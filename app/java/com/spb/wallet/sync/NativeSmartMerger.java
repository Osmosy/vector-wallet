package com.spb.wallet.sync;

/**
 * Замена нативного NativeSmartMerger: слияние кошельков при синхронизации.
 * Синхронизация в Vector Wallet отключена (Dropbox OAuth1 и Gmail-синк мертвы с 2016),
 * поэтому оба метода-заглушки: код возврата 999 = «слияние не выполнено».
 */
public class NativeSmartMerger {

    private String a;
    private String b;
    private final JavaConflictResolver c;

    public NativeSmartMerger(JavaConflictResolver resolver) {
        this.c = resolver;
    }

    public final int a() {
        return 999;
    }

    public final void a(String str) {
        this.a = str;
    }

    public final void b(String str) {
        this.b = str;
    }
}
