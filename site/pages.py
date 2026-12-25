"""홈페이지의 글. 숫자와 날짜는 되도록 자료에서 가져온다.

글을 고칠 때: 우리가 확인한 것만 적고, 확인한 곳과 날짜를 함께 적는다. '정품 보증', '가장 싼' 같은 말은 쓰지 않는다.
"""
from build import APP_PRIVACY, E, MAIL, MAKER, SECTIONS, UPDATED, day, listing, when
from door import AUSTRALIA, CANADA, COUNTRIES, door, usd

CBSA = "https://www.cbsa-asfc.gc.ca/import/postal-postale/dtytx-drttx-eng.html"
CBSA_ORIGIN = "https://www.cbsa-asfc.gc.ca/publications/dm-md/d11/d11-4-13-eng.html"
CBSA_KOREA = "https://cbsa-asfc.gc.ca/publications/cn-ad/cn14-030-eng.html"
CANADA_POST = "https://www.canadapost-postescanada.ca/cpc/en/support/articles/customs-requirements/customs-duty-taxes-and-exemptions.page"
CRA = "https://www.canada.ca/en/revenue-agency/services/tax/businesses/topics/gst-hst-businesses/charge-collect-which-rate/calculator.html"
ABF = "https://www.abf.gov.au/buying-online/buying-online"
ATO = "https://www.ato.gov.au/businesses-and-organisations/international-tax-for-business/gst-for-non-resident-businesses/gst-on-low-value-imported-goods"
ATO_WHO = "https://www.ato.gov.au/businesses-and-organisations/international-tax-for-business/gst-for-non-resident-businesses/how-australian-gst-works"
HANTEO = "https://www.hanteochart.com/en/family/search"
KFTC = "https://www.law.go.kr/행정규칙/전자상거래등에서의상품등의정보제공에관한고시"
LABEL_RULE = "https://www.law.go.kr/flDownload.do?flSeq=56172525"
FLARE_U = "https://www.kpopalbums.com/products/flare-u-official-light-stick"
TGA = "https://www.tga.gov.au/products/medicines/sunscreens/sunscreen-regulation-australia"
HEALTH_CANADA = "https://www.canada.ca/en/health-canada/services/sun-safety/sunscreens.html"
CLOUDFLARE = "https://www.cloudflare.com/privacypolicy/"

READ = "2026-12-25"  # 아래의 정부 안내와 누리집을 읽은 날

GUIDES = [
    ("cost-to-your-door", "What a parcel from Korea costs in Canada and Australia",
     "Delivery, tax and fees, with real prices.", "stick"),
    ("official-kpop-shops", "How to tell whether a K-pop shop is official",
     "Start from the agency's own website, then check the item.", "disc"),
    ("made-in-korea", "How to find out where an item was made",
     "The Korean words to look for on a shop page and on the pack.", "house"),
    ("korean-skincare-sellers", "How to check a seller of Korean skincare",
     "Use the list that the brand itself publishes.", "bride"),
]


def write_all(s):
    home(s)
    items(s)
    for i in s.data["items"]:
        s.at = f"/items/{i['id']}/"
        s.item_page(i)
    shops(s)
    guides(s)
    cost(s)
    kpop(s)
    made(s)
    skincare(s)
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
    show = [s.items["bts-arirang-living-legend"], s.items["haruharu-barrier-essence"]]
    most = max(d.high for i in show for d in s.doors(i))
    shelves = ""
    for key, (short, face, name) in SECTIONS.items():
        mine = [i for i in s.data["items"] if i["section"] == key]
        picks = {"albums": 3, "sticks": 3, "beauty": 3}[key]
        row = {"beauty": ["haruharu-barrier-essence", "laneige-lip-sleeping-mask", "haruharu-cleansing-oil"],
               "sticks": ["seventeen-light-stick-3", "bts-light-stick-4", "enhypen-light-stick-2"]}.get(key)
        row = [s.items[i] for i in row if i in s.items] if row else mine[:picks]
        pictures = "".join(s.img("goods/" + i["id"], 120, 120, "goods") for i in row)
        some = "".join(f'<li>{s.a("/items/" + i["id"] + "/", E(s.full(i)))}</li>' for i in mine[:4])
        shelves += (f'<section class="shelf"><span class="plate {key} wide">{pictures}</span><h3>{name}</h3><ul>{some}</ul>'
                    f'<p>{s.a("/items/#" + key, f"All {len(mine)} items" if len(mine) > 4 else "Prices and totals", "more")}</p></section>')
    head = f"""<div class="hero wrap">
<h1>Korean goods, checked one\u00a0by\u00a0one</h1>
<p class="lead">K-pop albums, light sticks and skincare made in Korea. For each item we look up where it was made and who sells it. Then we add delivery and tax, so you see the full price before you open the shop.</p>
<p class="acts">{s.a("/items/", f"See all {n} items", "button")} {s.a("/shops/", "Check a shop", "button line")}</p>
<p class="small">We do not sell anything. You buy from the shop, and the shop handles payment, delivery and refunds.</p>
</div>
{s.img("eave", 208, 264, "eave", "The corner of a Korean tiled roof with painted eaves", lazy=False)}"""
    body = f"""<div class="wrap">
<section>
<h2>What it costs at your door</h2>
<p class="measure">Delivery from Korea can cost more than the item itself. Here are two examples, with prices seen on {when(s.seen)}.</p>
<ul class="key" aria-hidden="true"><li class="goods">Item</li><li class="delivery">Delivery</li><li class="tax">Tax, at most</li></ul>
<ul class="sums">{"".join(s.sum_card(i, most) for i in show)}</ul>
<p>{s.a("/guides/cost-to-your-door/", "What a parcel from Korea costs, and how to pay less for delivery", "more")}</p>
</section>
<section>
<h2>What is on the list</h2>
<p class="measure">The list is short because we check every item by hand. All {n} were made in Korea.</p>
<div class="shelves">{shelves}</div>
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
<p class="measure">The app has the same list and the same shop check. It can also tell you when a group you picked gets a new item, and when an item you saved gets cheaper or is back in stock.</p>
<p class="measure">It is in private testing now, so you cannot download it yet. It will open first in Canada and Australia.</p>
<p class="small">The screens show sample items.</p>
</div>
<div class="phones"><img src="{s.to("/assets/app-check.png")}" alt="The app's shop check: an official shop with a link to where the agency says so" width="364" height="728" loading="lazy"><img src="{s.to("/assets/app-alerts.png")}" alt="The app asks whether you want an alert when a group gets a new item" width="364" height="728" loading="lazy"></div>
</section>
<section class="plain">
<h2>Nobody pays us today</h2>
<p class="measure">No link on this website earns us money, and no shop, brand or agency pays us. We plan to join the affiliate programmes of shops that we link to. A paid link will then say \u201cAd\u201d next to it. It will not change what we list or in which order. {s.a("/how-we-check/#earn", "How we earn")}</p>
</section>
</div>"""
    s.write("/", "All K in One: K-pop goods and skincare made in Korea",
            "K-pop albums, light sticks and skincare made in Korea. See who sells each item and what it costs at your door in Canada or Australia.",
            body, head=head, sky="home", kind="home")


def guide_list(s, level=3):
    return '<ul class="guides">' + "".join(
        f'<li>{s.img(art, 68, 68)}<div><h{level} class="name">{s.a(f"/guides/{path}/", title)}</h{level}><p>{about}</p></div></li>' for path, title, about, art in GUIDES) + "</ul>"


# ───────────────────────── 상품 목록

def items(s):
    s.at = "/items/"
    n = len(s.data["items"])
    made = {i["madeIn"] for i in s.data["items"]}
    jump, lists = "", ""
    for key, (short, face, name) in SECTIONS.items():
        mine = [i for i in s.data["items"] if i["section"] == key]
        jump += f'<li><a href="#{key}">{s.img(face, 68, 68, lazy=False)}<span>{short}</span></a></li>'
        lists += (f'<section id="{key}"><h2>{name} <span class="count">{len(mine)} items</span></h2>'
                  f'<ul class="grid four">{"".join(s.card(i) for i in mine)}</ul></section>')
    bundle = s.data["bundle"]
    pair = [s.items[i] for i in bundle["items"]]
    both = [door(s.data, pair, c) for c in COUNTRIES]
    tip = f"""<section class="tip">{s.img("bundle", 168, 156)}
<div><h2>Two items, no delivery cost</h2>
<p>At {E(pair[0]["shop"])}, delivery by Korea Post is free from US$50. {E(pair[0]["name"])} and {E(pair[1]["name"])} together cost {usd(both[0].goods)}. That comes to <b>{both[0].total}</b> {both[0].country.to} and <b>{both[1].total}</b> {both[1].country.to}, with tax.</p></div></section>"""
    head = s.head(f"{n} items, all made in Korea" if made == {"Korea"} else f"{n} official items",
                  "The first price is the shop's own, in US dollars. Below it is what the item costs at your door when you order it on its own, with delivery and tax.",
                  f'<ul class="jump">{jump}</ul>')
    body = f"""<div class="wrap">
<p class="small">Prices seen on {when(s.seen)}. The items keep the order of our list. The price does not decide the order, and nobody can pay to change it.</p>
{lists}
{tip}
<section class="plain"><h2>Is something missing?</h2>
<p class="measure">Send us a link to the item: {s.mail()}. We look for an official seller and for the country it was made in. We cannot promise to add everything. Sunscreen is not on the list, because Canada and Australia have {s.a("/guides/korean-skincare-sellers/#sunscreen", "stricter rules for it")}.</p></section>
</div>"""
    s.write("/items/", f"{n} items made in Korea",
            f"K-pop albums, light sticks, cradles, skincare and hair care: {n} items made in Korea, with the total to your door in Canada and Australia.",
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
<section id="skincare">
<h2>Shops that skincare brands name</h2>
<p class="measure">{listing(b["name"] for b in brands)} each publish the shops that sell their products: {pages}. We read both pages on {when(brands[0]["checked"])}. COSRX calls these shops authorised sellers. SKIN1004 calls them its stores. The links are the ones that the brands give.</p>
<p class="measure">A brand speaks only for its own products. If COSRX names a shop, that says nothing about other brands there. Some of these shops also host other sellers, so check who sells the item. {s.a("/guides/korean-skincare-sellers/", "How to check a seller")}</p>
<h3 id="canada">Canada <span class="count">{n["canada"]} shops</span></h3>
{s.shop_rows("canada")}
<h3 id="australia">Australia <span class="count">{n["australia"]} shops</span></h3>
{s.shop_rows("australia")}
<h3 id="international">Shops that send to many countries <span class="count">{n[None]} shops</span></h3>
{s.shop_rows(None)}
<p class="measure small">Both brands also name shops in the UK and in other countries. You can see them on the brands' own pages.</p>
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
            "Short guides: what a parcel from Korea costs, how to tell an official K-pop shop, and how to find out where an item was made.",
            body, head=s.head("Guides to buying from Korea", "Short answers to the questions that come up before you order. Each guide names its sources and the day we read them."),
            sky="ask", art=s.img("lanterns", 191, 264, "art hang", "Two paper lanterns", lazy=False))


def article(s, path, lead, body, sources, sky="ask"):
    title, about = next((t, a) for p, t, a, _ in GUIDES if p == path)
    others = "".join(f'<li>{s.a(f"/guides/{p}/", t)}</li>' for p, t, _, _ in GUIDES if p != path)
    listed = "".join(f"<li>{x}</li>" for x in sources)
    face = next(f for p, _, _, f in GUIDES if p == path)
    whole = f"""{body}
<section class="sources"><h2>Sources</h2>
<p class="small">We read these pages on {when(READ)}, unless another day is given.</p>
<ul>{listed}</ul></section>
<section><h2>More guides</h2><ul>{others}</ul></section>"""
    s.write(f"/guides/{path}/", title, about if about.endswith(".") and len(about) > 60 else f"{title}. {about}", whole,
            head=s.head(title, lead, f'<p class="small">Last checked on {when(READ)}</p>', above=f'<p class="crumbs">{s.a("/guides/", "Guides")}</p>'),
            sky=sky, kind="text", art=s.img(face, 68, 68, "art face", lazy=False))


def cost(s):
    s.at = "/guides/cost-to-your-door/"
    show = [s.items[i] for i in ("bts-arirang-living-legend", "seventeen-light-stick-3", "haruharu-barrier-essence", "torriden-dive-in-serum-set")]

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
    al, st = t["albums"], t["stick"]
    apart = {k: {c: sum(send(i, c) for i in v["items"]) for c in ("canada", "australia")} for k, v in (("al", al), ("st", st))}
    a1, a2 = (s.items[i] for i in al["items"])
    light = min((i for i in s.data["items"] if i.get("send")), key=lambda i: i["send"]["canada"])
    heavy = max((i for i in s.data["items"] if i.get("send")), key=lambda i: i["send"]["canada"])
    pf = s.facts["items"]
    pair = [s.items[i] for i in s.data["bundle"]["items"]]
    rates = [("Alberta, Northwest Territories, Nunavut, Yukon", "5%"), ("Saskatchewan", "11%"), ("British Columbia, Manitoba", "12%"), ("Ontario", "13%"),
             ("Nova Scotia", "14%"), ("Quebec", "14.975%"), ("New Brunswick, Newfoundland and Labrador, Prince Edward Island", "15%")]
    fx = s.data["door"]["rates"]
    body = f"""<p>We put four items in the shops' carts on {when(s.data["door"]["seen"])} and wrote down the delivery cost. For the album and the light stick, delivery is a large part of the price. For the skincare sent by post, it is a small one.</p>
{table(CANADA)}
{table(AUSTRALIA)}
<p class="small">Amounts are in US dollars, as the shops charge them. Where we cannot tell how much tax you will pay, we show the lowest and the highest total.</p>
<h2 id="delivery">Delivery goes by weight, or it has one price</h2>
<p>COKODIVE, which sells K-pop goods, goes by weight. {E(s.full(light))} counts as {pf[light["id"]]["parcel"]} and cost {usd(send(light["id"], "canada"))} to send to Canada. {E(s.full(heavy))} counts as {pf[heavy["id"]]["parcel"]} and cost {usd(send(heavy["id"], "canada"))}.</p>
<p>The two beauty shops on our list charge one price for a parcel. haruharu wonder asks US$5 by Korea Post, and nothing from US$50. OLIVE YOUNG Global asks US$25, and nothing from US$60.</p>
<h2 id="one-parcel">One parcel costs less than two</h2>
<p>We put two albums in one cart: {E(s.full(a1))} and {E(s.full(a2))}. Then we compared that with sending them one by one. We did the same with a light stick and its cradle.</p>
<table class="stack"><thead><tr><th scope="col">Delivery by COKODIVE</th><th scope="col">In one parcel</th><th scope="col">In two parcels</th><th scope="col">You save</th></tr></thead><tbody>
<tr><th scope="row">Two albums to Canada</th><td data-t="In one parcel">{usd(al["canada"])}</td><td data-t="In two parcels">{usd(apart["al"]["canada"])}</td><td data-t="You save">{usd(apart["al"]["canada"] - al["canada"])}</td></tr>
<tr><th scope="row">Two albums to Australia</th><td data-t="In one parcel">{usd(al["australia"])}</td><td data-t="In two parcels">{usd(apart["al"]["australia"])}</td><td data-t="You save">{usd(apart["al"]["australia"] - al["australia"])}</td></tr>
<tr><th scope="row">Light stick and cradle to Canada</th><td data-t="In one parcel">{usd(st["canada"])}</td><td data-t="In two parcels">{usd(apart["st"]["canada"])}</td><td data-t="You save">{usd(apart["st"]["canada"] - st["canada"])}</td></tr>
<tr><th scope="row">Light stick and cradle to Australia</th><td data-t="In one parcel">{usd(st["australia"])}</td><td data-t="In two parcels">{usd(apart["st"]["australia"])}</td><td data-t="You save">{usd(apart["st"]["australia"] - st["australia"])}</td></tr>
</tbody></table>
<p>So if a friend wants something too, order together. For skincare, look at the amount where delivery becomes free. {E(pair[0]["name"])} and {E(pair[1]["name"])} from {E(pair[0]["shop"])} come to {usd(sum(i["price"] for i in pair))}, which is just over the line.</p>
<h2 id="canada">Tax in Canada</h2>
<p><b>Up to CA$20:</b> an item that comes by mail is free of tax and duty. Splitting one order into small parcels does not help, because customs counts them together.</p>
<p><b>Above CA$20:</b> you pay sales tax on the price of the item. The rate depends on your province. The Canada Revenue Agency gives these rates:</p>
<table class="rates"><thead><tr><th scope="col">Province or territory</th><th scope="col">Sales tax</th></tr></thead><tbody>{"".join(f'<tr><th scope="row">{p}</th><td>{r}</td></tr>' for p, r in rates)}</tbody></table>
<p><b>Customs duty:</b> Canada has a trade agreement with Korea that ends duty on nearly everything, apart from some farm goods. An item gets the benefit when you buy it in Korea for your own use and it is marked as made in Korea. That is one reason to {s.a("/guides/made-in-korea/", "look up where it was made")}.</p>
<p><b>Handling fee:</b> Canada Post adds CA$9.95 to each parcel that it collects tax for. Couriers set their own fees. These fees are not in our totals.</p>
<h2 id="australia">Tax in Australia</h2>
<p><b>Up to A$1,000:</b> there is generally nothing to pay at the border. The shop may add 10% GST when you pay. A shop that sells A$75,000 or more a year to Australia has to do that, and the 10% is on the price with delivery.</p>
<p>Of the shops on our list, OLIVE YOUNG Global says that it adds GST. COKODIVE and haruharu wonder say that tax is not in their prices. That is why some of our totals for Australia have a lowest and a highest amount.</p>
<p><b>Above A$1,000:</b> you need an import declaration, and you pay duty, GST and charges at the border.</p>
<h2 id="before">Before you pay</h2>
<ul class="ticks">
<li>Put the item in the cart and enter your own address. The delivery cost you see there is the real one.</li>
<li>Look at who delivers it. In Canada that decides which handling fee you may get.</li>
<li>Check the currency. All three shops show prices in US dollars, and your bank uses its own rate and may add a fee. We use the daily rates of the {E(fx["from"])}: US$1 was CA${fx["canada"]} and A${fx["australia"]} on {when(fx["day"])}.</li>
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
             "The carts and delivery pages of " + listing(s.ext(x["home"], n) for n, x in s.facts["shops"].items())])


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
<p>Two shops have changed. {E(closed["name"])} stopped taking new orders on {when(closed["closed"])}, so use {E(closed["instead"])} for SM artists. The shop once called JYP SHOP is now FANS SHOP.</p>
<h2 id="retailers">Shops that sell official goods for others</h2>
<p>Many shops buy official albums and goods and sell them abroad. The goods are official even though the agency does not run the shop.</p>
<p>For albums there is a public list to check. Hanteo Chart, a Korean music chart, names the stores whose sales it counts. Each store has a code and a mark that is renewed every year. {s.ext(HANTEO, "Search the list")}</p>
<p>The list is about album sales. It does not vouch for light sticks, photocards or clothes in the same store. For those, check the item itself.</p>
<h2 id="item">Check the item, not only the shop</h2>
<p>Find the same item in the agency's own shop and compare. {s.ext(f["proof"], "Weverse Shop's page for the BTS light stick")}, for example, says that the box holds a {E(listing((f["facts"][0][1][0].lower() + f["facts"][0][1][1:]).split(", ")))}. It also says that the light stick was made in {E(stick["madeIn"])}. A real one from another shop should match all of that.</p>
<p>Compare the price as well. A shop that buys official goods and sells them on often asks more than the agency does. If the price is far lower, find out why before you pay.</p>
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
<table class="rates words-table"><thead><tr><th scope="col">Korean</th><th scope="col">English</th></tr></thead><tbody>{rows}</tbody></table>
<p>Would you like to try it? {s.ext(f["haruharu-hyaluronic-toner"]["proof"], "This page of the Korean shop Musinsa", lang="ko")} is about a toner on our list. The table gives {ko("한국")} next to {ko("제조국")}.</p>
<h2 id="pack">On the pack</h2>
<p>A Korean cosmetic names two companies: the one that made it and the one that is responsible for selling it. Often they are not the same, because many brands have their products made by a manufacturer. The ingredients start with the one that is used most. The use-by date is written as year, month, day. A drawing of an open jar with \u201c12M\u201d means 12 months after opening.</p>
<h2 id="differs">Official goods can come from another country</h2>
<p>Official light sticks show why it is worth a look. For the BTS light stick Ver.4, {s.ext(f["bts-light-stick-4"]["proof"], "Weverse Shop")} gives Korea. For the official light stick of FLARE U, {s.ext(FLARE_U, "kpopalbums.com")} gives China. Both are official goods.</p>
<p>So \u201cofficial\u201d and \u201cmade in Korea\u201d are two separate facts, and we write down both.</p>
<h2 id="matters">What it changes for you</h2>
<ul class="ticks">
<li>In Canada, goods that are marked as made in Korea and bought there for your own use come in without customs duty, apart from some farm goods. {s.a("/guides/cost-to-your-door/#canada", "Tax in Canada")}</li>
<li>The country tells you where an item was made. It does not tell you how good it is.</li>
<li>A page can be wrong or out of date. If the country matters to you, ask the shop before you order.</li>
</ul>
<h2 id="ours">What we write on this website</h2>
<p>Each item page gives the country, the shop page where we read it and the day. We add skincare only if it was made in Korea. K-pop goods can come from another country, and then we will name that country. Today all {len(s.data["items"])} items on the list were made in Korea.</p>"""
    article(s, "made-in-korea",
            "A Korean brand can have a product made in another country, and so can a K-pop agency. The country is written down, if you know the word for it.", body,
            [s.ext(KFTC, "Korea Fair Trade Commission notice on product information in online shops, in force since 1 January 2023", lang="ko") + " (in Korean)",
             s.ext(LABEL_RULE, "Enforcement Rule of the Cosmetics Act, annex 4: what a pack must say", lang="ko") + " (in Korean)",
             s.ext(CBSA_ORIGIN, "Canada Border Services Agency: origin rules for goods for personal use"),
             s.ext(CBSA_KOREA, "Canada Border Services Agency: the Canada\u2013Korea Free Trade Agreement"),
             s.ext(f["bts-light-stick-4"]["proof"], "Weverse Shop: BTS Official Light Stick Ver.4"),
             s.ext(FLARE_U, "kpopalbums.com: FLARE U Official Light Stick")])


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
<p>Some brands publish the shops that sell their products, country by country. That list is the best evidence you can get without asking the brand. Two brands that do this are COSRX and SKIN1004. On {when(brands[0]["checked"])} their pages named this many shops:</p>
<table class="stack"><thead><tr><th scope="col">Brand</th><th scope="col">Canada</th><th scope="col">Australia</th><th scope="col">Sends to many countries</th></tr></thead><tbody>{rows}</tbody></table>
<p>You can see every one of these shops on our {s.a("/shops/#skincare", "Official shops")} page. {len(both)} of them are on both lists, for example {E(listing(some))}.</p>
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
            + [s.ext(HEALTH_CANADA, "Health Canada: sunscreens"), s.ext(TGA, "Therapeutic Goods Administration, Australia: sunscreen regulation")])


# ───────────────────────── 확인하는 방법과 수입

def how(s):
    s.at = "/how-we-check/"
    d = door(s.data, [s.items["bts-arirang-living-legend"]], CANADA)
    a = door(s.data, [s.items["bts-arirang-living-legend"]], AUSTRALIA)
    fx = s.data["door"]["rates"]
    where = {}
    for i in s.data["items"]:
        where.setdefault(i["checkedAt"], []).append(i)
    about = {"Weverse Shop": "HYBE's own shop for its artists", "OLIVE YOUNG Korea": "the Korean shop of a chain of health and beauty stores",
             "Musinsa": "a large Korean online shop", "OLIVE YOUNG Global": "the overseas shop of the same chain"}
    rows = "".join(f'<tr><th scope="row">{E(n)}</th><td data-t="What it is">{about[n][0].upper() + about[n][1:]}</td><td data-t="Items">{len(v)}</td></tr>'
                   for n, v in sorted(where.items(), key=lambda x: -len(x[1])))
    body = f"""<section id="list">
<h2>What goes on the list</h2>
<ul class="ticks">
<li><b>Skincare</b> only if it was made in Korea.</li>
<li><b>K-pop goods</b> only if they are official. They can come from another country, and then we name that country.</li>
<li><b>No resold goods,</b> no private sellers and no unofficial goods.</li>
<li><b>No sunscreen,</b> because Canada and Australia have {s.a("/guides/korean-skincare-sellers/#sunscreen", "stricter rules for it")}.</li>
<li><b>No K-pop item that costs more than twice</b> what the agency's own shop asks.</li>
</ul>
</section>
<section id="made">
<h2>Where we look up the country</h2>
<p>We read it on the product page of an official shop or a large Korean shop, and write down the shop and the day. We do not open or test the goods.</p>
<table class="stack"><thead><tr><th scope="col">Shop</th><th scope="col">What it is</th><th scope="col">Items we checked there</th></tr></thead><tbody>{rows}</tbody></table>
</section>
<section id="official">
<h2>What we mean by official</h2>
<p>We link to a shop only if it is one of these:</p>
<ol>
<li>The brand's own shop.</li>
<li>OLIVE YOUNG Global, the overseas shop of a Korean chain of beauty stores.</li>
<li>A shop that a brand names as a seller on its own website. We link to it only for that brand's products, and we take the link away if the brand takes the shop off its list.</li>
<li>For K-pop goods, a store on Hanteo Chart's list of certified stores. We then check the item against the agency's own shop.</li>
</ol>
<p>Today the {len(s.data["items"])} items lead to {len(s.facts["shops"])} shops: {listing(s.facts["shops"])}. This does not promise that every item in a shop is genuine.</p>
</section>
<section id="totals">
<h2>How we work out the total</h2>
<ol>
<li>We take the shop's price in US dollars.</li>
<li>We add the delivery cost. We put the item in the shop's cart with an address in Canada and one in Australia, and take the cheapest offer.</li>
<li>We add the tax. In Canada it is {d.percent} of the price, depending on the province. In Australia it is {a.percent} of the price with delivery.</li>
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
<p>Every page shows the day we last looked. We aim to look at prices, delivery costs and exchange rates again every week. We last did so on {when(s.seen)}.</p>
</section>
<section id="earn">
<h2>How we earn</h2>
<p><b>Today we earn nothing.</b> This website and the app have no ads. No link here pays us, and no shop, brand or agency pays us.</p>
<p>We plan to join the affiliate programmes of shops that we link to. Such a programme pays us a share when someone follows our link and buys something. You pay the same price. When that starts:</p>
<ul class="ticks">
<li>Each paid link will say \u201cAd\u201d next to it, where you can see it before you follow it.</li>
<li>This page will name the shops that pay us.</li>
<li>The share will not decide what we list, what we write or the order of the list.</li>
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
<li><b>Readers:</b> adults in Canada and Australia who look for K-pop goods and Korean skincare. The UK comes later.</li>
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
<p>We earn nothing today. If we start to use paid links, we will mark each one \u201cAd\u201d. {s.a("/how-we-check/#earn", "How we earn")}</p>
<h2>If something is wrong</h2>
<p>Write to {s.mail()}. We look into it and correct or remove what is wrong. You can also ask us to add an item, but we cannot promise to add everything. If you send us an idea, we can use it without paying you.</p>
<p>If you own a brand, a name or other rights and want something changed or removed, write to the same address. Say who you are, what it is and where you saw it.</p>
<h2>Names and pictures</h2>
<p>The names of groups, agencies, brands and shops belong to their owners. We use them only to say which item or shop is meant. We are not connected with their owners. The drawings are our own, not photos of the items.</p>
<h2>Not advice</h2>
<p>This website does not give medical, skin, tax or legal advice. Read the label before you use a product, and ask a doctor or a pharmacist if you are not sure.</p>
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
