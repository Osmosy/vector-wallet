#!/usr/bin/env python3
"""Быстрый перебор пароля демо-кошелька: PIN-ы и словарь, два режима AES."""
import sqlite3, hashlib, struct, sys, unicodedata
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

DB = sys.argv[1]
con = sqlite3.connect(DB)
con.text_factory = bytes
samples = []
for (t,) in con.execute("select name from sqlite_master where type='table'"):
    t = t.decode()
    cols = [r[1].decode() for r in con.execute(f"PRAGMA table_info('{t}')")]
    for row in con.execute(f"select * from '{t}' limit 30"):
        for cname, v in zip(cols, row):
            if isinstance(v, (bytes, bytearray)) and len(v) >= 20:
                samples.append(bytes(v))
samples = samples[:24]
print("samples:", len(samples))


def key_of(pw, upper=False):
    h = hashlib.sha1((pw + "\x00").encode("utf-16-le")).hexdigest()
    return (h.upper() if upper else h)[:32].encode()


def score(s):
    if not s:
        return -9
    ok = sum(1 for ch in s if ch.isalnum() or ch in " .,-_:@/#()&+'\"!?=*<>[]|№%$€₽;+")
    return (ok - (len(s) - ok)) / len(s)


def check(pw, upper=False, ecb=False):
    key = key_of(pw, upper)
    tot, texts = 0, []
    for b in samples:
        ct = b[4:]
        ct = ct[: len(ct) - len(ct) % 16]
        if len(ct) < 16:
            continue
        alg = modes.ECB() if ecb else modes.CBC(b"\x00" * 16)
        d = Cipher(algorithms.AES(key), alg).decryptor()
        raw = d.update(ct) + d.finalize()
        pad = struct.unpack("<i", b[:4])[0]
        if 0 < pad <= len(raw) and pad % 2 == 0:
            raw = raw[: len(raw) - pad]
        try:
            s = raw.decode("utf-16-le")
        except UnicodeDecodeError:
            s = None
        tot += score(s)
        if s:
            texts.append(s)
    return tot / max(1, len(samples)), texts


cands = []
for i in range(10000):
    cands.append("%04d" % i)
    cands.append("%d" % i)
for w in ["demo", "spb", "spbwallet", "wallet", "password", "qwerty", "admin", "1234", "12345",
          "123456", "1234567890", "secret", "master", "test", "пароль", "йцукен", "Пароль"]:
    cands.append(w)
    cands.append(w.capitalize())

best = []
for pw in cands:
    for upper in (False, True):
        for ecb in (False, True):
            sc, texts = check(pw, upper, ecb)
            best.append((sc, pw, upper, ecb, texts[:3]))
best.sort(reverse=True, key=lambda x: x[0])
print("\n=== топ-5 ===")
for sc, pw, up, ecb, texts in best[:5]:
    mode = ("ECB" if ecb else "CBC") + (" upper-hex" if up else "")
    print(f"{sc:+.3f} pw={pw!r} {mode}")
    for t in texts:
        print("    ", repr(t[:60]))

hit = [b for b in best if b[0] > 0.6]
print("\nсильных попаданий:", len(hit))
