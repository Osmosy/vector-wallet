#!/usr/bin/env python3
"""Полный дамп Spb Wallet (.swl) в JSON. Модель шифрования подтверждена на демо-кошельке.

key  = SHA1(UTF-16LE(password + "\x00"))[20] + первые 12 байт хеша  -> 32 Б
AES-256-ECB (без IV, блочно)
blob = int32le(pad_bytes) + ciphertext(UTF-16LE text + нулевой паддинг)
"""
import sqlite3, hashlib, struct, sys, json, zlib

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def derive_key(password: str) -> bytes:
    h = hashlib.sha1((password + "\x00").encode("utf-16-le")).digest()
    return h + h[:12]


def decrypt(key: bytes, blob: bytes) -> bytes:
    ct = blob[4:]
    ct = ct[: len(ct) - len(ct) % 16]
    if not ct:
        return b""
    d = Cipher(algorithms.AES(key), modes.ECB()).decryptor()
    raw = d.update(ct) + d.finalize()
    pad = struct.unpack("<i", blob[:4])[0]
    if 0 < pad <= len(raw):
        raw = raw[: len(raw) - pad]
    return raw


def is_encrypted(v: bytes) -> bool:
    return len(v) >= 20 and (len(v) - 4) % 16 == 0


def text(key, blob):
    if blob is None:
        return None
    if not is_encrypted(blob):
        return blob.decode("utf-8", "replace")
    raw = decrypt(key, blob)
    try:
        return raw.decode("utf-16-le").rstrip("\x00")
    except UnicodeDecodeError:
        return "<не декодируется>"


def main(db_path, password, out_path):
    key = derive_key(password)
    con = sqlite3.connect(db_path)
    con.text_factory = bytes
    con.row_factory = sqlite3.Row

    def rows(table):
        cur = con.execute(f"select * from '{table}'")
        cols = [d[0] for d in cur.description]
        for r in cur:
            yield {c: r[i] for i, c in enumerate(cols)}

    def strval(v):
        if isinstance(v, (bytes, bytearray)):
            try:
                return bytes(v).decode("utf-8")
            except UnicodeDecodeError:
                return bytes(v).hex()
        return v

    out = {}
    cats = {}
    for r in rows("spbwlt_Category"):
        cid = strval(r["ID"])
        cats[cid] = {"id": cid, "name": text(key, r["Name"]), "parent": strval(r.get("ParentCategoryID"))}
    cards = []
    for r in rows("spbwlt_Card"):
        cid = strval(r["ID"])
        cards.append({
            "id": cid,
            "name": text(key, r["Name"]),
            "description": text(key, r["Description"]) if r.get("Description") else None,
            "category": cats.get(strval(r.get("ParentCategoryID")), {}).get("name"),
            "category_id": strval(r.get("ParentCategoryID")),
            "template_id": strval(r.get("TemplateID")),
            "fields": [],
        })
    by_id = {c["id"]: c for c in cards}
    for r in rows("spbwlt_CardFieldValue"):
        cid = strval(r.get("CardID"))
        if cid in by_id:
            by_id[cid]["fields"].append({
                "template_field_id": strval(r.get("TemplateFieldID")),
                "value": text(key, r.get("ValueString")),
            })
    templates = []
    for r in rows("spbwlt_Template"):
        templates.append({"id": strval(r["ID"]), "name": text(key, r["Name"]),
                          "description": text(key, r["Description"]) if r.get("Description") else None,
                          "fields": []})
    tbyid = {t["id"]: t for t in templates}
    for r in rows("spbwlt_TemplateField"):
        tid = strval(r.get("TemplateID"))
        if tid in tbyid:
            tbyid[tid]["fields"].append({"id": strval(r["ID"]), "name": text(key, r["Name"]),
                                         "type": r.get("FieldTypeID")})
    attachments = []
    for r in rows("spbwlt_CardAttachment"):
        data = r.get("Data")
        info = {"card_id": strval(r.get("CardID")), "name": text(key, r["Name"]), "size": None}
        if isinstance(data, (bytes, bytearray)) and is_encrypted(data):
            raw = decrypt(key, bytes(data))
            info["size"] = len(raw)
            try:
                info["unpacked"] = len(zlib.decompress(raw))
            except Exception:
                pass
        attachments.append(info)

    out = {"wallet": db_path, "categories": list(cats.values()), "cards": cards,
           "templates": templates, "attachments": attachments}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"категорий: {len(cats)}, карточек: {len(cards)}, шаблонов: {len(templates)}, "
          f"вложений: {len(attachments)}")
    print("категории:", [c["name"] for c in cats.values()][:10])
    print("шаблоны:", [t["name"] for t in templates][:12])
    for c in cards[:5]:
        print(" карточка:", c["name"], "| категория:", c["category"], "| полей:", len(c["fields"]))
    print("json:", out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "/tmp/wallet_dump.json")
