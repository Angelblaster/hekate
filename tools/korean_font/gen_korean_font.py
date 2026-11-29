#!/usr/bin/env python3
"""
Hocate/Nyx Korean font generator.

Renders Hangul glyphs (KS X 1001 2,350 syllables + every Hangul syllable used
in the translated sources) with Noto Sans CJK KR and appends them to Nyx's
res.pak. Also writes the C header that tells lv_font_korean.c where the data
lives inside res.pak.

Usage:
  python3 gen_korean_font.py --respak <original res.pak> --out <new res.pak> \
      --header <path to lv_font_korean_data.h> --src-root <hocate repo root> \
      [--font NotoSansCJK-Medium.ttc] [--font-index 1]

Data layout appended to res.pak (all little-endian, 4-byte aligned):
  header       : "NYXKOR01" + u32 glyph count + u32 reserved (checked by Nyx)
  for each size (20 px, then 30 px):
    unicode_list : u32[count + 1]   sorted code points, 0-terminated
    glyph_dsc    : u32[count]       (w_px & 0xFF) | (bitmap_offset << 8)
    bitmaps      : 4 bpp, row-major, ceil(w*4/8) bytes per row, h_px rows,
                   high nibble = left pixel (LVGL 5.3 format)
"""
import argparse
import os
import re
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

NYX_RES_SZ = 16 * 1024 * 1024
KOREAN_MAGIC = b"NYXKOR01"

# (name, line height h_px, font pixel size, baseline row)
# Baselines/sizes are tuned so Hangul sits centred on InterUI's cap height:
#   interui_20: caps on rows 4..15, interui_30: caps on rows 5..23.
SIZES = [
    ("20", 20, 16, 16),
    ("30", 30, 24, 24),
]


def ks_x_1001_hangul():
    out = []
    for hi in range(0xB0, 0xC9):
        for lo in range(0xA1, 0xFF):
            try:
                out.append(ord(bytes([hi, lo]).decode("euc-kr")))
            except UnicodeDecodeError:
                pass
    return out


def hangul_in_sources(root):
    found = set()
    for d, _, files in os.walk(root):
        if "/.git" in d or "/build" in d:
            continue
        for fn in files:
            if fn.endswith((".c", ".h")):
                try:
                    text = open(os.path.join(d, fn), encoding="utf-8").read()
                except UnicodeDecodeError:
                    continue
                found.update(ord(c) for c in text if 0xAC00 <= ord(c) <= 0xD7A3)
    return found


def render_size(font_path, font_index, h_px, px, baseline, codes):
    font = ImageFont.truetype(font_path, px, index=font_index)
    unicode_list, dsc, bitmaps = [], [], bytearray()
    for cp in codes:
        ch = chr(cp)
        w = int(round(font.getlength(ch)))
        img = Image.new("L", (w, h_px), 0)
        ImageDraw.Draw(img).text((0, baseline), ch, font=font, fill=255, anchor="ls")
        px_data = img.tobytes()
        off = len(bitmaps)
        if off >= (1 << 24):
            sys.exit("glyph bitmap offset overflow")
        row_bytes = (w * 4 + 7) // 8
        for y in range(h_px):
            row = bytearray(row_bytes)
            for x in range(w):
                v = px_data[y * w + x] >> 4  # 8 bit -> 4 bit
                if x & 1:
                    row[x >> 1] |= v
                else:
                    row[x >> 1] |= v << 4
            bitmaps += row
        unicode_list.append(cp)
        dsc.append((w & 0xFF) | (off << 8))
    return unicode_list, dsc, bytes(bitmaps)


def align(buf, a=16):
    while len(buf) % a:
        buf.append(0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--respak", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--header", required=True)
    ap.add_argument("--src-root", required=True)
    ap.add_argument("--font", default="/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc")
    ap.add_argument("--font-index", type=int, default=1, help="1 = Noto Sans CJK KR in the .ttc")
    a = ap.parse_args()

    base = bytearray(open(a.respak, "rb").read())
    codes = sorted(set(ks_x_1001_hangul()) | hangul_in_sources(a.src_root))

    pak = bytearray(base)
    align(pak, 0x1000)
    kr_base = len(pak)
    # Magic header so Nyx can tell whether this res.pak really carries the Korean font.
    pak += KOREAN_MAGIC + struct.pack("<II", len(codes), 0)
    defs = [f"#define KOREAN_RES_BASE        0x{kr_base:X}",
            f"#define KOREAN_GLYPH_CNT       {len(codes)}",
            f"#define KOREAN_UNICODE_FIRST   0x{codes[0]:X}",
            f"#define KOREAN_UNICODE_LAST    0x{codes[-1]:X}"]
    for name, h_px, px, baseline in SIZES:
        ul, dsc, bm = render_size(a.font, a.font_index, h_px, px, baseline, codes)
        align(pak)
        off_list = len(pak)
        pak += struct.pack(f"<{len(ul) + 1}I", *ul, 0)
        align(pak)
        off_dsc = len(pak)
        pak += struct.pack(f"<{len(dsc)}I", *dsc)
        align(pak)
        off_bm = len(pak)
        pak += bm
        defs += [f"#define KOREAN_{name}_H_PX         {h_px}",
                 f"#define KOREAN_{name}_LIST_OFF     0x{off_list:X}",
                 f"#define KOREAN_{name}_DSC_OFF      0x{off_dsc:X}",
                 f"#define KOREAN_{name}_BITMAP_OFF   0x{off_bm:X}"]
    align(pak)
    if len(pak) > NYX_RES_SZ:
        sys.exit(f"res.pak too big: {len(pak)} > {NYX_RES_SZ}")
    defs.append(f"#define KOREAN_RES_PAK_SIZE    0x{len(pak):X}")

    open(a.out, "wb").write(pak)
    hdr = ("/* Generated by tools/korean_font/gen_korean_font.py - do not edit.\n"
           f" * Original res.pak size: 0x{len(base):X}. Must match the res.pak shipped with this build. */\n"
           "#ifndef LV_FONT_KOREAN_DATA_H\n#define LV_FONT_KOREAN_DATA_H\n\n"
           + "\n".join(defs) + "\n\n#endif\n")
    open(a.header, "w").write(hdr)
    print(f"glyphs={len(codes)} res.pak {len(base)} -> {len(pak)} bytes")


if __name__ == "__main__":
    main()
