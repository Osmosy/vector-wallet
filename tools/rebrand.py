#!/usr/bin/env python3
"""Ребрендинг: app_name во всех локалях + имя файла/версия в манифесте (apktool-проект)."""
import glob, os, re, sys

PROJ = sys.argv[1] if len(sys.argv) > 1 else "build/base"
NEW = "Vector Wallet"

changed = []
for p in glob.glob(os.path.join(PROJ, "res", "values*", "strings.xml")):
    s = open(p, encoding="utf-8").read()
    s2, n = re.subn(r'(<string name="app_name">)([^<]*)(</string>)', r"\g<1>" + NEW + r"\g<3>", s)
    if n:
        open(p, "w", encoding="utf-8").write(s2)
        changed.append((os.path.relpath(p, PROJ), n))
print(f"файлов с app_name: {len(changed)}")
for c in changed[:5]:
    print("  ", c)

# имя приложения в манифесте — через ресурс, но на всякий случай проверим
man = os.path.join(PROJ, "AndroidManifest.xml")
m = open(man, encoding="utf-8").read()
if "SPB Wallet" in m:
    open(man, "w", encoding="utf-8").write(m.replace("SPB Wallet", NEW))
    print("манифест: заменено SPB Wallet -> Vector Wallet")
