[웹에서 보기](https://nicepayments.github.io/nicepay-manual/api/payment-subscribe.html)

# 빌링

## 빌링 결제창 호출
### 설명
빌링 서비스는 정기결제(한번의 결제수단 등록으로 반복적인 결제)를 구현할 수 있는 서비스 입니다.  
빌링 서비스는 빌키 발급, [빌키승인](#빌키승인), [빌키삭제](#빌키삭제) 순서로 연동 합니다. 빌키를 발급하는 방법은 승인 모델에 따라 다릅니다.

- [Server 승인 모델](#server-승인-모델-빌링-결제창) : 빌링 결제창 호출 뒤 가맹점 서버가 [빌키확정](#빌키확정) API를 호출 합니다.
- [Client 승인 모델](#client-승인-모델-빌링-결제창) : 인증이 끝나면 나이스페이가 빌키를 발급 합니다. 첫 결제까지 함께 할 수 있습니다.
- 결제자의 카드정보는 결제창에서만 입력되며, 가맹점은 카드정보를 받거나 저장하지 않습니다.

<br>

### 승인 모델별 차이

| 구분 | Server 승인 모델 (`R2_`) | Client 승인 모델 (`R1_`) |
|:----:|:-----|:-----|
| 결제창 호출 | `isBill: true`, `amount: 0` | 빌키 발급만 : `isBill: true`, `amount: 0`<br>빌키 발급과 첫 결제 : `isBill: true`, `isPay: true`, `amount` 0원 초과 |
| 빌키 발급 | 가맹점 서버가 빌키확정 API 호출 | 인증이 끝나면 나이스페이가 발급 |
| `returnUrl` 응답 | 인증 결과. bid 없음 | 최종 결과. 성공이면 bid 포함<br>`P026`은 [결과를 확인하지 못한 경우](#결과를-확인하지-못한-경우) 참고 |

<br>

> #### ⚠️ 중요
> 빌링 결제창은 Server 승인 모델과 Client 승인 모델의 [클라이언트 키](../common/api.md#클라이언트-키)에서 모두 사용할 수 있습니다. 클라이언트 키의 승인 모델에 맞는 절을 따라 주세요.  
> 빌링 결제창을 샌드박스에서 제공하지 않으므로, 빌키확정과 빌키확정 결과 조회도 샌드박스에서 사용할 수 없습니다.

<br>

### 지원 결제수단

| method        | 결제수단            | mallUserId | subMerchantName |
|:-------------:|:---------------:|:----------:|:---------------:|
| card          | 신용카드            | 선택         | 필수 아님           |
| kakaopay      | 카카오페이           | 필수         | 필수 아님           |
| naverpayCard  | 네이버페이-신용카드      | 필수         | 필수              |
| naverpayPoint | 네이버페이-포인트       | 필수         | 필수              |
| tosspay       | 토스페이            | 필수         | 필수 아님           |

<br>

## Server 승인 모델 빌링 결제창
### Over-view
<img src="../image/payment-subscribe-window.svg" width="800px">  

### Server 승인 모델 연동 순서
Server 승인 모델은 [빌링 결제창 호출](#server-승인-모델-빌링-결제창), [빌키확정](#빌키확정), [빌키승인](#빌키승인), [빌키삭제](#빌키삭제) 순서로 연동 합니다.

- 가맹점은 결제창을 `isBill: true`, `amount: 0`으로 호출 합니다.
- 결제자가 결제수단을 인증하면 나이스페이는 인증 결과를 `returnUrl`로 POST 합니다. 이 단계에서는 bid(빌키)가 발급되지 않습니다.
- 가맹점 서버는 응답된 tid로 [빌키확정](#빌키확정) API를 호출하고, 응답된 bid(빌키)를 저장 합니다.

<br>

> #### ⚠️ 중요
> 빌링 결제창 인증이 성공해도 bid(빌키)는 발급되지 않습니다. 인증 후 **10분 안에** [빌키확정](#빌키확정) API를 호출해야 합니다.  
> 인증 결과의 tid로 [승인](./payment-window-server.md#승인) API(`/v1/payments/{tid}`)를 호출하면 `U158`로 거절 됩니다.

<br>

### Server 승인 모델 결제창 화면
신용카드 빌링 결제창의 예시 화면 입니다.

<img src="../image/payment-subscribe-window-screen.png" width="360" style="border:0;border-radius:0" alt="신용카드 빌링 결제창 예시: 상품명, 0원, 카드번호, 유효기간, 식별정보, 이메일 입력과 등록하기 버튼">

<br>

### 샘플 코드 (빌링 결제창 호출)

웹 문서에서 파란색으로 표시한 줄은 필수 항목 입니다.

```html hl_lines="5 6 7 8 9 10 12"
<script src="https://pay.nicepay.co.kr/v1/js/"></script>
<script>
function billing() {
  AUTHNICE.requestPay({
    clientId: 'R2_xxxxxxxxxxxxxxxx',
    method: 'card',
    isBill: true,
    amount: 0,
    orderId: 'your-unique-orderid',
    goodsName: '정기구독',
    mallUserId: 'user-1234',
    returnUrl: 'https://your.site.com/billing/return',
    fnError: function (result) {
      alert('개발자확인용 : ' + result.errorMsg + '')
    }
  });
}
</script>
```

<br>

### 빌링 결제창 요청 명세
[결제창 요청 명세](./payment-window-server.md#공통)와 같고, 아래 항목의 값이 다르거나 추가 됩니다.

| Parameter  | Type    | 필수 | Byte | 설명 |
|:----------:|:-------:|:----:|:----:|:-----|
| isBill     | Boolean | O    | -    | 빌링 결제창 호출 여부<br>true : 빌링 결제창(기존 Y도 받습니다)<br>- 일반결제에서는 보내지 않습니다. |
| amount     | Integer | O    | 12   | 결제금액<br>빌링 결제창은 `0`만 허용 합니다. |
| method     | String  | O    | 20   | 결제수단<br>[지원 결제수단](#지원-결제수단)만 허용 합니다. |
| orderId    | String  | O    | 64   | 가맹점에서 관리하는 Unique한 주문번호<br>요청마다 새 orderId를 보냅니다.<br>- 이미 쓴 orderId는 다시 쓰지 않습니다. |
| mallUserId | String  | △    | 20   | 상점에서 관리하는 사용자 아이디<br>카카오페이, 네이버페이, 토스페이는 필수 |
| subMerchantName | String | △ | 100 | 네이버페이 하위 가맹점명<br>네이버페이(`naverpayCard`, `naverpayPoint`)는 필수 |

<br>

### 빌링 결제창 응답 명세
[결제창 응답 명세](./payment-window-server.md#응답-명세-server-승인-모델)와 같고, 아래 항목이 추가 됩니다.

| Parameter | Type   | 필수   | Byte | 설명 |
|:---------:|:------:|:------:|:----:|:-----|
| isBill    | String | 성공시 | 1    | Y : 빌링 결제창 인증 결과<br>- 인증에 성공한 경우(authResultCode=0000)에만 리턴됩니다. |

<br>

> #### ⚠️ 중요
> `returnUrl`로 응답된 `amount`(0), `orderId`, `signature`가 가맹점이 생성한 결제정보와 일치하는지 체크 후 [빌키확정](#빌키확정) API를 호출 해주세요.

<br>

## 빌키확정

### 빌키확정 설명
- 빌키확정은 Server 승인 모델의 빌링 결제창 인증 결과의 tid로 bid(빌키)를 발급받는 과정 입니다. Client 승인 모델은 빌키확정 API를 호출하지 않습니다.
- `returnUrl`로 응답된 tid로 `/v1/subscribe/{tid}/issue` API를 호출하면 bid(빌키)가 응답 됩니다.
- 인증 후 10분이 지나면 `U157`이 응답 됩니다. 이 경우 [빌링 결제창 호출](#server-승인-모델-빌링-결제창)부터 다시 진행 해주세요.

<br>

### 샘플 코드 (빌키확정)

```bash
curl -X POST 'https://api.nicepay.co.kr/v1/subscribe/{tid}/issue' \
-H 'Content-Type: application/json' \
-H 'Authorization: Basic ZWVjOGQzNTA4Y2IwNDI1ZGI5NTViMzBi...' \
-d '{
	"amount": 0
	,"ediDate": "2026-11-21T10:00:00.000+09:00"
	,"signData": "{위변조 검증 Data}"
}'
```

<br>

### 빌키확정 요청 명세
```bash
POST /v1/subscribe/{tid}/issue HTTP/1.1  
Host: api.nicepay.co.kr 
Authorization: Basic <credentials> or Bearer <token>
Content-type: application/json;charset=utf-8
```
| Parameter     | Type    | 필수 | Byte | 설명 |
|:-------------:|:-------:|:----:|:----:|:-----|
| amount        | Integer | O    | 12   | 결제금액<br>`0`만 허용 합니다. |
| ediDate       | String  | O    | -    | 전문생성일시<br>ISO 8601 형식 |
| signData      | String  | O    | 256  | 위변조 검증 Data<br>생성규칙 : hex(sha256(tid + amount + ediDate + SecretKey))<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다. |
| returnCharSet | String  |      | 10   | 응답파라메터 인코딩 방식<br>가맹점 서버의 encoding 방식 전달<br>utf-8(Default) / euc-kr |

- 경로의 `{tid}`는 빌링 결제창 `returnUrl`로 응답된 tid 입니다.

<br>

### 빌키확정 응답 명세
```bash
Content-type: application/json
```
| Parameter     | Type   | 필수 | Byte | 설명 |
|:-------------:|:------:|:----:|:----:|:-----|
| resultCode    | String | O    | 4    | 결과코드<br>0000 : 성공 / 그외 실패 |
| resultMsg     | String | O    | 100  | 결과메시지 |
| tid           | String | O    | 30   | 거래번호 |
| orderId       | String | O    | 64   | 상점 거래 고유번호 |
| bid           | String |      | 30   | 빌키<br>[빌키승인](#빌키승인), [빌키삭제](#빌키삭제) API 호출시 전달<br>- 성공시에만 리턴됩니다. |
| authDate      | String |      | -    | 인증일자 |
| cardCode      | String |      | 3    | 카드사 코드 |
| cardName      | String |      | 20   | 카드사 이름 |
| mallUserId    | String |      | 20   | 상점에서 관리하는 사용자 아이디 |
| status        | String | O    | 10   | 빌키확정 결과<br>issued : 발급 / failed : 실패 |
| messageSource | String | O    | 10   | 결과 출처<br>nicepay / external |
| signature     | String |      | 256  | 위변조 검증 데이터<br>- 빌키확정 성공(`resultCode`가 `0000`)시에만 리턴됩니다.<br>- 생성규칙 : hex(sha256(tid + bid + ediDate + SecretKey))<br>- 데이터 유효성 검증을 위해, 가맹점 수준에서 비교하는 로직 구현 권고<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다. |
| ediDate       | String |      | -    | 응답전문생성일시<br>ISO 8601 형식<br>- 빌키확정 성공시에만 리턴됩니다. |

<br>

> #### ⚠️ 중요
> 성공 여부는 HTTP 상태가 아니라 `resultCode`로 판정 합니다.  
> Server 승인 모델에서는 bid(빌키)를 가맹점 서버에 안전하게 저장하고, 브라우저로 전달하지 않습니다.  
> Client 승인 모델은 bid(빌키)가 `returnUrl`로 응답 됩니다.

<br>

### 빌키확정 예외처리
- 빌키확정 API 호출시 read-timeout이 발생한다면 같은 tid로 빌키확정 API를 다시 호출 해주세요.
- 이미 발급된 tid로 다시 호출하면 처음 빌키확정 응답과 같은 응답을 받습니다. 단, `signature`와 `ediDate`는 응답마다 새로 생성됩니다.
- 같은 tid의 빌키확정이 처리 중이면 `U156`이 응답 됩니다. 잠시 뒤 같은 tid로 다시 호출 해주세요.

<br>

### 빌키확정 결과 조회
빌키확정 응답을 받지 못한 경우, 같은 tid의 빌키확정 결과를 조회 합니다. 결과 조회는 확정 상태를 바꾸지 않습니다.

```bash
GET /v1/subscribe/{tid}/issue HTTP/1.1  
Host: api.nicepay.co.kr 
Authorization: Basic <credentials> or Bearer <token>
```
- 응답은 [빌키확정 응답 명세](#빌키확정-응답-명세)와 같습니다.
- 빌키확정 API를 호출하기 전이면 `U162`가 응답 됩니다.
- Client 승인 모델은 [결과를 확인하지 못한 경우](#결과를-확인하지-못한-경우)에 이 조회를 사용 합니다.

<br>

### 빌키확정 응답코드

| resultCode | 설명 | 조치 |
|:----------:|:-----|:-----|
| 0000 | 정상 처리되었습니다. | bid를 저장 합니다. |
| U100 | {0} 필수입력항목이 누락되었습니다. | 요청 값을 확인 합니다. |
| U119 | 지원하지 않는 지불수단입니다. | 빌링 결제창 호출부터 다시 진행 합니다. |
| U120 | TID가 유효하지 않습니다. | returnUrl로 응답된 tid를 그대로 전달 합니다. |
| U121 | 인증 요청내역이 존재하지 않습니다. | 인증한 clientId로 호출 합니다. (HTTP 404) |
| U155 | 2TR 빌링 인증 결과가 아닙니다. | 빌링 결제창(`isBill: true`)의 tid만 전달 합니다. |
| U156 | 빌키 발급을 처리하고 있습니다. 잠시 뒤 다시 요청해 주세요. | 잠시 뒤 같은 tid로 다시 호출 합니다. |
| U157 | 인증 뒤 빌키 발급 유효시간이 지났습니다. | 빌링 결제창 호출부터 다시 진행 합니다. |
| U159 | 빌키 발급 결과를 저장하지 못해 발급에 실패했습니다. | 빌링 결제창 호출부터 다시 진행 합니다. |
| U162 | 빌키 발급을 요청하기 전입니다. | (결과 조회) 빌키확정 API를 호출 합니다. |
| U163 | 빌키 발급 결과를 확인할 수 없습니다. | 나이스페이에 문의 합니다. |
| U312 | SIGN DATA 검증에 실패하였습니다. | signData 생성규칙을 확인 합니다. |
| U502 | 요청 금액이 올바르지 않습니다. | amount를 0으로 전달 합니다. |
| 9999 | 일시적인 오류가 발생하였습니다. | 같은 tid로 다시 호출해 `status`를 확인 합니다. |

- 표에 없는 `resultCode`가 올 수 있습니다(결제수단사 응답 코드 등). `status`가 `failed`이면 빌키확정이 실패한 것이므로 빌링 결제창 호출부터 다시 진행 합니다.

<br>

## Client 승인 모델 빌링 결제창
### Client 승인 모델 Over-view
<img src="../image/payment-subscribe-window-client.svg" width="800px">  

### Client 승인 모델 연동 순서
Client 승인 모델은 [빌링 결제창 호출](#client-승인-모델-빌링-결제창), [빌키승인](#빌키승인), [빌키삭제](#빌키삭제) 순서로 연동 합니다.

- `R1_`로 시작하는 [클라이언트 키](../common/api.md#클라이언트-키)로 결제창을 `isBill: true`로 호출 합니다.
- 결제자가 결제수단을 인증하면 나이스페이가 bid(빌키)를 발급 합니다. `isPay: true`이면 첫 결제까지 승인 합니다.
- 나이스페이는 최종 결과를 `returnUrl`로 POST 합니다. 성공이면 bid(빌키)가 포함 됩니다.
- `P026`은 결과를 확인하지 못한 것이며, PC는 `returnUrl`을 호출하지 않습니다. [결과를 확인하지 못한 경우](#결과를-확인하지-못한-경우)를 확인해 주세요.
- 가맹점 서버는 [빌키확정](#빌키확정) API를 호출하지 않습니다.

<br>

> #### ⚠️ 중요
> `isPay: true`로 연 결제창은 인증이 끝나면 첫 결제가 바로 승인 됩니다.  
> 결제창의 버튼은 "등록하기"로 표시되므로, 결제창을 열기 전에 구매자에게 첫 결제 금액이 바로 청구된다고 안내해 주세요.  
> 인증 거래번호(tid)로 [승인](./payment-window-server.md#승인) API(`/v1/payments/{tid}`)를 호출하면 `U174`로 거절 됩니다.

<br>

### Client 승인 모델 결제창 화면
신용카드 빌링 결제창의 예시 화면 입니다. 첫 결제를 함께 해도 버튼은 "등록하기"로 표시 됩니다.

**빌키 발급만 (0원)**

<img src="../image/payment-subscribe-window-screen.png" width="360" style="border:0;border-radius:0" alt="빌키 발급만 하는 신용카드 빌링 결제창 예시: 금액 0원, 버튼 등록하기">

**빌키 발급과 첫 결제 (1,000원)**

<img src="../image/payment-subscribe-window-screen-pay.png" width="360" style="border:0;border-radius:0" alt="빌키 발급과 첫 결제를 함께 하는 신용카드 빌링 결제창 예시: 금액 1,000원, 버튼 등록하기">

<br>

### 샘플 코드 (빌키 발급만)

웹 문서에서 파란색으로 표시한 줄은 필수 항목 입니다.

```html hl_lines="5 6 7 8 9 10 12"
<script src="https://pay.nicepay.co.kr/v1/js/"></script>
<script>
function issueBillkey() {
  AUTHNICE.requestPay({
    clientId: 'R1_xxxxxxxxxxxxxxxx',
    method: 'card',
    isBill: true,
    amount: 0,
    orderId: 'your-unique-orderid',
    goodsName: '정기구독',
    mallUserId: 'user-1234',
    returnUrl: 'https://your.site.com/billing/return',
    fnError: function (result) {
      alert('개발자확인용 : ' + result.errorMsg + '')
    }
  });
}
</script>
```

<br>

### 샘플 코드 (빌키 발급과 첫 결제)

웹 문서에서 파란색으로 표시한 줄은 필수 항목 입니다.

```html hl_lines="5 6 7 9 10 11 13"
<script src="https://pay.nicepay.co.kr/v1/js/"></script>
<script>
function issueBillkeyAndPay() {
  AUTHNICE.requestPay({
    clientId: 'R1_xxxxxxxxxxxxxxxx',
    method: 'card',
    isBill: true,
    isPay: true,
    amount: 1004,
    orderId: 'your-unique-orderid',
    goodsName: '정기구독',
    mallUserId: 'user-1234',
    returnUrl: 'https://your.site.com/billing/return',
    fnError: function (result) {
      alert('개발자확인용 : ' + result.errorMsg + '')
    }
  });
}
</script>
```

<br>

### Client 승인 모델 요청 명세
[결제창 요청 명세](./payment-window-client.md#공통)와 같고, 아래 항목의 값이 다르거나 추가 됩니다.

| Parameter  | Type    | 필수 | Byte | 설명 |
|:----------:|:-------:|:----:|:----:|:-----|
| isBill     | Boolean | O    | -    | 빌링 결제창 호출 여부<br>true : 빌링 결제창(기존 Y도 받습니다)<br>- 일반결제에서는 보내지 않습니다. |
| isPay      | Boolean |      | -    | 첫 결제 여부<br>true : 빌키 발급과 첫 결제<br>- 보내지 않으면 빌키만 발급 합니다.<br>- `true` 외의 값은 보내지 않은 것으로 처리 합니다. |
| amount     | Integer | O    | 12   | 결제금액<br>`isPay`가 없으면 `0`만 허용 합니다.<br>`isPay: true`이면 0원보다 커야 하며, 이 금액이 결제창에 표시되고 이 금액으로 첫 결제를 승인 합니다. |
| method     | String  | O    | 20   | 결제수단<br>[지원 결제수단](#지원-결제수단)만 허용 합니다. |
| orderId    | String  | O    | 64   | 가맹점에서 관리하는 Unique한 주문번호<br>요청마다 새 orderId를 보냅니다.<br>- 결제됐거나, 빌키 발급을 마쳤거나 진행 중인 orderId는 다시 쓸 수 없습니다. |
| mallUserId | String  | △    | 20   | 상점에서 관리하는 사용자 아이디<br>카카오페이, 네이버페이, 토스페이는 필수 |
| subMerchantName | String | △ | 100 | 네이버페이 하위 가맹점명<br>네이버페이(`naverpayCard`, `naverpayPoint`)는 필수 |
| cardQuota  | String  |      | -    | 보내지 않습니다.<br>- 값과 상관없이 거절 됩니다.<br>- 첫 결제는 일시불 입니다. |

<br>

### Client 승인 모델 응답 명세
[결제창 응답 명세](./payment-window-client.md#응답-명세-client-승인-모델)와 같고, 아래 항목의 값이 다르거나 추가 됩니다.

| Parameter  | Type    | 필수   | Byte | 설명 |
|:----------:|:-------:|:------:|:----:|:-----|
| resultCode | String  | O      | 4    | 결과코드<br>0000 : 빌키 발급(`isPay: true`이면 첫 결제까지) 성공<br>P026 : 결과를 확인하지 못함([결과를 확인하지 못한 경우](#결과를-확인하지-못한-경우)) |
| status     | String  |        | 20   | 처리상태<br>빌키 발급만 : issued, failed<br>빌키 발급과 첫 결제 : paid, failed<br>- `resultCode`가 `P026`이면 `failed`여도 실패 확정이 아닙니다. |
| bid        | String  | 성공시 | 30   | 빌키<br>다음 결제부터 [빌키승인](#빌키승인)에 사용 합니다. |
| tid        | String  |        | 30   | 거래번호<br>첫 결제까지 성공하면 결제 거래번호 입니다.<br>그 밖의 결과(빌키 발급만, 실패)는 인증 거래번호이며, 승인 API에 쓰지 않습니다. |
| amount     | Integer | O      | 12   | 결제금액<br>빌키 발급만이면 `0` |
| signature  | String  | 성공시 | 256  | 위변조 검증 데이터<br>- 빌키 발급만 : hex(sha256(tid + bid + ediDate + SecretKey))<br>- 빌키 발급과 첫 결제 : hex(sha256(tid + amount + ediDate + SecretKey))<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다. |
| ediDate    | String  | 성공시 | -    | 응답전문생성일시<br>ISO 8601 형식 |
| authDate   | String  |        | -    | 인증일자<br>- 빌키 발급만 응답 됩니다. |

<br>

### Client 승인 모델 결과 처리
- 카드 거절처럼 결과가 정해진 실패는 PC와 모바일 모두 `returnUrl`로 전체 결과(`resultCode`, `tid`, `orderId` 등)가 옵니다.
- `returnUrl`로 받은 `signature`, `amount`, `orderId`를 검증한 뒤 bid(빌키)를 가맹점 서버에 안전하게 저장 합니다.
- 첫 결제 승인이 실패하면 발급된 빌키는 폐기되고 `bid`는 응답되지 않습니다.
- 발급 뒤에는 [빌키승인](#빌키승인), [빌키삭제](#빌키삭제) API를 그대로 사용 합니다.

<br>

### 결과를 확인하지 못한 경우
`P026`(승인서버 요청 에러)은 결과를 확인하지 못한 것입니다. `status`가 `failed`여도 실패로 확정된 것이 아닙니다.  
발급이나 승인이 됐을 수도, 처리 중일 수도, 안 됐을 수도 있습니다.

> #### ⚠️ 중요
> `P026`을 받으면 새 `orderId`로 바로 다시 결제하지 마세요. 이중 결제가 될 수 있습니다.

<br>

`P026`은 PC와 모바일에서 받는 곳이 다릅니다.

- PC : `fnError`의 `errorMsg`("승인서버 요청 에러.")만 옵니다.
  - `returnUrl`은 호출되지 않습니다.
  - `resultCode`와 `tid`가 없으므로, 결제창 요청에 쓴 `orderId`로 찾아야 합니다.
- 모바일 : `returnUrl`로 `resultCode=P026`, `status=failed`, `tid`, `orderId`가 옵니다.

<br>

#### 빌키 발급과 첫 결제
1. `orderId`로 [거래를 조회](./status-transaction.md#거래조회orderid-활용) 합니다.
2. 결제된 거래가 있으면 `bid`를 받지 못한 상태이므로 나이스페이에 문의 합니다.
3. 결제된 거래가 없어도 처리 중일 수 있습니다. 새 `orderId`로 바로 다시 결제하지 말고, 잠시 뒤 다시 조회 합니다.
4. 계속 확인되지 않으면 나이스페이에 문의 합니다.

#### 빌키 발급만 : tid가 있을 때(모바일)
응답된 `tid`로 [빌키확정 결과 조회](#빌키확정-결과-조회)(`GET /v1/subscribe/{tid}/issue`)를 호출 합니다.

| 조회 결과 | 조치 |
|:----------|:-----|
| `0000` | `bid`를 저장 합니다. |
| `U156` (처리 중) | 잠시 뒤 같은 `tid`로 다시 조회 합니다. |
| `U163` | 나이스페이에 문의 합니다. |
| `U157`, 또는 그 밖에 `status`가 `failed`인 결과 | 발급되지 않았으므로 [빌링 결제창 호출](#client-승인-모델-빌링-결제창)부터 다시 합니다. |

#### 빌키 발급만 : tid가 없을 때(PC)
`orderId`를 알려 나이스페이에 문의 합니다.

<br>

### Client 승인 모델 응답코드
아래 코드는 결제창을 열기 전에 거절하는 코드 입니다. `U174`는 승인 API의 응답코드 입니다.

- PC : `fnError`의 `errorMsg`에 `[P056]메시지` 형식으로 옵니다.
- 모바일 : `returnUrl`로 옵니다.

| resultCode | 설명 | 조건 |
|:----------:|:-----|:-----|
| P053 | 빌링 결제(1TR)를 지원하지 않는 결제수단[{0}] 입니다. | 지원하지 않는 `method` |
| P054 | 빌링 결제(1TR) 요청 정보 길이 [{0}]가 최대길이 [{1}] 보다 큰값 입니다. | 요청에 담긴 주문 정보 전체의 길이가 4000바이트 초과 |
| P055 | 빌링 결제(1TR) 결제창을 사용할 수 없는 가맹점입니다. | 사용할 수 없는 가맹점 |
| P056 | 빌키 발급(1TR) 요청은 결제금액 0원만 허용합니다. | `isPay` 없이 `amount`가 0원 초과 |
| P057 | 필드명:[{0}],데이터:[{1}] 는 빌링 결제(1TR) 결제창에서만 사용할 수 있습니다. | `isBill: true` 없이, 또는 `R2_` 요청에 `isPay: true` |
| P058 | 빌링 결제(1TR) 결제창은 할부(cardQuota)를 지정할 수 없습니다. | `cardQuota`를 보냄 |
| U174 | 1TR 빌링 인증 결과로 일반 승인을 요청할 수 없습니다. | 인증 거래번호로 승인 API(`/v1/payments/{tid}`) 호출 |

아래는 결제창 공통 코드 중 Client 승인 모델 빌링에서 확인할 조건 입니다. 메시지는 [API 응답코드](../common/code.md#api-응답코드)를 확인해 주세요.

| resultCode | 조건 |
|:----------:|:-----|
| P007 | 필수 항목 누락 |
| P009 | 항목의 길이 초과 |
| P013 | `isPay: true`인데 `amount`가 0원, 또는 음수 |
| P015 | orderId 중복 |
| P025 | Client 승인 모델이 아닌 가맹점 |
| P036 | 면세금액 초과 |

<br>

## 빌키승인
### Over-view
<img src="../image/payment-subscribe-billing.svg" width="800px">  

### 설명
- 빌키 승인은 발급된 bid(빌키)를 통해 💳 결제(승인) 처리를 의미 합니다. 
- 등록된 빌키를 통해 `/v1/subscribe/{bid}/payments` API를 호출하면 💳 결제(승인) 처리가 됩니다.
- 빌키 승인을 위해 bid(빌키) 발급이 선행되어야 합니다. Server 승인 모델은 [빌키확정](#빌키확정)으로, Client 승인 모델은 빌링 결제창에서 발급 받습니다.

<br>

### 샘플 코드
```bash
curl -X POST 'https://api.nicepay.co.kr/v1/subscribe/{bid}/payments' \
-H 'Content-Type: application/json' \
-H 'Authorization: Basic ZWVjOGQzNTA4Y2IwNDI1ZGI5NTViMzBi...' \
-d '{
	"orderId":"{상점 거래 고유번호}"
	,"amount":500
	,"goodsName":"테스트 상품"
	,"cardQuota":0
	,"useShopInterest":false
}'
```

네이버페이 빌키는 `mallUserId`를 함께 보냅니다.

```bash
curl -X POST 'https://api.nicepay.co.kr/v1/subscribe/{bid}/payments' \
-H 'Content-Type: application/json' \
-H 'Authorization: Basic ZWVjOGQzNTA4Y2IwNDI1ZGI5NTViMzBi...' \
-d '{
    "orderId": "{상점 거래 고유번호}",
    "amount": 500,
    "goodsName": "테스트 상품",
    "cardQuota": 0,
    "useShopInterest": false,
    "mallUserId": "{상점 사용자 아이디}"
}'
```

토스페이 빌키는 `mallUserId`를 함께 보내고, `cardQuota`와 `useShopInterest`는 보내지 않습니다.

```bash
curl -X POST 'https://api.nicepay.co.kr/v1/subscribe/{bid}/payments' \
-H 'Content-Type: application/json' \
-H 'Authorization: Basic ZWVjOGQzNTA4Y2IwNDI1ZGI5NTViMzBi...' \
-d '{
    "orderId": "{상점 거래 고유번호}",
    "amount": 500,
    "goodsName": "테스트 상품",
    "mallUserId": "{상점 사용자 아이디}"
}'
```

<br>

### 요청 명세 (Body)

```bash
POST /v1/subscribe/{bid}/payments  
HTTP/1.1  
Host: api.nicepay.co.kr 
Authorization: Basic <credentials> or Bearer <token>
Content-type: application/json;charset=utf-8
```

| Parameter       | Type    | 필수 | Byte | 설명                                                             |
|-----------------|---------|------|------|------------------------------------------------------------------|
| orderId         | String  | O    | 64   | 상점 거래 고유번호<br>가맹점에서 관리하는 Unique한 주문번호 또는 결제번호<br>결제된 orderId로   재호출 불가            |
| amount          | Integer | O    | 12   | 결제 금액                                                        |
| goodsName       | String  | O    | 40   | 상품명                                                           |
| cardQuota       | String  | △    | 2    | 할부개월<br> 0:일시불, 2:2개월, 3:3개월   …<br>토스페이는 지원하지 않는 항목입니다. `0`이나 `false`도 보내지 말고 요청에서 빼 주세요(보내면 `U143`). 그 외 결제수단은 필수 |
| useShopInterest | Boolean | △    | -    | 상점분담무이자 사용여부 (현재 false만 사용 가능)<br>false : 유이자<br>토스페이는 지원하지 않는 항목입니다. `0`이나 `false`도 보내지 말고 요청에서 빼 주세요(보내면 `U143`). 그 외 결제수단은 필수       |
| mallUserId      | String  | △    | 20   | 상점에서 관리하는 사용자 아이디<br>네이버페이, 토스페이는 필수                                                            |
| buyerName       | String  | 　   | 30   | 구매자 이름                                                      |
| buyerTel        | String  | 　   | 20   | 구매자 전화번호<br>하이픈(-) 없이 숫자만   입력                                     |
| buyerEmail      | String  | 　   | 60   | 구매자 이메일                                                    |
| taxFreeAmt      | Integer | 　   | 12   | 면세공급가액<br>전체 거래금액(amount)중에서   면세에 해당하는 금액을 설정합니다. |
| mallReserved    | String  | 　   | 500  | 상점 정보 전달용 예비필드<br><br>승인응답 또는 webhook 시점에 요청 원문을 전달 합니다.<br> JSON string format으로 이용하시기를 권고 드립니다.<br>단, 큰따옴표(")는 이용불가                                       |
| ediDate         | String  | 　   | -    | 전문생성일시<br>ISO 8601 형식                                                    |
| signData        | String  | 　   | 256  | 위변조 검증 Data<br>생성규칙 : hex(sha256(orderId + bid +   ediDate + SecretKey))<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다.        |
| returnCharSet   | String  | 　   | 10   | 응답파라메터 인코딩 방식<br>가맹점 서버의 encoding 방식 전달<br>예시) utf-8(Default) / euc-kr                                    |

<br>

### 응답 명세 (Body)
```bash
Content-type: application/json

{
    "resultCode":"0000"
    ,"resultMsg":"정상 처리되었습니다."
    ,"tid":"{빌키 승인 거래번호 }"
    ,"orderId":"{상점 거래 고유번호}"
    ,"ediDate":"2023-02-14T18:41:26.100+0900"
    ,"status":"paid"
    ,"paidAt":"2023-02-14T18:41:25.000+0900"
    ,"failedAt":"0"
    ,"cancelledAt":"0"
    ,"payMethod":"card"
    ,"amount":500
    ,"balanceAmt":500
    ,"goodsName":"테스트 상품"
    ,"useEscrow":false
    ,"currency":"KRW"
    ,"receiptUrl":"{매출전표 확인 URL}"
    ,"issuedCashReceipt":false
    ,"card":{
        "cardCode":"06"
        ,"cardName":"신한"
        ,"cardNum":"{카드번호}"
        ,"cardQuota":0
        ,"isInterestFree":false
        ,"cardType":"credit"
        ,"canPartCancel":true
        ,"acquCardCode":"06"
        ,"acquCardName":"신한"
    }
}

```
| Parameter         | Type    | 필수 | Byte | 설명                                                                                                           |
|-------------------|---------|------|------|----------------------------------------------------------------------------------------------------------------|
| resultCode        | String  | O    | 4    | 결제결과코드<br> 0000 : 성공 / 그외 실패                                                                                        |
| resultMsg         | String  | O    | 100  | 결제결과메시지                                                                                                 |
| tid               | String  | O    | 30   | 결제 승인 키<br>최초 승인(가상계좌-채번)에 성공한 원거래의 NICEPAY 거래키 입니다.                                              |
| cancelledTid      | String  | 　   | 30   | 취소 거래 키<br>NICEPAY가 발행하는 취소 응답 TID (부분취소시 tid와 다른 값이 응답됨)<br>- 취소   요청건에 한하여 응답됨<br>- cancels 객체에서 현재 취소된 거래정보를 찾을 때 사용 하시면 됩니다.                                         |
| orderId           | String  | O    | 64   | 상점 거래 고유번호                                                                                             |
| ediDate           | String  | O    | -    | 응답전문생성일시 ISO 8601 형식                                                                                 |
| signature         | String  | 　   | 256  | 위변조 검증 데이터<br>- 유효한 거래건에   한하여 응답<br>- 생성규칙 :   hex(sha256(tid + amount + ediDate+ SecretKey))<br>- 데이터 유효성 검증을 위해, 가맹점 수준에서 비교하는 로직 구현 권고<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다.                                                      |
| status            | String  | O    | 20   | 결제 처리상태<br>paid:결제완료,   ready:준비됨, failed:결제실패, cancelled:취소됨, partialCancelled:부분 취소됨, expired:만료됨<br>['paid', 'ready', 'failed', 'cancelled', 'partialCancelled',   'expired']                                      |
| paidAt            | String  | O    | -    | 결제완료시점 ISO 8601 형식<br>결제완료가 아닐 경우 0    |
| failedAt          | String  | O    | -    | 결제실패시점 ISO 8601 형식<br>결제실패가 아닐 경우 0                                                       |
| cancelledAt       | String  | O    | -    | 결제취소시점 ISO 8601 형식결제취소가 아닐 경우 0 <br>부분취소인경우, 가장   마지막건의 취소 시간                   |
| payMethod         | String  | O    | 10   | 결제수단<br><br>card:신용카드,<br>vbank:가상계좌,<br>bank:계좌이체,<br>cellphone:휴대폰,<br>naverpay=네이버페이, kakaopay=카카오페이, samsungpay=삼성페이                   |
| amount            | Integer     | O    | 12   | 결제 금액                                                                                                      |
| balanceAmt        | Integer     | O    | 12   | 취소 가능 잔액<br>부분취소 거래인경우, 전체금액에서   현재까지 취소된 금액을 차감한 금액.                                        |
| goodsName         | String  | O    | 40   | 상품명                                                                                                         |
| mallReserved      | String  | 　   | 500  | 상점 정보 전달용 예비필드<br>returnUrl로 redirect되는 시점에 반환 됩니다.<br>JSON string format으로 이용하시기를 권고 드립니다.<br>단, 큰따옴표(")는 이용불가                                                                                     |
| useEscrow         | Boolean | O    | -    | 에스크로 거래 여부<br>false:일반거래 /   true:에스크로 거래                                                                          |
| currency          | String  | O    | 3    | 결제승인화폐단위<br>KRW:원화, USD:미화달러, CNY:위안화                                                                             |
| channel           | String  | 　   | 10   | pc:PC결제, mobile:모바일결제<br>['pc', 'mobile', 'null']                                                                                       |
| approveNo         | String  | 　   | 30   | 제휴사 승인 번호<br>신용카드, 계좌이체, 휴대폰                                                                                     |
| buyerName         | String  | 　   | 30   | 구매자 명                                                                                                      |
| buyerTel          | String  | 　   | 20   | 구매자 전화번호                                                                                                |
| buyerEmail        | String  | 　   | 60   | 구매자 이메일                                                                                                  |
| issuedCashReceipt | Boolean | 　   | -    | 현금영수증 발급여부<br>true:발행 /   false:미발행                                                                                     |
| receiptUrl        | String  | 　   | 200  | 매출전표 확인 URL                                                                                            |
| mallUserId        | String  | 　   | 20   | 상점에서 관리하는 사용자 아이디                                                                                |

<br>

### 할인정보 <img src="https://img.shields.io/badge/-Object-yellow"> <img src="https://img.shields.io/badge/-nullable-lightgrey">

| Parameter |           | Type   | 필수 | 　Byte | 설명                   |
|-----------|-----------|--------|------|--------|------------------------|
| coupon    | 　        | Object | 　   | -      | 즉시할인 프로모션 정보 |
| 　        | couponAmt | Integer    | 　   | 12     | 즉시할인 적용된 금액   |

<br>

### 카드 <img src="https://img.shields.io/badge/-Object-yellow"> <img src="https://img.shields.io/badge/-nullable-lightgrey">


| Parameter |                | Type    | 필수 | 　Byte | 설명                                                                                                      |
|-----------|----------------|---------|----|-------|---------------------------------------------------------------------------------------------------------|
| card      | 　              | Object  | 　  | 　     | 신용카드 정보                                                                                                 |
| 　         | cardCode       | String  | O  | 3     | 신용카드사별 코드                                                                                               |
|           | cardName       | String  | O  | 20    | 결제 카드사 이름<br>예) 비씨                                                                                      |
|           | cardNum        | String  | 　  | 20    | 카드번호<br>앞 6자 마지막 4자를 제외한 가운데 숫자 마스킹 처리됨<br>예) 536112******1234<br>- 카카오머니/네이버포인트/페이코포인트 전액결제 거래인경우 null |
|           | cardQuota      | String  | O  | 3     | 할부개월<br>0:일시불, 2:2개월, 3:3개월   …                                                                         |
|           | isInterestFree | Boolean | O  | -     | 상점분담무이자 여부<br>true:무이자,   false:일반                                                                      |
|           | cardType       | String  | 　  | 1     | 카드 구분<br>credit:신용,   check:체크                                                                          |
|           | canPartCancel  | String  | O  | -     | 부분취소 가능 여부<br>true:가능,   false:불가능                                                                      |
|           | acquCardCode   | String  | O  | 3     | 매입카드사코드                                                                                                 |
|           | acquCardName   | String  | O  | 100   | 매입카드사명                                                                                                  |

<br>

## 빌키삭제
### Over-view
<img src="../image/payment-subscribe-expire.svg" width="800px">  

### 설명
빌키 삭제는 발급된 bid(빌키)를 삭제는 과정을 의미 합니다.  
등록된 빌키를  통해 `/v1/subscribe/{bid}/expire` API를 호출하면 빌키 삭제 처리가 됩니다.  
삭제된 빌키는 복원과 💳 승인(결제)가 불가 합니다.  

응답을 받지 못했으면, 같은 `bid`로 다시 요청합니다. 이때도 `orderId`는 새로 만들어 보냅니다.  
`U115`가 응답되면 이미 삭제된 빌키입니다.  

<br>

### 샘플 코드
``` bash
curl -X POST 'https://api.nicepay.co.kr/v1/subscribe/{bid}/expire' \
-H 'Content-Type: application/json' \
-H 'Authorization: Basic ZWVjOGQzNTA4Y2IwNDI1ZGI5NTViMzBiZjM...' \
-d '{
    "orderId": "{상점 거래 고유번호}"
}'
```

간편결제(카카오페이, 네이버페이, 토스페이) 빌키는 `reason`을 함께 보냅니다.

```bash
curl -X POST 'https://api.nicepay.co.kr/v1/subscribe/{bid}/expire' \
-H 'Content-Type: application/json' \
-H 'Authorization: Basic ZWVjOGQzNTA4Y2IwNDI1ZGI5NTViMzBi...' \
-d '{
    "orderId": "{상점 거래 고유번호}",
    "reason": "{삭제 사유}"
}'
```

<br>

### 요청 명세 (Body)
```bash
POST /v1/subscribe/{bid}/expire   
HTTP/1.1  
Host: api.nicepay.co.kr 
Authorization: Basic <credentials> or Bearer <token>
Content-type: application/json;charset=utf-8
```
| Parameter     | Type   | 필수 | Byte | 설명                                                          |
|---------------|--------|------|------|---------------------------------------------------------------|
| orderId       | String | O    | 64   | 상점 거래 고유번호<br>삭제 요청마다 새로 만든 고유한 번호를 보냅니다.<br>- 삭제할 빌키는 `bid`로 정해집니다.           |
| reason        | String | △    | 100  | 삭제 사유<br>간편결제(카카오페이, 네이버페이, 토스페이)는 필수                                |
| ediDate       | String | 　   | -    | 전문생성일시<br> ISO 8601 형식                                                 |
| signData      | String | 　   | 256  | 위변조 검증 Data<br>생성규칙 : hex(sha256(orderId + bid +   ediDate + SecretKey))<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다.     |
| returnCharSet | String | 　   | 10   | 응답파라메터 인코딩 방식<br>가맹점 서버의 encoding 방식 전달<br>예시) utf-8(Default) / euc-kr                                 |	

<br>

### 응답 명세 (Body)
```bash
Accept: application/json

{
    "resultCode":"0000"
    ,"resultMsg":"정상 처리되었습니다."
    ,"tid":"{거래번호}"
    ,"orderId":"{상점 거래 고유번호}"
    ,"bid":"{삭제처리된 빌키}"
    ,"authDate":"2023-02-14T18:43:41.712+0900"
}

```
| Parameter  | TYPE   | 필수 | 크기 | 설명                                    |
|------------|--------|------|------|-----------------------------------------|
| resultCode | String | O    | 4    | 결제결과코드<br>0000 : 성공 / 그외 실패                 |
| resultMsg  | String | O    | 100  | 결제결과메시지<br>예시) 빌키가 정상적으로 생성되었습니다. |
| tid        | String | O    | 30   | 거래를 구분하는 transaction ID<br>예시) nictest00m01011104191651325596    |
| orderId    | String | O    | 64   | 상점 거래 고유번호                           |
| bid        | String | O    | 30   | 빌키<br>NICEPAY가 발급한 빌링 아이디            |
| authDate   | String | 　   | -    | ISO 8601 형식<br>처리에 성공한경우 리턴됩니다.           |

[전체 문서 목록](../README.md)
