#!/usr/bin/env python3
"""Подбор пароля/варианта KDF для Spb Wallet (.swl = SQLite).

KDF-варианты взяты из дизассемблера SpbCrypt::CCryptoSessionAES::Init:
  SHA1(пароль как UTF-16LE + 00 00) -> hex(нижний регистр) -> первые 32 байта = AES-256 ключ
Плюс C#-вариант (raw hash + повтор 12 байт) — как эталон альтернативы.
"""
import sqlite3, hashlib, struct, sys, itertools, unicodedata
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

DB = sys.argv[1] if len(sys.argv) > 1 else "/tmp/spb_demo/SpbWallet.swl"
HX = "0123456789abcdef"


def pw_bytes(pw: str) -> bytes:
    return (pw + "\x00").encode("utf-16-le")


def sha1(b: bytes) -> bytes:
    return hashlib.sha1(b).digest()


def kdf_hex32(pw, upper=False):
    h = sha1(pw_bytes(pw)).hex()
    if upper:
        h = h.upper()
    return h[:32].encode()


def kdf_hex_last(pw):
    return sha1(pw_bytes(pw)).hex()[32:64].encode()


def kdf_raw_cs(pw):
    h = sha1(pw_bytes(pw))
    return h + h[:12]


VARIANTS = {
    "hex32": kdf_hex32,
    "hex32-upper": lambda p: kdf_hex32(p, True),
    "raw-cs": kdf_raw_cs,
}


def dec(key, blob):
    ct = blob[4:]
    ct = ct[: len(ct) - len(ct) % 16]
    d = Cipher(algorithms.AES(key), modes.CBC(b"\x00" * 16)).decryptor()
    raw = d.update(ct) + d.finalize()
    pad = struct.unpack("<i", blob[:4])[0]
    if pad and 0 < pad <= len(raw) and pad % 2 == 0:
        raw = raw[: len(raw) - pad]
    try:
        return raw.decode("utf-16-le")
    except UnicodeDecodeError:
        return None


def score(s):
    if not s:
        return -5
    good = bad = 0
    for ch in s:
        cat = unicodedata.category(ch)
        if ch.isalnum() or ch in " .,-_:@/#()&+'\"!?*=+<>[]{}|№%$€₽;":
            good += 1
        elif cat.startswith("C") or cat in ("Co", "Cn", "Cs"):
            bad += 1
        else:
            bad += 0.5
    return (good - bad) / max(1, len(s))


con = sqlite3.connect(DB)
con.text_factory = bytes
blobs = []
for (t,) in con.execute("select name from sqlite_master where type='table'"):
    t = t.decode()
    cols = [r[1].decode() for r in con.execute(f"PRAGMA table_info('{t}')")]
    rows = con.execute(f"select * from '{t}'").fetchall()
    per_col = {}
    for row in rows:
        for cname, v in zip(cols, row):
            if isinstance(v, (bytes, bytearray)) and len(v) > 16:
                per_col.setdefault(cname, []).append(bytes(v))
    for cname, vals in per_col.items():
        for v in vals[:4]:
            blobs.append((t, cname, v))

print(f"blob-образцов: {len(blobs)} из {DB}")

PASSWORDS = ["", "demo", "Demo", "DEMO", "spb", "spbwallet", "SpbWallet", "SPB Wallet", "SPBWallet",
             "1234", "12345", "123456", "12345678", "0000", "1111", "password", "Password",
             "qwerty", "admin", "wallet", "Wallet", "test", "master", "letmein", "pass",
             "пароль", "Пароль", "йцукен", "1", "123", "8520", "2580"]

results = []
for name, fn in VARIANTS.items():
    for pw in PASSWORDS:
        key = fn(pw)
        scores, texts = [], []
        for t, c, v in blobs:
            s = dec(key, v)
            scores.append(score(s))
            if s:
                texts.append(s)
        avg = sum(scores) / len(scores)
        results.append((avg, name, pw, texts[:6]))

results.sort(reverse=True)
print("\n=== топ по правдоподобности ===")
for avg, name, pw, texts in results[:6]:
    print(f"{avg:+.3f}  kdf={name:<12} pw={pw!r}")
    for t in texts[:5]:
        print("      ", repr(t[:70]))
