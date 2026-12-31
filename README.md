# All K in One

**Website: <https://all-k-in-one.pages.dev/>**

K-pop goods, Korean skincare, gifts and clothes made in Korea, for people who buy from Canada and Australia. For each item we look up where it was made and who sells it, and we add delivery and tax, so you see what it costs at your door.

- [Check a shop](https://all-k-in-one.pages.dev/shops/): does the agency or the brand name it as a seller?
- [What a parcel from Korea costs in Canada and Australia](https://all-k-in-one.pages.dev/guides/cost-to-your-door/): delivery, tax and fees, with real prices
- [How to tell whether a K-pop shop is official](https://all-k-in-one.pages.dev/guides/official-kpop-shops/)
- [SMTOWN GLOBAL SHOP has closed: where to buy now](https://all-k-in-one.pages.dev/guides/smtown-global-shop/)
- [Are YesStyle, Jolse and Stylevana official sellers of K-beauty?](https://all-k-in-one.pages.dev/guides/yesstyle-jolse-stylevana/)
- [BTS in Melbourne and Sydney: the light stick to bring](https://all-k-in-one.pages.dev/guides/bts-melbourne-sydney/)
- [How to find out where an item was made](https://all-k-in-one.pages.dev/guides/made-in-korea/)

This repository holds the product list that our app and our website read. Group and brand names only say which item is meant. We are not the seller, and we are not connected with the groups, their agencies or the brands. The rest of this page is in Korean.

**All K in One** 앱과 홈페이지가 읽는 상품 목록입니다. `v1/products.json`이 바뀌면 앱이 스스로 새로 받습니다.

## 목록을 고칠 때

1. `v1/products.json`을 고치고 맨 위의 `rev`를 1 올립니다. 앱은 `rev`가 더 큰 목록만 받습니다.
2. 새 상품이면 올린 날을 `added`에 적고, 직접 만든 3D 그림을 `v1/goods/<id>.png`(480 x 480, 60KB까지)로 넣습니다. 그 그룹을 고르고 알림을 켠 사람에게 알림이 갑니다.
3. `python3 tool/check.py`와 `python3 site/check.py`로 확인한 뒤 올립니다. 인터넷에는 5분쯤 뒤에 바뀐 목록이 보입니다.

값과 배송비, 환율은 일주일에 한 번 다시 봅니다. 판매처에서 다시 본 상품은 `priced`를, 배송비를 다시 보았으면 `door`의 `seen`을 그날로 고칩니다.

## 상품에 적는 것

| 이름 | 뜻 |
| --- | --- |
| `id` | 바꾸지 않는 이름. 앱은 이것으로 새 상품인지 압니다. |
| `section` | `albums`, `sticks`, `goods`(K팝 굿즈), `beauty`, `gifts`(한국 선물), `clothes`(옷). 앱은 `kitchen`(주방 가전)도 알지만 지금은 넣지 않습니다. |
| `maker`, `name`, `note` | 그룹 또는 브랜드, 상품 이름, 덧붙이는 말. 한국 선물은 브랜드가 적혀 있지 않으면 무늬나 본뜬 것의 이름(`Dancheong`, `Gat`)을 적고, `site/data/facts.json`에 브랜드가 없다고 밝힙니다. |
| `price`, `from` | 미국 달러 값. 고르는 것에 따라 달라지면 `from: true` |
| `local` | 나라마다 그 나라 돈으로 값을 따로 매기는 판매처(W Concept, Beauty of Joseon, SUSUMU)의 상품은 `price` 대신 `{"canada": 110, "australia": 100}`처럼 적습니다. 보내지 않는 나라는 적지 않습니다. |
| `shop`, `url` | 판매처와 그 주소. 제휴(수수료) 제도가 있는 곳만 넣고(2026-12-26부터), `tool/check.py`의 `SHOPS`에 있는 곳만 됩니다. 아직 가입한 제휴가 없어 수수료 꼬리표는 받지 않습니다. 앱은 자기가 아는 판매처와 분류의 상품만 보여 줍니다. Jolse의 상품과 분류 `goods`, `gifts`는 앱 0.5.0부터, W Concept의 상품과 분류 `clothes`는 0.6.0부터, Beauty of Joseon과 SUSUMU의 상품은 0.8.0부터 보입니다. |
| `madeIn`, `checkedAt` | 제조국과 그것을 확인한 곳. 화장품, 한국 선물, 옷은 한국산(`Korea`)만 넣고, K팝 공식 상품은 다른 나라에서 만들었으면 그 나라를 적습니다. K팝 상품은 소속사의 가게나 OLIVE YOUNG Global의 상품 쪽에서, 한국 선물과 옷은 파는 곳의 상품 쪽에서 확인합니다. 브랜드의 가게에 제조국이 없으면 그 브랜드가 판매처로 적은 다른 가게에서 확인합니다. |
| `priced`, `checked` | 값을 본 날, 제조국을 확인한 날. 없으면 맨 위의 `checked` 날짜로 봅니다. |
| `added` | 올린 날. 앱에서 2주 동안 New로 보입니다. 그런 상품이 목록의 절반을 넘으면 앱은 아무것에도 New를 붙이지 않습니다(0.5.0부터). |
| `send` | 하나만 살 때 세 나라까지의 배송비(US$). 무게로 배송비를 정하는 COKODIVE의 상품에만 적습니다. |
| `soldOut` | 품절이면 `true`. 다시 들어오면 이 줄을 지웁니다. 담아 둔 사람에게 다시 들어왔다고 알림이 갑니다. |
| `unscented`, `low` | 무향으로 파는 상품, 그림을 조금 내려 그릴 상품 |
| `natural` | 대나무나 자개처럼 식물이나 동물에서 온 재료가 들었으면 그 사실을 적은 영어 문장. 호주로 보낼 때 검역을 받을 수 있다는 안내가 이 문장 뒤에 붙습니다(앱 0.5.0부터). |

## 집까지의 총액(`door`)

영국과 호주는 피할 수 없는 배송비와 세금까지 더한 값을 상품값과 함께 보이게 하라고 합니다. 그래서 앱은 상품값이 나오는 곳마다 총액을 함께 적습니다.

| 이름 | 뜻 |
| --- | --- |
| `seen` | 배송비를 판매처의 장바구니에서 본 날 |
| `rates` | 1달러가 그 나라 돈으로 얼마인지, 환율의 날과 출처 |
| `taxes` | 나라마다 세금의 이름과 비율 `[가장 낮은 %, 가장 높은 %]`. `withDelivery`는 배송비에도 붙는지, `free`는 그 나라 돈으로 세금이 없는 금액, `duty`는 관세가 붙을 수 있는 금액입니다. |
| `shops` | 판매처마다 보내는 방법(`by`)과 배송비 단계(`steps`: 상품값이 얼마부터 배송비가 얼마인지), 결제할 때 세금을 함께 받는 나라(`adds`). 행사로 배송비가 없으면 `[[0, 0]]`으로 적고, 행사가 끝나는 날을 `site/data/facts.json`의 `offer`에 함께 적습니다. 나라마다 값을 따로 매기는 판매처는 `steps` 대신 `local`에 나라별 단계를 그 나라 돈으로 적습니다. 첫 줄이 `[70, 0]`처럼 0보다 크면 그 아래의 배송비는 모른다는 뜻이고, 그런 상품에는 총액을 적지 않습니다. `only`는 보내는 나라, `note`는 총액 아래에 덧붙이는 영어 문장입니다. 나라마다 다르면 `note` 대신 `notes`에 나라별로 적습니다. `includes`는 값에 세금과 관세가 이미 들어 있는 나라, `unsure`는 세금을 결제할 때 내는지 받을 때 내는지 확인하지 못한 나라입니다(0부터 가장 많은 세금까지로 보입니다). `seen`은 그 가게의 배송비를 본 날이 위의 `seen`과 다를 때만 적습니다. `includes`, `unsure`, `notes`는 앱 0.8.0부터 압니다. |

## 브랜드의 본사가 직접 파는 상품(`direct`)

브랜드의 본사가 직접 하는 해외 가게의 이름마다 회사(`company`), 도시(`city`), 그것을 읽은 쪽(`page`)과 날(`checked`)을 적습니다. 그런 가게의 상품은 앱의 Brand direct 칸(0.8.0부터)과 홈페이지의 `/direct/`에 모입니다. 그 브랜드의 한국산만 넣습니다. 앱은 자기가 아는 가게의 주소만 열므로, 새 브랜드를 더하려면 앱의 `shops`(products.dart)에도 주소가 있어야 합니다. 배송비와 반품처럼 그 가게에 대해 알아 둘 것은 `site/pages.py`의 `BRANDS`에 적습니다.

COKODIVE의 배송비는 장바구니에 상품 하나를 담고, 배송비 계산 칸에 나라를 넣어 나온 가장 싼 값(FedEx)입니다. 무게가 같은 구간의 상품은 값이 같습니다. 택배사의 그때 요금이라 조금씩 바뀝니다.

## 홈페이지(`site/`)

이 목록을 읽어 만드는 영어 홈페이지입니다. 주소는 <https://all-k-in-one.pages.dev/>입니다. 만들고 고치는 법은 [site/README.md](site/README.md)에 있습니다. 목록에 상품을 더할 때는 `site/data/facts.json`에도 그 상품을 적습니다.

## 구글 플레이의 그림(`store/`)

앱을 소개하는 화면에 올리는 아이콘, 대표 그림, 휴대폰 화면 사진입니다. 화면 사진의 상품과 가게는 보기 이름입니다. The screenshots show sample items.
