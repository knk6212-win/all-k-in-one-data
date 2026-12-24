#!/usr/bin/env python3
"""v1/products.json이 앱과 맞는지 본다. 올리기 전에 돌리고, 올린 뒤 GitHub에서도 한 번 더 돈다.

사용: python3 tool/check.py
어긋난 것이 있으면 하나씩 적고 실패로 끝난다.
"""
import datetime
import json
import os
import pathlib
import re
import struct
import subprocess
import sys
from urllib.parse import parse_qs, urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]
LIST = ROOT / "v1" / "products.json"
GOODS = ROOT / "v1" / "goods"

# 앱(products.dart의 shops)이 열어 주는 공식 판매처. 앱은 이 밖의 주소를 받지 않는다.
SHOPS = {
    "COKODIVE": "cokodive.com",
    "haruharu wonder": "haruharuwonder.com",
    "OLIVE YOUNG Global": "global.oliveyoung.com",
}
SECTIONS = {"albums", "sticks", "beauty"}

# 첫 앱에 그림까지 들어 있는 상품. 그 뒤에 더한 상품은 added와 그림이 있어야 한다.
FIRST = set("""
bts-arirang-living-legend enhypen-sin-parallel-world boynextdoor-home bts-light-stick-4
seventeen-light-stick-3 le-sserafim-light-stick bts-light-stick-4-cradle cortis-light-stick-cradle
haruharu-barrier-essence haruharu-cleansing-oil haruharu-facial-oil haruharu-bakuchiol-eye-cream
haruharu-hyaluronic-toner haruharu-soft-cleansing-gel torriden-dive-in-serum-set
dr-althea-345-relief-cream aestura-atobarrier-365 unove-hair-mask-double bioheal-boh-3d-lifting
laneige-lip-sleeping-mask
""".split())

MUST = {"id", "section", "maker", "name", "note", "price", "shop", "checkedAt", "madeIn", "url"}
MAY = {"from", "unscented", "low", "added", "priced", "checked"}

bad = []


def day(text, where):
    """2026-12-23 꼴이고 아직 오지 않은 날이 아닌지"""
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    try:
        d = datetime.date.fromisoformat(text)
    except (TypeError, ValueError):
        bad.append(f"{where}: 날짜가 아닙니다: {text!r}")
        return
    if d > today:
        bad.append(f"{where}: 아직 오지 않은 날입니다: {text}")


def before(now):
    """바로 앞에 올라가 있던 목록"""
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout
    for commit in git("log", "--format=%H", "--", "v1/products.json").split():
        old = git("show", f"{commit}:v1/products.json")
        if old != now:
            return json.loads(old)
    return None


def picture(path, where):
    if not path.exists():
        bad.append(f"{where}: 그림이 없습니다: {path.relative_to(ROOT)}")
        return
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        bad.append(f"{where}: PNG가 아닙니다")
        return
    w, h = struct.unpack(">II", data[16:24])
    if w != h or not 200 <= w <= 512 or len(data) > 60_000:
        bad.append(f"{where}: 그림은 한 변 200~512의 정사각형, 60KB까지입니다({w}x{h}, {len(data)}바이트)")


def main():
    now = LIST.read_text(encoding="utf-8")
    d = json.loads(now)
    if set(d) != {"rev", "checked", "delivery", "bundle", "items"}:
        bad.append(f"맨 바깥 칸이 다릅니다: {sorted(d)}")
    day(d["checked"], "checked")

    old = before(now)
    if not isinstance(d["rev"], int) or d["rev"] < 1 or (old and d["rev"] <= old["rev"]):
        bad.append(f"rev는 고칠 때마다 1씩 올려야 합니다(앞 {old and old['rev']}, 지금 {d['rev']})")

    ids = [p.get("id") for p in d["items"]]
    if len(ids) != len(set(ids)):
        bad.append("같은 id가 두 번 있습니다")
    if len(ids) < 10:
        bad.append(f"상품이 {len(ids)}개뿐입니다. 목록이 잘린 것이 아닌지 보세요")

    for p in d["items"]:
        where = p.get("id", "id 없는 상품")
        if MUST - set(p) or set(p) - MUST - MAY:
            bad.append(f"{where}: 빠진 칸 {sorted(MUST - set(p))}, 모르는 칸 {sorted(set(p) - MUST - MAY)}")
            continue
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", p["id"]):
            bad.append(f"{where}: id는 영어 소문자, 숫자, 붙임표만 씁니다")
        if p["section"] not in SECTIONS:
            bad.append(f"{where}: 모르는 분류 {p['section']}")
        if p["section"] == "beauty" and p["madeIn"] != "Korea":
            bad.append(f"{where}: 화장품은 한국산만 넣습니다({p['madeIn']})")
        if not (isinstance(p["price"], (int, float)) and p["price"] > 0 and round(p["price"], 2) == p["price"]):
            bad.append(f"{where}: 값이 이상합니다: {p['price']}")
        for name in ("maker", "name", "note", "shop", "checkedAt", "madeIn"):
            if not isinstance(p[name], str) or not p[name].strip():
                bad.append(f"{where}: {name}이(가) 비어 있습니다")
        for name in ("added", "priced", "checked"):
            if name in p:
                day(p[name], f"{where} {name}")
        url = urlsplit(p["url"])
        if url.scheme != "https" or url.netloc != SHOPS.get(p["shop"]):
            bad.append(f"{where}: {p['shop']}의 주소가 아닙니다: {p['url']}")
        if set(parse_qs(url.query, keep_blank_values=True)) - {"prdtNo"}:
            bad.append(f"{where}: 주소에 꼬리표가 붙어 있습니다. 이 앱 버전은 수수료 링크를 받지 않습니다")
        if p["shop"] not in d["delivery"]:
            bad.append(f"{where}: {p['shop']}의 배송비 안내가 없습니다")
        if re.search(r"\bsun\b|sunscreen|\bspf\b|\bpa\+", f"{p['name']} {p['note']}".lower()):
            bad.append(f"{where}: 선크림은 나라마다 의약품일 수 있어 넣지 않습니다")
        if p["id"] not in FIRST:
            if "added" not in p:
                bad.append(f"{where}: 새 상품에는 올린 날(added)을 적습니다")
            picture(GOODS / f"{p['id']}.png", where)

    b = d["bundle"]
    pair = [p for p in d["items"] if p["id"] in b["items"]]
    if len(b["items"]) != 2 or len(pair) != 2 or len({p["shop"] for p in pair}) != 1:
        bad.append("묶음은 목록에 있는, 판매처가 같은 상품 두 개여야 합니다")
    elif sum(p["price"] for p in pair) < 50:
        bad.append("묶음 값이 US$50보다 적어 배송비가 줄지 않습니다")

    for text in bad:
        print(f"::error::{text}" if "GITHUB_ACTIONS" in os.environ else f"어긋남: {text}")
    if bad:
        sys.exit(1)
    print(f"맞습니다. rev {d['rev']}, 상품 {len(ids)}개")


if __name__ == "__main__":
    main()
