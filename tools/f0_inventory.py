#!/usr/bin/env python3
"""Ф0: инвентаризация Spb Wallet — карта smali -> .so, хранилище, внешние API."""
import os, re, sys, json, collections

SMALI = sys.argv[1] if len(sys.argv) > 1 else "/tmp/spb_smali"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "docs", "F0-inventory.md")

files = []
for root, _, names in os.walk(SMALI):
    for n in names:
        if n.endswith(".smali"):
            files.append(os.path.join(root, n))
files.sort()

def cls_of(path):
    rel = os.path.relpath(path, SMALI)
    return rel[:-6].replace("/", ".")

# 1. нативные объявления
native = []   # (class, modifiers, signature)
NAT_RE = re.compile(r"^\.method\s+(.+?)\s+native\s+(\S+?)\(", re.M)
for f in files:
    txt = open(f, "r", errors="replace").read()
    for m in NAT_RE.finditer(txt):
        native.append((cls_of(f), m.group(1), m.group(2)))

# 2. вызовы нативных методов по имени
nat_names = sorted({n[2].split("(")[0] for n in native})
callers = collections.defaultdict(list)
namemap = {n[2].split("(")[0]: n for n in native}
INV_RE = re.compile(r"invoke-\w+(?:/range)?\s+\{[^}]*\},\s+(\S+?)->(\w+)\(")
for f in files:
    txt = open(f, "r", errors="replace").read()
    for m in INV_RE.finditer(txt):
        owner, meth = m.group(1), m.group(2)
        if meth in namemap:
            callers[meth].append((cls_of(f), owner))

# 3. loadLibrary + состояние
loader = []
for f in files:
    txt = open(f, "r", errors="replace").read()
    if "loadLibrary" in txt:
        consts = re.findall(r'const-string[^\n]*"([^"]+)"', txt)
        loader.append((cls_of(f), [c for c in consts if "lib" in c or "allet" in c]))

# 4. маркеры хранилища / API
MARKERS = {
    "storage": [r"getExternalStorageDirectory", r"getExternalFilesDir", r"getFilesDir",
                r"getDatabasePath", r"getDir\(", r"Environment\.", r"/sdcard"],
    "db": [r"openOrCreateDatabase", r"SQLiteDatabase", r"\.sqlite", r"\.db\b", r"mNativeHandle"],
    "filefmt": [r"\.swl", r"wallet\.", r"spbwlt"],
    "cloud": [r"dropbox", r"gdata", r"oauth", r"GoogleDrive", r"SyncAdapter"],
    "crypto": [r"javax/crypto", r"Cipher", r"MessageDigest", r"SecureRandom", r"AndroidKeyStore"],
    "ui_landscape": [r"screenOrientation", r"landscape"],
    "privacy": [r"FLAG_SECURE", r"setFlags\(0x2000", r"Preferences"],
}
hits = collections.defaultdict(list)
for f in files:
    txt = open(f, "r", errors="replace").read()
    c = cls_of(f)
    for k, pats in MARKERS.items():
        for p in pats:
            if re.search(p, txt):
                hits[k].append((c, p))
                break

# 5. размеры пакетов
pkgs = collections.Counter()
lines = collections.Counter()
for f in files:
    c = cls_of(f)
    pkg = ".".join(c.split(".")[:4])
    pkgs[pkg] += 1
    lines[pkg] += open(f, "r", errors="replace").read().count("\n")

with open(OUT, "w") as o:
    w = o.write
    w("# Ф0 — инвентаризация Spb Wallet (автогенерация)\n\n")
    w(f"Декомпил: `{SMALI}` — {len(files)} .smali файлов.\n\n")
    w("## 1. Нативные методы\n\n| Класс | Модификаторы | Метод | Вызовов | Кто вызывает |\n|---|---|---|---|---|\n")
    for cls, mods, sig in native:
        name = sig.split("(")[0]
        cs = callers.get(name, [])
        who = sorted({c for c, _ in cs})
        w(f"| `{cls}` | {mods} | `{sig}` | {len(cs)} | {', '.join('`%s`' % x for x in who[:4]) or '—'} |\n")
    w("\n## 2. Загрузчик библиотеки\n\n")
    for c, consts in loader:
        w(f"- `{c}` — строки: {consts}\n")
    w("\n## 3. Пакеты по объёму\n\n| Пакет | Классов | Строк smali |\n|---|---|---|\n")
    for pkg, n in lines.most_common(15):
        w(f"| {pkg} | {pkgs[pkg]} | {n} |\n")
    w("\n## 4. Маркеры (классы, где встречаются)\n\n")
    for k, lst in hits.items():
        w(f"### {k} — {len(lst)} файлов\n\n")
        cnt = collections.Counter(c for c, _ in lst)
        for c, n in cnt.most_common(12):
            w(f"- `{c}`\n")
        w("\n")
print("written", OUT)
