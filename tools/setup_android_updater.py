#!/usr/bin/env python3
"""
Installs ENGAGE's native Android in-app APK updater plugin into Capacitor 6's
generated `android/` project so updates download inside the app with live
progress and launch Android's native installer sheet directly (zero browser
or GitHub Releases redirect!).

Run in CI right after `npx cap add android` and before `npx cap sync android`:
  python tools/setup_android_updater.py
"""

import re
import sys
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
ANDROID = WS / "android"
APP_MAIN = ANDROID / "app" / "src" / "main"
PKG_NAME = "com.engagetheyoungage.roboticsstudio"
PKG_DIR = APP_MAIN / "java" / Path(*PKG_NAME.split("."))

UPDATER_JAVA = r"""package com.engagetheyoungage.roboticsstudio;

import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import androidx.core.content.FileProvider;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.BufferedInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

@CapacitorPlugin(name = "EngageUpdater")
public class EngageUpdaterPlugin extends Plugin {
    private static volatile File lastDownloadedApk = null;

    @PluginMethod
    public void canInstall(PluginCall call) {
        JSObject ret = new JSObject();
        boolean allowed = true;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            allowed = getContext().getPackageManager().canRequestPackageInstalls();
        }
        ret.put("allowed", allowed);
        call.resolve(ret);
    }

    @PluginMethod
    public void downloadAndInstall(PluginCall call) {
        final String urlStr = call.getString("url", "");
        final String rawName = call.getString("fileName", "engage-update.apk");
        if (urlStr == null || !urlStr.startsWith("https://")) {
            call.reject("Invalid HTTPS update URL.");
            return;
        }
        final String safeName = rawName.replaceAll("[^A-Za-z0-9._-]", "_");
        final Context ctx = getContext();

        new Thread(() -> {
            HttpURLConnection conn = null;
            try {
                File dir = new File(ctx.getCacheDir(), "updates");
                if (!dir.exists() && !dir.mkdirs()) {
                    call.reject("Cannot create update cache directory.");
                    return;
                }
                // Remove stale cached APKs
                File[] old = dir.listFiles();
                if (old != null) {
                    for (File f : old) {
                        if (f.isFile() && f.getName().endsWith(".apk")) f.delete();
                    }
                }
                File outFile = new File(dir, safeName.endsWith(".apk") ? safeName : (safeName + ".apk"));

                emitProgress("connecting", 0, 0, 0, "Connecting to update server...");

                String currentUrl = urlStr;
                int redirects = 0;
                while (true) {
                    conn = (HttpURLConnection) new URL(currentUrl).openConnection();
                    conn.setInstanceFollowRedirects(false);
                    conn.setConnectTimeout(20000);
                    conn.setReadTimeout(60000);
                    conn.setRequestProperty("User-Agent", "ENGAGE-Robotics-Studio-Android");
                    int code = conn.getResponseCode();
                    if (code == 301 || code == 302 || code == 303 || code == 307 || code == 308) {
                        String loc = conn.getHeaderField("Location");
                        conn.disconnect();
                        if (loc == null || redirects >= 8) {
                            call.reject("Too many redirects while downloading update.");
                            return;
                        }
                        currentUrl = new URL(new URL(currentUrl), loc).toString();
                        redirects++;
                        continue;
                    }
                    if (code < 200 || code >= 300) {
                        conn.disconnect();
                        call.reject("Update download failed (HTTP " + code + ").");
                        return;
                    }
                    break;
                }

                long total = conn.getContentLengthLong();
                long downloaded = 0;
                int lastPct = -1;
                try (InputStream in = new BufferedInputStream(conn.getInputStream());
                     FileOutputStream out = new FileOutputStream(outFile)) {
                    byte[] buf = new byte[16384];
                    int n;
                    while ((n = in.read(buf)) != -1) {
                        out.write(buf, 0, n);
                        downloaded += n;
                        int pct = total > 0 ? (int) Math.min(100, (downloaded * 100L) / total) : 0;
                        if (pct != lastPct || total <= 0) {
                            lastPct = pct;
                            emitProgress("downloading", pct, downloaded, total, "Downloading update...");
                        }
                    }
                    out.flush();
                } finally {
                    if (conn != null) conn.disconnect();
                }

                // Verify APK is a real ZIP/APK archive (never an HTML page)
                if (outFile.length() < 100_000L || !hasZipMagic(outFile)) {
                    outFile.delete();
                    call.reject("Downloaded file is not a valid APK package.");
                    return;
                }

                lastDownloadedApk = outFile;
                emitProgress("downloaded", 100, downloaded, Math.max(total, downloaded), "Download complete. Preparing installer...");

                launchInstaller(ctx, outFile, call);
            } catch (Exception e) {
                call.reject("Update download error: " + e.getMessage());
            }
        }).start();
    }

    @PluginMethod
    public void installDownloaded(PluginCall call) {
        File f = lastDownloadedApk;
        if (f == null || !f.exists()) {
            call.reject("No downloaded APK ready yet.");
            return;
        }
        launchInstaller(getContext(), f, call);
    }

    private void launchInstaller(Context ctx, File apkFile, PluginCall call) {
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                    && !ctx.getPackageManager().canRequestPackageInstalls()) {
                Intent permIntent = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES);
                permIntent.setData(Uri.parse("package:" + ctx.getPackageName()));
                permIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                ctx.startActivity(permIntent);

                JSObject ret = new JSObject();
                ret.put("started", false);
                ret.put("needsPermission", true);
                ret.put("fileName", apkFile.getName());
                call.resolve(ret);
                return;
            }

            Uri uri = FileProvider.getUriForFile(ctx, ctx.getPackageName() + ".fileprovider", apkFile);
            Intent intent = new Intent(Intent.ACTION_VIEW);
            intent.setDataAndType(uri, "application/vnd.android.package-archive");
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            ctx.startActivity(intent);

            JSObject ret = new JSObject();
            ret.put("started", true);
            ret.put("needsPermission", false);
            ret.put("fileName", apkFile.getName());
            call.resolve(ret);
        } catch (Exception e) {
            call.reject("Could not launch Android installer: " + e.getMessage());
        }
    }

    private boolean hasZipMagic(File f) {
        byte[] hdr = new byte[4];
        try (FileInputStream fis = new FileInputStream(f)) {
            if (fis.read(hdr) != 4) return false;
            return hdr[0] == 0x50 && hdr[1] == 0x4B && hdr[2] == 0x03 && hdr[3] == 0x04;
        } catch (Exception e) {
            return false;
        }
    }

    private void emitProgress(String status, int pct, long downloaded, long total, String message) {
        JSObject data = new JSObject();
        data.put("status", status);
        data.put("progress", pct);
        data.put("downloaded", downloaded);
        data.put("total", total);
        data.put("message", message);
        notifyListeners("downloadProgress", data);
    }
}
"""


def write_plugin_java():
    PKG_DIR.mkdir(parents=True, exist_ok=True)
    p = PKG_DIR / "EngageUpdaterPlugin.java"
    p.write_text(UPDATER_JAVA, encoding="utf-8")
    print(f"  [OK] Wrote {p.relative_to(WS)}")


def patch_main_activity():
    ma = PKG_DIR / "MainActivity.java"
    if not ma.exists():
        print(f"  [WARN] {ma} not found — skipping patch")
        return
    txt = ma.read_text(encoding="utf-8")
    if "EngageUpdaterPlugin" in txt:
        print("  [OK] MainActivity.java already registers EngageUpdaterPlugin")
        return
    if "import android.os.Bundle;" not in txt:
        txt = txt.replace(
            "import com.getcapacitor.BridgeActivity;",
            "import android.os.Bundle;\nimport com.getcapacitor.BridgeActivity;",
        )
    if "public void onCreate(Bundle" in txt:
        txt = re.sub(
            r"(super\.onCreate\s*\(\s*savedInstanceState\s*\)\s*;)",
            "registerPlugin(EngageUpdaterPlugin.class);\n        \\1",
            txt,
            count=1,
        )
    else:
        txt = re.sub(
            r"(class\s+MainActivity\s+extends\s+BridgeActivity\s*\{)",
            r"\1\n    @Override\n    public void onCreate(Bundle savedInstanceState) {\n"
            r"        registerPlugin(EngageUpdaterPlugin.class);\n"
            r"        super.onCreate(savedInstanceState);\n"
            r"    }\n",
            txt,
            count=1,
        )
    ma.write_text(txt, encoding="utf-8")
    print(f"  [OK] Patched {ma.relative_to(WS)}")


def patch_manifest():
    mf = APP_MAIN / "AndroidManifest.xml"
    if not mf.exists():
        print(f"  [WARN] {mf} not found — skipping patch")
        return
    txt = mf.read_text(encoding="utf-8")
    perms = [
        '<uses-permission android:name="android.permission.INTERNET" />',
        '<uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />',
    ]
    to_add = [p for p in perms if p.split('"')[1] not in txt]
    if to_add:
        txt = txt.replace("</manifest>", "    " + "\n    ".join(to_add) + "\n</manifest>")
        mf.write_text(txt, encoding="utf-8")
        print(f"  [OK] Added permissions to {mf.relative_to(WS)}: {len(to_add)}")
    else:
        print("  [OK] AndroidManifest.xml permissions already present")


def patch_file_paths():
    fp = APP_MAIN / "res" / "xml" / "file_paths.xml"
    fp.parent.mkdir(parents=True, exist_ok=True)
    if fp.exists():
        txt = fp.read_text(encoding="utf-8")
        if "updates/" not in txt:
            txt = txt.replace(
                "</paths>",
                '    <cache-path name="engage_updates" path="updates/" />\n</paths>',
            )
            fp.write_text(txt, encoding="utf-8")
            print(f"  [OK] Added updates/ cache-path to {fp.relative_to(WS)}")
        else:
            print("  [OK] file_paths.xml already exposes updates/")
    else:
        fp.write_text(
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<paths xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <external-path name="my_images" path="." />\n'
            '    <cache-path name="engage_updates" path="updates/" />\n'
            "</paths>\n",
            encoding="utf-8",
        )
        print(f"  [OK] Created {fp.relative_to(WS)}")


def main():
    if not ANDROID.exists():
        print("android/ directory not found (generated by `npx cap add android` in CI).")
        sys.exit(0)
    print("Setting up ENGAGE native Android in-app updater...")
    write_plugin_java()
    patch_main_activity()
    patch_manifest()
    patch_file_paths()
    print("Android in-app updater setup complete!")


if __name__ == "__main__":
    main()
