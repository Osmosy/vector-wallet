package com.spb.wallet.data;

import java.io.ByteArrayOutputStream;
import java.util.zip.Deflater;
import java.util.zip.Inflater;

/**
 * Замена нативной сериализации (zlib 1.1.3 из libWalletAndroid.so).
 * Формат шаблонов .swt (loadTemplate/exportTemplate) пока не реализован — это единственная
 * функция старого движка, зависящая от неизвестного бинарного формата; импорт .swt из меню
 * шаблонов вернёт ошибку, встроенные 59 шаблонов берутся из БД кошелька и работают.
 */
public class NativeSerialization {

    public static byte[] compress(byte[] data) {
        if (data == null) {
            return null;
        }
        Deflater d = new Deflater(Deflater.BEST_COMPRESSION);
        try {
            d.setInput(data);
            d.finish();
            ByteArrayOutputStream out = new ByteArrayOutputStream(Math.max(64, data.length / 2));
            byte[] buf = new byte[8192];
            while (!d.finished()) {
                int n = d.deflate(buf);
                out.write(buf, 0, n);
            }
            return out.toByteArray();
        } finally {
            d.end();
        }
    }

    public static byte[] decompress(byte[] data) {
        if (data == null) {
            return null;
        }
        byte[] res = inflate(data, false);
        if (res == null) {
            res = inflate(data, true);   // на случай raw-deflate без zlib-заголовка
        }
        if (res == null) {
            throw new IllegalStateException("decompress failed");
        }
        return res;
    }

    private static byte[] inflate(byte[] data, boolean nowrap) {
        Inflater inf = new Inflater(nowrap);
        try {
            inf.setInput(data);
            ByteArrayOutputStream out = new ByteArrayOutputStream(Math.max(64, data.length * 4));
            byte[] buf = new byte[8192];
            while (!inf.finished()) {
                int n = inf.inflate(buf);
                if (n == 0) {
                    if (inf.needsInput() || inf.needsDictionary()) {
                        break;
                    }
                }
                out.write(buf, 0, n);
            }
            return out.size() == 0 ? null : out.toByteArray();
        } catch (Exception e) {
            return null;
        } finally {
            inf.end();
        }
    }

    public static byte[] exportTemplate(byte[] data) {
        throw new UnsupportedOperationException("Vector Wallet: экспорт шаблонов (.swt) не поддерживается");
    }

    public static Template loadTemplate(byte[] data) {
        throw new UnsupportedOperationException("Vector Wallet: импорт шаблонов (.swt) не поддерживается");
    }

    public static String getDropboxConsumerKey() {
        return "";
    }

    public static String getDropboxConsumerSecret() {
        return "";
    }
}
