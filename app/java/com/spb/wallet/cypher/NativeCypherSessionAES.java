package com.spb.wallet.cypher;

import java.io.ByteArrayOutputStream;
import java.io.UnsupportedEncodingException;
import java.security.MessageDigest;
import javax.crypto.Cipher;
import javax.crypto.spec.SecretKeySpec;

/**
 * Замена нативного движка SpbCrypt (libellatearmeabi/libWalletAndroid.so) для Vector Wallet.
 *
 * Модель восстановлена и проверена на демо-кошельке, встроенном в APK (res/raw/spbwallet.zip,
 * пароль "123"): 8 категорий, 16 карточек, 59 шаблонов, 931 значение — всё расшифровывается.
 *
 *   key  = SHA1(UTF-16LE(password + "\u0000"))[0..19] + SHA1(...)[0..11]   -> 32 байта
 *   шифр = AES-256/ECB/NoPadding
 *   blob = int32 little-endian(длина паддинга в байтах) + ciphertext
 *   паддинг нулевой, длина паддинга = (16 - len % 16) % 16 (0 при выравнивании)
 */
public class NativeCypherSessionAES implements CypherSession {

    private final SecretKeySpec mKey;

    NativeCypherSessionAES(String password) {
        this.mKey = new SecretKeySpec(deriveKey(password), "AES");
    }

    /** SHA1 по UTF-16LE(пароль + NUL), добитый своими первыми 12 байтами до 32. */
    static byte[] deriveKey(String password) {
        try {
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] pw = (password == null ? "" : password).getBytes("UTF-16LE");
            out.write(pw, 0, pw.length);
            out.write(0);
            out.write(0);
            byte[] hash = MessageDigest.getInstance("SHA-1").digest(out.toByteArray());
            byte[] key = new byte[32];
            System.arraycopy(hash, 0, key, 0, hash.length);
            System.arraycopy(hash, 0, key, 20, 12);
            return key;
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    private Cipher cipher(int mode) {
        try {
            Cipher c = Cipher.getInstance("AES/ECB/NoPadding");
            c.init(mode, mKey);
            return c;
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    @Override
    public byte[] a(String str) {
        if (str == null || str.length() == 0) {
            return null;
        }
        try {
            return a(str.getBytes("UTF-16LE"));
        } catch (UnsupportedEncodingException e) {
            throw new IllegalStateException(e);
        }
    }

    @Override
    public byte[] a(byte[] data) {
        if (data == null) {
            return null;
        }
        int pad = (16 - data.length % 16) % 16;
        byte[] plain = new byte[data.length + pad];
        System.arraycopy(data, 0, plain, 0, data.length);
        try {
            byte[] ct = cipher(Cipher.ENCRYPT_MODE).doFinal(plain);
            byte[] blob = new byte[4 + ct.length];
            blob[0] = (byte) pad;
            blob[1] = (byte) (pad >>> 8);
            blob[2] = (byte) (pad >>> 16);
            blob[3] = (byte) (pad >>> 24);
            System.arraycopy(ct, 0, blob, 4, ct.length);
            return blob;
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    @Override
    public String b(byte[] blob) {
        try {
            return new String(c(blob), "UTF-16LE");
        } catch (UnsupportedEncodingException e) {
            throw new IllegalStateException(e);
        }
    }

    @Override
    public byte[] c(byte[] blob) {
        if (blob == null || blob.length < 4) {
            return new byte[0];
        }
        int pad = (blob[0] & 0xff) | ((blob[1] & 0xff) << 8) | ((blob[2] & 0xff) << 16) | ((blob[3] & 0xff) << 24);
        int ctLen = (blob.length - 4) / 16 * 16;
        if (ctLen <= 0) {
            return new byte[0];
        }
        byte[] ct = new byte[ctLen];
        System.arraycopy(blob, 4, ct, 0, ctLen);
        try {
            byte[] raw = cipher(Cipher.DECRYPT_MODE).doFinal(ct);
            if (pad > 0 && pad <= raw.length) {
                byte[] shortRaw = new byte[raw.length - pad];
                System.arraycopy(raw, 0, shortRaw, 0, shortRaw.length);
                return shortRaw;
            }
            return raw;
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }
}
