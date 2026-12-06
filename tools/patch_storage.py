#!/usr/bin/env python3
"""Vector Wallet: убрать зависимость от внешней памяти в Consts.<clinit>.
Было: new File(Environment.getExternalStorageDirectory(), "/SPB Wallets/")
Стало: new File(WalletApplication.instance().getFilesDir(), "/wallets/")
Scoped storage в Android 11+ не даёт старому коду писать в /sdcard без прав,
а кошелёк — приватные данные, которым место в /data/data/<pkg>/files.
"""
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "build/base/smali/com/spb/wallet/Consts.smali"
src = open(path, encoding="utf-8").read()

old_invoke = """    invoke-static {}, Landroid/os/Environment;->getExternalStorageDirectory()Ljava/io/File;

    move-result-object v1
"""
new_invoke = """    invoke-static {}, Lcom/spb/wallet/WalletApplication;->instance()Lcom/spb/wallet/WalletApplication;

    move-result-object v1

    invoke-virtual {v1}, Lcom/spb/wallet/WalletApplication;->getFilesDir()Ljava/io/File;

    move-result-object v1
"""

n = src.count(old_invoke)
src = src.replace(old_invoke, new_invoke)
src = src.replace('"/SPB Wallets/"', '"/wallets/"')
src = src.replace('"/SPB Wallets/Attachments/"', '"/wallets/attachments/"')
open(path, "w", encoding="utf-8").write(src)
print(f"заменено обращений к внешней памяти: {n}")
