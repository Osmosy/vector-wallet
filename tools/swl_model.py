#!/usr/bin/env python3
"""Подбор модели шифрования на известном пароле демо-кошелька ("123" из WalletList.smali)."""
import sqlite3, hashlib, struct, itertools
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

DB = "/tmp/spb_demo/SpbWallet.swl"
PW = "123"
con = sqlite3.connect(DB)
con.text_factory = bytes

blobs = []
for (t,) in con.execute("select name from sqlite_master where type='table'"):
    t = t.decode()
    if "Template" not in t and "Category" not in t:
        continue
    cols = [r[1].decode() for r in con.execute(f"PRAGMA table_info('{t}')")]
    for row in con.execute(f"select * from '{t}' limit 8"):
        for c, v in zip(cols, row):
            if c in ("Name", "Description") and isinstance(v, (bytes, bytearray)) and len(v) > 20:
                blobs.append(bytes(v))
blobs = blobs[:20]
print("blob-ов:", len(blobs))

def sha1(x): return hashlib.sha1(x).digest()

pw_variants = {
    "utf16+nul": (PW + "\x00").encode("utf-16-le"),
    "utf16": PW.encode("utf-16-le"),
    "utf8+nul": (PW + "\x00").encode("utf-8"),
    "utf8": PW.encode(),
    "utf32le+nul": (PW + "\x00").encode("utf-32-le"),
}

keys = {}
for pn, pb in pw_variants.items():
    h = sha1(pb)
    hx = h.hex()
    keys[f"{pn}/hex32"] = hx[:32].encode()
    keys[f"{pn}/hex-byte16"] = bytes.fromhex(hx[:32])
    keys[f"{pn}/hex16"] = hx[:16].encode()
    keys[f"{pn}/raw20"] = h
    keys[f"{pn}/raw+rep"] = h + h[:12]
    keys[f"{pn}/sha256"] = hashlib.sha256(pb).digest()
    keys[f"{pn}/md5hex"] = hashlib.md5(pb).hexdigest().encode()

EXTRA = ["123", "SPBWallet", "spbwallet", ""]
for e in EXTRA:
    p2 = (e + "\x00").encode("utf-16-le")
    hx = sha1(p2).hex()
    keys[f"raw-pw={e!r}/hex32"] = hx[:32].encode()

def score(s):
    if not s:
        return -9
    ok = sum(1 for ch in s if ch.isalnum() or ch in " .,-_:@/#()&+'\"!?=*<>[]|№%$€₽;+")
    return (ok - (len(s) - ok)) / len(s)

def try_decode(raw, enc, pad, mode):
    if pad is not None and 0 < pad <= len(raw):
        cand = raw[: len(raw) - pad]
    else:
        cand = raw
    outs = []
    for e in enc:
        try:
            outs.append(cand.decode(e))
        except Exception:
            pass
    # PKCS7
    if raw and 1 <= raw[-1] <= 16:
        try:
            outs.append(raw[:-raw[-1]].decode("utf-16-le"))
        except Exception:
            pass
    return outs

results = []
for kn, key in keys.items():
    if len(key) not in (16, 24, 32):
        continue
    for mode_name in ("cbc0", "ecb"):
        m = modes.CBC(b"\x00" * 16) if mode_name == "cbc0" else modes.ECB()
        for enc in (("utf-16-le",), ("utf-16-be",), ("utf-8",)):
            scores = []
            sample = []
            for b in blobs:
                pad = struct.unpack("<i", b[:4])[0]
                ct = b[4:]
                ct = ct[: len(ct) - len(ct) % 16]
                if len(ct) < 16:
                    continue
                d = Cipher(algorithms.AES(key), m).decryptor()
                raw = d.update(ct) + d.finalize()
                for s in try_decode(raw, enc, pad, mode_name):
                    scores.append(score(s))
                    sample.append(s)
            if scores:
                results.append((sum(scores) / len(scores), kn, mode_name, enc[0], sample[:3]))

results.sort(reverse=True, key=lambda r: r[0])
for r in results[:8]:
    print(f"{r[0]:+.3f} key={r[1]:<22} {r[2]:<5} {r[3]}")
    for s in r[4]:
        print("     ", repr(s[:60]))
