#!/usr/bin/env python3
"""Confere se todo link interno do site (docs/) aponta para um arquivo que existe."""
import re, sys
from pathlib import Path
raiz = Path(sys.argv[1] if len(sys.argv) > 1 else "docs"); ruins = total = 0
for f in raiz.rglob("*.html"):
    for h in re.findall(r'(?:href|src)="([^"]*)"', f.read_text(encoding="utf-8")):
        if ":" in h or h.startswith("#"): continue
        total += 1
        if not (f.parent / h.split("#")[0]).resolve().is_file():
            ruins += 1; print("RUIM", f.relative_to(raiz), "->", repr(h))
print(f"{total} links internos conferidos, {ruins} ruins")
