#!/usr/bin/env python3
"""홈페이지에 쓰는 글자만 남긴 글꼴을 만든다. 새 한글을 글에 넣었을 때만 다시 돌린다(fonttools와 brotli가 있어야 한다).

사용: python3 site/fonts.py <Gothic A1 원본이 있는 폴더> <만든 홈페이지 폴더>...
"""
import pathlib
import re
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "fonts"
LATIN = [*range(0x20, 0x7F), *range(0xA0, 0x100), 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x20AC, 0x2122, 0x2212]


def loosen(font):
    """'OLIVE YOUNG'처럼 Y 앞의 띄어쓰기를 거의 없애 버리는 짝을 뺀다."""
    if "GPOS" not in font:
        return
    space = font.getBestCmap().get(0x20)
    for lookup in font["GPOS"].table.LookupList.Lookup:
        for sub in lookup.SubTable:
            sub = getattr(sub, "ExtSubTable", sub)
            if sub.LookupType == 2 and sub.Format == 1 and space in sub.Coverage.glyphs:
                pairs = sub.PairSet[sub.Coverage.glyphs.index(space)]
                pairs.PairValueRecord = [r for r in pairs.PairValueRecord if r.SecondGlyph != "Y"]
                pairs.PairValueCount = len(pairs.PairValueRecord)


def cut(source, chars, name):
    font = TTFont(source)
    have = set(font.getBestCmap())
    options = subset.Options(flavor="woff2", layout_features=["kern", "liga", "ccmp", "mark", "mkmk", "locl"], name_IDs=[0, 1, 2, 3, 4, 5, 6, 13, 14], notdef_outline=True)
    s = subset.Subsetter(options)
    s.populate(unicodes=[c for c in chars if c in have])
    s.subset(font)
    loosen(font)
    font.flavor = "woff2"
    font.save(OUT / name)
    print(name, (OUT / name).stat().st_size, "바이트,", "없는 글자:", "".join(chr(c) for c in chars if c not in have and c != 0xAD) or "없음")


def main():
    files, built = pathlib.Path(sys.argv[1]), [pathlib.Path(p) for p in sys.argv[2:]]
    text = "".join(re.sub(r"<[^>]+>", " ", f.read_text(encoding="utf-8")) for d in built for f in d.rglob("*.html"))
    hangul = sorted({ord(c) for c in text if 0xAC00 <= ord(c) <= 0xD7A3 or 0x3130 <= ord(c) <= 0x318F})
    OUT.mkdir(exist_ok=True)
    for w in (500, 700, 900):
        cut(files / f"gothic-a1-latin-{w}-normal.woff2", LATIN, f"gothic-a1-{w}.woff2")
    for w in (500, 700):
        cut(files / f"gothic-a1-korean-{w}-normal.woff2", hangul, f"gothic-a1-ko-{w}.woff2")
    (OUT / "chars.txt.used").write_text("".join(map(chr, hangul)), encoding="utf-8")


if __name__ == "__main__":
    main()
