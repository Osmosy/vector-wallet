package com.spb.wallet.support;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.DialogInterface;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.util.Log;

/**
 * Экран запроса «Доступ ко всем файлам».
 *
 * Зачем: без этого разрешения кошелёк лежит в приватном каталоге приложения и его не видит
 * ни файловый менеджер, ни Проводник при переносе на другое устройство, а встроенный
 * браузер файлов не может открыть .swl из чужой папки.
 *
 * Показывается поверх приложения при холодном старте, если разрешения нет; «Позже»
 * откладывает напоминание (Storage.ensureExternalAccess).
 */
public class PermissionActivity extends Activity {

    private static final String TAG = "Wallet";

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (Storage.hasAllFilesAccess(this)) {
            finish();
            return;
        }
        new AlertDialog.Builder(this)
                .setTitle("Доступ к памяти")
                .setMessage("Разрешите доступ ко всем файлам — тогда кошелёк будет лежать "
                        + "в папке Documents/Vector Wallet, его можно открыть из любой папки "
                        + "и скопировать в файловом менеджере на другое устройство.\n\n"
                        + "Без разрешения кошелёк работает, но файл будет виден только приложению.")
                .setPositiveButton("Разрешить", new DialogInterface.OnClickListener() {
                    @Override
                    public void onClick(DialogInterface d, int w) {
                        openSettings();
                    }
                })
                .setNegativeButton("Позже", new DialogInterface.OnClickListener() {
                    @Override
                    public void onClick(DialogInterface d, int w) {
                        finish();
                    }
                })
                .setCancelable(false)
                .show();
    }

    @Override
    protected void onResume() {
        super.onResume();
        Storage.markAsked(this);
        if (Storage.hasAllFilesAccess(this)) {
            finish();
        }
    }

    private void openSettings() {
        try {
            Intent intent = new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                    Uri.parse("package:" + getPackageName()));
            startActivity(intent);
        } catch (Exception e) {
            Log.w(TAG, "нет экрана настроек для пакета: " + e);
            try {
                startActivity(new Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION));
            } catch (Exception e2) {
                Log.w(TAG, "нет общего экрана «Доступ ко всем файлам»: " + e2);
            }
        }
    }
}
