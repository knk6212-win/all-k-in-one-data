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

# 목록에 올릴 수 있는 공식 판매처. 앱(products.dart의 shops)은 자기가 아는 판매처와 분류의 상품만 보여 주고 나머지는 건너뛴다.
# Jolse와 분류 goods, gifts는 앱 0.5.0부터 보인다. 홈페이지에는 모두 나온다.
SHOPS = {
    "COKODIVE": "cokodive.com",
    "haruharu wonder": "haruharuwonder.com",
    "OLIVE YOUNG Global": "global.oliveyoung.com",
    "Jolse": "jolse.com",
}
SECTIONS = {"albums", "sticks", "goods", "beauty", "gifts"}
KOREAN_ONLY = {"beauty": "화장품", "gifts": "한국 선물"}  # 한국산만 넣는 분류. K팝 공식 상품은 다른 나라에서 만들었으면 그 나라를 적는다.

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
MAY = {"from", "unscented", "low", "added", "priced", "checked", "send", "soldOut", "natural"}

# 총액을 보여 주는 나라. 상품값이 나오는 곳에 배송비와 세금을 더한 값도 함께 보여야 해서, 세 나라가 모두 있어야 한다.
COUNTRIES = {"uk", "canada", "australia"}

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


def number(x, low, high):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and low <= x <= high


def door(d):
    """집까지의 총액을 셈하는 자료(앱의 door.dart). 하나라도 어긋나면 앱은 총액을 아예 보여 주지 않는다."""
    if set(d) != {"seen", "rates", "taxes", "shops"}:
        bad.append(f"door의 칸이 다릅니다: {sorted(d)}")
        return
    day(d["seen"], "door seen")
    rates = d["rates"]
    if set(rates) != {"day", "from"} | COUNTRIES or not all(number(rates[c], 0.3, 3) for c in COUNTRIES):
        bad.append(f"환율이 이상합니다. 1달러가 그 나라 돈으로 얼마인지 적습니다: {rates}")
    else:
        day(rates["day"], "환율의 날")
    if set(d["taxes"]) != COUNTRIES:
        bad.append(f"세금에 적힌 나라가 다릅니다: {sorted(d['taxes'])}")
        return
    for c, tax in d["taxes"].items():
        p = tax.get("percent")
        if not (isinstance(p, list) and len(p) == 2 and all(number(x, 0, 40) for x in p) and p[0] <= p[1]):
            bad.append(f"{c}: 세금은 [가장 낮은 %, 가장 높은 %]로 적습니다: {p}")
        if not tax.get("name") or not isinstance(tax.get("withDelivery"), bool):
            bad.append(f"{c}: 세금의 이름(name)과 배송비에도 붙는지(withDelivery)를 적습니다")
        for name in ("free", "duty"):
            if name in tax and not number(tax[name], 1, 10_000):
                bad.append(f"{c}: {name}이(가) 이상합니다: {tax[name]}")
    if set(d["shops"]) != set(SHOPS):
        bad.append(f"배송을 적은 판매처가 다릅니다: {sorted(d['shops'])}")
        return
    for shop, s in d["shops"].items():
        steps = s.get("steps", [[0, 0]])
        if not s.get("by"):
            bad.append(f"{shop}: 무엇으로 보내는지(by)를 적습니다")
        if (not steps or steps[0][0] != 0 or [x[0] for x in steps] != sorted({x[0] for x in steps})
                or not all(number(x[1], 0, 100) for x in steps)):
            bad.append(f"{shop}: steps는 [상품값, 배송비]를 0부터 차례로 적습니다: {steps}")
        if set(s.get("adds", [])) - COUNTRIES:
            bad.append(f"{shop}: adds에 모르는 나라가 있습니다: {s['adds']}")


def delivery(d, shop, total):
    """[total]어치를 살 때의 배송비. 무게로 정하는 판매처면 None"""
    steps = d["door"]["shops"][shop].get("steps")
    return steps and [cost for start, cost in steps if start <= total][-1]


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
    if set(d) - {"sellers"} != {"rev", "checked", "delivery", "door", "bundle", "items"}:
        bad.append(f"맨 바깥 칸이 다릅니다: {sorted(d)}")
    if "sellers" in d:
        # 앱에 든 공식 판매처 목록을 통째로 대신한다. 처음 쓸 때 앱의 check_test.dart로도 맞춰 본다.
        if set(d["sellers"]) != {"official", "brands"}:
            bad.append("sellers에는 official과 brands를 모두 적습니다")
    day(d["checked"], "checked")
    if "door" in d:
        door(d["door"])
    if bad:
        return finish(d)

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
        if p["section"] in KOREAN_ONLY and p["madeIn"] != "Korea":
            bad.append(f"{where}: {KOREAN_ONLY[p['section']]}은 한국산만 넣습니다({p['madeIn']})")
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
        elif "steps" not in d["door"]["shops"][p["shop"]]:
            send = p.get("send") or {}
            if set(send) != COUNTRIES or not all(number(x, 5, 150) for x in send.values()):
                bad.append(f"{where}: {p['shop']}의 상품에는 세 나라까지의 배송비(send)를 적습니다: {send}")
        if "soldOut" in p and p["soldOut"] is not True:
            bad.append(f"{where}: 품절이 아니면 soldOut을 지웁니다")
        if "natural" in p and not (isinstance(p["natural"], str) and re.fullmatch(r"[A-Z][^\n]{5,80}\.", p["natural"])):
            bad.append(f"{where}: natural에는 무엇이 들었는지 짧은 영어 문장 하나를 적습니다: {p['natural']!r}")
        if p["section"] == "beauty" and re.search(r"\bsun\b|sunscreen|\bspf\b|\bpa\+", f"{p['name']} {p['note']}".lower()):
            bad.append(f"{where}: 선크림은 나라마다 의약품일 수 있어 넣지 않습니다")
        if p["id"] not in FIRST:
            if "added" not in p:
                bad.append(f"{where}: 새 상품에는 올린 날(added)을 적습니다")
            picture(GOODS / f"{p['id']}.png", where)

    b = d["bundle"]
    pair = [p for p in d["items"] if p["id"] in b["items"]]
    if len(b["items"]) != 2 or len(pair) != 2 or len({p["shop"] for p in pair}) != 1:
        bad.append("묶음은 목록에 있는, 판매처가 같은 상품 두 개여야 합니다")
    elif delivery(d, pair[0]["shop"], sum(p["price"] for p in pair)) != 0:
        bad.append("이 두 개를 함께 사도 배송비가 없어지지 않습니다")
    finish(d)


def finish(d):
    for text in bad:
        print(f"::error::{text}" if "GITHUB_ACTIONS" in os.environ else f"어긋남: {text}")
    if bad:
        sys.exit(1)
    print(f"맞습니다. rev {d['rev']}, 상품 {len(d['items'])}개")


if __name__ == "__main__":
    main()
