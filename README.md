# all-k-in-one-data

**All K in One** 앱이 읽는 상품 목록입니다. `v1/products.json`이 바뀌면 앱이 스스로 새로 받습니다.

The product list read by the All K in One app. Group and brand names only say which item is meant. We are not the seller, and we are not connected with the groups, their agencies or the brands.

## 목록을 고칠 때

1. `v1/products.json`을 고치고 맨 위의 `rev`를 1 올립니다. 앱은 `rev`가 더 큰 목록만 받습니다.
2. 새 상품이면 올린 날을 `added`에 적고, 직접 그린 그림을 `v1/goods/<id>.png`로 넣습니다. 그 그룹을 고르고 알림을 켠 사람에게 알림이 갑니다.
3. `python3 tool/check.py`로 확인한 뒤 올립니다. 인터넷에는 5분쯤 뒤에 바뀐 목록이 보입니다.

## 상품에 적는 것

| 이름 | 뜻 |
| --- | --- |
| `id` | 바꾸지 않는 이름. 앱은 이것으로 새 상품인지 압니다. |
| `section` | `albums`, `sticks`, `beauty` |
| `maker`, `name`, `note` | 그룹 또는 브랜드, 상품 이름, 덧붙이는 말 |
| `price`, `from` | 미국 달러 값. 고르는 것에 따라 달라지면 `from: true` |
| `shop`, `url` | 공식 판매처와 그 주소. 앱이 정해 둔 세 곳만 되고, 수수료 꼬리표는 받지 않습니다. |
| `madeIn`, `checkedAt` | 제조국과 그것을 확인한 곳. 화장품은 한국산(`Korea`)만 넣고, K팝 공식 상품은 다른 나라에서 만들었으면 그 나라를 적습니다. |
| `priced`, `checked` | 값을 본 날, 제조국을 확인한 날. 없으면 맨 위의 `checked` 날짜로 봅니다. |
| `added` | 올린 날. 앱에서 2주 동안 New로 보입니다. |
| `unscented`, `low` | 무향으로 파는 상품, 그림을 조금 내려 그릴 상품 |
