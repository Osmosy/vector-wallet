<div align="center">

<img src="assets/vector-logo.png" alt="Vector Wallet" width="200"/>

# Vector Wallet

[![Hermes Agent](https://img.shields.io/badge/Hermes-Agent-blue.svg)](https://github.com/NousResearch/hermes-agent)
[![Ecosystem: Vector](https://img.shields.io/badge/Ecosystem-Vector-blue.svg)](https://osmosy.github.io/)
[![License: personal use](https://img.shields.io/badge/License-personal_use-red.svg)](LICENSE)
[![Android: 5.0+](https://img.shields.io/badge/Android-5.0%2B-brightgreen.svg)](#требования)
[![Native code: 0](https://img.shields.io/badge/Native_code-0-green.svg)](#что-заменено)
[![Checked: X300 Ultra · X200 Ultra](https://img.shields.io/badge/Checked-X300%20Ultra%20%C2%B7%20X200%20Ultra-4f8ff7.svg)](#проверено)

**SPB Wallet 2.2 с движком на Java: работает там, где 32-битного ARM в процессоре уже нет.**

**Документы:** [Формат `.swl`](docs/FORMAT.md) · [План работ](PLAN.md) · [Карта движка](docs/F0-inventory.md)

</div>

---

Оригинальный `com.spb.wallet` 2.2 (2011) содержал единственную нативную библиотеку
`lib/armeabi/libWalletAndroid.so` — 3 МБ, ARMv5TE, 11 JNI-методов: всё хранилище, крипто,
SQLite и шаблоны. На Snapdragon 8 Elite 32-битный код не исполняется физически, поэтому
установка даёт `INSTALL_FAILED_NO_MATCHING_ABIS`, а репак и смена `targetSdk` не помогают.

Здесь нативный движок **вырезан и переписан на Java** при сохранении формата файла и всего UI.
Сборка не содержит `.so` вообще: ни `lib/`, ни `arm64-v8a` — только dex и ресурсы.

**Принцип: «формат важнее реализации».** Кошелёк, записанный этой сборкой, читается оригиналом,
и наоборот — критерий один: байт-в-байт совпадение шифртекста.

## Что заменено

| Нативный метод | Замена | Проверка |
|---|---|---|
| `NativeCypherSessionAES` (AES-256) | `app/java/.../cypher/NativeCypherSessionAES.java` | 931 значение: encrypt байт-в-байт, decrypt 923/931 |
| `NativeSerialization` (zlib) | `app/java/.../data/NativeSerialization.java` — `Deflater`/`Inflater` | демо-кошелёк и кошелёк пользователя открываются |
| `NativeSmartMerger` | `app/java/.../sync/NativeSmartMerger.java` — возвращает «конфликт» | синхронизация отключена (OAuth1 Dropbox мёртв) |
| шаблоны `.swt` | не реализовано | встроенные 59 шаблонов берутся из файла кошелька |

Криптоформат восстановлен дизассемблированием `CCryptoSessionAES::Init`, а не угадыванием:
ключ = `SHA1(UTF-16LE(пароль + "\x00"))` + первые 12 байт до 32, шифр — **AES-256-ECB** без IV,
значение = `int32le(длина паддинга)` + шифртекст. Подробности и схема таблиц — [docs/FORMAT.md](docs/FORMAT.md).

## Что ещё поправлено

- **Ребрендинг.** `app_name` во всех 37 локалях, шапка `title_bg.9.png` (логотип был запечён
  в растр, перерисован с сохранением 9-patch маркеров), иконки, экран «О программе».
- **LVL нейтрализован**, а не эмулирован: старый `LicenseChecker` падает на Android 5+
  с `Service Intent must be explicit`.
- **Доступ к памяти.** Кошелёк лежит в `/sdcard/Documents/Vector Wallet/` и виден файловым
  менеджерам — иначе перенос на другое устройство невозможен. Разрешение
  `MANAGE_EXTERNAL_STORAGE` спрашивается своим диалогом, без него приложение уходит
  в приватный каталог и продолжает работать.
- **Открытие из любой папки.** Браузер файлов стартует с корня внешней памяти и показывает
  текущий путь, а не только каталог кошелька.

## Проверено

| Что | Чем | Результат |
|---|---|---|
| Шифр | `app/test/CipherSelfTest.java` на 931 реальном значении демо-кошелька | encrypt **931/931** байт-в-байт, decrypt 923/931 |
| Чужой кошелёк | файл пользователя, 205 824 Б, 14 таблиц | **920/920** значений декодируются и ре-шифруются байт-в-байт |
| Сквозной сценарий | эмулятор API 33 (x86_64) | создание кошелька, перезапуск, открытие из другой папки |
| Перенос | копия файла + чистая переустановка | **Open existing Wallet → файл → пароль** → 8 категорий, 15 карточек |
| Устройства | vivo X300 Ultra (Snapdragon 8 Elite Gen 5), vivo X200 Ultra | запуск, работа с кошельком |

Скриншоты: [приветствие](assets/screens/welcome.png) · [о программе](assets/screens/about.png) · [шапка на широком экране](assets/screens/header-wide.png)

## Требования

- Java 8+ и Android SDK (`build-tools 35`, `platforms/android-35`) — `javac`, `d8`, `zipalign`, `apksigner`.
- `apktool` для декомпиляции и обратной сборки.
- **Свой экземпляр `Spb Wallet.apk`** (2.2). В репозитории его нет и не будет: это чужой
  проприетарный продукт, распространение которого здесь не предполагается.

## Сборка

```bash
# 1. распаковать свой экземпляр
apktool d -f refs/original.apk -o build/base

# 2. применить правки (каждый скрипт идемпотентен)
python3 tools/manifest_fix.py   build/base      # minSdk 21 / targetSdk 33, android:exported
python3 tools/patch_lvl.py      build/base      # отключить проверку лицензии
python3 tools/patch_storage.py  build/base      # каталог кошелька → внутренний
python3 tools/patch_file_access.py build/base   # …→ /sdcard/Documents/Vector Wallet + запрос доступа
python3 tools/patch_picker.py   build/base      # браузер файлов с корня памяти
python3 tools/rebrand_all.py    build/base      # строки во всех локалях
python3 tools/make_branding.py  build/base      # шапка и иконки из assets/vector-logo.png

# 3. собрать наш движок
javac -source 8 -target 8 -nowarn \
  -cp "$ANDROID_SDK/platforms/android-35/android.jar:build/stubs" \
  -d build/classes $(find app/java -name '*.java')

# 4. dex + zip + подпись
./tools/build.sh build/base dist/vector-wallet.apk build/classes
```

Вывод последнего шага на реальной сборке:

```text
Signer #1 certificate SHA-256 digest: 7938377138baa9bd9e0bf10d7e2c00fafcf8948e31cf55a8fcd5e7a2b9c8c125
-rw-r--r--  7 909 206  dist/vector-wallet.apk
```

Проверка результата:

```bash
aapt dump badging dist/vector-wallet.apk | grep -E "package:|application-label:|native-code"
# package: name='com.spb.wallet' versionCode='391' versionName='2.2'
# application-label:'Vector Wallet'
# (native-code отсутствует — .so в сборке нет)
```

## Проверка формата

```bash
python3 tools/swl_dump.py "My Wallet.swl" <пароль> /tmp/dump.json
```

```text
категорий: 8, карточек: 16, шаблонов: 59, вложений: 0
категории: ['Credit Cards', 'Finances', 'Personal', 'Family', 'Work', 'Computers', 'Traveling', 'About Spb Wallet']
```

```bash
python3 tools/verify_wallet.py "My Wallet.swl" <пароль>
```

```text
integrity_check: ok
page_size: 1024 | tables: 14 | file bytes: 205824
зашифрованных значений: 920
UTF-16 декодируются: 920 | пустых: 0
байт-в-байт ре-шифрование: 920/920
```

## Ограничения

- **Шаблоны `.swt`** (отдельный файл шаблонов) не читаются и не пишутся — формат не восстановлен.
- **Синхронизация** (Dropbox OAuth1, Gmail) отключена: сервисы не существуют с 2016 года,
  `NativeSmartMerger` всегда сообщает о конфликте.
- **`MANAGE_EXTERNAL_STORAGE`** — вне Google Play такая сборка не публикуется; для Play нужен
  другой механизм доступа к файлу.
- Локали интерфейса наследуются от оригинала; в русской части встречается «О программе Spb Wallet»
  как **имя категории внутри файла кошелька** — это данные, а не строка UI, и правится в самом кошельке.

## Отказ от ответственности

Проект — производная работа от SPB Wallet 2.2 и не связан с SPB Software, её правопреемниками
или Yandex. Сборка предназначена исключительно для личного использования на собственных
устройствах и не распространяется. Исходный код, интерфейс и формат данных принадлежат
правообладателю; здесь они сохранены только как объект совместимости.

## Лицензия

Скрипты, документация и Java-замена движка — [личное использование](LICENSE), без права
распространения. Логотип — знак экосистемы Vector.
