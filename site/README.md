# 홈페이지

`v1/products.json`을 읽어 만드는 All K in One의 영어 홈페이지입니다. 앱과 같은 상품, 같은 총액, 같은 가게 확인을 씁니다.

The source of the All K in One website. The texts and drawings are ours, so please ask before you reuse them. The typeface is Gothic A1 under the SIL Open Font License 1.1 (`fonts/OFL.txt`).

## 만들고 확인하기

```
python3 site/build.py          올릴 홈페이지를 site/dist에 만듭니다
python3 site/check.py          주소, 값, 글자, 가게 확인을 다시 봅니다
python3 site/build.py --preview 폴더   올리지 않고 열어 볼 때
```

파이썬만 있으면 됩니다. `node`가 있으면 가게 확인 시험(`check_test.mjs`)도 함께 돕니다.

## 무엇이 어디에 있나

| 파일 | 내용 |
| --- | --- |
| `pages.py` | 모든 글. 우리가 확인한 것만, 확인한 곳과 날짜를 함께 적습니다. |
| `build.py` | 페이지의 틀, 상품 카드, 상품 페이지, 가게 줄 |
| `door.py` | 집까지의 총액. 앱과 같은 셈입니다. |
| `marks.py` | 검색 로봇이 읽는 표시(JSON-LD). 화면에 이미 적힌 사실만 옮기고, 화면과 다르면 `check.py`가 멈춥니다. |
| `tell.py` | 바뀐 쪽의 주소를 빙 같은 검색 회사에 알립니다(IndexNow). `main`에 올라간 뒤 GitHub Actions(`tell.yml`)가 부릅니다. |
| `check.js` | 가게 확인. 앱과 같은 답을 합니다. |
| `data/facts.json` | 상품마다의 사실과 근거 주소, 판매처의 소개. 상품의 `picture`는 제조국이 그림 속에 적혀 있다는 표시, `natural`은 대나무나 자개처럼 호주에서 검사를 받을 수 있는 재료를 알리는 말, 판매처의 `gifts`는 한국 선물의 상품 페이지에만 쓰는 소개입니다. 판매처의 `named`는 자기 누리집에 그곳을 판매처로 적어 둔 브랜드, `proof`와 `proofName`은 판매처를 소개할 때 근거로 삼은 쪽, `fees`와 `feesName`은 배송비를 적은 쪽, `seenOn`은 배송비를 장바구니가 아닌 곳에서 보았을 때 그 자리, `offer`는 배송비 행사가 끝나는 날(`ends`)과 그 안내 주소, 끝난 뒤에도 배송비가 없으면 그것을 본 날(`still`), `seen`은 그 가게의 쪽을 본 날이 맨 위의 `seen`과 다를 때 적는 날입니다. |
| `data/sellers.json` | 소속사와 브랜드가 적어 둔 판매처. 앱의 것과 같은 파일이어야 합니다. |
| `site.css` | 모양 |
| `_headers` | 보안 규칙과 글꼴을 오래 두고 쓰는 규칙 |
| `fonts.py`, `pictures.py` | 글꼴과 그림을 다시 만들 때만 씁니다. 새 한글을 글에 넣으면 `fonts.py`를 돌립니다. |

## 고칠 때

- 상품을 더하면 `data/facts.json`에도 그 상품을 적고, 그림을 `art/goods/<id>.webp`(360 x 360, 목록용)와 `art/goods/<id>-l.webp`(720 x 720, 상품 페이지용)로 넣습니다. 사실이 빠지면 만들다가 멈추고, 그림이 빠지면 `check.py`가 알려 줍니다.
- `/new/`는 상품의 `added`로 날마다 더한 것을 보여 줍니다. 새 날의 상품을 넣으면 `pages.py`의 `news()`에 그날 바뀐 일(뺀 상품, 고친 글)도 적습니다. 빠지면 만들다가 멈춥니다.
- 값과 배송비, 환율은 `v1/products.json`에서 옵니다. 그 파일을 고치면 홈페이지도 새로 만들어집니다.
- 모든 페이지의 틀이나 표시를 한꺼번에 고쳤으면 `build.py`의 `ALL_DAY`를 그날로 고칩니다. 사이트 지도(`sitemap.xml`)에 적는 날은 상품마다 값을 본 날, 안내 글마다 마지막으로 확인한 날이며 `ALL_DAY`보다 이르지 않습니다.
- 앱의 판매처 명단, 가게 확인, 총액을 고치면 여기 것도 고치고 `check.py --app 앱의 폴더`를 돌립니다.
- 안내 글을 더할 때는 `pages.py`의 `GUIDES`와 `GUIDE_DAYS`, `news()`의 `more`에 적고, `pins/make.py`의 `PINS`에 세로 그림의 글을 적어 `python3 site/pins/make.py <글 이름>`으로 그림을 만듭니다(크롬과 Playwright가 있는 컴퓨터에서).
- `guides.xml`은 안내 글의 소식 목록(RSS)입니다. 핀터레스트가 이것을 읽어 `pins`의 그림을 스스로 올립니다. 그림에는 값을 적지 않습니다.
- 구글, 빙, 핀터레스트에 우리 홈페이지라고 알려 주는 표시는 `build.py`의 `VERIFY`에 넣습니다.
- 나라를 더할 때는 `door.py`의 `COUNTRIES`에 넣습니다.
- 갈래를 더할 때는 `build.py`의 `SECTIONS`와 `KOREAN_ONLY`, `site.css`의 `.plate`, `tool/check.py`를 함께 고칩니다. 판매처를 더할 때는 `check.js`의 `SHOPS`와 문제가 생겼을 때의 안내(`pages.py`의 표)도 고칩니다.
- 브랜드의 본사가 직접 하는 가게를 더할 때는 `v1/products.json`의 `direct`와 `pages.py`의 `BRANDS`에 적습니다. 아직 제휴를 맺지 않은 브랜드를 파트너라고 적지 않습니다.
- 수수료가 붙는 주소를 쓰기 시작하면 그 자리에 `Ad`를 붙이고, 첫 화면의 "Nobody pays us today", `/how-we-check/#earn`, `/privacy/`, `/terms/`, `/about/`, 상품 페이지의 "This link does not earn us money"를 함께 고칩니다. `check.py`는 수수료가 붙는 주소가 보이면 멈춥니다.

## 올릴 때

Cloudflare Pages가 이 저장소의 `main`을 보고 있어서, `main`에 올리면 몇 분 안에 <https://all-k-in-one.pages.dev/>가 새로 만들어집니다. 만드는 명령은 `python3 site/check.py && python3 site/build.py`, 내보낼 폴더는 `site/dist`입니다. 확인에서 걸리면 올라가지 않고 앞의 것이 그대로 남습니다. 주소가 바뀌면 `build.py`의 `BASE`를 고칩니다.
