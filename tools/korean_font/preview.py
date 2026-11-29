#!/usr/bin/env python3
"""
Render text the way Nyx's LVGL font chain would (InterUI 8bpp + Korean 4bpp),
reading glyphs straight from a generated res.pak. Used to check alignment.

Usage: preview.py <res.pak> <repo root> <out.png> <size 20|30> "line 1" ["line 2" ...]
"""
import re
import struct
import sys

from PIL import Image

respak, root, out, size = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
lines = sys.argv[5:]
pak = open(respak, "rb").read()
h = int(size)

src = open(f"{root}/bdk/libs/lvgl/lv_fonts/interui_{size}.c", encoding="utf-8").read()
latin_base = int(re.search(r"NYX_RES_ADDR \+ (0x[0-9A-Fa-f]+)", src).group(1), 16)
block = src.split("#elif", 1)[1].split("#endif", 1)[0]
latin = [(int(w), int(i)) for w, i in re.findall(r"w_px = (\d+),\s*\.glyph_index = (\d+)", block)]

hdr = open(f"{root}/bdk/libs/lvgl/lv_fonts/lv_font_korean_data.h").read()
d = {k: int(v, 0) for k, v in re.findall(r"#define (\w+)\s+(\S+)", hdr) if v[0].isdigit()}
cnt = d["KOREAN_GLYPH_CNT"]
klist = struct.unpack_from(f"<{cnt}I", pak, d[f"KOREAN_{size}_LIST_OFF"])
kdsc = struct.unpack_from(f"<{cnt}I", pak, d[f"KOREAN_{size}_DSC_OFF"])
kbm = d[f"KOREAN_{size}_BITMAP_OFF"]
kidx = {cp: i for i, cp in enumerate(klist)}


def glyph(ch):
    cp = ord(ch)
    if 32 <= cp <= 126:
        w, off = latin[cp - 32]
        return w, [pak[latin_base + off + r * w: latin_base + off + (r + 1) * w] for r in range(h)]
    if cp in kidx:
        v = kdsc[kidx[cp]]
        w, off = v & 0xFF, v >> 8
        rb = (w * 4 + 7) // 8
        rows = []
        for r in range(h):
            raw = pak[kbm + off + r * rb: kbm + off + (r + 1) * rb]
            rows.append(bytes(((raw[x >> 1] >> (0 if x & 1 else 4)) & 0xF) * 17 for x in range(w)))
        return w, rows
    return 0, []


LETTER_SPACE = 1
width = max(sum(glyph(c)[0] + LETTER_SPACE for c in ln) for ln in lines) + 20
img = Image.new("L", (width, (h + 6) * len(lines) + 20), 30)
for li, ln in enumerate(lines):
    x, y = 10, 10 + li * (h + 6)
    for c in ln:
        w, rows = glyph(c)
        for r, row in enumerate(rows):
            for cx, v in enumerate(row):
                if v:
                    img.putpixel((x + cx, y + r), max(30, v))
        x += w + LETTER_SPACE
img = img.resize((img.width * 2, img.height * 2), Image.NEAREST)
img.save(out)
print("saved", out)
