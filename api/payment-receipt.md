[웹에서 보기](https://nicepayments.github.io/nicepay-manual/api/payment-receipt.html)

# 현금영수증	

## 현금영수증 연동 순서
### Over-view
<img src="../image/payment-receipt-flow.svg" width="800px">

### 호출 순서
현금성 결제 후 현금영수증을 별도로 발급할 때는 아래 순서로 호출 합니다. 네 단계 모두 가맹점 서버에서 호출 합니다.

| 순서 | 언제 | API | 보내는 값 | 응답에서 쓰는 값 |
|:----:|:-----|:----|:----------|:-----------------|
| 1. [발급](#현금영수증-발급) | 현금성 결제 후 | `/v1/receipt` | orderId, amount, receiptType, receiptNo 등 | tid (저장) |
| 2. [발급 결과 조회](#현금영수증-조회) | 발급 요청 성공 후 D+2일 | `/v1/receipt/{tid}` | 1의 tid | status, approveNo |
| 3. [취소](#현금영수증-취소) | 발급한 현금영수증을 취소할 때 | `/v1/receipt/{tid}/cancel` | 1의 tid, orderId, reason | resultCode, balanceAmt |
| 4. [취소 결과 조회](#현금영수증-조회) | 취소 요청 성공 후 D+2일 | `/v1/receipt/{tid}` | 1의 tid | cancels의 status |

<br>

> #### ⚠️ 중요
> 발급, 취소 응답의 `resultCode` `0000`은 요청이 완료 되었다는 뜻 입니다. 국세청 처리 결과는 조회로 확인 합니다.  
> 조회 응답의 `resultCode` `0000`은 조회가 성공했다는 뜻 입니다. 발급, 취소 결과는 `status`로 판정 합니다.  
> D+2일은 영업일 기준 최대 시간간격 입니다.

<br>

### 발급 결과 판정
취소를 요청하기 전에는 조회 응답의 `status`로 판정 합니다. `status`가 `issued`이면 `approveNo`가 국세청 발행번호 입니다.

| status | 뜻 | 조치 |
|:-------|:---|:-----|
| issueRequested | 발급 접수 완료, 국세청 처리 전 | 나중에 다시 조회 합니다. |
| issued | 국세청 발급 완료 | `approveNo`를 저장 합니다. |
| issueFailed | 발급 실패 | 다시 발급하려면 새 `orderId`로 발급을 요청 합니다. |
| issueReqCancelled | 국세청 접수 전에 발급 요청이 회수됨 | 다시 발급하려면 새 `orderId`로 발급을 요청 합니다. |

<br>

### 취소할 때 보내는 값

| 구분 | cancelAmt | orderId | 금액 항목 |
|:----:|:----------|:--------|:----------|
| 전액취소 | 보내지 않습니다. | 필수 | 선택 |
| 부분취소 | 취소할 금액 | 발급, 이전 부분취소와 다른 새 값 | supplyAmt, goodsVat, taxFreeAmt, serviceAmt 필수 |

<br>

### 취소 결과 판정
취소를 요청한 뒤에는 조회 응답 `cancels` 배열의 항목마다 `status`를 확인 합니다. 부분취소를 여러 번 하면 항목이 여러 개 입니다.  
조회에는 발급 요청 때 받은 tid를 사용 합니다.

| cancels의 status | 뜻 |
|:-----------------|:---|
| cancelRequested | 취소 접수 완료, 국세청 처리 전 |
| cancelled | 국세청 취소 완료 |
| cancelFailed | 취소 실패 |
| cancelReqCancelled | 국세청 접수 전에 취소 요청이 회수됨 |

<br>

## 현금영수증 발급
### Over-view
<img src="../image/payment-receipt-issue.svg" width="800px">

### 설명
현금영수증은 [발급](#현금영수증-발급), [취소](#현금영수증-취소), [조회](#현금영수증-조회) 과정을 통해 관리가 가능 합니다.  
현금영수증 발급요청이 성공하면 정보는 다음날 국세청으로 전달되고 현금영수증 발급을 처리를 진행 합니다.  
국세청의 발급 처리 기간을 고려하여 현금영수증 발급 요청 성공 ⏱️ D+2일 기준으로 [현금영수증 조회](#현금영수증-조회)를 처리하면 현금영수증 발급(승인)여부를 확인 할 수 있습니다.  
현금영수증 발급 요청은 결제자 정보 및 유형을 `v1/receipt/` API로 전달 하는 것으로 완료 됩니다.  

<br>

> #### ⚠️ 중요  
> 현금영수증 발급요청 성공은 국세청으로 현금영수증 데이터 전달을 위한 요청이 완료 되었음을 의미 합니다.  
> 국세청으로 발급처리 요청과 발급여부 조회까지의 시간간격은 영업일 기준 최대 ⏱️ D+2일 발생합니다.

<br>

### 샘플 코드
```bash
curl -X POST 'https://api.nicepay.co.kr/v1/receipt' \
-H 'Content-Type: application/json' \
-H 'Authorization: Basic YWYwZDExNjIzNmRmNDM3ZjQ4...' \
-d '{
    "orderId" : "merchant-order-id",
    "amount" : 1000,
    "goodsName" : "나이스상품",
    "receiptType" : "individual",
    "receiptNo" : "01012341234",
    "supplyAmt" : 250,
    "goodsVat" : 250,
    "taxFreeAmt" : 250,
    "serviceAmt" : 250
}'
```

<br>

### 요청 명세 (Body)
``` bash
POST /v1/receipt/  HTTP/1.1  
Host: api.nicepay.co.kr 
Authorization: Basic <credentials> or Bearer <token>
Content-type: application/json;charset=utf-8
```
| Parameter     | Type   | 필수 | 크기 | 상세 설명                                                        |
|---------------|--------|------|------|------------------------------------------------------------------|
| orderId       | String | O    | 64   | 상점 거래 고유번호<br>가맹점에서 관리하는 Unique한 주문번호 또는 결제번호<br>결제된 orderId로   재호출 불가                                   |
| amount        | Integer    | O    | 12   | 현금영수증 발행금액                                              |
| goodsName     | String | O    | 40   | 상품명                                                           |
| receiptType   | String | O    | 20   | 현금영수증 발급 유형<br> individual : 개인 소득공제용<br>company : 사업자 지출증빙용                                      |
| receiptNo     | String | O    | 20   | 현금영수증 발행대상 식별정보<br>휴대폰번호(10 자리   또는 11 자리) 또는 사업자번호(10   자리)<br>- receiptType 이 individual 인경우 휴대폰번호 <br>- receiptType 이 company 인경우   사업자번호<br>- '-'없이 숫자만 입력                                            |
| supplyAmt     | Integer    | O    | 12   | amount중 공급가액<br>전체 거래금액(amount)중에서   공급가액에 해당하는 금액<br>해당없을 경우 0                                                  |
| goodsVat      | Integer    | O    | 12   | amount중 부가가치세<br>전체 거래금액(amount)중에서   부가세에 해당하는 금액<br>해당없을 경우 0                                                  |
| taxFreeAmt    | Integer    | O    | 12   | amount중 면세공급가액<br> 전체 거래금액(amount)중에서   면세에 해당하는 금액<br>해당없을 경우 0                                                  |
| serviceAmt    | Integer    | O    | 12   | amount중 봉사료<br> 전체 거래금액(amount)중에서   봉사료에 해당하는 금액<br>해당없을 경우 0                                                  |
| buyerName     | String | 　   | 30   | 구매자 이름                                                      |
| buyerTel      | String | 　   | 40   | 구매자 전화번호<br>하이픈(-) 없이 숫자만   입력                                     |
| buyerEmail    | String | 　   | 60   | 구매자 이메일                                                                             |
| ediDate       | String | 　   | -    | 전문생성일시<br>ISO 8601 형식                                                               |
| signData      | String | 　   | 256  | 위변조 검증 Data <br>생성규칙 : hex(sha256(orderId + amount +   ediDate + SecretKey))<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다.        |
| returnCharSet | String | 　   | 10   | 응답파라메터 인코딩 방식<br>가맹점 서버의 encoding 방식 전달<br>예시) utf-8(Default) / euc-kr                                    |

<br>


### 응답 명세 (Body)
```bash

Content-type: application/json

```
| Parameter  | TYPE   | 필수 | 크기 | 설명                                                                 |
|------------|--------|------|------|----------------------------------------------------------------------|
| resultCode | String | O    | 4    | 결과코드<br>0000 : 성공 / 그외 실패                                              |
| resultMsg  | String | O    | 100  | 결과메시지                                                           |
| tid        | String | O    | 30   | 결제 승인 키<br>NICEPAY 거래키 입니다.                                               |
| orderId    | String | O    | 64   | 상점 거래 고유번호                                                   |
| approvedAt | String | O    | -    | 발급시점<br>ISO 8601 형식<br>발급완료가 아닐 경우 0                                               |
| approveNo  | String | 　   | 30   | 현금영수증 국세청 발행번호<br>발급 성공시 리턴됩니다.                                              |
| ediDate    | String |     | 14   | 응답전문생성일시<br>ISO 8601 형식                                                        |
| signature  | String | 　   | 256  | 위변조 검증 데이터<br>- 유효한 거래건에   한하여 응답<br>- 생성규칙 :   hex(sha256(tid + orderId + ediDate+ SecretKey))<br>- 데이터 유효성 검증을 위해, 가맹점 수준에서 비교하는 로직 구현 권고<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다.            |

<br>

## 현금영수증 취소

### Over-view
<img src="../image/payment-receipt-cancel.svg" width="800px">

### 설명
현금영수증 취소는 현금영수증 발급 성공 건의 취소를 의미 합니다.  
현금영수증 취소 요청은 현금영수증 발급요청 성공시 응답받은 tid와 취소 금액을 `/v1/receipt/{tid}/cancel` API에 전달하는 것으로 처리 됩니다.

<br>

> #### ⚠️ 중요  
> 현금영수증 취소요청 성공은 국세청으로 현금영수증 취소 데이터 전달을 위한 요청이 완료 되었음을 의미 합니다.   
> 국세청으로 취소처리 요청과 조회까지의 시간간격은 영업일 기준 최대 ⏱️ D+2일 발생합니다.  

<br>

### 샘플 코드
``` bash
curl -X POST 'https://api.nicepay.co.kr/v1/receipt/nicuntct1m04012107272036221413/cancel' \
-H 'Content-Type: application/json' \
-H 'Authorization: Basic YWYwZDExNjIzNmRmNDM3ZjgzMTQ4M2...' \
-d '{
    "orderId" : "merchant-order-id",
    "reason" : "sample-code"
}'
```

<br>

### 요청 명세 (Body)
``` bash
POST /v1/receipt/{tid}/cancel  
HTTP/1.1  
Host: api.nicepay.co.kr 
Authorization: Basic <credentials>  or Bearer <token>
Content-type: application/json;charset=utf-8
```
| Parameter     | Type   | 필수 | Byte | 설명                                                                    |
|---------------|--------|------|------|-------------------------------------------------------------------------|
| orderId       | String | O    | 64   | 상점 거래 고유번호<br>가맹점에서 관리하는 Unique한 주문번호 또는 결제번호<br>결제된 orderId로 재호출 불가                                            |
| reason        | String | O    | 100  | 취소사유                                                                |
| cancelAmt     | Integer    | 　   | 12   | 취소요청금액<br>누락이면 전액취소<br>- 부분취소시 supplyAmt, goodsVat, taxFreeAmt, serviceAmt 필드 필수 전달 |
| ediDate       | String | 　   | -    | 전문생성일시<br>ISO 8601 형식                                                           |
| signData      | String | 　   | 256  | 위변조 검증 데이터<br>생성규칙 : hex(sha256(tid + ediDate + SecretKey))<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다.               |
| returnCharSet | String | 　   | 10   | 응답파라메터 인코딩 방식<br>가맹점 서버의 encoding 방식 전달<br>예시) utf-8(Default) / euc-kr                                           |
| supplyAmt     | Integer    | 　   | 12   | 취소금액(cancelAmt)중에서 공급가액에 해당하는 금액                      |
| goodsVat      | Integer    | 　   | 12   | 취소금액(cancelAmt)중에서 부가세에 해당하는 금액                        |
| taxFreeAmt    | Integer    | 　   | 12   | 취소금액(cancelAmt)중에서 면세에 해당하는 금액                          |
| serviceAmt    | Integer    | 　   | 12   | cancelAmt중 봉사료<br>취소금액(cancelAmt)중에서 봉사료에 해당하는 금액                        |

<br>

### 응답 명세 (Body)
``` bash

Content-type: application/json

```
| Parameter   | Type   | 필수 | 크기 | 상세 설명                                                               |
|-------------|--------|------|------|-------------------------------------------------------------------------|
| resultCode  | String | O    | 4    | 결과코드<br>0000 : 성공 / 그외 실패                                                 |
| resultMsg   | String | O    | 100  | 결과메시지                                                              |
| tid         | String | O    | 30   | 취소 거래 키<br>NICEPAY 거래키 입니다.                                                  |
| orderId     | String | O    | 64   | 상점 거래 고유번호                                                      |
| cancelAmt   | Integer    | O    | 12   | 취소금액<br>취소 실패일 경우 0                                                      |
| balanceAmt  | Integer    | O    | 12   | 취소 가능한 잔액<br>부분취소 거래인경우, 전체금액에서   현재까지 취소된 금액을 차감한 금액. |
| cancelledAt | String | O    | -    | 취소시점<br>ISO 8601 형식<br>취소 실패일 경우 0                                                      |
| approveNo   | String | 　   | 30   | 현금영수증 국세청 취소 승인번호<br>취소 성공시 리턴됩니다.                                                 |
| ediDate     | String |     | 14   | 응답전문생성일시<br>ISO 8601 형식                                                           |
| signature   | String | 　   | 256  | 위변조 검증 데이터<br>- 유효한 거래건에   한하여 응답<br>- 생성규칙 :   hex(sha256(tid + orderId + ediDate+ SecretKey))<br>- 데이터 유효성 검증을 위해, 가맹점 수준에서 비교하는 로직 구현 권고<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다.               |

<br>

## 현금영수증 조회
### Over-view
<img src="../image/payment-receipt-get.svg" width="800px">  

### 설명
현금영수증 조회는 현금영수증 요청 건의 조회를 의미 합니다.  
현금영수증 발급요청 성공시 응답받은 tid `/v1/receipt/{tid}` API에 전달하는 것으로 조회 처리 됩니다.

<br>

> #### ⚠️ 중요  
> 국세청으로 발급처리 요청과 발급여부 조회까지의 시간간격은 영업일 기준 최대 ⏱️ D+2일 발생합니다.  

<br>

### 샘플 코드
``` bash
curl -X GET 'https://api.nicepay.co.kr/v1/receipt/nicuntct1m04012107272036221413' \
-H 'Content-Type: application/json' \
-H 'Authorization: Basic YWYwZDExNjIzNmRmNDM3ZjgzMTQ4M2...' 
```

<br>

### 요청 명세 (Body)
``` bash
GET /v1/receipt/{tid}   
HTTP/1.1  
Host: api.nicepay.co.kr 
Authorization: Basic <credentials>  or Bearer <token>
Content-type: application/json;charset=utf-8
```
| Parameter     | Type   | 필수 | Byte | 설명                                                                      |
|---------------|--------|------|------|---------------------------------------------------------------------------|
| ediDate       | String | 　   | -    | 전문생성일시<br>ISO 8601 형식                                                             |
| signData      | String | 　   | 256  | 위변조 검증 Data<br>생성규칙 : hex(sha256(tid + ediDate +   SecretKey))<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다.                 |
| returnCharSet | String | 　   | 10   | 응답파라메터 인코딩 방식<br>가맹점 서버의 encoding 방식 전달<br>예시) utf-8(Default) / euc-kr                                             |

<br>

### 응답 명세 (Body)
``` bash
Content-type: application/json
```
| Parameter | Type | 필수 | Byte | 설명 |
|---|---|---|---|---|
| resultCode | String | O | 4 | 결과코드<br>0000 : 성공 / 그외 실패 |
| resultMsg | String | O | 100 | 결과메시지 |
| tid | String | O | 30 | 현금영수증 발급 거래 키<br>NICEPAY 거래키 입니다. |
| orderId | String | O | 64 | 발급 요청의 상점 거래 고유번호 |
| ediDate | String | O | - | 응답전문생성일시<br>ISO 8601 형식 |
| signature | String |  | 256 | 위변조 검증 데이터<br>- 유효한 거래건에 한하여 응답<br>- 생성규칙 : hex(sha256(tid + amount + ediDate + SecretKey))<br>- SecretKey는 가맹점관리자에 로그인 하여 확인 가능합니다. |
| status | String | O | 20 | 발급 상태<br>issueRequested : 발급 접수 완료, 국세청 처리 전<br>issued : 국세청 발급 완료<br>issueFailed : 발급 실패<br>issueReqCancelled : 국세청 접수 전에 발급 요청이 회수됨<br>취소가 있으면 `cancelled` 또는 `partialCancelled`가 올 수 있습니다. 이 값으로 전액취소와 부분취소를 구분하지 않습니다.<br>취소 결과는 cancels의 status로 확인합니다. |
| approvedAt | String | O | - | 발급시점<br>ISO 8601 형식 |
| payMethod | String | O | 10 | 결제수단<br>cashrcpt : 현금영수증 |
| amount | Integer | O | 12 | 현금영수증 발행금액 |
| balanceAmt | Integer | O | 12 | 잔액<br>amount에서 cancels의 amount 합계를 차감한 금액 |
| goodsName | String | O | 40 | 상품명 |
| approveNo | String |  | 30 | 현금영수증 국세청 발행번호<br>발급 성공시 리턴됩니다. |
| buyerName | String |  | 30 | 구매자 이름<br>일부 문자를 마스킹하여 응답합니다. |
| buyerTel | String |  | 40 | 구매자 전화번호<br>일부 문자를 마스킹하여 응답합니다. |
| buyerEmail | String |  | 60 | 구매자 이메일<br>일부 문자를 마스킹하여 응답합니다. |
| receiptUrl | String | O | 200 | 매출전표 확인 URL |

<br>

### 취소 <img src="https://img.shields.io/badge/-Array-blueviolet"> <img src="https://img.shields.io/badge/-nullable-lightgrey">

| Parameter | | Type | 필수 | Byte | 설명 |
|---|---|---|---|---|---|
| cancels | | Array | | | 취소/부분취소 내역<br>취소가 없으면 값이 없습니다. |
| | tid | String | O | 30 | 취소 거래 키<br>NICEPAY 거래키 입니다. |
| | amount | Integer | O | 12 | 취소금액 |
| | status | String | O | 20 | 취소 상태<br>cancelRequested : 취소 접수 완료, 국세청 처리 전<br>cancelled : 국세청 취소 완료<br>cancelFailed : 취소 실패<br>cancelReqCancelled : 국세청 접수 전에 취소 요청이 회수됨 |
| | cancelledAt | String | O | - | 취소시점<br>ISO 8601 형식 |
| | receiptType | String | O | 20 | 현금영수증 발급 유형<br>individual : 개인 소득공제용<br>company : 사업자 지출증빙용 |
| | approveNo | String |  | 30 | 현금영수증 국세청 취소 승인번호<br>취소 성공시 리턴됩니다. |
| | supplyAmt | Integer |  | 12 | 취소금액 중 공급가액 |
| | goodsVat | Integer |  | 12 | 취소금액 중 부가가치세 |
| | taxFreeAmt | Integer |  | 12 | 취소금액 중 면세공급가액 |
| | serviceAmt | Integer |  | 12 | 취소금액 중 봉사료 |
| | receiptUrl | String | O | 200 | 취소에 대한 매출전표 확인 URL |

[전체 문서 목록](../README.md)
