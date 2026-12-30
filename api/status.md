[웹에서 보기](https://nicepayments.github.io/nicepay-manual/api/status.html)

# 조회

### 거래 조회
👉 [거래 조회](./status-transaction.md)

나이스페이 통해 발생된 거래를 tid(거래id), orderId(주문번호)를 통해 조회 할 수 있습니다.

---

### 약관 조회
👉 [약관 조회](./status-terms.md)  

💡 결제창 없이 결제를 제공하는 경우 노출해야 하는 약관 데이터를 조회 할 수 있습니다.

---

### 카드 이벤트 조회
👉 [카드 이벤트 조회](./status-event.md)  

카드사가 진행하는 할부 이벤트 정보를 조회 할 수 있습니다.

---

### 카드 무이자 조회
👉 [카드 무이자 조회](./status-interest.md)  

카드 무이자 정보 조회가 필요할 때 사용 할 수 있습니다.

---

## 결제 화면을 직접 만들 때의 호출 순서
나이스페이 결제창 대신 가맹점이 만든 화면에서 결제수단, 카드사, 할부개월을 고르게 하는 경우의 순서 입니다.

<img src="../image/payment-card-screen.svg" width="800px">

세 API는 모두 가맹점 서버에서 호출 합니다. 브라우저에는 응답에서 화면에 쓸 값만 전달 합니다.

<br>

### 1. 결제 화면을 띄우기 전 : 약관 조회
[약관 조회](./status-terms.md) API를 약관 유형(`termsType`)마다 한 번씩 호출 합니다. 결제를 요청하기 전에 사용자에게 고지 합니다.

| 응답 필드 | 화면에 쓰는 곳 |
|:----------|:---------------|
| termsTitle | 약관 동의 항목의 제목 |
| content | 약관 전문 |

<br>

### 2. 결제 화면을 띄우기 전 : 카드 이벤트 조회
결제금액을 `amount`로 [카드 이벤트 조회](./status-event.md) API를 호출 합니다. `useAuth`는 인증 거래이면 `true`, 빌링(비인증)이면 `false` 입니다.  
결제금액이 바뀌면 다시 호출 합니다.

| 응답 필드 | 화면에 쓰는 곳 |
|:----------|:---------------|
| interestFree[].cardCode | 카드사 선택 값 |
| interestFree[].cardName | 카드사 이름 |
| interestFree[].freeInstallment | 그 카드사의 무이자 할부개월 표시<br>`02:03`은 2개월, 3개월 |
| cardPoint | 카드사 포인트를 쓸 수 있는 카드 표시<br>`01:02`처럼 카드코드를 나열 |

- `interestFree`는 무이자 정보 입니다. 결제할 수 있는 전체 카드사 목록이 아닙니다. 전체 카드코드는 [코드집](../common/code.md#카드코드)을 확인해 주세요.
- 제공할 무이자가 없으면 `interestFree`가 없을 수 있습니다.
- 기준금액이 5만원 이하이면 무이자를 제공하지 않는 것으로 응답 됩니다.

<br>

### 3. 카드사를 고를 때
2에서 받은 응답에는 카드사별 값이 모두 있습니다. 고른 `cardCode`의 `freeInstallment`를 할부개월 선택 항목에 표시 합니다.

<br>

### 4. 결제를 요청할 때
고른 카드사와 할부개월을 결제 방식에 맞는 요청에 넣습니다. 할부개월의 자리수는 요청마다 다릅니다.

| 결제 방식 | 카드사 | 할부개월 |
|:----------|:-------|:---------|
| [결제창](./payment-window-server.md#결제창-server-승인-모델)의 카드사 바로 노출(`method: 'directCard'`) | cardCode | cardQuota : 2자리. 일시불 `00`, 3개월 `03` |
| [EPAY](./payment-epay.md) | cardCode | cardQuota : 일시불 `0`, 3개월 `3` |
| [빌키승인](./payment-subscribe.md#빌키승인) | 빌키를 발급한 카드 | cardQuota : 일시불 `0`, 3개월 `3`<br>토스페이 빌키는 보내지 않습니다. |

- 빌키승인은 카드사를 새로 고르지 않습니다. 빌키를 발급할 때 응답받은 `cardCode`의 무이자 정보를 표시 합니다.
- `interestFree`는 나이스페이 기본 무이자와 상점 무이자를 합친 값 입니다. 상점분담무이자(`useShopInterest`) 사용 조건은 각 API의 명세를 따릅니다.

<br>

### 금액 구간별 무이자 안내표가 필요할 때
금액과 관계없이 카드사별 무이자 조건 전체를 보여주려면 [카드 무이자 조회](./status-interest.md) API를 호출 합니다.

| 응답 필드 | 화면에 쓰는 곳 |
|:----------|:---------------|
| interestFree[].cardName | 카드사 이름 |
| freeInstallment[].minAmt, maxAmt | 적용 금액 구간 |
| freeInstallment[].installment | 그 구간의 무이자 할부개월 |
| freeInstallment[].eventToDate | 이벤트 제공 기한 |

- 한 카드사의 `freeInstallment`는 여러 건일 수 있습니다. 금액 조건에 맞는 항목의 `installment`를 모두 합쳐 표시 합니다.

[전체 문서 목록](../README.md)
