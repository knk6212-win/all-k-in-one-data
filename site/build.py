#!/usr/bin/env python3
"""All K in One 홈페이지를 만든다. 파이썬에 처음부터 들어 있는 것만 쓴다.

사용:
  python3 site/build.py                  올릴 홈페이지를 site/dist에 만든다
  python3 site/build.py --preview 폴더   파일을 바로 열어 볼 수 있게(주소가 서로 이어지게) 만든다
  --list 파일                            상품 목록. 적지 않으면 v1/products.json

상품과 값은 앱이 읽는 목록(products.json)에서 온다. 홈페이지에만 쓰는 사실은 data/facts.json, 판매처는 data/sellers.json에 있다.
글을 고치면 python3 site/check.py로 다시 본다.
"""
import argparse
import datetime
import email.utils
import hashlib
import html
import json
import os
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import marks  # noqa: E402
from door import AUSTRALIA, CANADA, COUNTRIES, door, no_door, price_text, usd  # noqa: E402

BASE = "https://all-k-in-one.pages.dev"  # 올린 뒤의 주소. 정해지면 고친다.
MAIL = "anipage6212@gmail.com"
MAKER = "nk_kim"
ABF = "https://www.abf.gov.au/buying-online/buying-online"
APP_PRIVACY = "https://github.com/knk6212-win/all-k-in-one-data/blob/main/PRIVACY.md"
UPDATED = "2026-12-26"  # 개인정보 안내와 이용 안내를 고친 날
ALL_DAY = "2027-01-02"  # 모든 페이지의 틀이나 표시를 함께 고친 날. sitemap은 이보다 이른 날을 적지 않는다
VERIFY = {}  # 우리 홈페이지라고 알려 주는 표시. 예: {"google-site-verification": "…", "msvalidate.01": "…", "p:domain_verify": "…"}. 누구나 봐도 되는 글자다
INDEXNOW = "1b81311fba0080300df22fe986e63cd6"  # 빙 같은 검색 회사에 바뀐 쪽을 알릴 때 쓰는 이름표. 누구나 봐도 되는 글자다(tell.py)

SECTIONS = {
    "albums": ("Albums", "disc", "K-pop albums"),
    "sticks": ("Light sticks", "stick", "Light sticks and parts"),
    "goods": ("K-pop goods", "calendar", "K-pop goods"),
    "beauty": ("Skincare and hair", "bride", "Skincare and hair care"),
    "gifts": ("Korean gifts", "fan", "Korean gifts"),
    "clothes": ("Clothes", "jeogori", "Clothes"),
}
KOREAN_ONLY = ("beauty", "gifts", "clothes")  # 한국산만 넣는 갈래. 나머지는 K팝 공식 상품이다
SKIES = {"albums": "check", "sticks": "ask", "goods": "picks", "beauty": "home", "gifts": "check", "clothes": "picks"}  # 상품 페이지의 하늘색
E = html.escape


def find_list():
    p = HERE.parent / "v1/products.json"
    return p if p.exists() else sys.exit("상품 목록을 찾지 못했습니다. --list로 알려 주세요.")


def day(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def when(iso):
    return f'<time datetime="{iso}">{day(iso)}</time>'


def near_free(d):
    """캐나다의 면세 한도(CA$20) 바로 아래인가. 환율이 조금만 움직여도 세금이 붙을 수 있다."""
    return d.country is CANADA and d.tax_high == 0 and d.goods * d.rate > d.free * .9


def listing(words, last="and"):
    words = list(words)
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + f" {last} " + words[-1]


def polish(page):
    """글 속의 곧은 따옴표(don't)를 굽은 따옴표로 바꾸고, K-pop이 줄 끝에서 잘리지 않게 한다. 꼬리표 안은 건드리지 않는다."""
    out, before = [], ""
    for p in re.split(r"(<[^>]*>)", page):
        if p.startswith("<"):
            before = p
        elif not before.startswith("<script"):
            p = re.sub(r"(?<=\w)'(?=\w|\s|[.,;:)]|$)", "\u2019", p)
            if before != "<title>":
                p = p.replace("K-pop", '<span class="nb">K-pop</span>')
        out.append(p)
    return "".join(out)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", text).lower()).strip("-")


def contents(body):
    """긴 글의 제목마다 이름을 붙이고, 넓은 화면의 오른쪽에 놓을 차례를 만든다."""
    found = []

    def name(m):
        before, attrs, text = m.group(1) or "", m.group(2), m.group(3)
        own = re.search(r'id="([^"]+)"', attrs) or re.search(r'id="([^"]+)"', before)
        key = own.group(1) if own else slug(text)
        found.append((key, re.sub(r"<[^>]+>", "", text)))
        return m.group(0) if own else f'{before}<h2 id="{key}"{attrs}>{text}</h2>'

    body = re.sub(r'(<section[^>]*>\s*)?<h2([^>]*)>(.*?)</h2>', name, body, flags=re.S)
    items = "".join(f'<li><a href="#{k}">{t}</a></li>' for k, t in found)
    return body, f'<nav class="toc" aria-label="On this page"><p>On this page</p><ul>{items}</ul></nav>'


class Site:
    def __init__(self, out, preview, data, facts, sellers):
        self.out, self.preview, self.data, self.facts, self.sellers = out, preview, data, facts, sellers
        self.items = {i["id"]: i for i in data["items"]}
        for i in data["items"]:
            i.setdefault("priced", data["checked"])
        self.seen = max(i["priced"] for i in data["items"])
        self.oldest = min(i["priced"] for i in data["items"])  # 가게마다 다른 날에 보므로, 가장 오래된 값을 본 날도 적는다
        self.direct = data.get("direct", {})  # 브랜드의 본사가 직접 하는 가게: 회사, 도시, 근거
        self.pages, self.at = [], "/"
        self.stamp = {}

    # ───────────── 주소

    def to(self, path):
        """이 홈페이지 안의 주소. 미리 보기에서는 지금 페이지에서 본 상대 주소로 적는다."""
        if not self.preview:
            return path + self.stamp.get(path, "")
        path, mark, rest = path.partition("#")
        if path.endswith("/"):
            path += "index.html"
        here = os.path.dirname(self.at + ("index.html" if self.at.endswith("/") else ""))
        return os.path.relpath(path, here) + mark + rest

    def a(self, path, text, cls=""):
        return f'<a href="{E(self.to(path))}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{text}</a>'

    def ext(self, url, text, cls="", lang=""):
        """다른 누리집. 새 탭에서 열린다."""
        c = f' class="{cls}"' if cls else ""
        h = f' hreflang="{lang}"' if lang else ""
        first, space, last = text.rpartition(" ") if "<" not in text else ("", "", text)  # 화살표만 다음 줄로 내려가지 않게 한다
        words = f'{first}{space}<span class="nb">{last}{OUT}</span>'
        if "button" in cls:  # 단추는 flex라서 글과 span 사이의 빈칸이 사라진다. 한 덩어리로 묶는다
            words = f"<span>{words}</span>"
        return f'<a href="{E(url)}"{c}{h} target="_blank" rel="noopener">{words}</a>'

    def img(self, name, w, h, cls="", alt="", lazy=True, big=False):
        """3D로 만든 그림은 webp, 처마와 무늬는 svg. 상품 그림은 상품 페이지에 쓸 큰 것(-l)이 따로 있다."""
        c = f' class="{cls}"' if cls else ""
        file = name + ("-l.webp" if big else ".webp") if (HERE / "art" / f"{name}.webp").is_file() else name + ".svg"
        return (f'<img src="{self.to("/assets/art/" + file)}" alt="{E(alt)}" width="{w}" height="{h}"{c}'
                f'{" loading=lazy" if lazy else ""}>')

    def mail(self):
        return f'<a href="mailto:{MAIL}">{MAIL}</a>'

    # ───────────── 페이지의 틀

    def write(self, path, title, about, body, head=None, sky="home", art="", kind="page", index=True, marked=(), day=""):
        """path의 페이지를 쓴다. head가 있으면 하늘색 머리에 제목을 놓는다. marked는 검색 로봇이 읽는 표시, day는 내용을 마지막으로 확인한 날."""
        if kind == "text":
            inside, toc = contents(body)
            body = f'<div class="wrap text"><div class="body">{inside}</div>{toc}</div>'
        full = title if title.startswith("All K in One") else f"{title} | All K in One"
        nav = "".join(
            f'<li><a href="{self.to(p)}"{" aria-current=page" if path == p else " aria-current=true" if path.startswith(p) else ""}>{t}</a></li>'
            for p, t in (("/items/", "Items"), ("/direct/", "Brand direct"), ("/shops/", "Official shops"), ("/guides/", "Guides"), ("/how-we-check/", "How we check"), ("/about/", "About")))
        meta = "" if index else '\n<meta name="robots" content="noindex">'
        canon = f'\n<link rel="canonical" href="{BASE}{path}">' if index and not self.preview else ""
        ours = "".join(f'\n<meta name="{k}" content="{E(v)}">' for k, v in VERIFY.items()) if path == "/" else ""
        feed = "" if self.preview else f'\n<link rel="alternate" type="application/rss+xml" title="All K in One: guides" href="/guides.xml">'
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full)}</title>
<meta name="description" content="{E(about)}">{ours}{meta}{canon}{feed}{marks.tag(marked) if marked and not self.preview else ""}
<meta name="color-scheme" content="light">
<meta name="theme-color" content="{SKY[sky]}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="All K in One">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(about)}">
<meta property="og:image" content="{BASE}/assets/share.png">
<meta property="og:image:alt" content="All K in One. Korean goods, checked before you buy.">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{self.to("/assets/icon-96.png")}" type="image/png" sizes="96x96">
<link rel="apple-touch-icon" href="{self.to("/assets/icon-180.png")}">
<link rel="preload" href="{self.to("/assets/fonts/gothic-a1-900.woff2")}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{self.to("/assets/site.css")}">
</head>
<body class="is-{kind}">
<a class="skip" href="#main">Skip to the page</a>
<header class="top wrap">
<a class="logo" href="{self.to("/")}">{self.img("brand", 52, 52, lazy=False)}<span>All K in One</span></a>
<nav class="nav" aria-label="Main"><ul>{nav}</ul></nav>
<details class="menu"><summary>Menu</summary><nav aria-label="Main"><ul>{nav}</ul></nav></details>
</header>
<main id="main">
<div class="sky {sky}">
{head or ""}
</div>
<div class="saek"></div>
{body}
</main>
{self.footer()}
</body>
</html>
"""
        # 앞에서 연 하늘 칸 안의 그림은 제목 뒤에 온다
        page = page.replace("<!--art-->", art)
        page = polish(page)
        file = self.out / path.strip("/") / "index.html" if path.endswith("/") else self.out / path.strip("/")
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(re.sub(r"\n{2,}", "\n", page), encoding="utf-8")
        if index:
            self.pages.append((path, day or max(self.seen, UPDATED)))

    def head(self, title, lead="", more="", above=""):
        lead = f'<p class="lead">{lead}</p>' if lead else ""
        return f'<div class="head wrap"><div>{above}<h1>{title}</h1>{lead}{more}</div><!--art--></div>'

    def footer(self):
        links = [[("/items/", "Items"), ("/direct/", "Brand direct"), ("/new/", "What is new"), ("/shops/", "Official shops"), ("/guides/", "Guides")],
                 [("/how-we-check/", "How we check"), ("/how-we-check/#earn", "How we earn"), ("/about/", "About and contact")],
                 [("/privacy/", "Privacy"), ("/terms/", "Terms of use")]]
        cols = "".join("<ul>" + "".join(f"<li>{self.a(p, t)}</li>" for p, t in col) + "</ul>" for col in links)
        return f"""<footer class="foot">
<div class="tiles"></div>
<div class="wrap">
<div class="cols">
<div class="who"><p class="logo">{self.img("brand", 52, 52)}<span>All K in One</span></p>
<p>Made by {MAKER} in South Korea.<br>{self.mail()}</p></div>
{cols}
</div>
<p>We are not the seller. When you buy, you buy from the shop, and the shop handles payment, delivery and refunds. Prices, delivery costs and exchange rates are the ones we saw on the day shown.</p>
<p>The names of groups, agencies, brands and shops belong to their owners. We use them only to say which item or shop is meant, and we are not connected with them. The drawings are our own and do not show the real items. This website is for people aged 18 and over.</p>
</div>
</footer>"""

    # ───────────── 상품

    def doors(self, item):
        """나라마다의 총액. 가게가 보내지 않거나 아직 보지 않은 나라는 None"""
        return [door(self.data, [item], c) for c in COUNTRIES]

    def reach(self, item):
        """상품값 아래에 나라마다 한 줄씩 적는 것"""
        return [f"<b>{d.total}</b> <span>{c.to}</span>" if d else f"<span>{no_door(self.data, item, c)}</span>" for c, d in zip(COUNTRIES, self.doors(item))]

    def full(self, item):
        """'BTS ARIRANG, Living Legend Ver.'처럼 한 줄로 쓴 이름"""
        maker, name = item["maker"], item["name"]
        ver = item["note"] if item["note"].endswith("Ver.") else ""
        return f"{maker} {name}" + (f", {ver}" if ver else "")

    def plate(self, item, cls=""):
        """그림과 그 뒤의 바탕: 조각보, 창살, 구름, 소반, 칠보무늬"""
        s = item["section"]
        low = " low" if item.get("low") else ""
        table = self.img("soban", 170, 150, "table") if s == "beauty" else ""
        return f'<span class="plate {s}{low}{" " + cls if cls else ""}">{table}{self.img("goods/" + item["id"], 120, 120, "goods", big="big" in cls)}</span>'

    def card(self, item):
        to = "".join(f'<span class="to">{x}</span>' for x in self.reach(item))
        shop = '<span class="tag own">Straight from the brand</span>' if item["shop"] in self.direct else f'<span class="tag">at {E(item["shop"])}</span>'
        return (f'<li class="item">{self.plate(item)}<span class="maker">{E(item["maker"])}</span>'
                f'<h3>{self.a("/items/" + item["id"] + "/", E(item["name"]))}</h3><span class="note">{E(item["note"])}</span>'
                f'<span class="price">{"from " if item.get("from") else ""}{price_text(item)}</span>{to}{self.sold_out(item)}'
                f'<span class="tag made">{TICK}Made in {E(item["madeIn"])}</span>{shop}</li>')

    def sold_out(self, item):
        return f'<span class="tag out">Sold out on {when(item["priced"])}</span>' if item.get("soldOut") else ""

    def bar(self, d, most):
        """상품값, 배송비, 세금을 이어 붙인 막대. 길이는 숫자로도 적으므로 화면 읽어 주기에는 숨긴다."""
        parts = [("goods", d.goods), ("delivery", d.delivery), ("tax", d.tax_high)]
        return '<span class="bar" aria-hidden="true">' + "".join(
            f'<span class="{n} w{round(v / most * 200)}"></span>' for n, v in parts if v) + "</span>"

    def sum_card(self, item, most):
        rows = "".join(
            f'<div class="way"><p class="total"><b>{d.total}</b> <span>{d.country.to}</span></p>{self.bar(d, most)}'
            f'<p class="parts">Item {usd(d.goods)}, delivery {usd(d.delivery)}, tax {d.tax_text}</p></div>' for d in self.doors(item))
        return (f'<li class="sum">{self.plate(item)}<div><p class="maker">{E(item["maker"])}</p>'
                f'<h3>{self.a("/items/" + item["id"] + "/", E(item["name"]))}</h3>'
                f'<p class="price">{usd(item["price"])} <span>at {E(item["shop"])}</span></p>{rows}</div></li>')

    def fee_note(self, d):
        """총액에 넣지 않은 것. 캐나다에서는 세금을 대신 받는 곳이 자기 몫을 더 받는다."""
        if near_free(d):
            return f" This one is just below that, at about CA${d.goods * d.rate:.2f}. The exchange rate on the day decides."
        if d.country is not CANADA or d.tax_high == 0 or d.added:  # 가게가 세금을 함께 받으면 문 앞에서 낼 것이 없다
            return ""
        if d.by.startswith("Korea Post"):
            return " Canada Post adds CA$9.95 when it collects the tax. That fee is not in our total."
        return " The courier can add a fee for paying the tax at the border. That fee is not in our total."

    def door_panel(self, item, c, d):
        to = c.to[0].upper() + c.to[1:]
        if d is None:
            only = self.data["door"]["shops"][item["shop"]].get("only", [])
            why = (f'{item["shop"]} sends only to addresses in {listing(x.title for x in COUNTRIES if x.key in only)}.' if only and c.key not in only
                   else f'We have not checked the price and the delivery cost {c.to} yet.')
            return f"""<section class="to-door {c.key}" aria-label="Cost {c.to}">
<h3>{to}</h3>
<p class="total none">{no_door(self.data, item, c)}</p>
<p class="small">{E(why)}</p>
</section>"""
        note = d.tax_note.replace(", and the carrier can add a handling fee", "")
        by = d.by.split(",")[0]
        by = "" if by == "Courier" else f" by {by}"
        local = f'<p class="local">about {d.local}</p>' if d.local else ""
        more = f'<p class="small">{E(d.note)}</p>' if d.note else ""
        return f"""<section class="to-door {c.key}" aria-label="Cost {c.to}">
<h3>{to}</h3>
<p class="total">{d.total}</p>
{local}
<dl><div><dt>Item</dt><dd>{"from " if d.starting else ""}{d.money(d.goods)}</dd></div><div><dt>Delivery{E(by)}</dt><dd>{d.money(d.delivery)}</dd></div><div><dt>{E(d.tax_name[0].upper() + d.tax_name[1:])}{"" if d.included else ", " + d.percent}</dt><dd>{d.tax_text[0].upper() + d.tax_text[1:] if d.included else d.tax_text}</dd></div></dl>
<p class="small">{E(note)}{E(self.fee_note(d))}</p>{more}
</section>"""

    def seller(self, item):
        """파는 곳이 어떤 곳인지, 그 근거와 읽은 날. 브랜드가 자기 판매처로 적은 가게면 그 브랜드의 목록을 근거로 든다.

        한국 선물은 소속사도, 판매처를 적어 둔 브랜드도 없다. 공식이라고 하지 않고 어떤 가게인지만 적는다.
        """
        shop = self.facts["shops"][item["shop"]]
        if item["section"] == "gifts":
            g = shop["gifts"]
            return g["text"], self.ext(g["page"], E(g["name"])), self.facts["seen"]
        if item["maker"] in shop.get("named", []):
            b = next(b for b in self.sellers["brands"] if b["name"] == item["maker"])
            return f'{shop["text"]} {b["name"]} names it as a seller on its own website.', self.ext(b["page"], f'The list of {E(b["name"])}'), b["checked"]
        more = " " + shop["albums"] if item["section"] == "albums" and "albums" in shop else ""  # 음반 화면에 차트의 표시가 있는 가게
        return shop["text"] + more, self.ext(shop.get("proof", shop["home"]), E(shop.get("proofName", shop["site"]))), shop.get("seen", self.facts["seen"])

    def delivery_costs(self, item, doors):
        """'US$35.21 to Canada and US$31.42 to Australia.'처럼 나라마다의 배송비. 보내지 않는 나라도 적는다."""
        known, shop = [d for d in doors if d], item["shop"]
        o = self.facts["shops"][shop].get("offer", {})
        if any(d.delivery for d in known):
            sent = listing((d.money(d.delivery) if d.delivery else "nothing") + " " + d.country.to for d in known)
        else:
            sent = "nothing " + listing((d.country.to for d in known), "or") + (f", as a holiday offer until {when(o['ends'])}" if o and "still" not in o else "")
        only = self.data["door"]["shops"][shop].get("only")
        away = [c.to for c in COUNTRIES if only and c.key not in only]
        return sent[0].upper() + sent[1:] + "." + (f" The shop does not send {listing(away, 'or')}." if away else "")

    def offer(self, shop):
        """가게의 행사 덕분에 배송비가 없을 때, 그 행사가 끝나는 날. 끝난 뒤에도 배송비가 없었으면(still) 그렇게 적는다."""
        o = self.facts["shops"][shop].get("offer")
        if o and "still" in o:
            return (f'{self.ext(o["page"], E(shop) + " said that its free delivery would end")} on {when(o["ends"])}, US Pacific time. '
                    f'On {when(o["still"])} it still asked nothing. That can change, and then the total is higher.')
        return o and (f'{self.ext(o["page"], E(shop) + " calls its free delivery a holiday offer")}. '
                      f'It ends on {when(o["ends"])}, US Pacific time. After that the total can be higher.')

    def item_page(self, item):
        f, shop = self.facts["items"][item["id"]], self.facts["shops"][item["shop"]]
        name, made = self.full(item), item["madeIn"]
        doors = self.doors(item)
        known = [d for d in doors if d]
        checked = item.get("checked", self.data["checked"])
        korean_page = f.get("proof", "").startswith("https://www.musinsa.com")
        proof = (self.ext(f["proof"], E(item["checkedAt"]), lang="ko" if korean_page else "") if f.get("proof") else E(item["checkedAt"]))
        korean = bool(re.search("[가-힣]", f.get("says", "")))
        who = "A picture on the page" if f.get("picture") else "The page"
        says = f' {who} says <q{" lang=ko" if korean else ""}>{E(f["says"])}</q>.' if f.get("says") else ""
        if korean_page or korean:
            says += f' It is in Korean. {self.a("/guides/made-in-korea/", "How to read it")}.'
        saw = price_text(item)
        each = " The shop has its own price for each country." if len(item.get("local", {})) > 1 else ""
        facts = "".join(f"<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>" for k, v in f["facts"])
        listed = f"<div><dt>Name at the shop</dt><dd>{E(f['listed'])}</dd></div>" if f.get("listed") else ""  # 가게에 적힌 이름을 그대로 옮겨 적은 것만
        seller, proven, read = self.seller(item)
        own = " " + self.a("/direct/", "This is the brand's own shop") + "." if item["shop"] in self.direct else ""
        offer = self.offer(item["shop"])
        fees = (self.ext(shop["fees"], E(shop.get("feesName", "The delivery table of " + item["shop"]))) if shop.get("fees")
                else E(shop.get("seenOn", f'The cart at {item["shop"]}')))
        notes = [E(n) for n in f["notes"]]
        free = {d.country.to: d.money(d.free_from).removesuffix(".00") for d in known if d.free_from}
        if f.get("parcel"):
            notes.append(f'{E(item["shop"])} counts this item as {f["parcel"]} for delivery. Two items in one order usually cost less to send than two orders. '
                         f'{self.a("/guides/cost-to-your-door/#one-parcel", "See the difference")}.')
        elif free and "local" in item:
            notes.append(f'Delivery is free {listing(f"{to} from {v}" for to, v in free.items())}, so a second item can cost less than it seems.')
        elif free:
            notes.append(f'Delivery is free from {next(iter(free.values()))}, so a second item can cost less than it seems.')
        if item["section"] == "beauty" or f["kind"] == "K-pop lip balm":
            notes.append(f'Read the label before you use it. We have not tried it and cannot tell you whether it suits your skin. {self.a("/guides/korean-skincare-label/", "How to read the label")}.')
        elif item["section"] == "albums":
            notes.append(f'Not sure which version to pick? {self.a("/guides/kpop-album-versions/", "What is in the box")}.')
        elif f["kind"] == "Official light stick":
            notes.append(f'{self.a("/guides/light-stick-checklist/", "Five things to look at")} before you buy a light stick.')
        elif item["section"] == "clothes" and any(k == "Size" for k, _ in f["facts"]):
            notes.append("Compare the measurements with clothes that fit you.")
        if item.get("natural"):  # 대나무, 자개처럼 식물이나 동물에서 온 것
            notes.append(f'{E(item["natural"])} In Australia, the Department of Agriculture may have to inspect goods before you get them. '
                         f'{self.ext(ABF, "What the Australian Border Force says")}')
        more = SECTIONS[item["section"]][0]
        more = more if more.startswith("K-pop") or more.startswith("Korean") else more.lower()
        others = [i for i in self.data["items"] if i["section"] == item["section"] and i["id"] != item["id"]]
        k = [i["id"] for i in self.data["items"] if i["section"] == item["section"]].index(item["id"])
        others = (others[k:] + others[:k])[:4]
        body = f"""<div class="wrap">
<p class="crumbs">{self.a("/items/", "Items")} <span aria-hidden="true">/</span> {self.a("/items/#" + item["section"], SECTIONS[item["section"]][0])}</p>
<div class="product">
<div class="shown">{self.plate(item, "big")}
<p class="small">This is our own drawing, not a photo. {self.ext(item["url"], "See photos of the real item at " + E(item["shop"]))}</p></div>
<div class="buy">
<p class="maker">{E(item["maker"])}</p>
<h1>{E(item["name"])}</h1>
<p class="note">{E(item["note"])}</p>
<p class="lead">{E(f["what"])}</p>
<p class="tag made">{TICK}Made in {E(made)}</p>
<p class="price">{"from " if item.get("from") else ""}{saw} <span>at {E(item["shop"])}, seen on {when(item["priced"])}</span></p>
<ul class="both">{"".join(f'<li>{x}</li>' for x in self.reach(item))}</ul>{self.sold_out(item)}
<p>{self.ext(item["url"], "See it at " + E(item["shop"]), "button")}</p>
<p class="small">You buy from {E(item["shop"])}, not from us. This link does not earn us money.{own}</p>
</div>
</div>
<h2>What it costs at your door</h2>
<p class="measure">This is our estimate for one item on its own. The shop shows its own price and delivery cost before you pay.</p>{f'<p class="measure offer">{offer}</p>' if offer else ""}
<div class="two">{"".join(self.door_panel(item, c, d) for c, d in zip(COUNTRIES, doors))}</div>
<h2>What we checked</h2>
<table class="stack checked">
<thead><tr><th scope="col">Question</th><th scope="col">What we found</th><th scope="col">Where and when</th></tr></thead>
<tbody>
<tr><th scope="row">Where was it made?</th><td data-t="What we found">{E(made)}.{says}</td><td data-t="Where and when">{proof}, {when(checked)}</td></tr>
<tr><th scope="row">Who sells it?</th><td data-t="What we found">{E(seller)}</td><td data-t="Where and when">{proven}, {when(read)}</td></tr>
<tr><th scope="row">What does it cost?</th><td data-t="What we found">{"From " if item.get("from") else ""}{saw}, before delivery and tax.{each}</td><td data-t="Where and when">{E(item["shop"])}, {when(item["priced"])}</td></tr>
<tr><th scope="row">What does delivery cost?</th><td data-t="What we found">{self.delivery_costs(item, doors)}</td><td data-t="Where and when">{fees}, {when(known[0].seen if known else self.data["door"]["seen"])}</td></tr>
</tbody>
</table>
<div class="sides">
<section>
<h2>About this item</h2>
<dl class="facts">{listed}{facts}</dl>
</section>
<section>
<h2>Before you buy</h2>
<ul class="ticks">{"".join(f"<li>{n}</li>" for n in notes)}</ul>
</section>
</div>
<h2>Delivery from {E(item["shop"])}</h2>
<p class="measure">{E(shop["delivery"])}</p>
<p>{self.a("/guides/problem-with-an-order/", "If the parcel is late, damaged or wrong", "more")}</p>
<h2>More {E(more)}</h2>
<ul class="grid four">{"".join(self.card(i) for i in others)}</ul>
<p class="measure small">Is something on this page wrong? Write to {self.mail()} and we will look into it.</p>
</div>"""
        self.write(f"/items/{item['id']}/", name,
                   f"{name}, made in {made}. {saw} at {item['shop']}, or {listing(f'{d.total} {d.country.to}' for d in known)} with delivery and tax.",
                   body, sky=SKIES[item["section"]], kind="thing", day=max(item["priced"], checked),
                   marked=marks.product(BASE, item, name, f["what"], SECTIONS[item["section"]][0]))

    # ───────────── 판매처

    def check_form(self, heading):
        tries = "".join(f'<button type="button" data-try="{E(t)}">{E(t)}</button>' for t in ("shop.weverse.io", "Stray Kids", "Sephora"))
        return f"""<form id="check" class="check" hidden>
<label for="shop">{heading}</label>
<div class="row"><input id="shop" name="shop" type="text" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="2000" placeholder="Address or name"><button class="button" type="submit">Check</button></div>
<p class="try">Try {tries}</p>
<p class="small">What you type stays in your browser. We do not open the address or send it anywhere.</p>
</form>
<noscript><p>The check needs JavaScript. The lists on the {self.a("/shops/", "Official shops")} page say the same.</p></noscript>
<div id="answer" aria-live="polite"></div>
<script src="{self.to("/assets/check.js")}" defer></script>"""

    def brand_shops(self, country):
        """이 나라의 가게. 여러 브랜드가 적은 가게가 앞에 온다. 브랜드가 직접 하는 가게는 따로 다룬다."""
        by = {}
        for b in self.sellers["brands"]:
            for s in b["shops"]:
                if not s.get("own") and s.get("in") == country:
                    by.setdefault(s["name"], []).append((b, s))
        return sorted(by.items(), key=lambda x: -len(x[1]))

    def shop_rows(self, country):
        rows = []
        for name, by in self.brand_shops(country):
            at = next((a for _, s in by for a in s.get("at", [])), "")
            at = at.split("/")[0] if "*" in at else at
            links = {}
            for b, s in by:  # 브랜드가 자기 명단에 걸어 둔 주소. 가게의 첫 화면이면 두 브랜드의 주소가 같다.
                url = s.get("url")
                if url and url not in links:
                    front = not re.sub(r"^https://[^/]+/(en-ca)?", "", url).strip("/")
                    links[url] = "Its Instagram page" if "instagram.com/" in url else "Open the shop" if front else f"See {b['name']} there"
            fronts = [u for u, t in links.items() if t == "Open the shop"]
            if len(fronts) > 1:  # 브랜드마다 다른 주소를 적었으면 어느 주소인지 보인다
                links.update({u: "Open " + re.sub(r"^https://(www\.)?", "", u).split("/")[0] for u in fronts})
            go = " ".join(self.ext(u, t) for u, t in links.items())
            note = SHOP_NOTES.get(name, "" if at else "The list gives no web address.")
            rows.append(f'<li><h4>{E(name)}</h4>{f" <span class=address>{E(at)}</span>" if at else ""}<p>Named by {listing(b["name"] for b, _ in by)}</p>'
                        f'{f"<p class=go>{go}</p>" if go else ""}{f"<p class=small>{note}</p>" if note else ""}</li>')
        return f'<ul class="sellers">{"".join(rows)}</ul>'


# ───────────────────────── 작은 그림과 색

OUT = ('<svg class="out" viewBox="0 0 16 16" width="16" height="16" role="img" aria-label="(opens in a new tab)">'
       '<path d="M6 3H3v10h10v-3M9 2.8h4.2V7M13 3 7 9" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>')
TICK = ('<svg class="tick" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="#1F6B58"/>'
        '<path d="M6.5 12.4l3.7 3.6 7.3-7.6" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
SKY = {"home": "#CFE7EC", "check": "#F8E3B4", "ask": "#DAD3F0", "picks": "#F8DADD"}

# 브랜드의 명단에는 있지만 우리가 봤을 때 알려 둘 것이 있는 가게
SHOP_NOTES = {
    "Socialite Beauty": "Its web shop was not open when we looked on 25 December 2026.",
    "Jolse": "Its pages say that SKIN1004 cannot be bought from Australia. We read that on 25 December 2026.",
}


def write_feed(out, guides, first_day):
    """안내 글의 소식 목록(RSS). 핀터레스트가 이것을 읽어 글마다의 세로 그림(pins)을 스스로 올린다. 새 글이 맨 위에 온다.
    핀터레스트는 enclosure와 media:content를 모두 그림으로 읽으므로, 같은 그림이 두 번 올라가지 않게 enclosure만 적는다."""
    (out / "assets/pins").mkdir()
    at = lambda iso: email.utils.format_datetime(datetime.datetime.fromisoformat(iso + "T09:00:00+09:00"))  # noqa: E731
    items = ""
    for path, title, about, _ in sorted(guides, key=lambda g: first_day(g[0]), reverse=True):
        picture = shutil.copy(HERE / f"pins/{path}.jpg", out / f"assets/pins/{path}.jpg")
        link, image = f"{BASE}/guides/{path}/", f"{BASE}/assets/pins/{path}.jpg"
        items += (f'<item>\n<title>{E(title)}</title>\n<link>{link}</link>\n<guid isPermaLink="true">{link}</guid>\n<pubDate>{at(first_day(path))}</pubDate>\n'
                  f'<description>{E(about)}</description>\n<enclosure url="{image}" length="{picture.stat().st_size}" type="image/jpeg"/>\n</item>\n')
    (out / "guides.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>All K in One: guides to buying from Korea</title>
<link>{BASE}/guides/</link>
<atom:link href="{BASE}/guides.xml" rel="self" type="application/rss+xml"/>
<description>What a parcel from Korea costs, who sells official goods, and what the words on the pack mean.</description>
<language>en</language>
{items}</channel>
</rss>
""", encoding="utf-8")


def build(out, preview, list_file):
    data = json.loads(pathlib.Path(list_file).read_text(encoding="utf-8"))
    facts = json.loads((HERE / "data/facts.json").read_text(encoding="utf-8"))
    sellers = json.loads((HERE / "data/sellers.json").read_text(encoding="utf-8"))
    missing = [i["id"] for i in data["items"] if i["id"] not in facts["items"]]
    if missing:
        sys.exit(f"facts.json에 없는 상품: {missing}")
    if out.exists():
        shutil.rmtree(out)
    assets = out / "assets"
    (assets / "art").mkdir(parents=True)
    shutil.copytree(HERE / "art", assets / "art", dirs_exist_ok=True)
    shutil.copytree(HERE / "fonts", assets / "fonts", ignore=shutil.ignore_patterns("*.txt.used"))
    for f in (HERE / "pictures").iterdir():
        shutil.copy(f, assets / f.name)
    stamp = {}  # 내용이 바뀌면 주소도 바뀌어, 오래 두고 쓰는 옛 파일이 남지 않는다

    def mark(name):
        if not preview:
            stamp["/assets/" + name] = "?v=" + hashlib.sha256((assets / name).read_bytes()).hexdigest()[:8]
        return stamp.get("/assets/" + name, "")

    css = (HERE / "site.css").read_text(encoding="utf-8")
    for f in sorted((assets / "fonts").glob("*.woff2")):
        css = css.replace(f'"fonts/{f.name}"', f'"fonts/{f.name}{mark("fonts/" + f.name)}"')
    widths = "\n".join(f".w{n}{{width:{n / 2:g}%}}" for n in range(1, 201))
    (assets / "site.css").write_text(css + "\n" + widths + "\n", encoding="utf-8")
    mark("site.css")
    js = (HERE / "check.js").read_text(encoding="utf-8")
    (assets / "check.js").write_text(js.replace("__SELLERS__", json.dumps(sellers, ensure_ascii=False, separators=(",", ":"))), encoding="utf-8")

    mark("check.js")

    site = Site(out, preview, data, facts, sellers)
    site.stamp = stamp

    import pages  # noqa: PLC0415
    pages.write_all(site)

    if not preview:
        (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
        urls = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{max(day, ALL_DAY)}</lastmod></url>\n" for p, day in site.pages)
        (out / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
        write_feed(out, pages.GUIDES, lambda path: pages.GUIDE_DAYS.get(path, pages.READ))
        shutil.copy(HERE / "_headers", out / "_headers")
        (out / f"{INDEXNOW}.txt").write_text(INDEXNOW, encoding="utf-8")
        (out / "version.txt").write_text(os.environ.get("CF_PAGES_COMMIT_SHA", "") + "\n", encoding="utf-8")  # 올라간 것이 어느 판인지 tell.py가 본다
    return site


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--preview", type=pathlib.Path)
    p.add_argument("--list", type=pathlib.Path)
    a = p.parse_args()
    out = a.preview or HERE / "dist"
    site = build(out, a.preview is not None, a.list or find_list())
    print(f"{len(site.pages)}쪽을 {out}에 만들었습니다. 값을 본 날 {site.seen}")


if __name__ == "__main__":
    sys.modules["build"] = sys.modules["__main__"]
    main()
