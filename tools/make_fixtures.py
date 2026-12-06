#!/usr/bin/env python3
"""Готовит фикстуры для проверки Java-реализации: table, column, hex(blob), plaintext."""
import sqlite3, struct, hashlib

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

DB = "/tmp/spb_demo/SpbWallet.swl"
OUT = "build/test/blobs.tsv"

key = hashlib.sha1(("123" + "\x00").encode("utf-16-le")).digest()
key = key + key[:12]

con = sqlite3.connect(DB)
con.text_factory = bytes
rows = []
for (t,) in con.execute("select name from sqlite_master where type='table'"):
    t = t.decode()
    cols = [r[1].decode() for r in con.execute(f'PRAGMA table_info("{t}")')]
    for row in con.execute(f'select * from "{t}"'):
        for c, v in zip(cols, row):
            if isinstance(v, (bytes, bytearray)) and len(v) >= 20 and (len(v) - 4) % 16 == 0:
                b = bytes(v)
                pad = struct.unpack("<i", b[:4])[0]
                d = Cipher(algorithms.AES(key), modes.ECB()).decryptor()
                raw = d.update(b[4:]) + d.finalize()
                if 0 < pad <= len(raw):
                    raw = raw[: len(raw) - pad]
                plain = raw.decode("utf-16-le")
                rows.append((t, c, b.hex(), plain))

with open(OUT, "w", encoding="utf-8") as f:
    for t, c, h, p in rows:
        f.write(f"{t}\t{c}\t{h}\t{p.replace(chr(10), '\\n')}\n")
print("сохранено blob-ов:", len(rows), "| пример:", rows[0][0], rows[0][1], repr(rows[0][3][:30]))
