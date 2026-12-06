#!/usr/bin/env python3
"""Проверка реального кошелька: целостность, все blob-ы, байт-в-байт ре-шифрование."""
import sqlite3, struct, hashlib, sys, json, zlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

db, pw = sys.argv[1], sys.argv[2]

key = hashlib.sha1((pw + "\x00").encode("utf-16-le")).digest()
key = key + key[:12]
def new_cipher():
    return Cipher(algorithms.AES(key), modes.ECB())


def dec_blob(b):
    pad = struct.unpack("<i", b[:4])[0]
    ct = b[4:]
    ct = ct[: len(ct) - len(ct) % 16]
    d = new_cipher().decryptor()
    raw = d.update(ct) + d.finalize()
    return (raw[: len(raw) - pad] if 0 < pad <= len(raw) else raw), pad


con = sqlite3.connect(db)
con.text_factory = bytes

integrity = con.execute("pragma integrity_check").fetchone()[0].decode()
print("integrity_check:", integrity)
print("page_size:", con.execute("pragma page_size").fetchone()[0],
      "| tables:", con.execute("select count(*) from sqlite_master where type='table'").fetchone()[0],
      "| file bytes:", __import__("os").path.getsize(db))

bad_utf, reenc_ok, reenc_bad, total = [], 0, [], 0
empty = 0
for (t,) in con.execute("select name from sqlite_master where type='table'"):
    t = t.decode()
    cols = [r[1].decode() for r in con.execute(f'PRAGMA table_info("{t}")')]
    for row in con.execute(f'select * from "{t}"'):
        for c, v in zip(cols, row):
            if not isinstance(v, (bytes, bytearray)) or len(v) < 20 or (len(v) - 4) % 16:
                continue
            total += 1
            b = bytes(v)
            raw, pad = dec_blob(b)
            try:
                s = raw.decode("utf-16-le")
            except UnicodeDecodeError:
                bad_utf.append(f"{t}.{c}")
                continue
            if not s.strip():
                empty += 1
            # обратное шифрование
            plain = s.encode("utf-16-le")
            padded = plain + b"\x00" * ((16 - len(plain) % 16) % 16)
            e = new_cipher().encryptor()
            ct = e.update(padded) + e.finalize()
            blob = struct.pack("<i", len(padded) - len(plain)) + ct
            if blob == b:
                reenc_ok += 1
            else:
                reenc_bad.append(f"{t}.{c}")

print(f"зашифрованных значений: {total}")
print(f"UTF-16 декодируются: {total - len(bad_utf)} | пустых: {empty}")
print(f"байт-в-байт ре-шифрование: {reenc_ok}/{total}")
if bad_utf[:5]:
    print("не декодируются:", bad_utf[:5])
if reenc_bad[:5]:
    print("не совпали:", reenc_bad[:5])
