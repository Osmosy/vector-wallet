package com.spb.wallet.cypher;

/** Стаб интерфейса приложения (существует в classes.dex) — нужен только для компиляции. */
public interface CypherSession {
    byte[] a(String str);

    byte[] a(byte[] bArr);

    String b(byte[] bArr);

    byte[] c(byte[] bArr);
}
