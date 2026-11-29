#!/usr/bin/env python3
"""List C string literals that look like UI text: extract_strings.py <file.c> [...]"""
import re
import sys

LIT = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
SKIP = re.compile(r'^(?:[\w./%-]*\.(?:bin|ini|bmp|kip1?|kipm|bso|txt|log|nro|pak|json)|[A-Za-z0-9_]+=?|bootloader/.*|emuMMC/.*|%[^ ]*)$')

for path in sys.argv[1:]:
    seen = set()
    for n, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
        s = line.lstrip()
        if s.startswith(("//", "#include", "*", "/*")):
            continue
        for m in LIT.finditer(line):
            t = m.group(1)
            if not re.search(r"[A-Za-z]{2,}", t) or SKIP.match(t):
                continue
            if t in seen:
                continue
            seen.add(t)
            print(f"{n}\t{t}")
