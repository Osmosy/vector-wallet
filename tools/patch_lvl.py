#!/usr/bin/env python3
"""Нейтрализация LVL (лицензирование Google Play) — старый клиент падает на Android 5+
с "Service Intent must be explicit". Патчим LicenseChecker.check(): сразу allow()."""
import re, sys

path = sys.argv[1]
src = open(path, encoding="utf-8").read()
sig = ".method public final declared-synchronized a(Lcom/android/vending/licensing/LicenseCheckerCallback;)V"
start = src.index(sig)
end = src.index(".end method", start) + len(".end method")
new = sig + """
    .locals 1

    invoke-static {}, Landroid/os/Looper;->myLooper()Landroid/os/Looper;

    move-result-object v0

    if-nez v0, :cond_0

    invoke-static {}, Landroid/os/Looper;->prepare()V

    :cond_0
    invoke-interface {p1}, Lcom/android/vending/licensing/LicenseCheckerCallback;->a()V

    return-void
.end method"""
src = src[:start] + new + src[end:]
open(path, "w", encoding="utf-8").write(src)
print("LicenseChecker.check -> allow(): патч применён")
