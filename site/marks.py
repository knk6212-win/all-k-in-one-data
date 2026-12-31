"""검색 로봇이 읽는 표시(JSON-LD)를 만든다. 사람이 보는 화면에 이미 적힌 사실만 옮긴다.

- 첫 화면: 이 홈페이지의 이름
- 안내 글: 제목, 쓴 사람, 마지막으로 확인한 날
- 상품: 이름, 브랜드, 제조국, 값, 파는 가게. 우리 그림은 실제 상품이 아니므로 상품 사진으로 적지 않는다.
별점, 후기, 재고처럼 우리가 모르는 것은 적지 않는다. 화면과 다른지는 check.py가 본다.
"""
import json

from door import AUSTRALIA, CANADA

MONEY = {CANADA.key: ("CAD", "CA"), AUSTRALIA.key: ("AUD", "AU")}
BRANDED = ("beauty", "clothes")  # maker가 브랜드인 갈래. K팝은 그룹, 선물은 무늬의 이름일 때가 있다


def tag(marks):
    """페이지의 머리에 넣는 한 줄. 글 속의 <가 꼬리표로 읽히지 않게 바꾼다."""
    text = json.dumps({"@context": "https://schema.org", "@graph": marks}, ensure_ascii=False, separators=(",", ":"))
    return '\n<script type="application/ld+json">' + text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026") + "</script>"


def maker(base, name):
    return {"@type": "Person", "name": name, "url": base + "/about/"}


def us(base):
    return {"@type": "Organization", "@id": base + "/#site-maker", "name": "All K in One", "url": base + "/", "logo": base + "/assets/icon-180.png"}


def home(base, name, about):
    return [{"@type": "WebSite", "@id": base + "/#website", "name": "All K in One", "url": base + "/", "description": about, "inLanguage": "en",
             "publisher": {"@id": base + "/#site-maker"}},
            {**us(base), "founder": maker(base, name)}]


def crumbs(base, *steps):
    """[(이름, 주소)]. 마지막은 지금 페이지"""
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": name, "item": base + path} for n, (name, path) in enumerate(steps, 1)]}


def article(base, name, path, title, about, day):
    return [{"@type": "Article", "headline": title, "description": about, "inLanguage": "en", "dateModified": day,
             "mainEntityOfPage": base + path, "author": maker(base, name), "publisher": us(base)},
            crumbs(base, ("Guides", "/guides/"), (title, path))]


def offers(item):
    """가게의 값. 나라마다 값이 다른 가게는 나라마다 하나씩 적는다."""
    def one(price, money, **more):
        price = f"{price:.2f}"
        cost = {"@type": "AggregateOffer", "lowPrice": price} if item.get("from") else {"@type": "Offer", "price": price}
        gone = {"availability": "https://schema.org/SoldOut"} if item.get("soldOut") else {}
        return {**cost, "priceCurrency": money, "url": item["url"], "seller": {"@type": "Organization", "name": item["shop"]}, **gone, **more}
    if "local" in item:
        return [one(price, MONEY[c][0], eligibleRegion=MONEY[c][1]) for c, price in item["local"].items() if c in MONEY]
    return one(item["price"], "USD")


def product(base, item, name, what, section):
    path = f"/items/{item['id']}/"
    brand = {"brand": {"@type": "Brand", "name": item["maker"]}} if item["section"] in BRANDED else {}
    return [{"@type": "Product", "name": name, "description": what, "url": base + path, "category": section, **brand,
             "countryOfOrigin": {"@type": "Country", "name": {"Korea": "South Korea"}.get(item["madeIn"], item["madeIn"])}, "offers": offers(item)},
            crumbs(base, ("Items", "/items/"), (section, "/items/#" + item["section"]), (name, path))]
