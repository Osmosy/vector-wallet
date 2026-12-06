#!/usr/bin/env python3
"""Правки smali/манифеста под доступ файловых менеджеров к .swl (Vector Wallet).

1. Consts.<clinit>: каталог кошельков берём из com.spb.wallet.support.Storage.walletDir()
   (публичный Documents/Vector Wallet при разрешении, иначе приватный каталог).
2. WalletApplication.onCreate: один раз показываем системный экран «Доступ ко всем файлам».
3. AndroidManifest: MANAGE_EXTERNAL_STORAGE.
"""
import sys

BASE = sys.argv[1] if len(sys.argv) > 1 else "build/base"

# --- 1. Consts ---
p = f"{BASE}/smali/com/spb/wallet/Consts.smali"
s = open(p, encoding="utf-8").read()
old = """    invoke-static {}, Lcom/spb/wallet/WalletApplication;->instance()Lcom/spb/wallet/WalletApplication;

    move-result-object v1

    invoke-virtual {v1}, Lcom/spb/wallet/WalletApplication;->getFilesDir()Ljava/io/File;

    move-result-object v1
"""
new = """    invoke-static {}, Lcom/spb/wallet/WalletApplication;->instance()Lcom/spb/wallet/WalletApplication;

    move-result-object v1

    invoke-static {v1}, Lcom/spb/wallet/support/Storage;->walletDir(Landroid/content/Context;)Ljava/io/File;

    move-result-object v1
"""
n = s.count(old)
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print(f"Consts: заменено вызовов каталога — {n}")

# --- 2. WalletApplication.onCreate ---
p = f"{BASE}/smali/com/spb/wallet/WalletApplication.smali"
s = open(p, encoding="utf-8").read()
marker = """.method public onCreate()V
    .locals 5
"""
inject = """.method public onCreate()V
    .locals 5

    invoke-static {}, Lcom/spb/wallet/WalletApplication;->instance()Lcom/spb/wallet/WalletApplication;

    move-result-object v0

    invoke-static {v0}, Lcom/spb/wallet/support/Storage;->ensureExternalAccess(Landroid/content/Context;)V
"""
if "ensureExternalAccess" not in s:
    if marker not in s:
        raise SystemExit("onCreate в WalletApplication не найден")
    s = s.replace(marker, inject, 1)
    open(p, "w", encoding="utf-8").write(s)
    print("WalletApplication: вызов ensureExternalAccess добавлен")

# --- 3. Манифест ---
p = f"{BASE}/AndroidManifest.xml"
s = open(p, encoding="utf-8").read()
perm = 'android.permission.MANAGE_EXTERNAL_STORAGE'
if perm not in s:
    s = s.replace('<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE"/>',
                  '<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE"/>\n    '
                  '<uses-permission android:name="android.permission.MANAGE_EXTERNAL_STORAGE"/>', 1)
    open(p, "w", encoding="utf-8").write(s)
    print("манифест: MANAGE_EXTERNAL_STORAGE добавлен")
