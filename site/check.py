#!/usr/bin/env python3
"""홈페이지를 임시 폴더에 만들어 다시 본다. 고칠 것이 있으면 모두 적고 1로 끝난다.

사용: python3 site/check.py [--list 상품 목록 파일] [--app 앱의 폴더]
--app을 주면 판매처 명단이 앱의 것과 같은지도 본다.
"""
import argparse
import datetime
import html.parser
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import xml.etree.ElementTree as tree

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
import door as sums  # noqa: E402

wrong = []


def need(ok, what):
    if not ok:
        wrong.append(what)


# ───────────────────────── 총액: 앱의 시험(door_test.dart)과 같은 답이 나오는지

def same_as_app():
    uk = {"name": "VAT", "percent": [20, 20], "withDelivery": True, "duty": 135}
    canada = {"name": "sales tax", "percent": [5, 15], "withDelivery": False, "free": 20}
    australia = {"name": "GST", "percent": [10, 10], "withDelivery": True, "duty": 1000}
    data = {"door": {
        "rates": {"uk": 0.7845, "canada": 1.4377, "australia": 1.5396},
        "taxes": {"uk": uk, "canada": canada, "australia": australia},
        "shops": {"A": {"by": "FedEx"}, "B": {"by": "Korea Post", "steps": [[0, 5], [50, 0]]}, "C": {"by": "Courier", "steps": [[0, 25], [60, 0]], "adds": ["uk", "australia"]}, "D": {"by": "Courier", "steps": [[0, 0]]},
                  "E": {"by": "UPS", "local": {"canada": [[0, 15], [130, 0]], "australia": [[0, 15], [99, 0]]}, "adds": ["canada"], "note": "In your money."},
                  "F": {"by": "Courier", "local": {"canada": [[70, 0]]}, "only": ["canada"], "adds": ["canada"]},
                  # 세금이 값에 든 나라와, 세금을 언제 내는지 모르는 나라
                  "G": {"by": "Courier", "local": {"canada": [[0, 20], [95, 0]], "australia": [[0, 24]]}, "unsure": ["canada"], "includes": ["australia"], "notes": {"canada": "From the US or Korea."}}}}}

    def item(shop, price, **more):
        return {"shop": shop, "price": price, "madeIn": "Korea", **more}

    def own(shop, **local):
        return {"shop": shop, "local": local, "madeIn": "Korea"}

    send = {"uk": 35.59, "canada": 35.21, "australia": 31.42}
    album = item("A", 22.2, send=send)
    ten = {"uk": 10, "canada": 10, "australia": 10}
    for thing, country, total, local, tax in (
        (album, sums.UK, "US$57\u201370", "\u00a345\u201355", "up to US$11.56"),
        (album, sums.CANADA, "US$58\u201361", "CA$84\u201388", "US$1.11 to US$3.33"),
        (album, sums.AUSTRALIA, "US$53\u201359", "A$82\u201391", "up to US$5.36"),
        (item("C", 36.85), sums.UK, "US$74.22", "\u00a358", "US$12.37"),
        (item("C", 17.59, **{"from": True}), sums.UK, "from US$51.11", "\u00a340", "US$8.52"),
        (item("C", 17.59, **{"from": True}), sums.CANADA, "from US$43\u201346", "CA$62\u201366", "US$0.88 to US$2.64"),
        (item("B", 18), sums.UK, "US$23\u201328", "\u00a318\u201322", "up to US$4.60"),
        (item("A", 13.9, send=ten), sums.CANADA, "US$23.90", "CA$34", "US$0.00"),
        (item("D", 13.5), sums.AUSTRALIA, "US$13.50\u201315", "A$20\u201323", "up to US$1.35"),
        (item("D", 20.8), sums.CANADA, "US$21\u201324", "CA$31\u201335", "US$1.04 to US$3.12"),
        (own("E", canada=110, australia=100), sums.CANADA, "CA$130\u2013142", "", "CA$5.50 to CA$16.50"),
        (own("E", canada=110, australia=100), sums.AUSTRALIA, "A$100\u2013110", "", "up to A$10.00"),
        (own("E", canada=70, australia=70), sums.CANADA, "CA$88\u201396", "", "CA$3.50 to CA$10.50"),
        (own("E", canada=70, australia=70), sums.AUSTRALIA, "A$85\u201394", "", "up to A$8.50"),
        (own("E", canada=10, australia=10), sums.CANADA, "CA$25\u201327", "", "CA$0.50 to CA$1.50"),
        (own("F", canada=899), sums.CANADA, "CA$943\u20131,034", "", "CA$44.95 to CA$134.85"),
        (own("G", canada=22.95, australia=102), sums.CANADA, "CA$42\u201347", "", "up to CA$3.44"),
        (own("G", canada=22.95, australia=102), sums.AUSTRALIA, "A$126.00", "", "in the price"),
        (own("G", canada=18.4), sums.CANADA, "CA$38\u201342", "", "up to CA$2.76"),
        (own("G", canada=100), sums.CANADA, "CA$100\u2013115", "", "up to CA$15.00"),
    ):
        d = sums.door(data, [thing], country)
        got = (d.total, d.local, d.tax_text)
        need(got == (total, local, tax), f"총액이 앱과 다릅니다: {country.title} {got}, 앱은 {(total, local, tax)}")
    two = sums.door(data, [item("B", 28), item("B", 25)], sums.UK)
    need((two.delivery, two.total) == (0, "US$53\u201364"), f"묶음의 총액이 앱과 다릅니다: {two.total}")
    need(sums.door(data, [album, album], sums.CANADA) is None, "무게로 보내는 상품 둘의 배송비를 지어냈습니다")
    g = [sums.door(data, [own("G", canada=22.95, australia=1100)], c) for c in (sums.CANADA, sums.AUSTRALIA)]
    need([d.note for d in g] == ["From the US or Korea.", ""] and not g[1].over_duty and "nothing more to pay" in g[1].tax_note and "We could not see" in g[0].tax_note, "값에 든 세금이나 모르는 세금의 글이 다릅니다")
    # 나라마다 값을 따로 매기는 가게: 보내지 않거나 배송비를 모르면 총액이 없다
    two = sums.door(data, [own("E", canada=110), own("E", canada=30)], sums.CANADA)
    need((two.delivery, two.total) == (0, "CA$147\u2013161"), f"함께 산 옷의 총액이 앱과 다릅니다: {two.total}")
    for thing, country, why in ((own("F", canada=899), sums.AUSTRALIA, "Not sent to Australia"), (own("E", canada=110), sums.UK, "Not checked for the UK"), (own("F", canada=40), sums.CANADA, "Not checked for Canada")):
        need(sums.door(data, [thing], country) is None, f"모르는 총액을 지어냈습니다: {country.title}")
        need(sums.no_door(data, thing, country) == why, f"총액이 없는 까닭이 앱과 다릅니다: {sums.no_door(data, thing, country)}")


# ───────────────────────── 페이지

class Page(html.parser.HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags, self.words, self.skip, self.h1, self.title = [], [], 0, 0, ""
        self.inside, self.marks, self.marking = None, [], False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        self.h1 += tag == "h1"
        if tag in ("script", "style"):
            self.skip += 1
            self.marking = a.get("type") == "application/ld+json"
        self.inside = tag

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        self.inside = None

    def handle_data(self, data):
        if self.inside == "title":
            self.title += data
        elif not self.skip:
            self.words.append(data)
        elif self.marking:  # 실행되지 않는, 검색 로봇이 읽는 표시(marks.py)
            self.marks.append(data)
        elif data.strip():
            wrong.append(f"페이지 안에 스크립트나 모양을 바로 적었습니다: {data.strip()[:60]}")

    @property
    def text(self):
        return re.sub(r"\s+", " ", " ".join(self.words))


# 우리가 할 수 없는 약속이나 광고 같은 말
BANNED = re.compile(r"guarante|100%|authenticity|lowest price|best price|cheapest price|risk[- ]free|act now|hurry|miracle|cures?\b|best[- ]?sell", re.I)
# 제휴 회사의 주소. 하나라도 들어오면 '지금은 아무도 돈을 주지 않는다'는 글과 Ad 표시를 함께 고쳐야 한다
PAID = re.compile(r"awin1\.com|linksynergy|rakuten|shareasale|partnerize|prf\.hn|commissionfactory|cfjump|goaffpro|uppromote|[?&](ref|aff|affiliate|utm_\w+|rfsn)=", re.I)


def look_marks(folder, pages, data):
    """검색 로봇이 읽는 표시가 사람이 보는 화면과 같은지. 화면에 없는 말이나 다른 값을 적으면 안 된다."""
    items = {i["id"]: i for i in data["items"]}
    seen = 0
    for p, page in pages.items():
        path = "/" + str(p.relative_to(folder).parent).replace(".", "").strip("/")
        path = path.rstrip("/") + "/"
        say = lambda what: wrong.append(f"{path}의 표시: {what}")  # noqa: E731, B023
        should = path == "/" and p.name == "index.html" or re.fullmatch(r"/(items|guides)/[^/]+/", path)
        if bool(page.marks) != bool(should):
            say("표시가 없습니다" if should else "표시가 있을 자리가 아닙니다")
        if not page.marks:
            continue
        seen += 1
        whole = "".join(page.marks)
        marked = json.loads(whole)
        need(marked["@context"] == "https://schema.org", f"{path}: @context")
        if BANNED.search(whole) or PAID.search(whole):
            say(f"쓰지 않기로 한 말이나 주소: {(BANNED.search(whole) or PAID.search(whole)).group(0)}")
        for word in ("aggregateRating", "review", "image"):
            if f'"{word}"' in whole:
                say(f"우리가 모르는 것을 적었습니다: {word}")
        for url in re.findall(rf'"{re.escape(build.BASE)}([^"#]*)(?:#[^"]*)?"', whole):
            to = folder / url.lstrip("/")
            if not (to / "index.html" if url.endswith("/") else to).is_file():
                say(f"없는 주소: {url}")
        text = re.sub("[\u2018\u2019]", "'", page.text)
        plain = lambda v: re.sub("[\u2018\u2019]", "'", v)  # noqa: E731
        for m in marked["@graph"]:
            if m["@type"] == "Article":
                for v in (m["headline"], m["author"]["name"], build.day(m["dateModified"])):
                    if plain(v) not in text:
                        say(f"화면에 없는 말: {v}")
            if m["@type"] == "Product":
                i = items[path.split("/")[2]]
                offers = m["offers"] if isinstance(m["offers"], list) else [m["offers"]]
                want = {("USD", i["price"])} if "price" in i else {({"canada": "CAD", "australia": "AUD"}[c], v) for c, v in i["local"].items() if c in ("canada", "australia")}
                got = {(o["priceCurrency"], float(o.get("price") or o["lowPrice"])) for o in offers}
                if got != want:
                    say(f"값이 목록과 다릅니다: {got}, 목록은 {want}")
                if any(o["url"] != i["url"] or o["seller"]["name"] != i["shop"] for o in offers):
                    say("파는 가게나 주소가 목록과 다릅니다")
                if m["countryOfOrigin"]["name"].removeprefix("South ") != i["madeIn"]:
                    say("제조국이 목록과 다릅니다")
                if any(("lowPrice" in o) != bool(i.get("from")) or ("availability" in o) != bool(i.get("soldOut")) for o in offers):
                    say("'부터'인 값이나 품절이 목록과 다릅니다")
                for v in (i["name"], i["maker"], m["description"], m["category"]):
                    if plain(html.unescape(v)) not in text:
                        say(f"화면에 없는 말: {v}")
    need(seen == len(items) + 1 + sum(p.parent.parent.name == "guides" for p in pages), f"표시가 있는 쪽이 {seen}쪽")


def look_feed(folder):
    """소식 목록(RSS)과 세로 그림. 안내 글마다 하나씩 있고, 적은 주소와 크기가 맞는지"""
    import pages as texts  # noqa: PLC0415
    items = tree.parse(folder / "guides.xml").getroot().findall("channel/item")
    need([i.findtext("link") for i in items] and {i.findtext("link") for i in items} == {f"{build.BASE}/guides/{g[0]}/" for g in texts.GUIDES}, "guides.xml의 글이 안내 글과 다릅니다")
    for i in items:
        name = i.findtext("link").split("/")[-2]
        need(not BANNED.search(i.findtext("title") + i.findtext("description")), f"guides.xml {name}: 쓰지 않기로 한 말")
        need((folder / "guides" / name / "index.html").is_file(), f"guides.xml {name}: 없는 쪽")
        box = i.find("enclosure")
        file = folder / box.get("url").removeprefix(build.BASE + "/")
        if not file.is_file() or int(box.get("length")) != file.stat().st_size:
            wrong.append(f"guides.xml {name}: 그림이 없거나 크기가 다릅니다")
            continue
        raw, at = file.read_bytes(), 2  # JPEG의 가로세로를 읽는다
        while raw[at + 1] not in (0xC0, 0xC1, 0xC2):
            at += 2 + int.from_bytes(raw[at + 2:at + 4], "big")
        size = int.from_bytes(raw[at + 7:at + 9], "big"), int.from_bytes(raw[at + 5:at + 7], "big")
        need(size == (1000, 1500), f"pins/{name}.jpg: {size}. 1000 x 1500이어야 합니다")


def look(folder, preview, data, sellers):
    pages = {p: Page(p.read_text(encoding="utf-8")) for p in sorted(folder.rglob("*.html"))}
    ids = {p: [a["id"] for _, a in page.tags if "id" in a] for p, page in pages.items()}
    used = set()
    for p, page in pages.items():
        at = p.relative_to(folder)
        say = lambda what: wrong.append(f"{at}: {what}")  # noqa: E731, B023
        meta = {a.get("name") or a.get("property"): a.get("content", "") for t, a in page.tags if t == "meta"}
        if page.h1 != 1:
            say(f"큰 제목이 {page.h1}개")
        if not 10 <= len(page.title) <= 90:
            say(f"제목 길이 {len(page.title)}: {page.title}")
        if not 20 <= len(meta.get("description", "")) <= 210:
            say(f"소개 길이 {len(meta.get('description', ''))}")
        for i in {i for i in ids[p] if ids[p].count(i) > 1}:
            say(f"같은 이름표가 둘: {i}")
        bad = BANNED.search(page.text) or BANNED.search(meta.get("description", ""))
        if bad:
            say(f"쓰지 않기로 한 말: {bad.group(0)}")
        if re.search(r"\b(None|nan|undefined)\b|\{\w*\}|__\w+__", page.text):
            say("채우지 못한 자리가 있습니다")
        for tag, a in page.tags:
            if "style" in a or any(k.startswith("on") for k in a):
                say(f"<{tag}>에 모양이나 동작을 바로 적었습니다(보안 규칙이 막습니다)")
            if tag == "img" and "alt" not in a:
                say(f"그림에 설명이 없습니다: {a.get('src')}")
            for key in ("href", "src"):
                url = a.get(key)
                if not url or url.startswith("mailto:"):
                    continue
                if re.match(r"https?:", url):
                    if tag == "link" and a.get("rel") == "canonical":
                        continue
                    if tag != "a":
                        say(f"밖에서 불러오는 파일: {url}")
                    if not url.startswith("https://"):
                        say(f"https가 아닌 주소: {url}")
                    if a.get("target") != "_blank" or a.get("rel") != "noopener":
                        say(f"새 탭으로 열리지 않는 바깥 주소: {url}")
                    if PAID.search(url):
                        say(f"수수료가 붙는 주소로 보입니다. Ad 표시와 수입 안내를 먼저 고치세요: {url}")
                    continue
                path, _, mark = url.partition("#")
                path = path.partition("?")[0]
                if not preview and path and not path.startswith("/"):
                    say(f"주소가 /로 시작하지 않습니다: {url}")
                    continue
                to = p if not path else (p.parent / path).resolve() if preview else folder / path.lstrip("/")
                if to.is_dir():
                    if preview:
                        say(f"파일 이름이 없는 주소: {url}")
                    to = to / "index.html"
                if not to.is_file():
                    say(f"없는 곳으로 이어집니다: {url}")
                elif mark and mark not in ids.get(to, []):
                    say(f"없는 자리로 이어집니다: {url}")
                else:
                    used.add(to)
    # 상품마다 페이지가 있고, 페이지의 값이 목록과 같은지
    for i in data["items"]:
        p = folder / "items" / i["id"] / "index.html"
        need(p in pages, f"상품 페이지가 없습니다: {i['id']}")
        if p in pages:
            text = pages[p].text
            for must in (sums.price_text(i), i["madeIn"], i["shop"], i["checkedAt"], i["maker"]):
                need(html.unescape(must) in text, f"{i['id']}: '{must}'이 페이지에 없습니다")
            need(any(a.get("href") == i["url"] for _, a in pages[p].tags), f"{i['id']}: 판매처 주소가 목록과 다릅니다")
    # 모양 파일이 부르는 글꼴과 그림
    for url in re.findall(r'url\("([^"]+)"\)', (folder / "assets/site.css").read_text(encoding="utf-8")):
        need((folder / "assets" / url.partition("?")[0]).is_file(), f"모양 파일이 없는 것을 부릅니다: {url}")
    left = {f for f in (folder / "assets").rglob("*") if f.is_file()} - used
    known = ("fonts/", "art/cloth.svg", "art/door.svg", "art/cloud.svg", "art/chilbo.svg", "art/quilt.svg", "art/check.svg", "art/wall.svg", "share.png", "check.js", "site.css", "pins/")  # 모양 파일이나 주소에서 부르는 것. pins는 guides.xml이 부른다(look_feed)
    unused = [str(f.relative_to(folder / "assets")) for f in sorted(left)]
    unused = [f for f in unused if not f.startswith(known)]
    need(not unused, f"아무 데서도 쓰지 않는 파일: {unused}")
    return pages


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--list", type=pathlib.Path)
    p.add_argument("--app", type=pathlib.Path)
    a = p.parse_args()
    list_file = a.list or build.find_list()
    sys.modules.setdefault("build", build)
    data = json.loads(list_file.read_text(encoding="utf-8"))
    sellers = json.loads((HERE / "data/sellers.json").read_text(encoding="utf-8"))
    facts = json.loads((HERE / "data/facts.json").read_text(encoding="utf-8"))

    same_as_app()

    # 앱과 같은 판매처 명단을 쓰는지
    if a.app:
        need(json.loads((a.app / "assets/data/sellers.json").read_text(encoding="utf-8")) == sellers, "판매처 명단이 앱의 것과 다릅니다")

    # 제조국의 근거가 적어 둔 곳의 주소인지, 상품이 정해 둔 판매처로 이어지는지
    hosts = {"Weverse Shop": "shop.weverse.io", "SMTOWN &STORE": "en.smtownandstore.com", "Musinsa": "www.musinsa.com", "OLIVE YOUNG Global": "global.oliveyoung.com", "OLIVE YOUNG Korea": "www.oliveyoung.co.kr", "Jolse": "jolse.com", "COKODIVE": "cokodive.com",
             "W Concept": "www.wconcept.com", "Boniik": "boniik.com.au", "SUSUMU": "thesusumu.com"}
    brands = {b["name"]: b for b in sellers["brands"]}
    for i in data["items"]:
        f = facts["items"].get(i["id"])
        if not f:
            wrong.append(f"{i['id']}: facts.json에 없습니다")
            continue
        if f.get("proof"):
            host = urllib.parse.urlparse(f["proof"]).hostname
            need(host == hosts.get(i["checkedAt"]), f"{i['id']}: 근거 주소({host})가 {i['checkedAt']}의 것이 아닙니다")
        site = facts["shops"][i["shop"]]["site"]
        host = urllib.parse.urlparse(i["url"]).hostname or ""
        need(host == site or host.endswith("." + site), f"{i['id']}: 상품 주소({host})가 {site}의 것이 아닙니다")
        need(i["section"] not in build.KOREAN_ONLY or i["madeIn"] == "Korea", f"{i['id']}: 한국산이 아닌 {i['section']}")
        # K팝 상품의 제조국은 소속사의 가게에서 확인한다. 상품마다 제조국을 적고 음반에 한터의 표시를 다는 OLIVE YOUNG Global은 그 상품 쪽을 근거로 쓸 수 있다
        need(i["section"] in build.KOREAN_ONLY or i["checkedAt"] != i["shop"] or (i["shop"] == "OLIVE YOUNG Global" and f.get("proof") == i["url"]),
             f"{i['id']}: 제조국을 소속사의 가게에서 확인하지 않았습니다")
        # 브랜드가 적어 둔 가게는 그 브랜드의 상품만 이어 준다
        if "named" in facts["shops"][i["shop"]]:
            b = brands.get(i["maker"], {"shops": []})
            need(i["maker"] in facts["shops"][i["shop"]]["named"] and any(x["name"] == i["shop"] for x in b["shops"]), f"{i['id']}: {i['maker']}이(가) {i['shop']}을(를) 판매처로 적었는지 확인하지 않았습니다")

    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t).resolve()
        site = build.build(t / "up", False, list_file)
        pages = look(t / "up", False, data, sellers)
        look_marks(t / "up", pages, data)
        look_feed(t / "up")
        build.build(t / "see", True, list_file)
        look(t / "see", True, data, sellers)
        sitemap = (t / "up/sitemap.xml").read_text(encoding="utf-8")
        need(sitemap.count("<loc>") == len(site.pages) == len(pages) - 1, "sitemap의 쪽수가 다릅니다")
        need(all(d <= str(datetime.date.today() + datetime.timedelta(1)) for d in re.findall("<lastmod>(.*?)</lastmod>", sitemap)), "sitemap에 오지 않은 날이 있습니다")
        for f in ("robots.txt", "_headers", "404.html", "assets/fonts/OFL.txt", "assets/share.png", "version.txt", f"{build.INDEXNOW}.txt"):
            need((t / "up" / f).is_file(), f"{f}이 없습니다")
        need("__SELLERS__" not in (t / "up/assets/check.js").read_text(encoding="utf-8"), "check.js에 판매처 명단이 들어가지 않았습니다")

        # 글에 쓴 한글이 줄인 글꼴에 모두 있는지
        have = set((HERE / "fonts/chars.txt.used").read_text(encoding="utf-8"))
        hangul = {c for page in pages.values() for c in page.text if "\uac00" <= c <= "\ud7a3" or "\u3130" <= c <= "\u318f"}
        need(hangul <= have, f"글꼴에 없는 한글: {''.join(sorted(hangul - have))} (fonts.py를 다시 돌리세요)")
        # 라틴 글꼴에 없는 글자
        latin = {c for page in pages.values() for c in page.text if ord(c) > 0x7E and c not in hangul}
        odd = {c for c in latin if not (0xA0 <= ord(c) <= 0xFF or c in "\u2013\u2014\u2018\u2019\u201c\u201d\u2022\u2026\u20ac\u2122\u2212")}
        need(not odd, f"글꼴에 없는 글자: {sorted(odd)}")

    if shutil.which("node"):
        r = subprocess.run(["node", str(HERE / "check_test.mjs")], capture_output=True, text=True)
        need(r.returncode == 0, "가게 확인 시험이 틀립니다:\n" + (r.stdout + r.stderr)[-1500:])
    else:
        print("node가 없어서 가게 확인 시험(check_test.mjs)은 건너뜁니다.")

    old = (datetime.date.today() - datetime.date.fromisoformat(site.oldest)).days
    if old > 10:
        print(f"가장 오래된 값을 본 지 {old}일이 지났습니다. 값과 배송비, 환율을 다시 보세요.")
    for name, shop in facts["shops"].items():
        ends, still = (shop.get("offer", {}).get(k) for k in ("ends", "still"))
        today = datetime.date.today()
        if ends and today > datetime.date.fromisoformat(ends) and (not still or today - datetime.date.fromisoformat(still) > datetime.timedelta(days=2)):
            print(f"{name}의 배송비 행사가 {ends}에 끝났습니다. 배송비(products.json의 door와 delivery, facts.json의 delivery와 offer)를 다시 보세요.")
    if wrong:
        print("\n".join(f"- {w}" for w in dict.fromkeys(wrong)))
        sys.exit(1)
    print(f"맞습니다. {len(site.pages)}쪽, 상품 {len(data['items'])}개, 값을 본 날 {site.oldest}부터 {site.seen}까지")


if __name__ == "__main__":
    main()
