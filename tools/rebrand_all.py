#!/usr/bin/env python3
"""Ребрендинг: заменить «SPB Wallet» на «Vector Wallet» во всех строковых ресурсах и манифесте."""
import glob, os, re, sys

PROJ = sys.argv[1] if len(sys.argv) > 1 else "build/base"
NEW = "Vector Wallet"
OLD = re.compile(r"SPB\s+Wallet|SPBWallet")
total = 0
files = 0
for p in glob.glob(os.path.join(PROJ, "res", "values*", "*.xml")) + [os.path.join(PROJ, "AndroidManifest.xml")]:
    s = open(p, encoding="utf-8").read()
    s2, n = OLD.subn(NEW, s)
    if n:
        open(p, "w", encoding="utf-8").write(s2)
        files += 1
        total += n
print(f"замен: {total} в {files} файлах")
