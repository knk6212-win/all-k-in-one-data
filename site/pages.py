"""홈페이지의 글. 숫자와 날짜는 되도록 자료에서 가져온다.

글을 고칠 때: 우리가 확인한 것만 적고, 확인한 곳과 날짜를 함께 적는다. '정품 보증', '가장 싼' 같은 말은 쓰지 않는다.
"""
import re

import marks
from build import ABF, APP_PRIVACY, BASE, E, MAIL, MAKER, SECTIONS, UPDATED, day, listing, near_free, slug, when
from door import AUSTRALIA, CANADA, COUNTRIES, door, usd

CBSA = "https://www.cbsa-asfc.gc.ca/import/postal-postale/dtytx-drttx-eng.html"
CBSA_ORIGIN = "https://www.cbsa-asfc.gc.ca/publications/dm-md/d11/d11-4-13-eng.html"
CBSA_KOREA = "https://cbsa-asfc.gc.ca/publications/cn-ad/cn14-030-eng.html"
CANADA_POST = "https://www.canadapost-postescanada.ca/cpc/en/support/articles/customs-requirements/customs-duty-taxes-and-exemptions.page"
CRA = "https://www.canada.ca/en/revenue-agency/services/tax/businesses/topics/gst-hst-businesses/charge-collect-which-rate/calculator.html"
ATO = "https://www.ato.gov.au/businesses-and-organisations/international-tax-for-business/gst-for-non-resident-businesses/gst-on-low-value-imported-goods"
ATO_WHO = "https://www.ato.gov.au/businesses-and-organisations/international-tax-for-business/gst-for-non-resident-businesses/how-australian-gst-works"
HANTEO = "https://www.hanteochart.com/en/family/search"
KFTC = "https://www.law.go.kr/행정규칙/전자상거래등에서의상품등의정보제공에관한고시"
LABEL_RULE = "https://www.law.go.kr/flDownload.do?flSeq=56172525"
FLARE_U = "https://www.kpopalbums.com/products/flare-u-official-light-stick"
TGA = "https://www.tga.gov.au/products/medicines/sunscreens/sunscreen-regulation-australia"
HEALTH_CANADA = "https://www.canada.ca/en/health-canada/services/sun-safety/sunscreens.html"
CLOUDFLARE = "https://www.cloudflare.com/privacypolicy/"
ACCC = "https://www.accc.gov.au/consumers/buying-products-and-services/buying-online-including-apps-and-ai-tools"
COKO_REFUND = "https://cokodive.com/policies/refund-policy"
OLIVE_REFUND = "https://global.oliveyoung.com/foot-info/footer-contents?foterMenuSeq=12"
JOLSE_REFUND = "https://jolse.com/article/faq/3/130701/"
JOLSE_CANCEL = "https://jolse.com/article/faq/3/133957/"
JOLSE_HELP = "https://jolse.com/shopinfo/guide.html"
JOLSE_CUSTOMS = "https://jolse.com/article/faq/3/130700/"
WCONCEPT_ORDER = "https://www.wconcept.com/mypage/customer-service/order-shipping.html"
WCONCEPT_RETURN = "https://www.wconcept.com/mypage/customer-service/return-exchange.html"
BOJ_REFUND = "https://beautyofjoseon.com/policies/refund-policy"
SUSUMU_REFUND = "https://thesusumu.com/policies/refund-policy"
SUSUMU_ITEM = "https://thesusumu.com/products/ghibon-tee-red"
ALLERGENS = "https://www.law.go.kr/%ED%96%89%EC%A0%95%EA%B7%9C%EC%B9%99/%ED%99%94%EC%9E%A5%ED%92%88%EC%82%AC%EC%9A%A9%ED%95%A0%EB%95%8C%EC%9D%98%EC%A3%BC%EC%9D%98%EC%82%AC%ED%95%AD%EB%B0%8F%EC%95%8C%EB%A0%88%EB%A5%B4%EA%B8%B0%EC%9C%A0%EB%B0%9C%EC%84%B1%EB%B6%84%ED%91%9C%EC%8B%9C%EC%97%90%EA%B4%80%ED%95%9C%EA%B7%9C%EC%A0%95"
WEVERSE = "https://shop.weverse.io/en/shop/USD/artists/"
SMTOWN = "https://en.smtownandstore.com/product/detail.html?product_no="
HYALURONIC = "https://www.musinsa.com/products/1581212"  # 하루하루원더 10 히알루론 크림(라벤더 오일이 든 것)

SM_GLOBAL = "https://global.shop.smtown.com/"
SM_HELP = "https://en.smtownandstore.com/shopinfo/guide.html"
SM_FANLIGHTS = "https://en.smtownandstore.com/category/official-fanlight/442/"
COKO_SHIPPING = "https://cokodive.com/policies/shipping-policy"
COKO_PREPARE = "https://cokodive.com/blogs/fan-guides/prepare-bts-official-light-stick-ver-4-before-concert"
JOLSE_SKIN = "https://jolse.com/product/skin1004-madagascar-centella-light-cleansing-oil-200ml/28746/"
BTS_NOTICE = "https://weverse.io/bts/notice/33579"
BTS_DATES = "https://themusic.com/news/bts-add-extra-show-to-2027-australian-tour/65FR__7h4OM/02-06-26"
ACCOR = "https://www.accorstadium.com.au/articles/bts_announce_arirang_world_tour_dates_for_accor_stadium"
TOUR_SALE = "https://x.com/weverseshop/status/2043872878714654775"

READ = "2026-12-25"  # 아래의 정부 안내와 누리집을 읽은 날
OWN_READ = "2026-12-26"  # 본사가 직접 하는 두 가게의 규칙과 배송비를 읽은 날
PLAVE_SET, PLAVE_ONE, PLAVE_DAY = 31.83, 6.36, "2026-12-26"  # 위버스샵의 HYPERDRIVE Racer Ver. 다섯 장 묶음과 한 장
TOLD = "2026-12-31"  # SM 가게, 판매처 견주기, BTS 호주 공연 글의 자료를 읽은 날
FANLIGHTS = [("TVXQ!", 31.11), ("SUPER JUNIOR, special edition", 34.81), ("SHINee", 31.11), ("EXO, Ver.3.0", 31.85), ("Red Velvet, Ver.2", 34.81),
             ("NCT DREAM", 33.33), ("WayV, Ver.2.0", 33.33), ("RIIZE", 34.81), ("NCT WISH", 33.33), ("Hearts2Hearts", 34.81)]  # TOLD에 본 SMTOWN &STORE의 값
# 주문할 날은 첫 공연 전날부터 평일 20일(준비 10일, 배송 10일)을 거꾸로 센 것. 호주의 날(1월 26일)과 한국의 설 연휴(2월 6~9일)는 뺐다
TOUR = [("Melbourne", "Marvel Stadium", "Wednesday 10, Friday 12 and Saturday 13 February 2027", "7\u00a0January\u00a02027"),
        ("Sydney", "Accor Stadium", "Saturday 20 and Sunday 21 February 2027", "19\u00a0January\u00a02027")]
OPENED_WITH = 8  # 홈페이지를 열 때의 안내 글 수
GUIDE_DAYS = {"bts-melbourne-sydney": TOLD, "smtown-global-shop": TOLD, "yesstyle-jolse-stylevana": TOLD}  # 나중에 더한 글을 올린 날. 없으면 홈페이지를 연 날(READ)
COUNT = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine")

GUIDES = [
    ("cost-to-your-door", "What a parcel from Korea costs in Canada and Australia",
     "Delivery, tax and fees, with real prices.", "parcel"),
    ("kpop-album-versions", "K-pop album versions: what is in the box",
     "Photobook, compact, app or vinyl, and what \u201crandom\u201d means.", "album"),
    ("light-stick-checklist", "Before you buy an official light stick",
     "The version, the country, the batteries and the delivery cost.", "stick"),
    ("bts-melbourne-sydney", "BTS in Melbourne and Sydney: the light stick to bring",
     "Which version connects, what it costs and when to order it from Korea.", "calendar"),
    ("official-kpop-shops", "How to tell whether a K-pop shop is official",
     "Start from the agency's own website, then check the item.", "disc"),
    ("smtown-global-shop", "SMTOWN GLOBAL SHOP has closed: where to buy now",
     "Open orders, refunds, and the shops that still sell goods of SM artists.", "lanterns"),
    ("made-in-korea", "How to find out where an item was made",
     "The Korean words to look for on a shop page and on the pack.", "house"),
    ("korean-skincare-label", "How to read the label of Korean skincare",
     "The dates, the ingredients and the two company names.", "bottle"),
    ("korean-skincare-sellers", "How to check a seller of Korean skincare",
     "Use the list that the brand itself publishes.", "bride"),
    ("yesstyle-jolse-stylevana", "Are YesStyle, Jolse and Stylevana official sellers of K-beauty?",
     "What five Korean brands say about these shops and others.", "mapae"),
    ("problem-with-an-order", "When a parcel is late, damaged or wrong",
     "What the shops on our list ask for, and how long you have.", "hurt"),
]


def write_all(s):
    home(s)
    items(s)
    for i in s.data["items"]:
        s.at = f"/items/{i['id']}/"
        s.item_page(i)
    direct(s)
    news(s)
    shops(s)
    guides(s)
    cost(s)
    versions(s)
    sticks(s)
    tour(s)
    kpop(s)
    smtown(s)
    made(s)
    label(s)
    skincare(s)
    named(s)
    trouble(s)
    how(s)
    about(s)
    privacy(s)
    terms(s)
    lost(s)


def cheap_money(v):
    """US$50처럼 센트가 없으면 떼고 적는다"""
    return usd(v).removesuffix(".00")


# ───────────────────────── 첫 화면

def home(s):
    s.at = "/"
    n = len(s.data["items"])
    show = [s.items["bts-arirang-living-legend"], s.items["cosrx-snail-96-essence"]]
    most = max(d.high for i in show for d in s.doors(i))
    last = max(first_day(i) for i in s.data["items"])
    new = [i for i in s.data["items"] if first_day(i) == last]
    shelves = ""
    for key, (short, face, name) in SECTIONS.items():
        mine = [i for i in s.data["items"] if i["section"] == key]
        # 갈래가 여섯이라 한 줄에 셋씩, 칸마다 그림 셋
        row = {"sticks": ["seventeen-light-stick-3", "bts-light-stick-4", "enhypen-light-stick-2"],
               "goods": ["enhypen-seasons-greetings-2027", "fansignal-super-junior", "txt-seasons-greetings-2027"],
               "beauty": ["haruharu-barrier-essence", "laneige-lip-sleeping-mask", "cosrx-propolis-toner"],
               "clothes": ["unalloyed-argyle-wool-knit", "82gallery-heavy-cotton-sweatshirt", "chiquita-corduroy-dress"],
               "gifts": ["gaanche-irworobongdo-silk-fan", "gat-wind-chime", "gaanche-folk-painting-umbrella"]}.get(key)
        row = [s.items[i] for i in row if i in s.items] if row else mine[:3]
        pictures = "".join(s.img("goods/" + i["id"], 120, 120, "goods") for i in row)
        some = "".join(f'<li>{s.a("/items/" + i["id"] + "/", E(s.full(i)))}</li>' for i in mine[:4])
        shelves += (f'<section class="shelf"><span class="plate {key} wide">{pictures}</span><h3>{name}</h3><ul>{some}</ul>'
                    f'<p>{s.a("/items/#" + key, f"All {len(mine)} items" if len(mine) > 4 else "Prices and totals", "more")}</p></section>')
    head = f"""<div class="hero wrap">
<h1>Korean goods, checked one\u00a0by\u00a0one</h1>
<p class="lead">K-pop goods, skincare, gifts and clothes made in Korea. For each item we look up where it was made and who sells it. Then we add delivery and tax, so you see the full price before you open the shop.</p>
<p class="acts">{s.a("/items/", f"See all {n} items", "button")} {s.a("/shops/", "Check a shop", "button line")}</p>
<p class="small">We do not sell anything. You buy from the shop, and the shop handles payment, delivery and refunds.</p>
</div>
{s.img("eave", 208, 264, "eave", "The corner of a Korean tiled roof with painted eaves", lazy=False)}"""
    body = f"""<div class="wrap">
<section>
<h2>What it costs at your door</h2>
<p class="measure">Delivery from Korea can cost more than the item itself. Here are two examples. The page of each item shows the day we saw its price.</p>
<ul class="key" aria-hidden="true"><li class="goods">Item</li><li class="delivery">Delivery</li><li class="tax">Tax, at most</li></ul>
<ul class="sums">{"".join(s.sum_card(i, most) for i in show)}</ul>
<p>{s.a("/guides/cost-to-your-door/", "What a parcel from Korea costs, and how to pay less for delivery", "more")}</p>
</section>
</div>
<div class="band direct"><section class="wrap">
<h2>Straight from the brand</h2>
<p class="measure">Some Korean brands sell abroad in an online shop of their own. For these items you buy in the shop of the company behind the brand, not from a shop that sells many brands.</p>
<div class="brands">{"".join(brand_card(s, b) for b in s.direct)}</div>
<p>{s.a("/direct/", "How a brand gets here, and what it asks for delivery", "more")}</p>
</section></div>
<div class="wrap">
<section>
<h2>What is on the list</h2>
<p class="measure">The list grows slowly because we check every item by hand. All {n} were made in Korea.</p>
<div class="shelves">{shelves}</div>
<p>{s.a("/new/", f"{len(new)} new items on {day(last)}", "more")}</p>
</section>
</div>
<div class="band check"><section class="wrap ask">
<div><h2>Is that shop official?</h2>
<p class="measure">We compare the shop with what K-pop agencies and beauty brands publish on their own websites.</p>
{s.check_form("Paste a shop's address, or type the name of a shop or a K-pop group")}
</div>
{s.img("mapae", 176, 264, "medal", "A medallion that royal officers in old Korea showed as proof")}
</section></div>
<div class="wrap">
<section>
<h2>Good to know before you buy</h2>
{guide_list(s)}
</section>
<section class="app">
<div>
<h2>There is an Android app too</h2>
<p class="measure">The app has the same list and the same kind of shop check. It can also tell you when a group you picked gets a new item, and when an item you saved gets cheaper or is back in stock.</p>
<p class="measure">It is in private testing now, so you cannot download it yet. It will open first in Canada and Australia.</p>
<p class="small">The screens show sample items.</p>
</div>
<div class="phones"><img src="{s.to("/assets/app-check.png")}" alt="The app's shop check: an official shop with a link to where the agency says so" width="364" height="728" loading="lazy"><img src="{s.to("/assets/app-alerts.png")}" alt="The app asks whether you want an alert when a group gets a new item" width="364" height="728" loading="lazy"></div>
</section>
<section class="plain">
<h2>Nobody pays us today</h2>
<p class="measure">No link on this website earns us money, and no shop, brand or agency pays us. Later we would like to earn a share when you buy through one of our links. That is why we list only shops that have a partner programme. A paid link will then say \u201cAd\u201d next to it. The share will not change the facts we write or the order of the list. {s.a("/how-we-check/#earn", "How we earn")}</p>
</section>
</div>"""
    about = "K-pop goods, skincare, gifts and clothes made in Korea. See who sells each item and what it costs at your door in Canada or Australia."
    s.write("/", "All K in One: K-pop goods, skincare, gifts and clothes made in Korea", about,
            body, head=head, sky="home", kind="home", marked=marks.home(BASE, MAKER, about))


def read_on(brands):
    """브랜드의 목록을 읽은 날. 한 달 안의 여러 날에 읽었으면 '24, 25 and 26 December 2026'"""
    days = sorted({b["checked"] for b in brands})
    if len({d[:7] for d in days}) == 1:
        return listing([f'<time datetime="{d}">{int(d[8:])}</time>' for d in days[:-1]] + [when(days[-1])])
    return listing(when(d) for d in days)


def guide_list(s, level=3):
    return '<ul class="guides">' + "".join(
        f'<li>{s.img(art, 68, 68)}<div><h{level} class="name">{s.a(f"/guides/{path}/", title)}</h{level}><p>{about}</p></div></li>' for path, title, about, art in GUIDES) + "</ul>"


# ───────────────────────── 브랜드의 본사가 직접 파는 상품

BRANDS = {  # 무엇을 파는지, 회사의 주소, 배송비 말고 알아 둘 것
    "Beauty of Joseon": {
        "sells": "Skincare", "at": "541 Eonju-ro, Gangnam-gu, Seoul",
        "time": {"canada": "3 to 10 business days, from the brand's warehouse in the US or in Korea", "australia": "2 to 7 business days, from Korea by DHL Express"},
        "more": [("Tax", "The shop says that duty, tax and handling fees are not in its prices"),
                 ("Returns", "Ask within 14 days, and only for an item that you have not opened. You pay for the way back"),
                 ("Other sellers", ("https://beautyofjoseon.com/pages/authorized-online-retailers", "The brand names its other sellers, country by country"))]},
    "SUSUMU": {
        "sells": "Clothes", "at": "30 Sangwon 12-gil, Seongdong-gu, Seoul",
        "time": {"canada": "10 to 14 days, from its studio in Seoul", "australia": "10 to 14 days, from its studio in Seoul"},
        "free": "The shop says that orders from US$150 go free",
        "more": [("Tax", "Customs duty is in the price. For Australia GST is in it too. For Canada the shop adds sales tax when you pay"),
                 ("Returns", "Not for items on sale. Anything else has to be unworn and unwashed, with the tags on, and you pay for the way back"),
                 ("Payment", "A company called Global-e takes it. The shop's page says that you buy from Global-e"),
                 ("Its Korean shop", ("https://susumuservice.com/index.html", "The website that leads to this shop"))]},
}


def direct_items(s, brand):
    return [i for i in s.data["items"] if i["shop"] == brand]


def brand_card(s, brand):
    """첫 화면의 브랜드 하나: 상품 그림 셋, 회사와 도시, 무엇을 몇 개"""
    mine, about = direct_items(s, brand), s.direct[brand]
    pictures = "".join(s.img("goods/" + i["id"], 120, 120, "goods") for i in mine[:3])
    some = "".join(f'<li>{s.a("/items/" + i["id"] + "/", E(i["name"]))}</li>' for i in mine)
    company = "" if about["company"] == brand else f'{E(about["company"])}, '
    return (f'<section class="brandbox"><span class="plate {mine[0]["section"]} wide">{pictures}</span><div><h3>{E(brand)}</h3><p>{BRANDS[brand]["sells"]}. {company}{E(about["city"])}</p>'
            f'<ul>{some}</ul><p>{s.a("/direct/#" + slug(brand), "Prices and totals", "more")}</p></div></section>')


def sent(s, brand, c):
    """'CA$20, or nothing from CA$95'처럼 그 나라로 보내는 배송비"""
    steps = s.data["door"]["shops"][brand]["local"][c.key]
    free = next((a for a, cost in steps if cost == 0), None)
    return f"{c.sign}{steps[0][1]:g}" + (f", or nothing from {c.sign}{free:g}" if free else "")


def direct(s):
    s.at = "/direct/"
    blocks = ""
    for brand, about in s.direct.items():
        b, mine = BRANDS[brand], direct_items(s, brand)
        rows = [("Company", f'{E(about["company"])}, {b["at"]}. {s.ext(about["page"], "Where it says so")}, read on {when(about["checked"])}')]
        rows += [(c.to[0].upper() + c.to[1:], f'{sent(s, brand, c)}. {b["time"][c.key]}. {b.get("free", "")}'.strip().removesuffix(".") + ".") for c in COUNTRIES]
        rows += [(k, s.ext(*v) + "." if isinstance(v, tuple) else v + ".") for k, v in b["more"]]
        rows.append(("Partner programme", "It has one. We have not joined it yet, so no link here pays us."))
        table = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)
        blocks += (f'<section id="{slug(brand)}"><h2>{E(brand)} <span class="count">{len(mine)} items, made in Korea</span></h2>'
                   f'<dl class="facts house">{table}</dl><ul class="grid four">{"".join(s.card(i) for i in mine)}</ul></section>')
    body = f"""<div class="wrap">
{blocks}
<section class="sides">
<div>
<h2>How a brand gets here</h2>
<ul class="ticks">
<li>The company behind the brand is in Korea, and a website of the brand names it.</li>
<li>It sells abroad in an online shop of its own, and that shop sends to Canada and Australia.</li>
<li>The item was made in Korea. We look that up for each item, not for the brand as a whole.</li>
<li>The shop has a partner programme, because that is {s.a("/how-we-check/#earn", "how we hope to earn")} later.</li>
</ul>
</div>
<div>
<h2>What it does not mean</h2>
<ul class="ticks">
<li>It does not mean that we work with the brand. We are not its partner today, and it has not asked us to write this.</li>
<li>It does not mean that you pay the least here. Another shop can ask less for the same item.</li>
<li>It does not mean that the brand makes everything in its own factory. Many Korean brands have their goods made by another company in Korea.</li>
</ul>
</div>
</section>
<section class="plain" id="brands">
<h2>Do you run a Korean brand?</h2>
<p class="measure">We would like to list more brands that sell abroad themselves. You need an online shop that sends to Canada or Australia, goods that were made in Korea, and a partner programme or a direct agreement about a share. We write facts only, we use your photos only if you allow it, and a paid link will say \u201cAd\u201d. Write to {s.mail()}, in Korean or English.</p>
<div lang="ko" class="ko">
<p><b>한국 브랜드 담당자께</b></p>
<p class="measure">한국 본사가 직접 하는 해외 공식몰의 상품을 모아 소개하는 쪽입니다. 캐나다나 호주로 보내는 온라인 가게가 있고, 한국에서 만든 상품이며, 제휴 제도가 있거나 판매 수수료를 따로 정할 수 있으면 넣을 수 있습니다. 저희는 물건을 팔지 않습니다. 손님은 브랜드의 가게에서 직접 삽니다. 확인한 사실만 적고, 사진은 허락하신 것만 쓰며, 수수료를 받는 링크에는 Ad라고 적습니다. 문의는 {MAIL}으로 받습니다.</p>
</div>
</section>
</div>"""
    n = sum(len(direct_items(s, b)) for b in s.direct)
    s.write("/direct/", "Straight from the brand",
            f"{n} items made in Korea that {listing(s.direct)} sell in their own online shops, with the total to your door in Canada and Australia.",
            body, head=s.head("Straight from the brand", "Skincare and clothes that you buy in the online shop of the Korean company behind the brand. We looked up who runs each shop, where each item was made and what it costs at your door."),
            sky="home", art=s.img("house", 68, 68, "art face", lazy=False))


# ───────────────────────── 새로 바뀐 것

START = "2026-12-24"  # 목록을 시작한 날. 그날의 상품에는 added가 없다


def first_day(item):
    return item.get("added", START)


def news(s):
    """날마다 더한 상품은 목록에서 가져오고, 뺀 것과 글을 고친 것만 여기에 적는다. 새 날은 more의 맨 위에 더한다."""
    s.at = "/new/"
    guide = lambda path, text: s.a(f"/guides/{path}/", text)  # noqa: E731
    more = {
        "2027-01-02": [
            "We looked at the prices of clothes, skincare and lip balms again, and at the delivery cost at Jolse and W Concept.",
            f"At W Concept {s.a('/items/cet-blin-wool-long-skirt/', 'a long skirt')} is on sale now, and {s.a('/items/alvinclo-half-zip-hoodie/', 'a hoodie')} costs more in Canada. At SUSUMU the sale has ended for three of our four items.",
            "At OLIVE YOUNG Global three creams cost more than before. Five items of haruharu wonder cost less.",
            "Delivery at Jolse was still free. We also changed the exchange rates in our totals.",
        ],
        "2026-12-31": [
            f"Three new guides: {guide('bts-melbourne-sydney', 'the light stick for the BTS concerts in Melbourne and Sydney')}, {guide('smtown-global-shop', 'where to buy now that SMTOWN GLOBAL SHOP has closed')}, and {guide('yesstyle-jolse-stylevana', 'whether YesStyle, Jolse and Stylevana are official sellers')}.",
            "The pictures on this website are our own drawings. Each item page now has a link to the shop's photos of the real item.",
            "We looked at the prices and the delivery cost at Jolse again. The prices were the same. Delivery was still free, although the shop had said that this would end on 30 December.",
        ],
        "2026-12-26": [
            f"A new page, {s.a('/direct/', 'Straight from the brand')}, shows items that a Korean company sells abroad in its own online shop. It starts with Beauty of Joseon, a skincare brand, and SUSUMU, a clothing brand.",
            f"The {s.a('/shops/', 'shop check')} now knows the sellers that Beauty of Joseon names on its website.",
            f"Our albums now open at OLIVE YOUNG Global. We took 14 albums off the list, because it does not sell them. We also took off a cream that it sells only in another version, and three juicers, because we found no partner programme at the shop in Canada that sold them. {s.a('/how-we-check/#earn', 'Why we need one')}",
            f"The {guide('kpop-album-versions', 'guide to album versions')} now shows what one, two and three albums cost in one parcel.",
        ],
        "2026-12-25": [
            f"This website opened, with {s.a('/guides/', COUNT[OPENED_WITH] + ' guides')}.",
            f"The {s.a('/shops/', 'shop check')} now knows the sellers that Purito Seoul and AXIS-Y name on their websites.",
        ],
        START: ["We started the list for the Android app that we are testing."],
    }
    added = {first_day(i) for i in s.data["items"]}
    assert added <= set(more), "news()의 more에 새 날을 적으세요"
    days = sorted(more, reverse=True)
    word = {"albums": "albums", "sticks": "light sticks and parts", "goods": "K-pop goods", "beauty": "skincare and hair care items",
            "gifts": "Korean gifts", "clothes": "pieces of clothing"}
    body = ""
    for d in days:
        mine = [i for i in s.data["items"] if first_day(i) == d]
        kinds = listing(s.a(f"/items/#{k}", f"{n}\u00a0{word[k]}") for k in SECTIONS if (n := sum(i["section"] == k for i in mine))) if mine else ""
        # 가장 새로운 날의 상품만 하나씩 보여 준다
        count = [] if not mine else [f"{len(mine)} new items: {kinds}." if d == max(added) else f"{len(mine)} items from that day are on the list now: {kinds}."]
        cards = f'<ul class="grid four">{"".join(s.card(i) for i in mine)}</ul>' if d == max(added) else ""
        body += f'<section><h2 id="d{d}">{when(d)}</h2>' + "".join(f'<p class="measure">{x}</p>' for x in [*more[d], *count]) + cards + "</section>"
    s.write("/new/", "What is new on All K in One", "The items we added, the ones we took off the list and the guides we changed, day by day.",
            f'<div class="wrap">{body}</div>',
            head=s.head("What is new", "In Korea, a magpie is said to bring good news. Here is ours, day by day: what we added, what we took off the list and which guides we changed.",
                        f'<p class="small">Last change on {when(days[0])}</p>'),
            sky="picks", art=s.img("magpie", 200, 180, "art perch", "A magpie on a persimmon branch", lazy=False))


# ───────────────────────── 상품 목록

INTRO = {
    "albums": "OLIVE YOUNG Global sells all of these. It asks US$25 for the delivery of an order under US$60, and nothing from US$60. So it can pay to order two or three albums at once.",
    "goods": "A season\u2019s greetings set is a box that a group sells once a year. It holds a calendar for the new year, and photos and small goods. The lip balms are a joint product of SM Entertainment, the agency of these groups, and Amorepacific, a Korean cosmetics company.",
    "gifts": "These are not K-pop goods, so no agency stands behind them. We list a gift only if its page at the shop says that it was made in Korea.",
    "beauty": "Beauty of Joseon has its own price for each country, so its prices and totals are in Canadian and Australian dollars. The other prices are in US dollars.",
    "clothes": "W Concept and SUSUMU have their own prices for each country, so these prices and totals are in Canadian and Australian dollars. W Concept charges your card in US dollars. Many of these are sale prices, so they can go up again.",
}


def items(s):
    s.at = "/items/"
    n = len(s.data["items"])
    made = {i["madeIn"] for i in s.data["items"]}
    jump, lists = "", ""
    for key, (short, face, name) in SECTIONS.items():
        mine = [i for i in s.data["items"] if i["section"] == key]
        jump += f'<li><a href="#{key}">{s.img(face, 68, 68, lazy=False)}<span>{short}</span></a></li>'
        offers = "".join(f'<p class="measure offer">{s.offer(shop)}</p>' for shop in s.facts["shops"] if s.offer(shop) and any(i["shop"] == shop for i in mine))
        intro = f'<p class="measure">{INTRO[key]}</p>' if key in INTRO else ""
        lists += (f'<section id="{key}"><h2>{name} <span class="count">{len(mine)} items</span></h2>{intro}{offers}'
                  f'<ul class="grid four">{"".join(s.card(i) for i in mine)}</ul></section>')
    jump += f'<li><a href="{s.to("/direct/")}">{s.img("house", 68, 68, lazy=False)}<span>Straight from the brand</span></a></li>'
    bundle = s.data["bundle"]
    pair = [s.items[i] for i in bundle["items"]]
    both = [door(s.data, pair, c) for c in COUNTRIES]
    tip = f"""<section class="tip">{s.img("bundle", 168, 156)}
<div><h2>Two items, no delivery cost</h2>
<p>At {E(pair[0]["shop"])}, delivery is free from US$60. {E(pair[0]["maker"])} {E(pair[0]["name"])} and {E(pair[1]["maker"])} {E(pair[1]["name"])} together cost {usd(both[0].goods)}. That comes to <b>{both[0].total}</b> {both[0].country.to} and <b>{both[1].total}</b> {both[1].country.to}, with tax.</p></div></section>"""
    head = s.head(f"{n} items, all made in Korea" if made == {"Korea"} else f"{n} official items",
                  "The first price is the shop's own, most often in US dollars. Below it is what the item costs at your door when you order it on its own, with delivery and tax.",
                  f'<ul class="jump">{jump}</ul>')
    body = f"""<div class="wrap">
<p class="small">The pictures are our own drawings. Each item page leads to the shop's photos. Prices seen {'on ' + when(s.seen) if s.oldest == s.seen else 'from ' + when(s.oldest) + ' to ' + when(s.seen)}. The items keep the order of our list. The price does not decide the order, and nobody can pay to change it. We list only shops that have a partner programme, because we hope to earn from it later. {s.a("/how-we-check/#earn", "How we earn")}</p>
{lists}
{tip}
<section class="plain"><h2>Is something missing?</h2>
<p class="measure">Send us a link to the item: {s.mail()}. We look for an official seller and for the country it was made in. We cannot promise to add everything. Sunscreen is not on the list, because Canada and Australia have {s.a("/guides/korean-skincare-sellers/#sunscreen", "stricter rules for it")}.</p></section>
</div>"""
    s.write("/items/", f"{n} items made in Korea",
            f"K-pop goods, skincare, gifts and clothes: {n} items made in Korea, with the total to your door in Canada and Australia.",
            body, head=head, sky="home", art=s.img("bundle", 168, 156, "art sit", lazy=False))


# ───────────────────────── 공식 판매처

def artists(o):
    return [a.split("|")[0] for a in o.get("artists", [])]


def shops(s):
    s.at = "/shops/"
    cards = ""
    for o in sorted(s.sellers["official"], key=lambda o: bool(o.get("closed"))):  # 문을 닫은 가게는 끝에
        proof = s.ext(o["page"], f'Where {E(o["by"])} says so')
        names = artists(o)
        who = (f'<details><summary>{len(names)} artists there</summary><p>{E(", ".join(names))}</p></details>' if len(names) > 6
               else f'<p>Artists there: {E(listing(names))}.</p>' if names else "")
        if o.get("closed"):
            top = f'<p class="flag">Closed to new orders since {when(o["closed"])}</p>'
            go = ""
        else:
            top, go = "", f'<p>{s.ext(o["url"], "Open " + E(o["name"]), "button light")}</p>'
        cards += (f'<li class="agency">{top}<h3>{E(o["name"])}</h3><p class="address">{E(o["at"][0])}</p><p>{E(o["about"])}</p>{who}{go}'
                  f'<p class="small">{proof}, read on {when(o["checked"])}</p></li>')
    brands = s.sellers["brands"]
    n = {c: len(s.brand_shops(c)) for c in ("canada", "australia", None)}
    pages = listing(s.ext(b["page"], b["name"]) for b in brands)
    head = s.head("Is that shop official?",
                  "Paste its address, or type the name of a shop or a K-pop group. We compare it with what agencies and brands publish on their own websites.",
                  s.check_form("Shop address, shop name or group name"))
    agencies = [o for o in s.sellers["official"] if not o.get("closed")]
    body = f"""<div class="wrap">
<section id="kpop">
<h2>Shops run by K-pop agencies</h2>
<p class="measure">We list a shop here only when the agency runs it, or a company in the same group does, and the agency's own website leads to it. We know {len(agencies)} such shops. {s.a("/guides/official-kpop-shops/", "How to check one yourself")}</p>
<ul class="agencies">{cards}</ul>
</section>
<section id="own">
<h2>Shops that brands run themselves</h2>
<p class="measure">{listing(s.a("/direct/#" + slug(b), E(b)) for b in s.direct)} sell to Canada and Australia in online shops of their own. {s.a("/direct/", "What they sell, and what delivery costs")}</p>
</section>
<section id="skincare">
<h2>Shops that skincare brands name</h2>
<p class="measure">These brands publish the shops that sell their products: {pages}. We read their lists on {read_on(brands)}. COSRX calls the shops authorised sellers, AXIS-Y calls them authorised retail partners, and Beauty of Joseon calls them authorised retailers. Purito Seoul speaks of its international partners, and SKIN1004 of its stores. The links are the ones that the brands give.</p>
<p class="measure">A brand speaks only for its own products. If COSRX names a shop, that says nothing about other brands there. Some of these shops also host other sellers, so check who sells the item. We left out Amazon and Walmart for that reason. We also left out a few stores for which Beauty of Joseon gives no web address. {s.a("/guides/korean-skincare-sellers/", "How to check a seller")}</p>
<h3 id="canada">Canada <span class="count">{n["canada"]} shops</span></h3>
{s.shop_rows("canada")}
<h3 id="australia">Australia <span class="count">{n["australia"]} shops</span></h3>
{s.shop_rows("australia")}
<h3 id="international">Shops that send to many countries <span class="count">{n[None]} shops</span></h3>
{s.shop_rows(None)}
<p class="measure small">The brands also name shops in the UK and in other countries. You can see them on the brands' own pages.</p>
</section>
<section class="plain" id="meaning">
<h2>What this page can and cannot tell you</h2>
<ul class="ticks">
<li>It tells you who names a shop, on which page, and the day we read that page.</li>
<li>It does not promise that every item in a shop is genuine.</li>
<li>If a shop is missing here, it only means that we cannot confirm it. It does not mean that the shop is bad.</li>
<li>An agency or a brand can change its list at any time. Follow the link to see the latest one.</li>
</ul>
<p class="measure small">Do you run one of these shops or brands, and is something wrong here? Write to {s.mail()}.</p>
</section>
</div>"""
    s.write("/shops/", "Official K-pop shops and skincare sellers",
            "Check whether a K-pop agency or a skincare brand names a shop on its own website. Lists for Canada, Australia and worldwide orders.",
            body, head=head, sky="check", art=s.img("mapae", 176, 264, "art hang coin", "A medallion that royal officers in old Korea showed as proof", lazy=False))


# ───────────────────────── 안내 글

def guides(s):
    s.at = "/guides/"
    body = f'<div class="wrap"><section>{guide_list(s, 2)}</section></div>'
    s.write("/guides/", "Guides to buying from Korea",
            "Short guides: what a parcel from Korea costs, which album version to pick, how to read a skincare label, and what to do when something goes wrong.",
            body, head=s.head("Guides to buying from Korea", "Short answers to the questions that come up before you order. Each guide names its sources and the day we read them."),
            sky="ask", art=s.img("lanterns", 180, 264, "art hang", "Two paper lanterns", lazy=False))


def article(s, path, lead, body, sources, sky="ask", last=READ, read=READ):
    title, about = next((t, a) for p, t, a, _ in GUIDES if p == path)
    others = "".join(f'<li>{s.a(f"/guides/{p}/", t)}</li>' for p, t, _, _ in GUIDES if p != path)
    listed = "".join(f"<li>{x}</li>" for x in sources)
    face = next(f for p, _, _, f in GUIDES if p == path)
    whole = f"""{body}
<section class="sources"><h2>Sources</h2>
<p class="small">We read these pages on {when(read)}, unless another day is given.</p>
<ul>{listed}</ul></section>
<section><h2>More guides</h2><ul>{others}</ul></section>"""
    about = about if about.endswith(".") and len(about) > 60 else f"{title}. {about}"
    s.write(f"/guides/{path}/", title, about, whole,
            head=s.head(title, lead, f'<p class="small">Last checked on {when(last)}</p>', above=f'<p class="crumbs">{s.a("/guides/", "Guides")}</p>'),
            sky=sky, kind="text", art=s.img(face, 68, 68, "art face", lazy=False), day=last,
            marked=marks.article(BASE, MAKER, f"/guides/{path}/", title, about, last))


def cost(s):
    s.at = "/guides/cost-to-your-door/"
    show = [s.items[i] for i in ("bts-arirang-living-legend", "seventeen-light-stick-3", "cosrx-snail-96-essence", "torriden-dive-in-serum-set")]

    def table(c):
        rows = ""
        for i in show:
            d = door(s.data, [i], c)
            rows += (f'<tr><th scope="row">{s.a("/items/" + i["id"] + "/", E(s.full(i)))}</th><td data-t="Price">{usd(d.goods)}</td><td data-t="Delivery">{usd(d.delivery)}</td>'
                     f'<td data-t="Tax">{d.tax_text}</td><td data-t="At your door"><b>{d.total}</b></td></tr>')
        return (f'<table class="stack sums-table"><caption>{c.to[0].upper() + c.to[1:]}, one item on its own</caption><thead><tr><th scope="col">Item</th><th scope="col">Price</th>'
                f'<th scope="col">Delivery</th><th scope="col">Tax</th><th scope="col">At your door</th></tr></thead><tbody>{rows}</tbody></table>')

    send = lambda i, c: s.items[i]["send"][c]  # noqa: E731
    t = s.facts["together"]
    st = t["stick"]
    apart = {c: sum(send(i, c) for i in st["items"]) for c in ("canada", "australia")}
    light = min((i for i in s.data["items"] if i.get("send")), key=lambda i: i["send"]["canada"])
    heavy = max((i for i in s.data["items"] if i.get("send")), key=lambda i: i["send"]["canada"])
    pf = s.facts["items"]
    pair = [s.items[i] for i in s.data["bundle"]["items"]]
    rates = [("Alberta, Northwest Territories, Nunavut, Yukon", "5%"), ("Saskatchewan", "11%"), ("British Columbia, Manitoba", "12%"), ("Ontario", "13%"),
             ("Nova Scotia", "14%"), ("Quebec", "14.975%"), ("New Brunswick, Newfoundland and Labrador, Prince Edward Island", "15%")]
    fx = s.data["door"]["rates"]
    free = s.facts["shops"]["Jolse"]["offer"]  # 행사가 완전히 끝나 offer를 지우면 아래의 Jolse 문장도 고친다
    body = f"""<p>We looked up the delivery cost at COKODIVE and OLIVE YOUNG Global on {when(s.data["door"]["seen"])}, at the two brands with a shop of their own on {when(OWN_READ)}, and at Jolse and W Concept on {when(free["still"])}. Every shop has its own rule. So two items with nearly the same price can come to very different amounts at your door.</p>
{table(CANADA)}
{table(AUSTRALIA)}
<p class="small">Amounts are in US dollars, as the shops charge them. Where we cannot tell how much tax you will pay, we show the lowest and the highest total.</p>
<h2 id="delivery">Delivery goes by weight, or it has one price</h2>
<p>COKODIVE, which sells light sticks and Korean gifts, goes by weight. {E(s.full(light))} counts as {pf[light["id"]]["parcel"]} and cost {usd(send(light["id"], "canada"))} to send to Canada. {E(s.full(heavy))} counts as {pf[heavy["id"]]["parcel"]} and cost {usd(send(heavy["id"], "canada"))}.</p>
<p>OLIVE YOUNG Global sells K-pop albums and skincare. It has one price for a parcel: US$25, and nothing from US$60. Jolse sells skincare. It said that its free standard delivery would end on {when(free["ends"])} (US Pacific time). On {when(free["still"])} it still asked nothing.</p>
<p>W Concept, which sells clothes, asks CA$15 to Canada and A$15 to Australia. On its item pages delivery is free from CA$130 or A$99.</p>
<p>Two brands send their goods {s.a("/direct/", "straight from their own shop")}. Beauty of Joseon asks {sent(s, "Beauty of Joseon", CANADA)}. To Australia it asks {sent(s, "Beauty of Joseon", AUSTRALIA)}. SUSUMU asks {sent(s, "SUSUMU", CANADA)} to Canada, {sent(s, "SUSUMU", AUSTRALIA)} to Australia, and nothing from US$150.</p>
<h2 id="one-parcel">One parcel costs less than two</h2>
<p>We put a light stick and its cradle in one cart at COKODIVE. Then we compared that with sending them one by one.</p>
<table class="stack"><thead><tr><th scope="col">Delivery by COKODIVE</th><th scope="col">In one parcel</th><th scope="col">In two parcels</th><th scope="col">You save</th></tr></thead><tbody>
<tr><th scope="row">Light stick and cradle to Canada</th><td data-t="In one parcel">{usd(st["canada"])}</td><td data-t="In two parcels">{usd(apart["canada"])}</td><td data-t="You save">{usd(apart["canada"] - st["canada"])}</td></tr>
<tr><th scope="row">Light stick and cradle to Australia</th><td data-t="In one parcel">{usd(st["australia"])}</td><td data-t="In two parcels">{usd(apart["australia"])}</td><td data-t="You save">{usd(apart["australia"] - st["australia"])}</td></tr>
</tbody></table>
<p>So if a friend wants something too, order together. At OLIVE YOUNG Global, look at the amount where delivery becomes free. {E(pair[0]["maker"])} {E(pair[0]["name"])} and {E(pair[1]["maker"])} {E(pair[1]["name"])} come to {usd(sum(i["price"] for i in pair))}, which is just over the line. With albums it works in the same way. {s.a("/guides/kpop-album-versions/#delivery", "One, two or three albums")}</p>
<h2 id="canada">Tax in Canada</h2>
<p><b>Up to CA$20:</b> an item that comes by mail is free of tax and duty. Splitting one order into small parcels does not help, because customs counts them together.</p>
<p><b>Above CA$20:</b> you pay sales tax on the price of the item. The rate depends on your province. The Canada Revenue Agency gives these rates:</p>
<table class="rates"><thead><tr><th scope="col">Province or territory</th><th scope="col">Sales tax</th></tr></thead><tbody>{"".join(f'<tr><th scope="row">{p}</th><td>{r}</td></tr>' for p, r in rates)}</tbody></table>
<p><b>Customs duty:</b> Canada has a trade agreement with Korea that ends duty on nearly everything, apart from some farm goods. An item gets the benefit when you buy it in Korea for your own use and it is marked as made in Korea. That is one reason to {s.a("/guides/made-in-korea/", "look up where it was made")}.</p>
<p><b>Handling fee:</b> Canada Post adds CA$9.95 to each parcel that it collects tax for. Couriers set their own fees. These fees are not in our totals. W Concept and SUSUMU work differently: they take the tax when you pay, so it is in the amount that you see there. For Beauty of Joseon we could not see when the tax is due, so our lowest total has none in it.</p>
<h2 id="australia">Tax in Australia</h2>
<p><b>Up to A$1,000:</b> there is generally nothing to pay at the border. The shop may add 10% GST when you pay. A shop that sells A$75,000 or more a year to Australia has to do that, and the 10% is on the price with delivery.</p>
<p>Of the shops on our list, OLIVE YOUNG Global says that it adds GST. COKODIVE and Jolse say that tax is not in their prices. W Concept says that it works out the tax when you pay, and its page showed none for a sweater of A$100. SUSUMU says that GST and duty are in its prices for Australia. Beauty of Joseon says that they are not in its prices. That is why some of our totals for Australia have a lowest and a highest amount.</p>
<p><b>Above A$1,000:</b> you need an import declaration, and you pay duty, GST and charges at the border.</p>
<h2 id="before">Before you pay</h2>
<ul class="ticks">
<li>Put the item in the cart and enter your own address. The delivery cost you see there is the real one.</li>
<li>Look at who delivers it. In Canada that decides which handling fee you may get.</li>
<li>Check the currency. Our prices from COKODIVE, Jolse and OLIVE YOUNG Global are in US dollars. OLIVE YOUNG Global can show you Canadian dollars instead, at a rate of its own. W Concept shows Canadian or Australian dollars, but charges your card in US dollars. Beauty of Joseon and SUSUMU show Canadian or Australian dollars too. Your bank uses its own rate and may add a fee. We use the daily rates of the {E(fx["from"])}: US$1 was CA${fx["canada"]} and A${fx["australia"]} on {when(fx["day"])}.</li>
<li>Keep the order confirmation. It shows what you paid if customs asks.</li>
</ul>
<p class="small">This is general information, not tax advice.</p>"""
    article(s, "cost-to-your-door",
            "The price on a shop's page is only the first part. Delivery can cost more than the item, and tax can come on top.", body,
            [s.ext(CBSA, "Canada Border Services Agency: duty and taxes on goods sent by mail"),
             s.ext(CRA, "Canada Revenue Agency: GST, HST and PST rates by province"),
             s.ext(CBSA_ORIGIN, "Canada Border Services Agency: origin rules for goods for personal use"),
             s.ext(CBSA_KOREA, "Canada Border Services Agency: the Canada\u2013Korea Free Trade Agreement"),
             s.ext(CANADA_POST, "Canada Post: customs duty, taxes and exemptions"),
             s.ext(ABF, "Australian Border Force: buying online"),
             s.ext(ATO, "Australian Taxation Office: GST on low value imported goods"),
             s.ext(ATO_WHO, "Australian Taxation Office: who has to register for GST"),
             "The carts and delivery pages of " + listing(s.ext(x["home"], n) for n, x in s.facts["shops"].items())], last=free["still"])


def kpop(s):
    s.at = "/guides/official-kpop-shops/"
    live = [o for o in s.sellers["official"] if not o.get("closed")]
    rows = "".join(
        f'<tr><th scope="row">{E(o["by"])}</th><td data-t="Shop">{E(o["name"])}</td><td data-t="Address">{s.ext(o["url"], E(o["at"][0]))}</td>'
        f'<td data-t="Where the agency says so">{s.ext(o["page"], "See the page")}</td></tr>' for o in live)
    closed = next(o for o in s.sellers["official"] if o.get("closed"))
    stick = s.items["bts-light-stick-4"]
    f = s.facts["items"]["bts-light-stick-4"]
    body = f"""<h2 id="agency">Start from the agency's website</h2>
<p>Type the agency's own address into your browser. Do not use a link from an ad or a message. If the agency's website leads to a shop, that shop is the agency's. We did this for {len(live)} agencies on {when(live[0]["checked"])}:</p>
<table class="stack"><thead><tr><th scope="col">Agency</th><th scope="col">Shop</th><th scope="col">Address</th><th scope="col">Where the agency says so</th></tr></thead><tbody>{rows}</tbody></table>
<p>Two shops have changed. {E(closed["name"])} stopped taking new orders on {when(closed["closed"])}, so use {E(closed["instead"])} for SM artists. {s.a("/guides/smtown-global-shop/", "What it says about open orders")} The shop once called JYP SHOP is now FANS SHOP.</p>
<h2 id="retailers">Shops that sell official goods for others</h2>
<p>Many shops buy official albums and goods and sell them abroad. The goods are official even though the agency does not run the shop.</p>
<p>For albums there is a public list to check. Hanteo Chart, a Korean music chart, names the stores whose sales it counts. Each store has a code and a mark that is renewed every year. {s.ext(HANTEO, "Search the list")}. Some shops show the mark on the page of an album. OLIVE YOUNG Global does, for example.</p>
<p>The list is about album sales. It does not vouch for light sticks, photocards or clothes in the same store. For those, check the item itself.</p>
<h2 id="item">Check the item, not only the shop</h2>
<p>Find the same item in the agency's own shop and compare. {s.ext(f["proof"], "Weverse Shop's page for the BTS light stick")}, for example, says that the box holds a {E(listing((f["facts"][0][1][0].lower() + f["facts"][0][1][1:]).split(", ")))}. It also says that the light stick was made in {E(stick["madeIn"])}. A real one from another shop should match all of that.</p>
<p>Compare the price as well. The agency's shop and the others often ask different amounts, and it is not always the same one that is cheaper. If one price is far below all the others, find out why before you pay.</p>
<h2 id="address">Read the address from the right</h2>
<p>In <span class="address">shop.weverse.io</span> the part that counts is <span class="address">weverse.io</span>. Anyone can register an address such as <span class="address">weverse-shop</span> with another ending, or put a famous name in front of their own. Our {s.a("/shops/", "shop check")} compares an address with the ones we know and tells you when it only looks similar.</p>
<h2 id="words">Words you will see</h2>
<dl class="words">
<div><dt>Ver.</dt><dd>Version. The same album with another cover, photo book or set of cards. The songs are usually the same.</dd></div>
<div><dt>Random</dt><dd>The shop picks the version or the card. You cannot choose.</dd></div>
<div><dt>Set</dt><dd>One of each version, sold together.</dd></div>
<div><dt>Pre-order</dt><dd>You pay now, and the shop sends the item from a later date. The page should give that date.</dd></div>
<div><dt>Pre-order benefit, POB</dt><dd>A small gift, often a photocard, for people who order early. It differs from shop to shop.</dd></div>
<div><dt>Photocard</dt><dd>A small card with a photo of a member. Which one you get is often random.</dd></div>
<div><dt>Repackage</dt><dd>A later edition of an album, often with new songs and a new cover.</dd></div>
<div><dt>Cradle</dt><dd>A stand for a light stick. It fits one version only, so check the number.</dd></div>
</dl>"""
    article(s, "official-kpop-shops",
            "\u201cOfficial\u201d can mean two things. The agency runs the shop, or another shop sells the agency's official goods. You can check both.", body,
            [s.ext(o["page"], f"{o['by']}: the page that leads to {o['name']}") + f", read on {day(o['checked'])}" for o in live]
            + [s.ext(closed["page"], f"{closed['name']}: notice of closing") + f", read on {day(closed['checked'])}",
               s.ext(HANTEO, "Hanteo Chart: certified stores"),
               s.ext(f["proof"], "Weverse Shop: BTS Official Light Stick Ver.4")], sky="ask")


def made(s):
    s.at = "/guides/made-in-korea/"
    ko = lambda t: f'<span lang="ko">{t}</span>'  # noqa: E731
    words = [("제조국", "Country of manufacture"), ("원산지", "Origin"), ("한국, 대한민국", "Korea, Republic of Korea"), ("중국", "China"),
             ("화장품제조업자", "The company that made the cosmetic"), ("화장품책임판매업자", "The company that is responsible for selling it"),
             ("사용기한", "Use by"), ("개봉 후 사용기간", "How long it keeps after opening"), ("모든 성분", "All ingredients"),
             ("사용할 때의 주의사항", "Warnings for use")]
    rows = "".join(f'<tr><th scope="row">{ko(k)}</th><td>{e}</td></tr>' for k, e in words)
    f = s.facts["items"]
    body = f"""<h2 id="word">The word to look for</h2>
<p>The word is {ko("제조국")}. It is read \u201cje-jo-guk\u201d and means country of manufacture. Online shops in Korea have to show it. A notice of the Korea Fair Trade Commission lists what a shop must tell you about each kind of goods. For cosmetics, the country of manufacture is on that list. For goods that have no list of their own, it is the country of manufacture or origin.</p>
<p>Look near the bottom of the product page for a table with the title {ko("상품정보 제공고시")}, the product information notice. If your browser can search a page, search for {ko("제조국")}.</p>
<p>Often the words are part of a long picture. Then the search finds nothing, and you have to scroll down. {s.ext(f["changdeokgung-phoenix-silk-scarf"]["proof"], "The page of a silk scarf on our list")} is an example. Near its end, a table gives {ko("대한민국")} next to {ko("제조국")}.</p>
<table class="rates words-table"><thead><tr><th scope="col">Korean</th><th scope="col">English</th></tr></thead><tbody>{rows}</tbody></table>
<p>Would you like to try it? {s.ext(f["haruharu-hyaluronic-toner"]["proof"], "This page of the Korean shop Musinsa", lang="ko")} is about a toner on our list. The table gives {ko("한국")} next to {ko("제조국")}.</p>
<h2 id="pack">On the pack</h2>
<p>A Korean cosmetic names two companies: the one that made it and the one that is responsible for selling it. Often they are not the same, because many brands have their products made by a manufacturer. The ingredients start with the one that is used most. The use-by date is written as year, month, day. A drawing of an open jar with \u201c12M\u201d means 12 months after opening. {s.a("/guides/korean-skincare-label/", "How to read the label")}</p>
<h2 id="differs">Official goods can come from another country</h2>
<p>Official light sticks show why it is worth a look. For the BTS light stick Ver.4, {s.ext(f["bts-light-stick-4"]["proof"], "Weverse Shop")} gives Korea. For the official light stick of FLARE U, {s.ext(FLARE_U, "kpopalbums.com")} gives China. Both are official goods.</p>
<p>It can even change from one version to the next. For the first official light stick of aespa, {s.ext(WEVERSE + "133/sales/36224", "Weverse Shop")} gives Korea. For {s.ext(WEVERSE + "133/sales/44759", "Ver.2")} it gives China. So look at the page of the version that you want to buy.</p>
<p>So \u201cofficial\u201d and \u201cmade in Korea\u201d are two separate facts, and we write down both.</p>
<h2 id="matters">What it changes for you</h2>
<ul class="ticks">
<li>In Canada, goods that are marked as made in Korea and bought there for your own use come in without customs duty, apart from some farm goods. {s.a("/guides/cost-to-your-door/#canada", "Tax in Canada")}</li>
<li>The country tells you where an item was made. It does not tell you how good it is.</li>
<li>A page can be wrong or out of date. If the country matters to you, ask the shop before you order.</li>
</ul>
<h2 id="ours">What we write on this website</h2>
<p>Each item page gives the country, the shop page where we read it and the day. We add skincare, Korean gifts and clothes only if they were made in Korea. K-pop goods can come from another country, and then we will name that country. Today all {len(s.data["items"])} items on the list were made in Korea.</p>"""
    article(s, "made-in-korea",
            "A Korean brand can have a product made in another country, and so can a K-pop agency. The country is written down, if you know the word for it.", body,
            [s.ext(KFTC, "Korea Fair Trade Commission notice on product information in online shops, in force since 1 January 2023", lang="ko") + " (in Korean)",
             s.ext(LABEL_RULE, "Enforcement Rule of the Cosmetics Act, annex 4: what a pack must say", lang="ko") + " (in Korean)",
             s.ext(CBSA_ORIGIN, "Canada Border Services Agency: origin rules for goods for personal use"),
             s.ext(CBSA_KOREA, "Canada Border Services Agency: the Canada\u2013Korea Free Trade Agreement"),
             s.ext(f["bts-light-stick-4"]["proof"], "Weverse Shop: BTS Official Light Stick Ver.4"),
             s.ext(FLARE_U, "kpopalbums.com: FLARE U Official Light Stick"),
             s.ext(WEVERSE + "133/sales/36224", "Weverse Shop: aespa Official Fanlight") + " and " + s.ext(WEVERSE + "133/sales/44759", "Ver.2")])


def skincare(s):
    s.at = "/guides/korean-skincare-sellers/"
    brands = s.sellers["brands"]

    def count(b, c):
        return len({x["name"] for x in b["shops"] if x.get("in") == c and not x.get("own")})

    rows = "".join(f'<tr><th scope="row">{s.ext(b["page"], b["name"])}</th><td data-t="Canada">{count(b, "canada")}</td><td data-t="Australia">{count(b, "australia")}</td>'
                   f'<td data-t="Many countries">{count(b, None)}</td></tr>' for b in brands)
    both = [n for c in ("canada", "australia", None) for n, by in s.brand_shops(c) if len(by) > 1]
    some = [n for n in ("T&T Supermarket", "Adore Beauty", "Chemist Warehouse", "YesStyle") if n in both]
    body = f"""<h2 id="list">Use the brand's own list</h2>
<p>Some brands publish the shops that sell their products, country by country. That list is the best evidence you can get without asking the brand. {COUNT[len(brands)].capitalize()} brands that do this are {listing(b["name"] for b in brands)}. On {read_on(brands)} their pages named this many shops, not counting Amazon, Walmart and stores of Beauty of Joseon without a web address:</p>
<table class="stack"><thead><tr><th scope="col">Brand</th><th scope="col">Canada</th><th scope="col">Australia</th><th scope="col">Sends to many countries</th></tr></thead><tbody>{rows}</tbody></table>
<p>You can see every one of these shops on our {s.a("/shops/#skincare", "Official shops")} page. {len(both)} of them are on more than one list, for example {E(listing(some))}.</p>
<p>For another brand, look at the bottom of its website for a link such as \u201cStores\u201d, \u201cStockists\u201d or \u201cWhere to buy\u201d. If there is none, write to the brand and ask.</p>
<h2 id="one-brand">A list covers one brand</h2>
<p>If COSRX names a shop, you know something about COSRX in that shop. You do not know anything about the other brands on its shelves. We follow the same rule: when we link to a shop because a brand names it, we do so only for that brand's products.</p>
<h2 id="markets">Marketplaces need a second look</h2>
<p>On a marketplace, many sellers share one website, and sometimes one product page. The address alone does not tell you who sends the parcel. Look for \u201csold by\u201d and open the seller's page. If the brand links to its own store there, use that link and do not search for it.</p>
<h2 id="arrives">When the parcel arrives</h2>
<ul class="ticks">
<li>Compare the pack with the photos on the brand's own website. A brand can change its design, so an older pack is not proof that something is wrong.</li>
<li>Look for the use-by date, or for the number of months after opening.</li>
<li>Look for the country of manufacture. {s.a("/guides/made-in-korea/", "The Korean words to look for")}</li>
<li>If something seems wrong, do not use it. Write to the shop first, and then to the brand.</li>
</ul>
<p>We have not tested any of these products and cannot tell you whether the one in your hand is genuine.</p>
<h2 id="sunscreen">Sunscreen has its own rules</h2>
<p>You will not find sunscreen on our list. In Canada, a sunscreen counts as a non-prescription drug or a natural health product and needs a number from Health Canada. In Australia, most sunscreens count as therapeutic goods and generally have to be on an official register before they can be sold there. A sunscreen sent from Korea may not have been through either check.</p>"""
    article(s, "korean-skincare-sellers",
            "The best list of sellers is the one that the brand publishes. Here is how to use it, and what it does not cover.", body,
            [s.ext(b["page"], f"{b['name']}: stores") + f", read on {day(b['checked'])}" for b in brands]
            + [s.ext(HEALTH_CANADA, "Health Canada: sunscreens"), s.ext(TGA, "Therapeutic Goods Administration, Australia: sunscreen regulation")], last=OWN_READ)


def versions(s):
    s.at = "/guides/kpop-album-versions/"
    i, f = s.items, s.facts["items"]
    link = lambda id: s.a(f"/items/{id}/", E(s.full(i[id])))  # noqa: E731
    price = lambda id: usd(i[id]["price"])  # noqa: E731
    spy, blingy = s.ext(SMTOWN + "29341", "NCT WISH I SPY"), s.ext(SMTOWN + "29120", "NCT 127 BLINGY")
    rows = [("Standard Ver., Photobook Ver.", "A CD with a photo book and cards", f"{link('enhypen-border-day-one')}: a book of 136 pages, {price('enhypen-border-day-one')}"),
            ("Deluxe Ver.", "A CD with a thicker book or a bigger box", s.ext(SMTOWN + "29341", "NCT WISH I SPY, Deluxe Book Ver.") + ": a book of 184 pages"),
            ("Compact Ver.", "A CD in a smaller pack", f"{link('bts-proof-compact')}, Compact Edition: {price('bts-proof-compact')}"),
            ("Jewel Case Ver.", "A CD in an ordinary CD case, with a thin booklet", f"{link('nct-wish-ode-to-love')}: a booklet of 16 pages, {price('nct-wish-ode-to-love')}"),
            ("Weverse Albums Ver., SMART ALBUM", "A card with a code. You play the songs on your phone", f"{link('cortis-greengreen')}, Weverse Albums Ver.: {price('cortis-greengreen')}"),
            ("SMini Ver.", "A very small case with a chip. You play the songs on your phone", f"{link('red-velvet-cosmic')}, SMini Ver.: {price('red-velvet-cosmic')}"),
            ("LP, Vinyl", "A record. You need a record player", f"{link('bts-arirang-vinyl')}: {price('bts-arirang-vinyl')}"),
            ("Set", "One of each cover", s.ext(WEVERSE + "167/sales/69957", "PLAVE HYPERDRIVE, Racer Ver., five covers"))]
    table = "".join(f'<tr><th scope="row">{a}</th><td data-t="What you usually get">{b}</td><td data-t="For example">{c}</td></tr>' for a, b, c in rows)
    pile = [i[k] for k in ("boynextdoor-home", "enhypen-sin-vanish", "bts-map-of-the-soul-7")]
    orders = [pile[:n] for n in (1, 2, 3)]
    ways = [[door(s.data, o, c) for c in (CANADA, AUSTRALIA)] for o in orders]
    assert [w[0].delivery for w in ways] == [25, 25, 0] and ways[2][0].goods < ways[1][0].goods + 25, "음반 세 장의 보기를 다시 고르세요"
    sums = "".join(f'<tr><th scope="row">{" + ".join(link(x["id"]) for x in o)}</th><td data-t="Price">{usd(c.goods)}</td><td data-t="Delivery">{usd(c.delivery)}</td>'
                   f'<td data-t="To Canada"><b>{c.total}</b></td><td data-t="To Australia"><b>{a.total}</b></td></tr>' for o, (c, a) in zip(orders, ways))
    under = [x for x in s.data["items"] if x["section"] == "albums" and door(s.data, [x], CANADA).tax_high == 0]
    line = (f'<p>Canada charges no tax on an order of up to CA$20, so there is none on {listing(E(s.full(x)) for x in under)}. {s.a("/guides/cost-to-your-door/#canada", "Tax in Canada")}</p>' if under else "")
    body = f"""<h2 id="names">What the names mean</h2>
<p>The version comes after the title. These are the names you will meet most often:</p>
<table class="stack"><thead><tr><th scope="col">Name</th><th scope="col">What you usually get</th><th scope="col">For example</th></tr></thead><tbody>{table}</tbody></table>
<p>Some versions have a name of their own, such as ACID or REFINED. Then only the shop's page tells you what is inside.</p>
<h2 id="cd">Look for the word CD</h2>
<p>A version for an app has no CD. {link("cortis-greengreen")} holds a card with a code. SM calls its own kind SMART ALBUM. For {s.ext(SMTOWN + "26351", "one by RIIZE")}, SMTOWN &amp;STORE writes \u201cQR\u201d where it writes \u201cCD\u201d for other versions. If you want something for a CD player, look for that word.</p>
<p>Some CDs are small. The one in {link("plave-hyperdrive")} is a mini CD, and a player with a slot may not take it.</p>
<h2 id="random">Random, or a set</h2>
<p>\u201cRandom\u201d means that the shop picks the cover. A set has one of each. The Racer version of {link("plave-hyperdrive")} has five covers. On {when(PLAVE_DAY)} Weverse Shop asked {s.ext(WEVERSE + "167/sales/69956", usd(PLAVE_ONE))} for a random one and {s.ext(WEVERSE + "167/sales/69957", usd(PLAVE_SET))} for the set. That is about what five random ones cost, but with the set you know that you get each cover once.</p>
<p>So if you want every cover, buy the set. If any cover will do, one random album is enough.</p>
<h2 id="cards">The photocard is a draw</h2>
<p>Most versions hold a photocard, and which one you get is random too. SMTOWN &amp;STORE writes how many there are: one of 4 for {link("aespa-lemonade")}, one of 5 for {blingy} and one of 6 for {spy}. It adds that each has the same chance. A shop cannot pick one for you.</p>
<p>The first batch of an album can hold something more. For {spy} it is an extra photocard, one of 12. If a page says \u201cfirst press only\u201d, ask the shop whether it still has that batch.</p>
<h2 id="delivery">Delivery often costs more than the album</h2>
<p>The albums on our list open at OLIVE YOUNG Global. It asks US$25 for the delivery of an order under US$60, and nothing from US$60. The weight does not matter. This is what one, two and three albums come to, with delivery and any tax:</p>
<table class="stack sums-table"><thead><tr><th scope="col">Order</th><th scope="col">Price</th><th scope="col">Delivery</th><th scope="col">To Canada</th><th scope="col">To Australia</th></tr></thead><tbody>{sums}</tbody></table>
<p>Here three albums come to less than two. So if you are just under US$60, see whether there is something else that you want anyway, or order with a friend. {s.a("/guides/cost-to-your-door/#one-parcel", "More about one parcel or two")}</p>
{line}
<h2 id="country">Two versions can come from two countries</h2>
<p>For the CD of Made My Night by LE SSERAFIM, {s.ext(WEVERSE + "50/sales/67136", "Weverse Shop")} gives Korea. For the {s.ext(WEVERSE + "50/sales/68333", "vinyl of the same title")} it gives the Czech Republic. If the country matters to you, look it up for the version that you want. {s.a("/guides/made-in-korea/", "How to find it")}</p>
<h2 id="choose">Which one to pick</h2>
<ul class="ticks">
<li><b>To listen on a CD player:</b> any version that says CD.</li>
<li><b>For the photos:</b> a photobook or deluxe version. The page often gives the number of pages.</li>
<li><b>For every cover:</b> the set.</li>
<li><b>To spend as little as you can:</b> a small version or one for an app, in one parcel with something else.</li>
</ul>
<p>Before you pay, compare the name of the version with the one in the agency's own shop. Compare the price too, because the agency's shop can be cheaper. {s.a("/guides/official-kpop-shops/", "How to tell whether a shop is official")}</p>"""
    article(s, "kpop-album-versions",
            "One album can come in many versions. The songs are usually the same. The book, the cards, the price and sometimes even the CD are not.", body,
            [s.ext(f[k]["proof"], f"{i[k]['checkedAt'].replace('&', '&amp;')}: {E(s.full(i[k]))}") for k in
             ("enhypen-border-day-one", "bts-proof-compact", "nct-wish-ode-to-love", "cortis-greengreen", "red-velvet-cosmic", "bts-arirang-vinyl", "aespa-lemonade")]
            + [s.ext(SMTOWN + "29341", "SMTOWN &amp;STORE: NCT WISH I SPY, Deluxe Book Ver."), s.ext(SMTOWN + "29120", "SMTOWN &amp;STORE: NCT 127 BLINGY"),
               s.ext(SMTOWN + "26351", "SMTOWN &amp;STORE: RIIZE ODYSSEY, SMART ALBUM"),
               s.ext(WEVERSE + "167/sales/69957", "Weverse Shop: PLAVE HYPERDRIVE, Racer Ver., set") + f", read on {day(PLAVE_DAY)}",
               s.ext(WEVERSE + "50/sales/67136", "Weverse Shop: LE SSERAFIM Made My Night, CD") + " and " + s.ext(WEVERSE + "50/sales/68333", "vinyl"),
               "The product pages of " + s.ext(s.facts["shops"]["OLIVE YOUNG Global"]["home"], "OLIVE YOUNG Global") + f", read on {day(PLAVE_DAY)}"], sky="check", last=PLAVE_DAY)


def sticks(s):
    s.at = "/guides/light-stick-checklist/"
    i, f = s.items, s.facts["items"]
    link = lambda id: s.a(f"/items/{id}/", E(s.full(i[id])))  # noqa: E731
    mine = [x for x in s.data["items"] if f[x["id"]]["kind"] == "Official light stick"]

    def lasts(x):
        """'2.5 hours in normal mode, up to 4 hours in others'를 표에 들어갈 만큼 줄인다."""
        text = dict(map(tuple, f[x["id"]]["facts"])).get("Runs for") or "Not given"
        hours = re.findall(r"\d+(?:\.\d+)?", text)
        return f"{hours[0]}\u2013{hours[-1]} hours" if len(hours) > 1 else text
    rows = "".join(
        f'<tr><th scope="row">{link(x["id"])}</th><td data-t="Price">{usd(x["price"])}</td><td data-t="Runs for">{E(lasts(x))}</td>'
        f'<td data-t="To Canada"><b>{door(s.data, [x], CANADA).total}</b></td><td data-t="To Australia"><b>{door(s.data, [x], AUSTRALIA).total}</b></td></tr>' for x in mine)
    send = [x["send"]["canada"] for x in mine]
    lands = [("aespa, first version", WEVERSE + "133/sales/36224", "Korea"), ("aespa, Ver.2", WEVERSE + "133/sales/44759", "China"),
             ("Red Velvet, first version", WEVERSE + "129/sales/36218", "Korea"),
             ("Red Velvet, Ver.2", WEVERSE + "129/sales/64446", "China"), ("RIIZE", WEVERSE + "151/sales/36225", "China")]
    where = "".join(f'<tr><th scope="row">{g}</th><td>{s.ext(u, land)}</td></tr>' for g, u, land in lands)
    stick = s.facts["together"]["stick"]
    apart = sum(i[k]["send"]["canada"] for k in stick["items"])
    body = f"""<h2 id="version">1. The version</h2>
<p>The number is part of the name: Ver.2, Ver.3, Ver.4. What you buy for one version may not fit another. The {s.a("/items/bts-light-stick-4-cradle/", "charging cradle for the BTS Ver.4")}, for example, works with Ver.4 only. So do {s.a("/items/bts-light-stick-4-part-bts/", "the small parts")} that change its look.</p>
<p>A renewal or an anniversary edition is a separate item again, with its own price. These are the light sticks on our list. The totals are for one on its own, with delivery and tax:</p>
<table class="stack sums-table"><thead><tr><th scope="col">Light stick</th><th scope="col">Price</th><th scope="col">Runs for</th><th scope="col">To Canada</th><th scope="col">To Australia</th></tr></thead><tbody>{rows}</tbody></table>
<h2 id="country">2. The country</h2>
<p>All of these were made in Korea. Many others were not, and they are just as official. It can change from one version to the next. This is what Weverse Shop gives for three groups of SM, which calls its light sticks fanlights:</p>
<table class="rates"><thead><tr><th scope="col">Official fanlight</th><th scope="col">Made in</th></tr></thead><tbody>{where}</tbody></table>
<p>Small parts can come from somewhere else as well. The {s.a("/items/bts-light-stick-4-keyring/", "BTS")} and {s.a("/items/illit-light-stick-keyring/", "ILLIT")} keyrings on our list were made in Korea, and their batteries in China.</p>
<h2 id="batteries">3. The batteries</h2>
<p>Most light sticks take three AAA batteries, and those are not in the box. The shops ask you to use new alkaline ones, not manganese ones. They also ask you to take them out when you put the light stick away, because old batteries can leak.</p>
<p>With new batteries they run for about 1.5 to 4 hours, depending on the light stick and the mode. When the batteries get weak, some colours stop working. The shops say that this is not a defect.</p>
<p>Keyrings use button batteries. Keep those away from small children. They are dangerous when swallowed, so if that may have happened, get medical help at once.</p>
<h2 id="concert">4. The concert</h2>
<p>In a concert hall the light sticks can be controlled by radio, so that they all change colour together. COKODIVE's pages say that this uses up the batteries fast, and advise new ones for each concert.</p>
<p>Before you buy a light stick for one concert, read the notice for that concert. Look for the versions that you can connect, and for how to do it.</p>
<h2 id="price">5. The price and the delivery</h2>
<p>The box is big, so delivery is not cheap. For the light sticks on our list, COKODIVE asked {usd(min(send))} to {usd(max(send))} to Canada. If you want the cradle too, put both in one parcel: for the BTS Ver.4 that saved {usd(apart - stick["canada"])}. {s.a("/guides/cost-to-your-door/#one-parcel", "See the difference")}</p>
<p>Look at the agency's own shop as well. It can be cheaper or more expensive. These are prices from {when(READ)}, before delivery and tax:</p>
<table class="stack"><thead><tr><th scope="col">Item</th><th scope="col">Weverse Shop</th><th scope="col">COKODIVE</th></tr></thead><tbody>
<tr><th scope="row">{link("tws-light-stick")}</th><td data-t="Weverse Shop">{s.ext(f["tws-light-stick"]["proof"], "US$35.05")}, sold from Korea</td><td data-t="COKODIVE">{usd(i["tws-light-stick"]["price"])}</td></tr>
<tr><th scope="row">{link("illit-light-stick-keyring")}</th><td data-t="Weverse Shop">{s.ext(f["illit-light-stick-keyring"]["proof"], "US$36.00")}, sold from the US</td><td data-t="COKODIVE">{usd(i["illit-light-stick-keyring"]["price"])}</td></tr>
</tbody></table>
<p>Weverse Shop shows only after you log in whether it sends an item to your address. So we could not compare the totals.</p>
<h2 id="preorder">Pre-orders</h2>
<p>Some light sticks are sold in rounds. \u201c4th pre-order\u201d means the fourth round. You pay now and the shop sends it later, so look for the date on the page. For the {link("katseye-light-stick")} the shop says that it sends them from 24 December 2026. For some goods it also says that you may not be able to cancel.</p>
<h2 id="real">Is it the real one?</h2>
<p>Compare it with the agency's page: what is in the box, the size and the name of the maker. Some pages also give the numbers under which the radio part is approved. For the {s.ext(f["tws-light-stick"]["proof"], "TWS light stick")}, Weverse Shop gives one each for Korea, Japan and the US. If the label on yours shows another number, ask the shop.</p>"""
    article(s, "light-stick-checklist",
            "A light stick costs about as much as two albums, and every group has its own. Look at these five things before you order.", body,
            [s.ext(f[x["id"]]["proof"], f"Weverse Shop: {E(s.full(x))}") for x in mine]
            + [s.ext(u, f"Weverse Shop: Official Fanlight, {g}") for g, u, _ in lands]
            + [s.ext(f["illit-light-stick-keyring"]["proof"], "Weverse Shop: ILLIT Official Light Stick Keyring"),
               "The carts and product pages of " + s.ext(s.facts["shops"]["COKODIVE"]["home"], "COKODIVE")])


# ───────────────────────── 12월 31일에 더한 글 셋

def smtown(s):
    """문을 닫은 SM의 해외 가게와, 지금 살 수 있는 곳"""
    s.at = "/guides/smtown-global-shop/"
    closed = next(o for o in s.sellers["official"] if o.get("closed"))
    store = next(o for o in s.sellers["official"] if o["name"] == closed["instead"])
    weverse = next(o for o in s.sellers["official"] if o["name"] == "Weverse Shop")
    clean = lambda names: {n.split("|")[0] for n in names}  # noqa: E731
    both = [n.split("|")[0] for n in weverse["artists"] if n.split("|")[0] in clean(store["artists"])]
    link = lambda id: s.a(f"/items/{id}/", E(s.full(s.items[id])))  # noqa: E731
    albums = [i["id"] for i in s.data["items"] if i["section"] == "albums" and i["maker"] in clean(store["artists"])]
    balms = [i for i in s.data["items"] if i["id"].startswith("fansignal-")]
    lights = "".join(f'<tr><th scope="row">{E(g)}</th><td>US${p:.2f}</td></tr>' for g, p in FANLIGHTS)
    body = f"""<h2 id="notice">What the shop says</h2>
<p>SMTOWN GLOBAL SHOP was an online shop of SM Entertainment with prices in US dollars. It sold albums, light sticks and goods of groups such as aespa, NCT, RIIZE and EXO. A notice on {s.ext(SM_GLOBAL, "its website")} now says:</p>
<ul class="ticks">
<li>It took its last orders on Friday 11 December 2026, at 5 p.m. Pacific Time.</li>
<li>It sent its last parcels on Tuesday 15 December 2026. Some of them may still be on their way.</li>
<li>If it cannot send something that you paid for, it tells you by email and pays you back the item, the tax and the delivery cost. That goes for pre-orders too.</li>
<li>It is still planning what comes next, and will say so on the same website.</li>
</ul>
<p>The notice does not name a new shop. So be careful with a website that says it is the new one.</p>
<h2 id="waiting">If you are still waiting for an order</h2>
<p>Look for an email from the shop first, in the spam folder too. If there is none, use the contact form on its website and give your order number. The shop says that the website stays open for this, also for returns and for tracking that does not move. {s.a("/guides/problem-with-an-order/#silence", "What to do if a shop does not answer")}</p>
<h2 id="now">Where to buy now</h2>
<table class="stack"><thead><tr><th scope="col">Shop</th><th scope="col">What it has</th><th scope="col">Delivery to Canada and Australia</th></tr></thead><tbody>
<tr><th scope="row">{s.ext(store["url"], E(store["name"]))}</th><td data-t="What it has">Albums, light sticks and goods. A company of SM Entertainment runs it</td><td data-t="Delivery">Yes, by express and at your cost. It expects 5 to 10 business days from the day you pay, or from the day the goods come in for albums and pre-orders. You see the delivery cost only after you log in, so we cannot give it here</td></tr>
<tr><th scope="row">{s.ext(weverse["url"], E(weverse["name"]))}</th><td data-t="What it has">{E(listing(both))}</td><td data-t="Delivery">It shows after you log in whether an item can go to your address</td></tr>
<tr><th scope="row">{s.ext("https://global.oliveyoung.com/", "OLIVE YOUNG Global")}</th><td data-t="What it has">Some albums. On our list are {listing(link(i) for i in albums)}. It also has lip balms of {len(balms)} SM groups, such as {link("fansignal-nct-dream")}</td><td data-t="Delivery">Yes. US$25, or nothing from US$60</td></tr>
</tbody></table>
<p>SMTOWN &amp;STORE does not send to Korea, Japan or mainland China. Its prices do not include customs duty. If you order something that is ready together with a pre-order, it sends both at once, when the last one has come in.</p>
<h2 id="fanlights">Official light sticks</h2>
<p>SM calls its light sticks fanlights. SMTOWN &amp;STORE had these on {when(TOLD)}. The prices are before delivery:</p>
<table class="rates"><thead><tr><th scope="col">Official fanlight</th><th scope="col">Price</th></tr></thead><tbody>{lights}</tbody></table>
<p>The closed shop still shows US$54.90 for the one of Red Velvet. But you cannot compare the two prices as they are, because delivery comes on top.</p>
<p>Some fanlights were made in Korea and others in China. {s.a("/guides/light-stick-checklist/#country", "Which ones")} You will not find these on our list. We list only goods made in Korea, from shops with a partner programme. That says nothing against the shop.</p>
<h2 id="check">Check that it is the right shop</h2>
<p>Type smtownandstore.com yourself, or start from SM's own website, smtown.com, which links to it. If someone sends you another address, paste it into our {s.a("/shops/", "shop check")}. It knows the shops of SM and of other agencies.</p>"""
    article(s, "smtown-global-shop",
            "The shop took its last orders on 11 December 2026. Here is what it says about open orders, and where you can still buy goods of SM artists.", body,
            [s.ext(SM_GLOBAL, "SMTOWN GLOBAL SHOP: notice on its website"),
             s.ext(SM_HELP, "SMTOWN &amp;STORE: help with delivery"), s.ext(SM_FANLIGHTS, "SMTOWN &amp;STORE: official fanlights"),
             s.ext(store["page"], "SM BRAND MARKETING: the page about its online store") + f", read on {day(store['checked'])}",
             s.ext(weverse["page"], "Weverse Company: the page about Weverse Shop") + f", read on {day(weverse['checked'])}"], sky="check", last=TOLD, read=TOLD)


def named(s):
    """예스스타일, 졸스, 스타일바나를 브랜드가 판매처로 적었는지"""
    s.at = "/guides/yesstyle-jolse-stylevana/"
    brands = [b["name"] for b in s.sellers["brands"]]
    words = COUNT[len(brands)]

    def rows(c, least):
        out = ""
        for name, by in s.brand_shops(c):
            has = [b["name"] for b, _ in by]
            rest = [b for b in brands if b not in has]
            if len(has) >= least and name not in ("Amazon", "Walmart", "TikTok"):
                out += (f'<tr><th scope="row">{E(name)}</th><td data-t="Named by">{E(listing(b for b in brands if b in has)) if rest else f"All {words}"}</td>'
                        f'<td data-t="Not named by">{E(listing(rest)) if rest else "none"}</td></tr>')
        return out

    def on(name):
        return {b["name"] for n, by in s.brand_shops(None) if n == name for b, _ in by}

    assert on("YesStyle") == on("Stylevana") == set(brands) and set(brands) - on("Jolse") == {"Beauty of Joseon"}, "짧은 답을 고치세요"
    table = lambda c, least: ('<table class="stack"><thead><tr><th scope="col">Shop</th><th scope="col">Named by</th><th scope="col">Not named by</th></tr></thead>'  # noqa: E731
                              f'<tbody>{rows(c, least)}</tbody></table>')
    mine = [i for i in s.data["items"] if i["maker"] in brands]
    body = f"""<h2 id="answer">The short answer</h2>
<p>{words.capitalize()} Korean skincare brands publish the shops that sell their products: {listing(brands)}. <b>YesStyle and Stylevana are on all {words} lists. Jolse is on {COUNT[len(on("Jolse"))]}.</b> So for these brands you do not have to rely on reviews. The brand itself names the shop.</p>
<p>A brand speaks only for its own products. For any other brand in the same shop, look for that brand's own list.</p>
<h2 id="table">Which brand names which shop</h2>
<p>We read the lists on {read_on(s.sellers["brands"])}. These shops send to many countries:</p>
{table(None, 4)}
<h3>In Canada</h3>
{table("canada", 3)}
<h3>In Australia</h3>
{table("australia", 3)}
<p>These are the shops that most of the brands name. {s.a("/shops/#skincare", "All shops on the lists, with their addresses")}</p>
<h2 id="means">What a list does not tell you</h2>
<ul class="ticks">
<li><b>A shop is missing.</b> That does not prove that anything is wrong with it. A list can be short or out of date. Ask the brand if you want to be sure.</li>
<li><b>Your country.</b> A shop does not send everything everywhere. On {when(READ)}, the pages of four SKIN1004 items at Jolse said that you cannot buy them in Australia. Look at {s.ext(JOLSE_SKIN, "the page of the item")} before you fill a cart.</li>
<li><b>The pack in your hand.</b> We have not tested any product. {s.a("/guides/korean-skincare-sellers/#arrives", "What to look at when the parcel arrives")}</li>
</ul>
<h2 id="address">Check the address</h2>
<p>A copy of a known shop can have nearly the same address. Paste the one you have into our {s.a("/shops/", "shop check")}. It compares it with the addresses on these lists, and tells you when it only looks similar.</p>
<h2 id="cost">Then compare the cost at your door</h2>
<p>Two shops on the same list can ask very different amounts, because each has its own prices and its own delivery cost. {s.a("/guides/cost-to-your-door/", "What a parcel from Korea costs")}</p>
<p>Our list has {len(mine)} items of these {words} brands. For each one you see where it was made and what it costs at your door in Canada and Australia. {s.a("/items/#beauty", "See the skincare")}</p>"""
    article(s, "yesstyle-jolse-stylevana",
            "Do not ask the shop, ask the brand. Some Korean brands name their sellers, and we put their lists side by side.", body,
            [s.ext(b["page"], f"{b['name']}: stores") + f", read on {day(b['checked'])}" for b in s.sellers["brands"]]
            + [s.ext(JOLSE_SKIN, "Jolse: page of a SKIN1004 cleansing oil") + f", read on {day(READ)}"], sky="picks", last=OWN_READ, read=OWN_READ)


def tour(s):
    """멜버른과 시드니의 BTS 공연: 이어지는 응원봉, 값, 주문할 날"""
    s.at = "/guides/bts-melbourne-sydney/"
    item = s.items["bts-light-stick-4"]
    link = s.a("/items/bts-light-stick-4/", E(s.full(item)))
    au = next(d for d in s.doors(item) if d.country.key == "australia")
    dates = "".join(f'<tr><th scope="row">{city}, {place}</th><td data-t="Concerts">{shows}</td><td data-t="Order by">{by}</td></tr>' for city, place, shows, by in TOUR)
    body = f"""<h2 id="version">Ver.4 is the one that connects</h2>
<p>At a BTS concert the light sticks are controlled by radio, so that they all change colour together. BIGHIT MUSIC, the agency of BTS, has said which ones can join in on this tour:</p>
<ul class="ticks">
<li>Up to the concerts in Las Vegas in May 2026: Ver.3, the Map of the Soul special edition and Ver.4.</li>
<li>Since the concert in Busan on 12 June 2026: only Ver.4.</li>
</ul>
<p>The notices for later cities, among them Bangkok, Singapore and Jakarta, say Ver.4 too. For Melbourne and Sydney we had not found a notice by {when(TOLD)}. Read it on Weverse when it comes out. It can say more, for example whether you have to link the light stick to your seat.</p>
<h2 id="when">The concerts, and when to order</h2>
<table class="stack"><thead><tr><th scope="col">Stadium</th><th scope="col">Concerts</th><th scope="col">Order by</th></tr></thead><tbody>{dates}</tbody></table>
<p>The last column is our own count for an order from Korea, and for the first concert in each city. {s.ext(COKO_SHIPPING, "COKODIVE")}, the shop on our list, says that it gets an order ready in 3 to 10 business days. Express delivery then takes 2 to 5 business days most of the time, and it can take 10 or more. We counted 20 business days, and left out Australia Day and the Lunar New Year holiday in Korea, from 6 to 9 February.</p>
<p>A parcel can still be late. If you order after these days, ask the shop first when it will send yours.</p>
<h2 id="cost">What it costs</h2>
<table class="stack"><thead><tr><th scope="col">Shop</th><th scope="col">Price</th><th scope="col">At your door in Australia</th></tr></thead><tbody>
<tr><th scope="row">{s.ext(item["url"], "COKODIVE")}</th><td data-t="Price">{usd(item["price"])}</td><td data-t="At your door in Australia"><b>{au.total}</b>, with delivery and tax</td></tr>
<tr><th scope="row">{s.ext(s.facts["items"]["bts-light-stick-4"]["proof"], "Weverse Shop")}</th><td data-t="Price">US$35.05</td><td data-t="At your door in Australia">You see only after you log in whether it can go to your address, and for how much</td></tr>
</tbody></table>
<p>Weverse Shop is the agency's own shop, so look there first. It sells at most two to one account. The page of {link} shows how we got to our total. On {when(TOLD)} COKODIVE had it ready to send, and called it the final batch.</p>
<p>Could you buy one at the stadium? {s.ext(TOUR_SALE, "At other stops of the tour")}, official goods and the light stick were on sale at the concert. We have not found anything about that for Melbourne or Sydney yet, so do not count on it.</p>
<h2 id="ready">Get it ready at home</h2>
<ul class="ticks">
<li>Buy three new alkaline AAA batteries. They are not in the box. Take a second set to the concert.</li>
<li>Switch it on, and try the colours. If some of them look wrong, the batteries may be weak.</li>
<li>Get the app \u201cBTS Official Light Stick Ver.4\u201d on your phone. The notices for other cities asked people to update the light stick with it before the show.</li>
<li>Read what {s.ext("https://www.marvelstadium.com.au/", "Marvel Stadium")} or {s.ext("https://www.accorstadium.com.au/", "Accor Stadium")} says about what you can bring.</li>
<li>Take the batteries out after the concert, because old ones can leak.</li>
</ul>
<p>COKODIVE writes that owning the light stick does not by itself mean that it will work with every show. That is why the notice for your own concert counts.</p>
<h2 id="other">Another group, another light stick</h2>
<p>Every group has its own light stick, and its own rules for a concert. {s.a("/guides/light-stick-checklist/", "Five things to look at before you buy one")}</p>"""
    article(s, "bts-melbourne-sydney",
            "On this tour only Ver.4 has connected to the show since June 2026. If you order it from Korea, order early in January. There is a long holiday in February.", body,
            [s.ext(BTS_NOTICE, "Weverse: notice of BIGHIT MUSIC on the light sticks for this tour") + ", from February 2026. The page did not open for us, so we read its text in a web search",
             s.ext(BTS_DATES, "The Music: the five concerts in Australia"), s.ext(ACCOR, "Accor Stadium: the concerts in Sydney"),
             s.ext(COKO_SHIPPING, "COKODIVE: shipping policy"), s.ext(COKO_PREPARE, "COKODIVE: getting the Ver.4 ready for a concert"),
             s.ext(item["url"], "COKODIVE: BTS Official Light Stick Ver.4"),
             s.ext(s.facts["items"]["bts-light-stick-4"]["proof"], "Weverse Shop: BTS Official Light Stick Ver.4"),
             s.ext(TOUR_SALE, "Weverse Shop: goods at the stops of the tour") + ", read in a web search"], sky="ask", last=TOLD, read=TOLD)


def label(s):
    s.at = "/guides/korean-skincare-label/"
    ko = lambda t: f'<span lang="ko">{t}</span>'  # noqa: E731
    f = s.facts["items"]
    dates = [("사용기한 2028.03.15", "Use by 15 March 2028"), ("2028.03.15 까지", "Until 15 March 2028"), ("2026.03.16 제조", "Made on 16 March 2026"),
             ("개봉 후 12개월", "12 months after you open it. The drawing of an open jar with \u201c12M\u201d means the same")]
    names = [("향료", "Fragrance"), ("라벤더오일", "Lavender oil"), ("리날룰", "Linalool"), ("리모넨", "Limonene"), ("시트로넬올", "Citronellol"), ("제라니올", "Geraniol"), ("시트랄", "Citral")]
    table = lambda rows, a, b: (f'<table class="rates words-table"><thead><tr><th scope="col">{a}</th><th scope="col">{b}</th></tr></thead><tbody>'  # noqa: E731
                                + "".join(f'<tr><th scope="row">{ko(k)}</th><td>{e}</td></tr>' for k, e in rows) + "</tbody></table>")
    body = f"""<h2 id="dates">The dates</h2>
<p>A Korean pack gives the date in one of two ways: the last day to use it, or the day it was made and how long it keeps once open. The order is year, month, day.</p>
{table(dates, "On the pack", "In English")}
<p>Many people read the wrong date. {ko("제조")} is the day it was made, not the last day to use it. {ko("까지")} means until. If a pack gives only the months after opening, it has to give the day it was made too.</p>
<p>A line of letters and numbers next to the date is most often the batch number, {ko("제조번호")}. Keep it if you write to the shop or the brand about a problem.</p>
<h2 id="ingredients">The ingredients</h2>
<p>Look for {ko("전성분")} or {ko("모든 성분")}, all ingredients. The list starts with the one that is used most. There is an exception: ingredients of 1% or less can come in any order, and so can fragrance and colours. So the end of a long list does not tell you much about amounts.</p>
<h2 id="fragrance">Fragrance, and \u201cunscented\u201d</h2>
<p>{ko("향료")} means fragrance. Some substances in fragrances are known to cause allergies. Korea keeps {s.ext(ALLERGENS, "a list of them", lang="ko")}, and the word {ko("향료")} alone is not enough for those. Above a very small amount, the pack has to give their names. These are some that you will meet:</p>
{table(names, "Korean", "English")}
<p>On our list, {s.a("/items/haruharu-hand-nail-cream/", "the haruharu wonder hand cream")} names fragrance and five of these. {s.a("/items/haruharu-facial-oil/", "Its facial oil")} has lavender oil. The brand sells its 10 Hyaluronic Cream in two versions, {s.ext(HYALURONIC, "one with lavender oil", lang="ko")} and one that is unscented. The names of the two are nearly the same, so read the whole name in the shop.</p>
<p>If something has made your skin react before, look for its name in the list before you order. A list without that name does not prove that there is none of it at all. If you are not sure, ask a doctor or a pharmacist. We cannot tell you what suits your skin.</p>
<h2 id="companies">Two companies</h2>
<p>{ko("화장품제조업자")} is the company that made it. {ko("화장품책임판매업자")} is the company that is responsible for selling it. If one company does both, the pack can say so in one line.</p>
<p>A maker that you have never heard of is normal, because many brands have their products made for them. For {s.a("/items/haruharu-cleansing-oil/", "the cleansing oil of haruharu wonder")}, for example, the maker is GDK Cosmetics.</p>
<h2 id="other">Three more words</h2>
<dl class="words">
<div><dt>{ko("용량")}</dt><dd>The amount inside, in ml or g. The weight of the pack is not part of it.</dd></div>
<div><dt>{ko("제조국")}</dt><dd>The country where it was made. {s.a("/guides/made-in-korea/", "More about this word")}</dd></div>
<div><dt>{ko("기능성화장품")}</dt><dd>Functional cosmetic. Korean law uses this name for certain kinds of products, such as sunscreen. It does not mean that a product is better than others. OLIVE YOUNG Global shows it as \u201cMFDS Evaluation of Functional Cosmetics\u201d, with \u201cN\u201d for no.</dd></div>
</dl>
<h2 id="english">No English on the pack?</h2>
<ul class="ticks">
<li>Look at the outer box before you throw it away. The date or the ingredients may be only there.</li>
<li>Take a photo of the label, and let a translation app on your phone read it.</li>
<li>Look the product up in a Korean shop. {s.ext(f["haruharu-hyaluronic-toner"]["proof"], "This page of Musinsa", lang="ko")} shows how long it keeps, the maker, the country and all ingredients in one table.</li>
</ul>
<p class="small">This page is about labels. It does not tell you whether a product is safe for you.</p>"""
    article(s, "korean-skincare-label",
            "The label tells you how long it keeps, what is in it and who made it. Here is how to find that when the pack is in Korean.", body,
            [s.ext(LABEL_RULE, "Enforcement Rule of the Cosmetics Act, annex 4: what a pack must say", lang="ko") + " (in Korean)",
             s.ext(ALLERGENS, "Ministry of Food and Drug Safety: rules on warnings and on allergens in cosmetics", lang="ko") + " (in Korean)",
             s.ext(f["haruharu-hyaluronic-toner"]["proof"], "Musinsa: haruharu wonder Hyaluronic Toner", lang="ko") + " (in Korean)",
             s.ext(HYALURONIC, "Musinsa: haruharu wonder 10 Hyaluronic Cream", lang="ko") + " (in Korean)",
             s.ext(f["haruharu-hand-nail-cream"]["proof"], "Musinsa: haruharu wonder Hand &amp; Nail Cream", lang="ko") + " (in Korean)",
             s.ext(f["skin1004-centella-ampoule"]["proof"], "OLIVE YOUNG Global: SKIN1004 Madagascar Centella Ampoule")], sky="home")


def trouble(s):
    s.at = "/guides/problem-with-an-order/"
    body = f"""<h2 id="film">Film it while you open it</h2>
<p>{s.ext(COKO_REFUND, "COKODIVE")} asks for a video of you opening the parcel. Without one it may not look into your claim. A video helps with any other shop too. Show the label on the closed parcel first, and then each item as you take it out.</p>
<h2 id="rules">What the shops say</h2>
<p>These are the {COUNT[len(s.facts["shops"])]} shops on our list, as we read their pages on {when(READ)}, and the last two on {when(OWN_READ)}:</p>
<table class="stack"><thead><tr><th scope="col">Shop</th><th scope="col">Damaged, wrong or missing</th><th scope="col">What it wants from you</th><th scope="col">You changed your mind</th></tr></thead><tbody>
<tr><th scope="row">{s.ext(COKO_REFUND, "COKODIVE")}</th><td data-t="Damaged, wrong or missing">Tell it within 10 days of delivery</td><td data-t="What it wants from you">An email with the order number, the items and the reason, and the video</td><td data-t="You changed your mind">Tell it within 10 days. The cost of the way back comes off your refund, and the first delivery cost is lost</td></tr>
<tr><th scope="row">{s.ext(OLIVE_REFUND, "OLIVE YOUNG Global")}</th><td data-t="Damaged, wrong or missing">Tell it as soon as you can, and within 30 days</td><td data-t="What it wants from you">A 1:1 inquiry on its website, with the order number and photos. If the item is a wrong one, a photo of the label on the parcel too</td><td data-t="You changed your mind">No returns and no exchanges</td></tr>
<tr><th scope="row">{s.ext(JOLSE_REFUND, "Jolse")}</th><td data-t="Damaged, wrong or missing">Tell it within 7 days of delivery</td><td data-t="What it wants from you">An email or a 1:1 inquiry with the order number, photos of everything that came, a photo or video of the damage, and the label on the parcel</td><td data-t="You changed your mind">No returns. That is also the rule if you ordered the wrong item</td></tr>
<tr><th scope="row">{s.ext(WCONCEPT_RETURN, "W Concept")}</th><td data-t="Damaged, wrong or missing">Tell it within 30 days of delivery</td><td data-t="What it wants from you">A return request on its website. For a missing parcel, an email within 7 days of the delivery date</td><td data-t="You changed your mind">Ask within 7 days, with the clothes unworn and in their packaging. The return costs CA$15 or A$15, or twice that if delivery was free. No returns of items under US$50, of final sale items, or of items reduced by half or more</td></tr>
<tr><th scope="row">{s.ext(BOJ_REFUND, "Beauty of Joseon")}</th><td data-t="Damaged, wrong or missing">Tell it within 14 days of delivery. It pays for a lost parcel only if the courier admits a mistake</td><td data-t="What it wants from you">A message to its customer service with clear photos</td><td data-t="You changed your mind">Ask within 14 days, and only for things that you have not opened. You pay for the way back, and the first delivery cost and the taxes are lost</td></tr>
<tr><th scope="row">{s.ext(SUSUMU_REFUND, "SUSUMU")}</th><td data-t="Damaged, wrong or missing">Its page gives no rule for this. Write as soon as you can</td><td data-t="What it wants from you">An email that says which item it is. Wait for a return number before you send anything back</td><td data-t="You changed your mind">Only unworn and unwashed, with the tags on. The cost of the way back comes off your refund. Its {s.ext(SUSUMU_ITEM, "item pages")} say that sale items cannot be returned</td></tr>
</tbody></table>
<p>If COKODIVE finds that you are right, you get a new one or your money back. OLIVE YOUNG Global pays for the return if it accepts your request. Jolse pays you back once the item is in Korea again, and it does not take back anything that has been opened. The money goes back the way you paid. Depending on the shop, that can take up to 15 business days.</p>
<p>Have you changed your mind about something cheap? COKODIVE does not take back an item that costs less than half of the return fee.</p>
<h2 id="cancel">If you want to cancel</h2>
<p>Write at once. COKODIVE pays back the full amount as long as it has not packed or sent the order. After that, the rules for returns apply. {s.ext(JOLSE_CANCEL, "Jolse")} sends most orders after about one business day, so there it can soon be too late. If one of your items is sold out, Jolse pays back that item and sends the rest.</p>
<p>At W Concept you can cancel until the brand has sent the item. W Concept can cancel too, if the brand finds that the item is sold out.</p>
<h2 id="late">If it is late</h2>
<ul class="ticks">
<li><b>Look at the tracking first.</b> Go to the courier's website yourself and type in the number. Do not follow a link in a text message about a parcel, because many of those are scams.</li>
<li><b>Look at how long it should take.</b> OLIVE YOUNG Global expects 8 to 11 days to Canada and 7 to 9 days to Australia. {s.ext(JOLSE_HELP, "Jolse")} says 7 to 50 business days for standard delivery, not counting customs. W Concept expects 4 to 12 business days. Beauty of Joseon expects 3 to 10 business days to Canada and 2 to 7 to Australia, and SUSUMU says 10 to 14 days.</li>
<li><b>Was it a pre-order?</b> Then count from the day that the shop gives for sending it, not from the day you paid.</li>
<li><b>Is there tax to pay?</b> A parcel can wait until you have paid it. {s.a("/guides/cost-to-your-door/#canada", "Tax in Canada")}</li>
</ul>
<p>Do not leave it too long. If nobody pays the tax or takes the parcel, it can go back to Korea or be destroyed. COKODIVE asks you for the cost of the return, and pays nothing back for a parcel that customs has destroyed. COKODIVE, OLIVE YOUNG Global and Beauty of Joseon do not pay you back if the address was wrong. {s.ext(JOLSE_CUSTOMS, "Jolse")} keeps the cost of sending the parcel both ways, even if delivery was free for you. That can be all you paid.</p>
<h2 id="write">What to write</h2>
<p>Keep it short. Give the order number, say what is wrong, add your proof and say what you want. For example:</p>
<blockquote><p>Order 12345 arrived on 3 January. One of the two albums has a broken cover. I add a video of the opening and two photos. Please send a new one, or pay me back for that album. Thank you.</p></blockquote>
<h2 id="silence">If the shop does not answer</h2>
<p><b>Ask the company that you paid with.</b> The ACCC, the consumer authority in Australia, says that a card company may be able to undo a payment if you paid by credit card and the goods did not come. There can be a time limit. It says that PayPal can also pay you back in some cases. In Canada, ask your card company how it handles this.</p>
<p><b>In Australia:</b> a shop abroad that sells straight to people in Australia has to follow the Australian Consumer Law. The ACCC adds that it can be difficult in practice to get your money back from such a shop. The law does not cover you if you have the goods sent to an address abroad first and forwarded from there.</p>
<p><b>In Canada:</b> the consumer office of your province or territory can tell you what your rights are.</p>
<h2 id="next">Before you order</h2>
<ul class="ticks">
<li>Write your address in full, with the postcode, and check it twice.</li>
<li>Look for words such as \u201cnon-refundable\u201d on the page. COKODIVE does not take back goods from special promotions, and W Concept marks some clothes as \u201cNon-returnable\u201d.</li>
<li>Keep the order confirmation and the box until you know that all is well.</li>
</ul>
<p>We do not see your order and cannot step in for you. But if one of these shops did not keep to its own rules, {s.a("/about/#contact", "tell us")}. That matters for our list.</p>
<p class="small">This is general information, not legal advice. The shop's own page counts.</p>"""
    article(s, "problem-with-an-order",
            "Every shop has its own rules, and one of them wants proof that you can make only once. Read this before you open the parcel.", body,
            [s.ext(COKO_REFUND, "COKODIVE: refund policy"), s.ext(OLIVE_REFUND, "OLIVE YOUNG Global: returns and exchanges"),
             s.ext(JOLSE_REFUND, "Jolse: returns"), s.ext(JOLSE_CANCEL, "Jolse: cancelling"), s.ext(JOLSE_CUSTOMS, "Jolse: customs and shipping"), s.ext(JOLSE_HELP, "Jolse: help"),
             s.ext(WCONCEPT_RETURN, "W Concept: returns and exchanges"), s.ext(WCONCEPT_ORDER, "W Concept: orders and shipping"),
             s.ext(BOJ_REFUND, "Beauty of Joseon: refund policy") + f", read on {day(OWN_READ)}", s.ext(SUSUMU_REFUND, "SUSUMU: refund policy") + f", read on {day(OWN_READ)}",
             s.ext(ACCC, "Australian Competition and Consumer Commission: buying online")], sky="picks", last=OWN_READ)


# ───────────────────────── 확인하는 방법과 수입

def how(s):
    s.at = "/how-we-check/"
    d = door(s.data, [s.items["bts-arirang-living-legend"]], CANADA)
    a = door(s.data, [s.items["bts-arirang-living-legend"]], AUSTRALIA)
    fx = s.data["door"]["rates"]
    where = {}
    for i in s.data["items"]:
        where.setdefault(i["checkedAt"], []).append(i)
    about = {"Weverse Shop": "HYBE's own shop, which also sells the official goods of some other agencies", "SMTOWN &STORE": "SM's own shop for its artists", "OLIVE YOUNG Korea": "the Korean shop of a chain of health and beauty stores",
             "Musinsa": "a large Korean online shop", "OLIVE YOUNG Global": "the overseas shop of OLIVE YOUNG. It gives the country on the page of each item",
             "Jolse": "a Korean online shop that the brands name as a seller",
             "COKODIVE": "a K-pop shop in Korea. We read the country there only for the Korean gifts that it sells",
             "W Concept": "a Korean online shop for clothes. We read the country on the page of each item",
             "Boniik": "a beauty shop in Australia. Beauty of Joseon names it as an authorised retailer",
             "SUSUMU": "the brand's own shop. It gives the country on the page of each item"}
    rows = "".join(f'<tr><th scope="row">{E(n)}</th><td data-t="What it is">{about[n][0].upper() + about[n][1:]}</td><td data-t="Items">{len(v)}</td></tr>'
                   for n, v in sorted(where.items(), key=lambda x: -len(x[1])))
    body = f"""<section id="list">
<h2>What goes on the list</h2>
<ul class="ticks">
<li><b>Skincare, Korean gifts and clothes</b> only if they were made in Korea.</li>
<li><b>K-pop goods</b> only if they are official. They can come from another country, and then we name that country.</li>
<li><b>No resold goods,</b> no private sellers and no unofficial goods.</li>
<li><b>No sunscreen,</b> because Canada and Australia have {s.a("/guides/korean-skincare-sellers/#sunscreen", "stricter rules for it")}.</li>
<li><b>No K-pop item that costs more than twice</b> what the agency's own shop or Weverse Shop asks, when we can see a price there.</li>
<li><b>Only shops that have a partner programme,</b> because that is how we hope to earn later. A shop without one is not on the list, even if it is cheaper. {s.a("/how-we-check/#earn", "How we earn")}</li>
</ul>
</section>
<section id="made">
<h2>Where we look up the country</h2>
<p>We read it on the product page of an official shop or a large Korean shop. For Korean gifts, clothes and some of the K-pop goods, we read it on the page of the shop that sells them. We write down the shop and the day. We do not open or test the goods.</p>
<table class="stack"><thead><tr><th scope="col">Shop</th><th scope="col">What it is</th><th scope="col">Items we checked there</th></tr></thead><tbody>{rows}</tbody></table>
</section>
<section id="official">
<h2>What we mean by official</h2>
<p>We link to a shop only if it is one of these:</p>
<ol>
<li>The brand's own shop. Beauty of Joseon and SUSUMU are the two on our list today. {s.a("/direct/", "Straight from the brand")}</li>
<li>OLIVE YOUNG Global, the overseas shop of a Korean chain of beauty stores. It sells K-pop albums too, and its album pages carry the mark of Hanteo Chart, a Korean music chart that counts album sales.</li>
<li>A shop that a brand names as a seller on its own website. We link to it only for that brand's products, and we take the link away if the brand takes the shop off its list.</li>
<li>For K-pop goods, a store on Hanteo Chart's list of certified stores. We then check the item against the agency's own shop or Weverse Shop.</li>
<li>For Korean gifts, the same K-pop store. These goods have no agency, and we have not asked their makers which shops they supply. So we do not call them official. We tell you what the shop's page says about the maker and the country.</li>
<li>For the other clothes, W Concept, a Korean fashion shop. Its page about orders says that each brand sends the item to W Concept first. We have not asked the brands, so we do not call it official either.</li>
</ol>
<p>Today the {len(s.data["items"])} items lead to {len(s.facts["shops"])} shops: {listing(s.facts["shops"])}. This does not promise that every item in a shop is genuine.</p>
</section>
<section id="totals">
<h2>How we work out the total</h2>
<ol>
<li>We take the shop's price in US dollars. {listing(k for k, x in s.data["door"]["shops"].items() if "local" in x)} have a price in the money of your country, and then we take that one.</li>
<li>We add the delivery cost. We put the item, or one that weighs about the same, in the shop's cart with an address in Canada and one in Australia, and take the cheapest offer. For Jolse we use the {s.ext(s.facts["shops"]["Jolse"]["fees"], "delivery table")} on its website, and for W Concept the cost on the page of the item.</li>
<li>We add the tax. In Canada it is {d.percent} of the price, depending on the province. In Australia it is {a.percent} of the price with delivery.</li>
<li>If tax is already in the shop's price, as it is at SUSUMU for Australia, we add nothing.</li>
<li>If we cannot tell whether tax will be charged, or how much, we show the lowest and the highest total. We round the first down and the second up.</li>
</ol>
<p>For {E(s.full(s.items["bts-arirang-living-legend"]))} that gives {usd(d.goods)} + {usd(d.delivery)} + {d.tax_text} = <b>{d.total}</b> to Canada. To Australia it is {usd(a.goods)} + {usd(a.delivery)} + {a.tax_text} = <b>{a.total}</b>.</p>
<p>Handling fees of the post or a courier are not in the total. Amounts in Canadian and Australian dollars use the daily rates of the {E(fx["from"])}, last taken from {when(fx["day"])}.</p>
<p>The totals are estimates for one item on its own. They are for Canada and Australia. We plan to add the UK later. The United States is not planned yet, because its duties work in another way.</p>
</section>
<section id="order">
<h2>The order of the list</h2>
<p>Items are grouped by type and keep the order in which we added them. The price does not decide the order, and nobody can pay to change it. The list does not cover every shop, so a lower price may exist somewhere else.</p>
</section>
<section id="again">
<h2>How often we look again</h2>
<p>Every page shows the day we last looked. We aim to look at prices, delivery costs and exchange rates again every week. The oldest price on our list is from {when(s.oldest)}.</p>
</section>
<section id="earn">
<h2>How we earn</h2>
<p><b>Today we earn nothing.</b> This website and the app have no ads. No link here pays us, and no shop, brand or agency pays us.</p>
<p>We plan to join the partner programmes, also called affiliate programmes, of the shops that we link to. Such a programme pays us a share when someone follows our link and buys something. You pay the same price. We have not joined any of them yet.</p>
<p><b>This plan already changes what you see here.</b> Our items lead only to shops that have such a programme. A shop without one is missing from the list, even if it is cheaper. That can be an agency's own shop. You find those on the {s.a("/shops/", "Official shops")} page, and no link there pays us.</p>
<p>When a programme accepts us:</p>
<ul class="ticks">
<li>Each paid link will say \u201cAd\u201d next to it, where you can see it before you follow it.</li>
<li>This page will name the shops that pay us.</li>
<li>The size of the share will not change what we write about an item, or the order of the list.</li>
</ul>
</section>
<section id="wrong">
<h2>If something is wrong</h2>
<p>Write to {s.mail()} and say what is wrong and on which page. We look into it and correct or remove it. If you own a brand, a name or other rights, use the same address.</p>
</section>
<section id="who">
<h2>Who does the work</h2>
<p>{MAKER}, one developer in South Korea, runs All K in One. An AI assistant, Claude, helps with looking things up, writing, drawing and building the website. What goes public is {MAKER}'s decision.</p>
</section>"""
    s.write("/how-we-check/", "How we check, and how we earn",
            "Where we look up the country and the seller, how we work out the total to your door, and how this website earns money.",
            body, head=s.head("How we check, and how we earn", "What goes on the list, where we look things up, and who pays us. The short answer to the last one is nobody, for now."),
            sky="picks", art=s.img("magpie", 200, 180, "art perch", "A magpie on a persimmon branch", lazy=False), kind="text")


def about(s):
    s.at = "/about/"
    n = len(s.data["items"])
    body = f"""<section>
<h2>What this is</h2>
<p>All K in One helps people outside Korea buy Korean goods. It answers three questions about an item: where was it made, is the seller official, and what does it cost at your door? There are {n} items on the list, and it grows slowly because every item is checked by hand.</p>
<p>It is a website and an Android app with the same list. The app is in private testing. It will open first in Canada and Australia.</p>
<p>We are not a shop. We do not take orders or payments, and we never see your order. If you have a question about an order, please ask the shop.</p>
</section>
<section>
<h2>Who runs it</h2>
<p>{MAKER}, one developer in South Korea. An AI assistant, Claude, helps with research, writing, drawing and code.</p>
</section>
<section id="contact">
<h2>Contact</h2>
<p>Write to {s.mail()}, in English or Korean. You can use this address for corrections, ideas for new items, questions about rights and anything else.</p>
</section>
<section id="shops">
<h2>For shops, brands and affiliate programmes</h2>
<p>We would like to link to more official sellers, and to work with their affiliate programmes. This is how we work:</p>
<ul class="ticks">
<li><b>Readers:</b> adults in Canada and Australia who look for K-pop goods and for skincare, clothes and gifts from Korea. The UK comes later.</li>
<li><b>Where links go:</b> on the page of an item, on the list of official shops and later in the app. A paid link is marked \u201cAd\u201d.</li>
<li><b>What we write:</b> facts that we have checked, with the source and the day. We do not write reviews of goods that we have not tried, and we make no claims about what a product does for your skin.</li>
<li><b>Pictures:</b> our own drawings. We use a shop's photos only if the shop allows it.</li>
<li><b>What we do not do:</b> coupon codes, cashback, ads on search engines, email lists, pop-ups, or links that open by themselves.</li>
</ul>
<p>Please write to {s.mail()}. We are glad to change how we show your name or your shop.</p>
</section>
<section id="credits">
<h2>Drawings and typeface</h2>
<p>The drawings are our own, made with the help of an AI assistant. They show the kind of item, not the real one. The typeface is Gothic A1 by HanYang I&amp;C, under the {s.a("/assets/fonts/OFL.txt", "SIL Open Font License")}.</p>
</section>"""
    s.write("/about/", "About and contact",
            f"All K in One is made by {MAKER}, one developer in South Korea. What it does, how to reach us, and how we work with shops and affiliate programmes.",
            body, head=s.head("About All K in One", "A short, checked list of Korean goods, for people who live somewhere else."),
            sky="picks", art=s.img("jar", 350, 176, "art jar", "A white moon jar on a low wooden table", lazy=False), kind="text")


# ───────────────────────── 개인정보와 이용 안내

def privacy(s):
    s.at = "/privacy/"
    body = f"""<p>This page is about the website of All K in One, made by {MAKER}, an individual developer in South Korea (\u201cwe\u201d). The Android app has {s.ext(APP_PRIVACY, "its own privacy policy")}. Questions: {s.mail()}</p>
<h2>In short</h2>
<p>This website has no accounts, no ads, no cookies, no analytics and no tracking. Only two things reach anyone: your visit reaches the company that hosts the website, and an email reaches us if you write one.</p>
<h2>What stays in your browser</h2>
<p>The addresses and names that you type into the shop check. The page compares them with a list on your own device. It does not send them to anyone, does not store them and does not open the address.</p>
<h2>What leaves your browser</h2>
<ul class="ticks">
<li><b>Your visit.</b> Cloudflare (Cloudflare, Inc., United States) hosts this website. To send you a page and to keep the website safe, it handles your IP address and basic details of the request, such as the page and the type of browser. We can see totals, such as the number of requests. They do not tell us who you are. See {s.ext(CLOUDFLARE, "Cloudflare's privacy policy")}.</li>
<li><b>Links to other websites.</b> When you open a shop or another website, that website's own privacy policy applies. We add nothing about you to the address.</li>
<li><b>Email.</b> If you write to us, we receive your email address and what you write, through Gmail (Google). We use them only to answer you and to look into what you ask for. An AI assistant (Claude, made by Anthropic in the United States) may help us read and answer email. Your email is kept in South Korea and in the countries where these two companies work, such as the United States. We keep it only as long as we need to answer you, and delete it sooner if you ask. We do not sell it, and we give it to no one else unless a law requires us to.</li>
</ul>
<h2>If we start to use paid links</h2>
<p>No link on this website is an affiliate link today. When that changes, the shop or its affiliate network can set a cookie after you follow a paid link, so that it knows where the visit came from. We will say so here first, and mark each paid link \u201cAd\u201d.</p>
<h2>Your choices</h2>
<p>You can ask us by email for a copy of what we hold about you, or ask us to correct or delete it. You can also tell us to stop using it, and we will.</p>
<h2>If you have a complaint</h2>
<p>Write to {s.mail()} with \u201cPrivacy\u201d in the subject. We confirm that we have your complaint within 30 days, look into it, keep you informed and tell you the outcome. You can also go to the authority in your country:</p>
<ul class="ticks">
<li><b>Canada:</b> the {s.ext("https://www.priv.gc.ca", "Office of the Privacy Commissioner of Canada")}. In Quebec, it is the {s.ext("https://www.cai.gouv.qc.ca", "Commission d'accès à l'information")}. {MAKER} is the person in charge of personal information. Your email is kept outside Canada, so the law of the places where it is kept applies to it, and the authorities there may be able to see it.</li>
<li><b>Australia:</b> the {s.ext("https://www.oaic.gov.au", "Office of the Australian Information Commissioner")}. Your email is kept outside Australia, in the countries named above.</li>
<li><b>South Korea:</b> the {s.ext("https://privacy.kisa.or.kr", "Personal Information Infringement Report Center", lang="ko")}, phone 118.</li>
<li><b>Other countries:</b> the data protection authority where you live.</li>
</ul>
<h2>Age</h2>
<p>This website is for people aged 18 and over.</p>
<h2>Changes</h2>
<p>If this policy changes, we will update this page and the date above.</p>
<section lang="ko" class="korean"><h2>한국어 요약</h2>
<p>이 홈페이지에는 계정, 광고, 쿠키, 분석 도구가 없습니다. 가게 확인 칸에 쓴 글은 브라우저 안에서만 견주고 어디로도 보내지 않습니다. 홈페이지를 맡아 보내 주는 Cloudflare(미국)는 IP 주소와 요청의 기본 정보를 다룹니다. 메일로 문의하시면 답장하는 데만 쓰고, 답장에 필요한 동안만 둡니다. 메일을 읽고 답하는 데 AI 비서(미국 Anthropic의 Claude)의 도움을 받을 수 있습니다. 지워 달라고 하시면 지웁니다. 개인정보 담당은 {MAKER}이고, 문의는 {MAIL}으로 받습니다. 만 18세 이상을 위한 홈페이지입니다.</p></section>"""
    s.write("/privacy/", "Privacy", "This website has no accounts, no ads, no cookies and no tracking. What stays in your browser, what our host sees, and how we handle email.",
            body, head=s.head("Privacy on this website", more=f'<p class="small">Last updated: {when(UPDATED)}</p>'), sky="home", kind="text")


def terms(s):
    s.at = "/terms/"
    body = f"""<p>All K in One is a free website made by {MAKER}, an individual developer in South Korea (\u201cwe\u201d). This page says what the website does, what it does not do and what you can expect from us. If you use it, these terms apply. Questions: {s.mail()}</p>
<h2>In short</h2>
<ul class="ticks">
<li>We help you find goods. We do not sell them.</li>
<li>We show what we checked, where and when. We have not seen or tested the goods.</li>
<li>Nobody pays us to list an item or to move it up.</li>
<li>Nothing here takes away the rights that the law of your country gives you.</li>
</ul>
<h2>We are not the seller</h2>
<p>When you follow a link to a shop, your order is between you and that shop, and its terms apply. The shop handles payment, delivery, returns and refunds. We do not see your order, so please ask the shop about it first.</p>
<h2>Using the website</h2>
<p>The website is for your own use. You can link to any page and quote short parts with a link. Please do not use it to break the law, do not try to harm it, and do not copy our list for another service without asking us.</p>
<h2>Prices, delivery and tax</h2>
<p>A price is the one that we saw on the day shown. The total to your door is our estimate for one item on its own. The shop, the courier or customs can charge a different amount. Look at the shop's final price before you pay. {s.a("/how-we-check/#totals", "How we work out the total")}</p>
<h2>What \u201cofficial\u201d means here</h2>
<p>We say who names a shop, on which page and when we read it. This does not promise that every item in the shop is genuine. If a shop is not on our lists, it only means that we cannot confirm it. {s.a("/how-we-check/#official", "What we mean by official")}</p>
<h2>How we earn</h2>
<p>We earn nothing today. We list only shops that have a partner programme, because it can pay us a share later. If we start to use paid links, we will mark each one \u201cAd\u201d. {s.a("/how-we-check/#earn", "How we earn")}</p>
<h2>If something is wrong</h2>
<p>Write to {s.mail()}. We look into it and correct or remove what is wrong. You can also ask us to add an item, but we cannot promise to add everything. If you send us an idea, we can use it without paying you.</p>
<p>If you own a brand, a name or other rights and want something changed or removed, write to the same address. Say who you are, what it is and where you saw it.</p>
<h2>Names and pictures</h2>
<p>The names of groups, agencies, brands and shops belong to their owners. We use them only to say which item or shop is meant. We are not connected with their owners. The drawings are our own, not photos of the items.</p>
<h2>Not advice</h2>
<p>This website does not give medical, skin, tax or legal advice. Read the label or the manual before you use a product. If you are not sure about your skin or your health, ask a doctor or a pharmacist.</p>
<h2>What we are responsible for</h2>
<p>The website is free. We take care, but we cannot promise that it always works or has no mistakes. As far as the law allows, we are not responsible for what a shop does, or for a price, a delivery cost or a tax that changed after the day shown. We are also not responsible for a loss that neither you nor we could have expected when you used the website.</p>
<p>We stay responsible wherever the law says so, for example for death or injury caused by our negligence, and for fraud.</p>
<h2>Your country</h2>
<ul class="ticks">
<li><b>Canada:</b> you keep your rights under the consumer protection law of your province or territory. The website is in English only for now.</li>
<li><b>Australia:</b> nothing here excludes or limits a right that the Australian Consumer Law gives you.</li>
<li><b>Other countries:</b> you keep the consumer rights that the law of your country gives you.</li>
</ul>
<h2>Law and disputes</h2>
<p>Please write to us first, so that we can try to put it right. These terms follow the law of South Korea. If you are a consumer, you also keep the protection of the law where you live that no contract can take away, and you can go to the courts there. If a part of these terms is not valid where you live, the rest still applies.</p>
<h2>Age</h2>
<p>This website is for people aged 18 and over.</p>
<h2>Changes</h2>
<p>We can change the website or its list, or stop offering it. If these terms change, we will update this page and the date above. A change applies only from that date.</p>"""
    s.write("/terms/", "Terms of use", "What this website does, what it does not do, and what you can expect from us.",
            body, head=s.head("Terms of use", more=f'<p class="small">Last updated: {when(UPDATED)}</p>'), sky="home", kind="text")


def lost(s):
    s.at = "/404.html"
    body = f"""<div class="wrap"><section><p>The address may be old, or it has a typing mistake. These pages may help:</p>
<ul><li>{s.a("/items/", "All items")}</li><li>{s.a("/shops/", "Official shops")}</li><li>{s.a("/guides/", "Guides")}</li></ul></section></div>"""
    s.write("/404.html", "Page not found", "This page does not exist.", body, head=s.head("There is no page here"),
            sky="picks", art=s.img("magpie", 200, 180, "art perch", "A magpie on a persimmon branch", lazy=False), index=False)
