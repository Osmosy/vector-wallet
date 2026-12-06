#!/usr/bin/env bash
# Сборка Vector Wallet из apktool-проекта:
#   apktool b -> (опц.) вклейка замен нативных классов через d8 -> zipalign -> apksigner
# Использование: build.sh <каталог-проекта> <выходной.apk> [каталог .class замены]
set -euo pipefail

SRC="${1:?каталог проекта}"
OUT="${2:?выходной apk}"
CLASSES_DIR="${3:-}"
ROOT="$HOME/projects/vector-wallet"
BT="$HOME/android-sdk/build-tools/35.0.0"
AJAR="/usr/lib/android-sdk/platforms/android-35/android.jar"
KS="$ROOT/keystore/vectorwallet.jks"
FRAMES="$ROOT/build/framework"
export PATH="$BT:$PATH"
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64

mkdir -p "$ROOT/dist" "$ROOT/keystore" "$FRAMES" "$(dirname "$OUT")" "$ROOT/build/tmp"

if [ ! -f "$FRAMES/1.apk" ]; then
  apktool if "$AJAR" -p "$FRAMES" >/dev/null 2>&1 || true
fi

if [ ! -f "$KS" ]; then
  keytool -genkeypair -v -keystore "$KS" -alias vectorwallet \
    -keyalg RSA -keysize 4096 -validity 10000 \
    -storepass vectorwallet -keypass vectorwallet \
    -dname "CN=Vector Wallet, O=Osmosy, C=RU" >/dev/null 2>&1
  echo "keystore: создан $KS"
fi

UNSIGNED="$ROOT/build/tmp/unsigned.apk"
ALIGNED="$ROOT/build/tmp/aligned.apk"
rm -f "$UNSIGNED" "$ALIGNED" "$OUT"

apktool b "$SRC" -o "$UNSIGNED" --frame-path "$FRAMES" 2>&1 | grep -vE "^I: |^W: (aapt|.*9\.png)" | tail -5 || true
[ -f "$UNSIGNED" ] || { echo "СБОРКА НЕ УДАЛАСЬ"; exit 1; }

if [ -n "$CLASSES_DIR" ] && [ -d "$CLASSES_DIR" ]; then
  TMPD="$ROOT/build/tmp/merge"
  rm -rf "$TMPD"; mkdir -p "$TMPD/out"
  ( cd "$TMPD" && unzip -q -o "$UNSIGNED" classes.dex )
  mapfile -t CLASSFILES < <(find "$CLASSES_DIR" -name '*.class')
  "$BT/d8" --min-api 21 --lib "$AJAR" --classpath "$ROOT/build/stubs" \
      --output "$TMPD/out" "$TMPD/classes.dex" "${CLASSFILES[@]}" 2>&1 | grep -vE "^Warning|^$" | head -5 || true
  [ -f "$TMPD/out/classes.dex" ] || { echo "d8 НЕ СОБРАЛ classes.dex"; exit 1; }
  ( cd "$TMPD/out" && zip -q -X "$UNSIGNED" classes.dex )
  echo "замены вклеены: ${#CLASSFILES[@]} классов"
fi

"$BT/zipalign" -f -p 4 "$UNSIGNED" "$ALIGNED"
"$BT/apksigner" sign --ks "$KS" --ks-pass pass:vectorwallet --key-pass pass:vectorwallet \
  --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true \
  --out "$OUT" "$ALIGNED"
"$BT/apksigner" verify --print-certs "$OUT" | head -2
ls -la "$OUT"
