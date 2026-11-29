#!/usr/bin/env python3
"""
Apply Korean translations to Nyx sources.

  apply_translations.py <repo root> [--check]

For each tools/korean_font/translations/<name>.c.txt, every "< original" /
"> Korean" pair replaces the exact C literal "original" with "Korean" in
nyx/nyx_gui/frontend/<name>.c (or nyx/nyx_gui/<name>.c). Line endings are
preserved. Pairs are validated so a translation can't break the program:
  * printf conversions (%d, %s, %02X ...) must be identical and in the same order
  * colour codes (#RRGGBB) must be identical and in the same order, and the
    number of '#' must match (LVGL recolor markers)
  * the number of \\n line breaks must match (info panes align columns by line)
  * leading control bytes (\\2xx button-matrix flags) and leading spaces must match
--check validates only (no file is written).
Write {SP} for a significant trailing space (editors strip them).
"""
import glob
import os
import re
import sys

FMT = re.compile(r"%[-+ 0#]*(?:\d+|\*)?(?:\.\d+)?(?:hh|h|ll|l|z)?[diouxXcsp%]")
COLOR = re.compile(r"#[0-9A-Fa-f]{6}")
LEAD = re.compile(r"^((?:\\[0-7]{3})*)( *)")


# Code changes needed for UTF-8 text (applied together with the translations so a
# fresh upstream tree only needs: core patch without frontend + this script).
CODE_FIXES = [
    # Label positions are counted in characters with UTF-8, not bytes.
    ("fe_emmc_tools.c", "strlen(lv_label_get_text(gui->label_info))",
     "lv_txt_get_encoded_length(lv_label_get_text(gui->label_info))"),
    ("fe_emummc_tools.c", "strlen(lv_label_get_text(gui->label_info))",
     "lv_txt_get_encoded_length(lv_label_get_text(gui->label_info))"),
    # Symbols are 3 bytes in UTF-8 (1 byte before): skip symbol + 2 spaces properly.
    ("gui_emmc_tools.c", 'SYMBOL_UPLOAD"  Backup ", win_label+3);',
     'SYMBOL_UPLOAD"  Backup ", win_label + strlen(SYMBOL_DOT) + 2); // Skip symbol (1 byte ASCII / 3 bytes UTF-8) + 2 spaces.'),
]


def parse(path):
    pairs, cur = [], None
    for n, line in enumerate(open(path, encoding="utf-8").read().split("\n"), 1):
        if line.startswith("< "):
            cur = (line[2:].replace("{SP}", " "), n)
        elif line.startswith("> "):
            if cur is None:
                sys.exit(f"{path}:{n}: '>' without '<'")
            pairs.append((cur[0], line[2:].replace("{SP}", " "), cur[1]))
            cur = None
        elif line.startswith("#") or not line.strip():
            continue
        else:
            sys.exit(f"{path}:{n}: bad line")
    return pairs


def validate(src, dst):
    errs = []
    if FMT.findall(src) != FMT.findall(dst):
        errs.append(f"format specifiers differ {FMT.findall(src)} vs {FMT.findall(dst)}")
    if COLOR.findall(src) != COLOR.findall(dst):
        errs.append("colour codes differ")
    if src.count("#") != dst.count("#"):
        errs.append(f"'#' count differs ({src.count('#')} vs {dst.count('#')})")
    if src.count("\\n") != dst.count("\\n"):
        errs.append(f"line count (\\n) differs ({src.count(chr(92) + 'n')} vs {dst.count(chr(92) + 'n')})")
    if LEAD.match(src).groups() != LEAD.match(dst).groups():
        errs.append("leading control bytes/spaces differ")
    if '"' in dst.replace('\\"', ""):
        errs.append("unescaped quote")
    if dst.endswith("\\") and not dst.endswith("\\\\"):
        errs.append("trailing backslash")
    return errs


def main():
    root = sys.argv[1]
    check = "--check" in sys.argv
    bad = 0
    tdir = os.path.join(root, "tools/korean_font/translations")
    for tfile in sorted(glob.glob(os.path.join(tdir, "*.c.txt"))):
        name = os.path.basename(tfile)[:-4]
        target = os.path.join(root, "nyx/nyx_gui/frontend", name)
        if not os.path.exists(target):
            target = os.path.join(root, "nyx/nyx_gui", name)
        data = open(target, "rb").read().decode("utf-8")
        total = 0
        for fname, a, b in CODE_FIXES:
            if fname == name and a in data:
                data = data.replace(a, b)
                print(f"{name}: code fix applied ({a[:40]}...)")
        for src, dst, n in parse(tfile):
            errs = validate(src, dst)
            lit = '"' + src + '"'
            cnt = data.count(lit)
            if cnt == 0 and ('"' + dst + '"') not in data:
                errs.append("original literal not found in source")
            for e in errs:
                print(f"{os.path.basename(tfile)}:{n}: {e}\n    {src}")
                bad += 1
            if not errs:
                data = data.replace(lit, '"' + dst + '"')
                total += cnt
        if not check:
            open(target, "wb").write(data.encode("utf-8"))
        print(f"{name}: {total} literal(s) translated")
    if bad:
        sys.exit(f"{bad} problem(s)")


if __name__ == "__main__":
    main()
