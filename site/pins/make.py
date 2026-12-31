"""핀터레스트에 올릴 세로 그림(1000 x 1500)을 만든다. 안내 글 하나에 하나.

  python3 site/pins/make.py [글 이름 ...]

크롬과 Playwright가 있는 컴퓨터에서만 돌린다(홈페이지를 만드는 곳에서는 돌리지 않는다). 글을 고쳐 사실이 달라졌으면 그 그림도 다시 만든다.
그림에는 값을 적지 않는다. 핀은 몇 해 동안 돌아다니는데 값은 바뀐다. 가수의 사진과 로고도 넣지 않는다.
"""
import base64
import html
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SITE = HERE.parent
SKY = {"home": ("#CFE7EC", "#EAF3EE"), "check": ("#F8E3B4", "#FCF1D6"), "ask": ("#DAD3F0", "#EEEAF6"), "picks": ("#F8DADD", "#FCEDE6")}

# 글: (하늘색, 그림, 제목, 꼴, 줄들). 꼴 words는 한글과 뜻, steps는 차례가 있는 것, facts는 이름과 설명, lead는 한 문장
PINS = {
    "cost-to-your-door": ("home", "parcel", "What a parcel from Korea costs in Canada and Australia", "facts", [
        ("Delivery", "by weight, or one flat price"), ("Sales tax", "Canada 5\u201315%, Australia 10%"), ("Courier fee", "can come on top in Canada")]),
    "kpop-album-versions": ("check", "album", "K-pop album versions: what is in the box", "facts", [
        ("Photobook", "a CD, a photo book and cards"), ("Compact", "a CD in a smaller pack"), ("Jewel Case", "a CD and a thin booklet"),
        ("Smart Album", "no CD: you play it on your phone")]),
    "light-stick-checklist": ("ask", "stick", "Before you buy an official light stick, look at five things", "steps", [
        "The version", "The country", "The batteries", "The concert", "The delivery cost"]),
    "bts-melbourne-sydney": ("ask", "calendar", "BTS in Melbourne and Sydney: the light stick to bring", "facts", [
        ("Ver.4", "is the one that connects"), ("Melbourne", "10, 12 and 13 February 2027"), ("Sydney", "20 and 21 February 2027")]),
    "official-kpop-shops": ("ask", "disc", "How to tell whether a K-pop shop is official", "steps", [
        "Start from the agency\u2019s website", "Look for the shop on public lists", "Compare the item with the agency\u2019s page"]),
    "smtown-global-shop": ("check", "lanterns", "SMTOWN GLOBAL SHOP has closed", "lead", [
        "What it says about open orders, and where you can buy goods of SM artists now"]),
    "made-in-korea": ("home", "house", "Was it made in Korea? The words to look for", "words", [
        ("제조국", "Country of manufacture"), ("원산지", "Origin"), ("한국, 대한민국", "Korea"), ("중국", "China")]),
    "korean-skincare-label": ("picks", "bottle", "How to read the label of Korean skincare", "words", [
        ("사용기한", "Use by"), ("까지", "Until"), ("제조", "Made on"), ("전성분", "All ingredients"), ("향료", "Fragrance")]),
    "korean-skincare-sellers": ("picks", "bride", "How to check a seller of Korean skincare", "steps", [
        "Find the brand\u2019s own list of shops", "Remember: a list covers one brand", "On a marketplace, see who sells it"]),
    "yesstyle-jolse-stylevana": ("picks", "mapae", "Are YesStyle, Jolse and Stylevana official sellers of K-beauty?", "lead", [
        "Five Korean brands publish their sellers. We put the lists side by side"]),
    "problem-with-an-order": ("picks", "hurt", "A parcel from Korea is late, damaged or wrong", "steps", [
        "Film it while you open it", "Tell the shop fast. Some give you only 7 days", "Send photos and the order number"]),
}


def data(path, kind):
    return f"data:{kind};base64," + base64.b64encode(path.read_bytes()).decode()


def font(weight, name, more=""):
    return f'@font-face {{ font-family: "Gothic A1"; font-weight: {weight}; src: url("{data(SITE / "fonts" / name, "font/woff2")}") format("woff2"); {more} }}'


KO = "unicode-range: U+3130-318F, U+AC00-D7A3;"
CSS = "\n".join([font(500, "gothic-a1-500.woff2"), font(700, "gothic-a1-700.woff2"), font(900, "gothic-a1-900.woff2"),
                 font(500, "gothic-a1-ko-500.woff2", KO), font(700, "gothic-a1-ko-700.woff2", KO), font(900, "gothic-a1-ko-700.woff2", KO)]) + """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1000px; height: 1500px; font: 500 38px/1.35 "Gothic A1"; color: #3B3F5C; overflow: hidden; }
.pin { position: relative; width: 1000px; height: 1500px; padding: 64px 72px 0; }
.logo { display: flex; align-items: center; gap: 18px; font-weight: 900; font-size: 38px; color: #232745; }
.logo img { width: 84px; height: 84px; }
h1 { margin-top: 40px; font-weight: 900; font-size: 92px; line-height: 1.04; letter-spacing: -.02em; color: #232745; text-wrap: balance; }
h1.long { font-size: 80px; }
.rows { margin-top: 48px; list-style: none; }
.rows li { display: flex; align-items: baseline; gap: 28px; padding: 17px 0; border-top: 3px solid rgba(35, 39, 69, .14); }
.rows b { flex: none; font-weight: 700; color: #232745; }
.facts b { width: 250px; }
.steps b { width: 40px; color: #2F4E96; font-weight: 900; }
.words b { width: 330px; font-size: 50px; line-height: 1.1; color: #2F4E96; }
.lead { margin-top: 40px; font-size: 48px; line-height: 1.32; text-wrap: balance; }
.rail { position: absolute; left: 72px; right: 72px; bottom: 750px; height: 3px; background: rgba(35, 39, 69, .14); }
.art { position: absolute; right: 56px; bottom: 128px; height: 520px; }
.art.low { height: 430px; }
.art.lower { height: 370px; }
.art.hang { bottom: 190px; height: 560px; }
.saek { position: absolute; left: 0; right: 0; bottom: 112px; height: 44px; background:
  linear-gradient(transparent 28px, #0000 28px),
  repeating-linear-gradient(90deg, #F3AEB8 0 125px, #97D3C6 125px 250px, #F7D67C 250px 375px, #C2B0E2 375px 500px, #EADFC4 500px 625px, #9DBDE8 625px 750px, #F8C39A 750px 875px, #BCDB9C 875px 1000px) 0 100% / 100% 16px no-repeat,
  repeating-linear-gradient(90deg, #F7C8CE 0 125px, #BAE2D8 125px 250px, #FAE5A3 250px 375px, #D5C8EB 375px 500px, #F9EFD9 500px 625px, #BDD3F0 625px 750px, #FBD7B6 750px 875px, #D2E6B8 875px 1000px); }
.foot { position: absolute; left: 0; right: 0; bottom: 0; height: 112px; padding: 0 72px; display: flex; align-items: center; justify-content: space-between; background: #232745; color: #fff; font-weight: 700; font-size: 36px; }
.foot span { font-weight: 500; font-size: 30px; color: #DDD3EF; }
"""


def page(name):
    sky, art, title, kind, rows = PINS[name]
    e = html.escape
    if kind == "lead":
        body = f'<p class="lead">{e(rows[0])}</p><div class="rail"></div>'
    elif kind == "steps":
        body = '<ul class="rows steps">' + "".join(f"<li><b>{n}</b><span>{e(t)}</span></li>" for n, t in enumerate(rows, 1)) + "</ul>"
    else:
        body = f'<ul class="rows {kind}">' + "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in rows) + "</ul>"
    top, mid = SKY[sky]
    how = "hang" if art in ("lanterns", "mapae") else "lower" if len(rows) > 4 and kind == "words" else "low" if len(rows) > 3 else ""
    return f"""<!DOCTYPE html><meta charset="utf-8"><style>{CSS}</style>
<div class="pin" id="pin">
<div class="logo"><img src="{data(SITE / "art/brand.webp", "image/webp")}" alt="">All K in One</div>
<h1{' class="long"' if len(title) > 46 else ''}>{e(title)}</h1>
{body}
<img class="art {how}" src="{data(SITE / f"art/{art}.webp", "image/webp")}" alt="">
<div class="saek"></div>
<div class="foot">all-k-in-one.pages.dev<span>Guides to buying from Korea</span></div>
</div>
<style>.pin {{ background: linear-gradient({top}, {mid} 45%, #FFFAEF 85%); }}</style>"""


def main():
    from playwright.sync_api import sync_playwright
    names = sys.argv[1:] or list(PINS)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        tab = b.new_page(viewport={"width": 1000, "height": 1500})
        for name in names:
            tab.set_content(page(name), wait_until="load")
            tab.evaluate("document.fonts.ready")
            tab.wait_for_timeout(200)
            boxes = tab.evaluate("""() => { const r = s => { const e = document.querySelector(s); return e && e.getBoundingClientRect(); };
                const t = r('.rows') || r('.lead'), a = r('.art'); return [Math.round(t.bottom), Math.round(a.top), document.documentElement.scrollWidth]; }""")
            file = HERE / f"{name}.jpg"
            tab.screenshot(path=str(file), type="jpeg", quality=88)
            print(f"{name}: {file.stat().st_size // 1024}KB, 글의 끝 {boxes[0]}, 그림의 위 {boxes[1]}")
        b.close()


if __name__ == "__main__":
    main()
