#!/usr/bin/env python3
"""Правки под «открыть .swl из любой папки» + регистрация экрана запроса доступа.

1. FolderPathSelectActivity: extra "start folder" игнорируется → список начинается с корня
   внешней памяти (/storage/emulated/0), видно Download, Documents, любую папку.
2. В режимах открытия кошелька строка с текущим путём показывается (была скрыта): меняем
   только регистр v3, который сразу переустанавливается для следующего виджета. Класть
   собственные v0/v1 нельзя — в v1 лежит Intent, метод падает с NPE.
3. AndroidManifest: activity com.spb.wallet.support.PermissionActivity.
"""
import sys

BASE = sys.argv[1] if len(sys.argv) > 1 else "build/base"

p = f"{BASE}/smali/com/spb/wallet/FolderPathSelectActivity.smali"
s = open(p, encoding="utf-8").read()

# --- 1. стартовый каталог ---
if '"vw-start-folder"' not in s:
    n = s.count('const-string v0, "start folder"')
    s = s.replace('const-string v0, "start folder"', 'const-string v0, "vw-start-folder"')
    print(f"браузер: стартовый каталог → корень памяти (заменено {n})")

# --- 2. показать путь (без добавления новых регистров) ---
bad = """
    iget-object v0, p0, Lcom/spb/wallet/FolderPathSelectActivity;->a:Landroid/widget/TextView;

    const/4 v1, 0x0

    invoke-virtual {v0, v1}, Landroid/widget/TextView;->setVisibility(I)V
"""
if bad in s:
    s = s.replace(bad, "\n")
    print("браузер: откачена неудачная вставка (портила v1 = Intent)")

old = """    iget-object v0, p0, Lcom/spb/wallet/FolderPathSelectActivity;->a:Landroid/widget/TextView;

    invoke-virtual {v0, v3}, Landroid/widget/TextView;->setVisibility(I)V
"""
new = """    iget-object v0, p0, Lcom/spb/wallet/FolderPathSelectActivity;->a:Landroid/widget/TextView;

    const/4 v3, 0x0

    invoke-virtual {v0, v3}, Landroid/widget/TextView;->setVisibility(I)V
"""
n = s.count(old)
if n and new not in s:
    s = s.replace(old, new)
    print(f"браузер: строка пути показана ({n})")

# v3 переиспользуется для второго виджета — возвращаем ему 8, иначе станет видимой
# и панель кнопок (LinearLayout b).
old_b = """    iget-object v0, p0, Lcom/spb/wallet/FolderPathSelectActivity;->b:Landroid/widget/LinearLayout;

    invoke-virtual {v0, v3}, Landroid/widget/LinearLayout;->setVisibility(I)V
"""
new_b = """    iget-object v0, p0, Lcom/spb/wallet/FolderPathSelectActivity;->b:Landroid/widget/LinearLayout;

    const/16 v3, 0x8

    invoke-virtual {v0, v3}, Landroid/widget/LinearLayout;->setVisibility(I)V
"""
n = s.count(old_b)
if n and new_b not in s:
    s = s.replace(old_b, new_b)
    print(f"браузер: панель кнопок оставлена скрытой ({n})")

open(p, "w", encoding="utf-8").write(s)

# --- 3. манифест ---
p = f"{BASE}/AndroidManifest.xml"
s = open(p, encoding="utf-8").read()
if "com.spb.wallet.support.PermissionActivity" not in s:
    act = ('<activity android:name="com.spb.wallet.support.PermissionActivity" '
           'android:taskAffinity="" android:theme="@android:style/Theme.Translucent.NoTitleBar" '
           'android:exported="false" android:excludeFromRecents="true" />')
    s = s.replace("</application>", "    " + act + "\n</application>", 1)
    open(p, "w", encoding="utf-8").write(s)
    print("манифест: PermissionActivity добавлена")
