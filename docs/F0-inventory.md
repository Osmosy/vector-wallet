# Ф0 — инвентаризация Spb Wallet (автогенерация)

Декомпил: `/tmp/spb_smali` — 1540 .smali файлов.

## 1. Нативные методы

| Класс | Модификаторы | Метод | Вызовов | Кто вызывает |
|---|---|---|---|---|
| `smali.com.spb.wallet.cypher.NativeCypherSessionAES` | private static | `nativeDecrypt` | 2 | `smali.com.spb.wallet.cypher.NativeCypherSessionAES` |
| `smali.com.spb.wallet.cypher.NativeCypherSessionAES` | private static | `nativeDestructor` | 1 | `smali.com.spb.wallet.cypher.NativeCypherSessionAES` |
| `smali.com.spb.wallet.cypher.NativeCypherSessionAES` | private static | `nativeEncrypt` | 1 | `smali.com.spb.wallet.cypher.NativeCypherSessionAES` |
| `smali.com.spb.wallet.cypher.NativeCypherSessionAES` | private | `nativeInit` | 1 | `smali.com.spb.wallet.cypher.NativeCypherSessionAES` |
| `smali.com.spb.wallet.data.NativeSerialization` | public static | `getDropboxConsumerKey` | 1 | `smali.com.spb.wallet.sync.DropboxUtil` |
| `smali.com.spb.wallet.data.NativeSerialization` | public static | `getDropboxConsumerSecret` | 1 | `smali.com.spb.wallet.sync.DropboxUtil` |
| `smali.com.spb.wallet.data.NativeSerialization` | public static | `nativeCompress` | 1 | `smali.com.spb.wallet.data.NativeSerialization` |
| `smali.com.spb.wallet.data.NativeSerialization` | public static | `nativeDecompress` | 1 | `smali.com.spb.wallet.data.NativeSerialization` |
| `smali.com.spb.wallet.data.NativeSerialization` | public static | `nativeExportTemplate` | 1 | `smali.com.spb.wallet.data.NativeSerialization` |
| `smali.com.spb.wallet.data.NativeSerialization` | public static | `nativeLoadTemplate` | 1 | `smali.com.spb.wallet.data.NativeSerialization` |
| `smali.com.spb.wallet.sync.NativeSmartMerger` | private | `merge` | 1 | `smali.com.spb.wallet.sync.NativeSmartMerger` |

## 2. Загрузчик библиотеки

- `smali.com.spb.wallet.WalletApplication` — строки: ['\n\n    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V\n\n    const/4 v0, 0x0\n\n    sput-object v0, Lcom/spb/wallet/WalletApplication;->b:Lcom/spb/wallet/WalletApplication;\n\n    return-void\n.end method\n\n.method public constructor <init>()V\n    .locals 1\n\n    const/4 v0, 0x0\n\n    invoke-direct {p0}, Landroid/app/Application;-><init>()V\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->c:Lcom/spb/wallet/cypher/CypherSession;\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->d:Lcom/spb/wallet/cypher/CypherSession;\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->e:Landroid/database/sqlite/SQLiteDatabase;\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    return-void\n.end method\n\n.method public static instance()Lcom/spb/wallet/WalletApplication;\n    .locals 1\n\n    sget-object v0, Lcom/spb/wallet/WalletApplication;->b:Lcom/spb/wallet/WalletApplication;\n\n    return-object v0\n.end method\n\n\n# virtual methods\n.method public final a()I\n    .locals 3\n\n    invoke-static {p0}, Landroid/preference/PreferenceManager;->getDefaultSharedPreferences(Landroid/content/Context;)Landroid/content/SharedPreferences;\n\n    move-result-object v0\n\n    const-string v1, ', '\n\n    invoke-interface {v0, v1, p1}, Landroid/content/SharedPreferences$Editor;->putInt(Ljava/lang/String;I)Landroid/content/SharedPreferences$Editor;\n\n    move-result-object v0\n\n    invoke-interface {v0}, Landroid/content/SharedPreferences$Editor;->commit()Z\n\n    return-void\n.end method\n\n.method public final a(Landroid/database/sqlite/SQLiteDatabase;)V\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->e:Landroid/database/sqlite/SQLiteDatabase;\n\n    if-eqz v0, :cond_0\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->e:Landroid/database/sqlite/SQLiteDatabase;\n\n    invoke-virtual {v0}, Landroid/database/sqlite/SQLiteDatabase;->close()V\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->e:Landroid/database/sqlite/SQLiteDatabase;\n\n    invoke-virtual {v0}, Landroid/database/sqlite/SQLiteDatabase;->getPath()Ljava/lang/String;\n\n    move-result-object v0\n\n    invoke-static {v0}, Lcom/spb/wallet/WalletUtil;->h(Ljava/lang/String;)V\n\n    :cond_0\n    iput-object p1, p0, Lcom/spb/wallet/WalletApplication;->e:Landroid/database/sqlite/SQLiteDatabase;\n\n    const/4 v0, 0x0\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    return-void\n.end method\n\n.method public final a(Lcom/spb/wallet/cypher/CypherSession;)V\n    .locals 1\n\n    iput-object p1, p0, Lcom/spb/wallet/WalletApplication;->c:Lcom/spb/wallet/cypher/CypherSession;\n\n    const/4 v0, 0x0\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->d:Lcom/spb/wallet/cypher/CypherSession;\n\n    return-void\n.end method\n\n.method public final a(Lcom/spb/wallet/data/DataObject;)V\n    .locals 0\n\n    iput-object p1, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    return-void\n.end method\n\n.method public final a(Z)V\n    .locals 2\n\n    invoke-static {p0}, Landroid/preference/PreferenceManager;->getDefaultSharedPreferences(Landroid/content/Context;)Landroid/content/SharedPreferences;\n\n    move-result-object v0\n\n    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;\n\n    move-result-object v0\n\n    const-string v1, ', '\n\n    const/4 v2, 0x0\n\n    invoke-interface {v0, v1, v2}, Landroid/content/SharedPreferences;->getBoolean(Ljava/lang/String;Z)Z\n\n    move-result v0\n\n    return v0\n.end method\n\n.method public final c()Z\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->c:Lcom/spb/wallet/cypher/CypherSession;\n\n    if-eqz v0, :cond_0\n\n    const/4 v0, 0x1\n\n    :goto_0\n    return v0\n\n    :cond_0\n    const/4 v0, 0x0\n\n    goto :goto_0\n.end method\n\n.method public final d()Lcom/spb/wallet/cypher/CypherSession;\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->c:Lcom/spb/wallet/cypher/CypherSession;\n\n    return-object v0\n.end method\n\n.method public final e()V\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->c:Lcom/spb/wallet/cypher/CypherSession;\n\n    if-eqz v0, :cond_0\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->c:Lcom/spb/wallet/cypher/CypherSession;\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->d:Lcom/spb/wallet/cypher/CypherSession;\n\n    const/4 v0, 0x0\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->c:Lcom/spb/wallet/cypher/CypherSession;\n\n    :cond_0\n    return-void\n.end method\n\n.method public final f()V\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->d:Lcom/spb/wallet/cypher/CypherSession;\n\n    if-eqz v0, :cond_0\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->d:Lcom/spb/wallet/cypher/CypherSession;\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->c:Lcom/spb/wallet/cypher/CypherSession;\n\n    const/4 v0, 0x0\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->d:Lcom/spb/wallet/cypher/CypherSession;\n\n    :cond_0\n    return-void\n.end method\n\n.method public final g()Lcom/spb/wallet/camera/WalletCamera;\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->a:Lcom/spb/wallet/camera/WalletCamera;\n\n    if-nez v0, :cond_0\n\n    new-instance v0, Lcom/spb/wallet/camera/WalletCamera;\n\n    invoke-direct {v0, p0}, Lcom/spb/wallet/camera/WalletCamera;-><init>(Landroid/content/Context;)V\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->a:Lcom/spb/wallet/camera/WalletCamera;\n\n    :cond_0\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->a:Lcom/spb/wallet/camera/WalletCamera;\n\n    return-object v0\n.end method\n\n.method public final h()Landroid/database/sqlite/SQLiteDatabase;\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->e:Landroid/database/sqlite/SQLiteDatabase;\n\n    return-object v0\n.end method\n\n.method public final i()Z\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    if-eqz v0, :cond_0\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    instance-of v0, v0, Lcom/spb/wallet/data/Category;\n\n    if-eqz v0, :cond_0\n\n    const/4 v0, 0x1\n\n    :goto_0\n    return v0\n\n    :cond_0\n    const/4 v0, 0x0\n\n    goto :goto_0\n.end method\n\n.method public final j()Z\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    if-eqz v0, :cond_0\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    instance-of v0, v0, Lcom/spb/wallet/data/Card;\n\n    if-eqz v0, :cond_0\n\n    const/4 v0, 0x1\n\n    :goto_0\n    return v0\n\n    :cond_0\n    const/4 v0, 0x0\n\n    goto :goto_0\n.end method\n\n.method public final k()Z\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    if-eqz v0, :cond_0\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    instance-of v0, v0, Lcom/spb/wallet/data/Template;\n\n    if-eqz v0, :cond_0\n\n    const/4 v0, 0x1\n\n    :goto_0\n    return v0\n\n    :cond_0\n    const/4 v0, 0x0\n\n    goto :goto_0\n.end method\n\n.method public final l()Lcom/spb/wallet/data/DataObject;\n    .locals 1\n\n    iget-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    return-object v0\n.end method\n\n.method public final m()V\n    .locals 1\n\n    const/4 v0, 0x0\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->f:Lcom/spb/wallet/data/DataObject;\n\n    return-void\n.end method\n\n.method public onConfigurationChanged(Landroid/content/res/Configuration;)V\n    .locals 2\n\n    iget-object v0, p1, Landroid/content/res/Configuration;->locale:Ljava/util/Locale;\n\n    iget-object v1, p0, Lcom/spb/wallet/WalletApplication;->g:Ljava/util/Locale;\n\n    if-nez v1, :cond_1\n\n    invoke-virtual {v0}, Ljava/util/Locale;->clone()Ljava/lang/Object;\n\n    move-result-object v0\n\n    check-cast v0, Ljava/util/Locale;\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->g:Ljava/util/Locale;\n\n    :cond_0\n    :goto_0\n    return-void\n\n    :cond_1\n    iget-object v1, p0, Lcom/spb/wallet/WalletApplication;->g:Ljava/util/Locale;\n\n    invoke-virtual {v1, v0}, Ljava/util/Locale;->equals(Ljava/lang/Object;)Z\n\n    move-result v1\n\n    if-nez v1, :cond_0\n\n    invoke-static {}, Lcom/spb/wallet/data/WalletList;->a()V\n\n    invoke-virtual {v0}, Ljava/util/Locale;->clone()Ljava/lang/Object;\n\n    move-result-object v0\n\n    check-cast v0, Ljava/util/Locale;\n\n    iput-object v0, p0, Lcom/spb/wallet/WalletApplication;->g:Ljava/util/Locale;\n\n    goto :goto_0\n.end method\n\n.method public onCreate()V\n    .locals 5\n\n    const/4 v4, 0x1\n\n    sput-object p0, Lcom/spb/wallet/WalletApplication;->b:Lcom/spb/wallet/WalletApplication;\n\n    const-string v0, ', '\n\n    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;\n\n    move-result-object v1\n\n    sget-object v2, Lcom/spb/wallet/WalletApplication;->b:Lcom/spb/wallet/WalletApplication;\n\n    invoke-virtual {v1, v2}, Ljava/lang/StringBuilder;->append(Ljava/lang/Object;)Ljava/lang/StringBuilder;\n\n    move-result-object v1\n\n    invoke-virtual {v1}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;\n\n    move-result-object v1\n\n    invoke-static {v0, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I\n\n    invoke-super {p0}, Landroid/app/Application;->onCreate()V\n\n    invoke-virtual {p0}, Lcom/spb/wallet/WalletApplication;->getPackageManager()Landroid/content/pm/PackageManager;\n\n    move-result-object v0\n\n    new-instance v1, Landroid/content/ComponentName;\n\n    const-class v2, Lcom/spb/wallet/licensing/LicenseService;\n\n    invoke-direct {v1, p0, v2}, Landroid/content/ComponentName;-><init>(Landroid/content/Context;Ljava/lang/Class;)V\n\n    invoke-virtual {v0, v1, v4, v4}, Landroid/content/pm/PackageManager;->setComponentEnabledSetting(Landroid/content/ComponentName;II)V\n\n    new-instance v0, Landroid/content/Intent;\n\n    const-class v1, Lcom/spb/wallet/licensing/LicenseService;\n\n    invoke-direct {v0, p0, v1}, Landroid/content/Intent;-><init>(Landroid/content/Context;Ljava/lang/Class;)V\n\n    invoke-virtual {p0, v0}, Lcom/spb/wallet/WalletApplication;->startService(Landroid/content/Intent;)Landroid/content/ComponentName;\n\n    invoke-static {p0}, Landroid/preference/PreferenceManager;->getDefaultSharedPreferences(Landroid/content/Context;)Landroid/content/SharedPreferences;\n\n    move-result-object v0\n\n    invoke-interface {v0}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;\n\n    move-result-object v1\n\n    const-string v2, ']

## 3. Пакеты по объёму

| Пакет | Классов | Строк smali |
|---|---|---|
| smali.com.spb.wallet | 510 | 133443 |
| smali.org.apache.http | 401 | 72141 |
| smali.com.sun.mail | 130 | 63466 |
| smali.org.apache.james | 176 | 34020 |
| smali.org.apache.commons | 53 | 23868 |
| smali.javax.mail.internet | 30 | 22571 |
| smali.org.apache.harmony | 16 | 4737 |
| smali.com.android.vending | 26 | 4703 |
| smali.myjava.awt.datatransfer | 6 | 3812 |
| smali.org.json.simple | 12 | 3591 |
| smali.com.dropbox.client | 12 | 3532 |
| smali.com.sun.activation | 7 | 3398 |
| smali.javax.mail.search | 24 | 3002 |
| smali.javax.mail.Session | 1 | 2985 |
| smali.javax.activation.MailcapCommandMap | 1 | 2267 |

## 4. Маркеры (классы, где встречаются)

### crypto — 11 файлов

- `smali.com.android.vending.licensing.AESObfuscator`
- `smali.com.android.vending.licensing.LicenseChecker`
- `smali.com.spb.wallet.cypher.CypherSessionAES`
- `smali.com.sun.mail.pop3.Protocol`
- `smali.com.sun.mail.smtp.DigestMD5`
- `smali.com.sun.mail.util.SocketFetcher`
- `smali.oauth.signpost.signature.HmacSha1MessageSigner`
- `smali.org.apache.commons.codec.digest.DigestUtils`
- `smali.org.apache.http.conn.ssl.SSLSocketFactory`
- `smali.org.apache.http.impl.auth.DigestScheme`
- `smali.org.apache.james.mime4j.storage.CipherStorageProvider`

### privacy — 17 файлов

- `smali.com.android.vending.licensing.PreferenceObfuscator`
- `smali.com.android.vending.licensing.ServerManagedPolicy`
- `smali.com.spb.wallet.BaseActivityWrapper`
- `smali.com.spb.wallet.ChangePasswdActivity`
- `smali.com.spb.wallet.CreateWalletActivity`
- `smali.com.spb.wallet.EnterPasswdActivity`
- `smali.com.spb.wallet.FolderListActivity`
- `smali.com.spb.wallet.MyWalletMainActivity`
- `smali.com.spb.wallet.OptionsSecurityTabActivity`
- `smali.com.spb.wallet.TemplateListActivity`
- `smali.com.spb.wallet.WalletApplication`
- `smali.com.spb.wallet.WalletMainActivity`

### cloud — 58 файлов

- `smali.com.dropbox.client.Authenticator`
- `smali.com.dropbox.client.DropboxAPI$Account`
- `smali.com.dropbox.client.DropboxAPI$Config`
- `smali.com.dropbox.client.DropboxAPI$DropboxReturn`
- `smali.com.dropbox.client.DropboxAPI$Entry`
- `smali.com.dropbox.client.DropboxAPI$FileDownload`
- `smali.com.dropbox.client.DropboxAPI`
- `smali.com.dropbox.client.DropboxClient`
- `smali.com.dropbox.client.DropboxException`
- `smali.com.dropbox.client.RESTUtility`
- `smali.com.dropbox.client.TrustedAuthenticator`
- `smali.com.dropbox.client.a`

### storage — 3 файлов

- `smali.com.spb.wallet.Consts`
- `smali.com.spb.wallet.FolderPathSelectActivity`
- `smali.com.spb.wallet.WalletUtil`

### filefmt — 51 файлов

- `smali.com.spb.wallet.Consts`
- `smali.com.spb.wallet.FolderPathSelectActivity`
- `smali.com.spb.wallet.WalletUtil`
- `smali.com.spb.wallet.data.Card`
- `smali.com.spb.wallet.data.CardAttachment`
- `smali.com.spb.wallet.data.CardFieldValue`
- `smali.com.spb.wallet.data.CardView`
- `smali.com.spb.wallet.data.CardViewField`
- `smali.com.spb.wallet.data.Category`
- `smali.com.spb.wallet.data.Icon`
- `smali.com.spb.wallet.data.IconData`
- `smali.com.spb.wallet.data.Icons`

### db — 55 файлов

- `smali.com.spb.wallet.WalletApplication`
- `smali.com.spb.wallet.WalletUtil`
- `smali.com.spb.wallet.cypher.NativeCypherSessionAES`
- `smali.com.spb.wallet.data.Card`
- `smali.com.spb.wallet.data.CardAttachment`
- `smali.com.spb.wallet.data.CardFieldValue`
- `smali.com.spb.wallet.data.CardView`
- `smali.com.spb.wallet.data.CardViewField`
- `smali.com.spb.wallet.data.Category`
- `smali.com.spb.wallet.data.DataObject`
- `smali.com.spb.wallet.data.Icon`
- `smali.com.spb.wallet.data.IconData`

### ui_landscape — 1 файлов

- `smali.com.spb.wallet.util.PasswordHelper`

