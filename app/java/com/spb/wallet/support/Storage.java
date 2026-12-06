package com.spb.wallet.support;

import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import android.os.Environment;
import android.util.Log;

import java.io.File;

/**
 * Выбор каталога кошелька и запрос доступа к памяти.
 *
 * Задача: файл .swl должен быть доступен файловым менеджерам и открываться из любой папки.
 * В Android 11+ обычный путь /sdcard закрыт scoped storage, поэтому:
 *   - есть «Доступ ко всем файлам» (MANAGE_EXTERNAL_STORAGE) → /sdcard/Documents/Vector Wallet
 *   - нет → приватный каталог приложения (файл не видит никто, кроме приложения)
 *
 * Разрешение выдаётся в системных настройках; при холодном старте показываем свой диалог
 * (PermissionActivity) с объяснением и кнопкой перехода. «Позже» откладывает напоминание
 * на сутки, чтобы не мешать на каждом запуске.
 */
public final class Storage {

    private static final String TAG = "Wallet";
    private static final String DIR_NAME = "Vector Wallet";
    private static final String PREF = "vector_wallet_support";
    private static final String PREF_ASKED_AT = "all_files_asked_at";
    private static final long REMIND_AFTER_MS = 24L * 60 * 60 * 1000;

    private Storage() {
    }

    public static boolean hasAllFilesAccess(Context ctx) {
        if (Build.VERSION.SDK_INT >= 30) {
            return Environment.isExternalStorageManager();
        }
        if (Build.VERSION.SDK_INT >= 23) {
            return ctx.checkSelfPermission("android.permission.WRITE_EXTERNAL_STORAGE")
                    == android.content.pm.PackageManager.PERMISSION_GRANTED;
        }
        return true;
    }

    /** Каталог кошельков: публичный Documents, если есть доступ, иначе приватный. */
    public static File walletDir(Context ctx) {
        if (ctx != null && hasAllFilesAccess(ctx)) {
            File docs = Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOCUMENTS);
            if (docs != null) {
                File dir = new File(docs, DIR_NAME);
                if (dir.exists() || dir.mkdirs()) {
                    return dir;
                }
                Log.w(TAG, "не удалось создать " + dir + ", используем приватный каталог");
            }
        }
        File priv = new File(ctx.getFilesDir(), "wallets");
        priv.mkdirs();
        return priv;
    }

    /** Показать диалог о доступе к памяти, если разрешения нет и не спрашивали за сутки. */
    public static void ensureExternalAccess(Context ctx) {
        if (ctx == null || hasAllFilesAccess(ctx)) {
            return;
        }
        try {
            SharedPreferences sp = ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE);
            long last = sp.getLong(PREF_ASKED_AT, 0L);
            if (System.currentTimeMillis() - last < REMIND_AFTER_MS) {
                return;
            }
            markAsked(ctx);
            final Context app = ctx;
            // Даём первому экрану приложения подняться: иначе диалог окажется под ним
            // (Application.onCreate срабатывает раньше, чем активность становится видимой).
            new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(new Runnable() {
                @Override
                public void run() {
                    Intent intent = new Intent(app, PermissionActivity.class);
                    intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                    app.startActivity(intent);
                }
            }, 1200L);
        } catch (Exception e) {
            Log.w(TAG, "не удалось показать запрос доступа к файлам: " + e);
        }
    }

    public static void markAsked(Context ctx) {
        try {
            ctx.getSharedPreferences(PREF, Context.MODE_PRIVATE)
                    .edit()
                    .putLong(PREF_ASKED_AT, System.currentTimeMillis())
                    .apply();
        } catch (Exception ignored) {
        }
    }
}
