#!/usr/bin/env python3
"""홈페이지에 쓰는 그림 네 장을 만든다. 앱 화면이나 표어가 바뀌었을 때만 다시 돌린다(Pillow와 크롬이 있어야 한다).

- app-check.png, app-alerts.png: 스토어 그림에서 휴대폰 화면만 잘라 낸 것
- share.png: 누가 이 홈페이지의 주소를 보냈을 때 함께 보이는 그림(1200x630)
- icon-180.png: 아이폰의 바로 가기 그림
사용: python3 site/pictures.py
"""
import pathlib

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
STORE = HERE.parent / "store"
OUT = HERE / "pictures"


def main():
    OUT.mkdir(exist_ok=True)
    for name, new in (("screen-3-official-shop", "app-check"), ("screen-4-alerts", "app-alerts")):
        im = Image.open(STORE / f"{name}.png").convert("RGB").crop((90, 343, 990, 2143))
        im.resize((728, 1456), Image.LANCZOS).quantize(200, dither=Image.Dither.NONE).save(OUT / f"{new}.png")
    art = (HERE / "art").as_uri()
    font = (HERE / "fonts").as_uri()
    stripes = "#F3AEB8 0 75px,#97D3C6 75px 150px,#F7D67C 150px 225px,#C2B0E2 225px 300px,#EADFC4 300px 375px,#9DBDE8 375px 450px,#F8C39A 450px 525px,#BCDB9C 525px 600px"
    share = f"""<!DOCTYPE html><meta charset="utf-8"><style>
@font-face{{font-family:G;font-weight:900;src:url({font}/gothic-a1-900.woff2)}}@font-face{{font-family:G;font-weight:700;src:url({font}/gothic-a1-700.woff2)}}
*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;position:relative;overflow:hidden;font-family:G;color:#232745;background:linear-gradient(#CFE7EC,#EAF3EE 60%,#FFFAEF)}}
.e{{position:absolute;right:0;top:0;height:604px}}.t{{position:absolute;left:72px;top:92px;width:690px}}.l{{display:flex;align-items:center;gap:14px;font-weight:900;font-size:40px}}
h1{{font-weight:900;font-size:86px;line-height:1.02;letter-spacing:-.025em;margin-top:38px}}p{{font-weight:700;font-size:31px;line-height:1.4;margin-top:30px;color:#3B3F5C}}
.s{{position:absolute;left:0;bottom:0;width:100%;height:26px;background:repeating-linear-gradient(90deg,{stripes})}}</style>
<img class="e" src="{art}/eave.svg"><div class="t"><div class="l"><img src="{art}/brand.svg" width="84" height="84">All K in One</div>
<h1>Korean goods, checked before you buy</h1><p>K-pop goods, skincare and gifts from Korea</p></div><div class="s"></div>"""
    page_file = OUT / "share.html"
    page_file.write_text(share, encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
        page = b.new_page(viewport={"width": 1200, "height": 630})
        page.goto(page_file.as_uri())
        page.wait_for_timeout(400)
        page.screenshot(path=OUT / "share.png")
        page.set_viewport_size({"width": 180, "height": 180})
        page.set_content(f'<style>*{{margin:0}}</style><img src="{(HERE / "art/icon.svg").as_uri()}" width="180" height="180">')
        page.goto((HERE / "art/icon.svg").as_uri())
        page.evaluate("document.documentElement.setAttribute('width','180');document.documentElement.setAttribute('height','180')")
        page.screenshot(path=OUT / "icon-180.png")
        b.close()
    page_file.unlink()
    im = Image.open(OUT / "share.png").convert("RGB")
    im.quantize(256, dither=Image.Dither.NONE).save(OUT / "share.png")
    for f in sorted(OUT.glob("*.png")):
        print(f.name, Image.open(f).size, f.stat().st_size)


if __name__ == "__main__":
    main()
