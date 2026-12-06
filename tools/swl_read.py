#!/usr/bin/env python3
"""Читалка Spb Wallet (.swl = SQLite) — проверка криптоформата.

Крипто (по konste/SpbWalletExport + CypherUtil.java):
  key = SHA1(UTF-16LE(password + "\x00\x00")) -> 20 Б, добивается первыми 12 Б хеша до 32
  AES-256-CBC, IV = 16 нулевых байт, без паддинга PKCS (паддинг свой)
  blob = int32le(padding_bytes) + ciphertext(UTF-16LE text + padding)
"""
import sqlite3, hashlib, struct, sys, json

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

DB = sys.argv[1] if len(sys.argv) > 1 else "/tmp/spb_demo/SpbWallet.swl"


def derive_key(password: str) -> bytes:
    data = (password + "\x00").encode("utf-16-le")
    h = hashlib.sha1(data).digest()          # 20 байт
    return h + h[:12]                         # 32 байта


def aes_cbc(key: bytes):
    return Cipher(algorithms.AES(key), modes.CBC(b"\x00" * 16))


def dec_raw(key: bytes, blob: bytes) -> bytes:
    ct = blob[4:]
    ct = ct[: len(ct) - len(ct) % 16]
    d = aes_cbc(key).decryptor()
    return d.update(ct) + d.finalize()


def dec_str(key: bytes, blob: bytes):
    if blob is None:
        return None
    pad = struct.unpack("<i", blob[:4])[0]
    raw = dec_raw(key, blob)
    if pad and pad % 2 == 0 and pad <= len(raw):
        raw = raw[: len(raw) - pad]
    try:
        return raw.decode("utf-16-le")
    except UnicodeDecodeError:
        return None


def plausible(s) -> bool:
    if s is None:
        return False
    if not s:
        return True
    printable = sum(1 for ch in s if ch.isprintable() or ch in "\n\r\t")
    return printable / len(s) > 0.9


con = sqlite3.connect(DB)
con.text_factory = bytes


def schema():
    out = []
    for name, sql in con.execute("select name, sql from sqlite_master where type='table' order by name"):
        out.append((name.decode(), (sql or b"").decode(errors="replace")))
    return out


def sample_blobs(limit=6):
    """Имена таблиц + колонки + пара blob-значений для проверки пароля."""
    res = []
    for name, _ in schema():
        cols = [r[1].decode() for r in con.execute(f"PRAGMA table_info('{name}')")]
        typed = []
        for c in cols:
            t = [r[2] for r in con.execute(f"PRAGMA table_info('{name}')") if r[1].decode() == c][0]
            typed.append((c, (t or b"").decode()))
        row = con.execute(f"select * from '{name}' limit 1").fetchone()
        if row:
            for (c, t), v in zip(typed, row):
                if isinstance(v, (bytes, bytearray)) and len(v) > 12:
                    res.append((name, c, bytes(v)))
    return res[:limit]


if __name__ == "__main__":
    print("=== schema ===")
    for n, s in schema():
        first = s.replace("\n", " ")[:180]
        print(f"{n}: {first}")
    print("\n=== проба паролей ===")
    blobs = sample_blobs(8)
    print(f"blob-образцов: {len(blobs)}")
    candidates = ["", "demo", "spbwallet", "spb", "password", "1234", "12345", "wallet", "SPB Wallet", "test"]
    for pw in candidates:
        key = derive_key(pw)
        ok, texts = 0, []
        for t, c, v in blobs:
            s = dec_str(key, v)
            if plausible(s) and s and s.strip():
                ok += 1
                texts.append((t, c, s[:40]))
        if ok:
            print(f"пароль {pw!r}: {ok}/{len(blobs)} правдоподобных")
            for x in texts[:4]:
                print("   ", x)
