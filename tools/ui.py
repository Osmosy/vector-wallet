#!/usr/bin/env python3
"""Мини-автоматизация UI через adb: dump / tap по тексту / tap по resource-id / список элементов.

Использование:
  ui.py dump                — печать дерева (текст, id, bounds)
  ui.py tap "Create a new Wallet"
  ui.py tapid button_ok
  ui.py shot <файл.png>
"""
import subprocess, sys, time
import xml.etree.ElementTree as ET

PKG = "com.spb.wallet"


def sh(*args, **kw):
    return subprocess.run(["adb", *args], capture_output=True, text=True, **kw).stdout


def dump(path="/tmp/ui.xml"):
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    out = subprocess.run(["adb", "exec-out", "cat", "/sdcard/ui.xml"], capture_output=True, text=True).stdout
    if not out.strip():
        return None
    open(path, "w", encoding="utf-8").write(out)
    return ET.fromstring(out)


def walk(root):
    for n in root.iter("node"):
        yield n


def bounds(n):
    b = n.get("bounds", "")
    x1, y1, x2, y2 = (int(v) for v in b.replace("][", ",").strip("[]").split(","))
    return (x1 + x2) // 2, (y1 + y2) // 2, (x2 - x1), (y2 - y1)


def show(root):
    for n in walk(root):
        t = n.get("text") or ""
        rid = n.get("resource-id") or ""
        cls = n.get("class") or ""
        if t or rid:
            x, y, w, h = bounds(n)
            print(f"{cls.split('.')[-1]:<12} {rid.split('/')[-1]:<22} {t[:40]!r:<44} ({x},{y}) {w}x{h}")


def find(root, text=None, rid=None):
    for n in walk(root):
        if text is not None and n.get("text") == text:
            return n
        if rid is not None and n.get("resource-id") == rid:
            return n
    # частичное совпадение
    for n in walk(root):
        if text is not None and text.lower() in (n.get("text") or "").lower():
            return n
    return None


def tap_text(text, exact=False):
    root = dump()
    n = find(root, text=text) if not exact else None
    if n is None:
        print("не найдено:", text)
        show(root)
        return 1
    x, y, _, _ = bounds(n)
    sh("shell", "input", "tap", str(x), str(y))
    print(f"tap {text!r} -> {x},{y}")
    return 0


def tap_id(rid):
    root = dump()
    n = find(root, rid=rid)
    if n is None:
        print("не найдено id:", rid)
        show(root)
        return 1
    x, y, _, _ = bounds(n)
    sh("shell", "input", "tap", str(x), str(y))
    print(f"tap id={rid} -> {x},{y}")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "dump"
    if cmd == "dump":
        show(dump())
    elif cmd == "tap":
        sys.exit(tap_text(sys.argv[2]))
    elif cmd == "tapid":
        sys.exit(tap_id(sys.argv[2]))
    elif cmd == "shot":
        data = subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout
        open(sys.argv[2], "wb").write(data)
        print("saved", sys.argv[2], len(data))
    else:
        print(__doc__)
