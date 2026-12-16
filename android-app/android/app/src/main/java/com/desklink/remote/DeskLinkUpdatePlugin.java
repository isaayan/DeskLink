package com.desklink.remote;

import android.app.PendingIntent;
import android.content.ActivityNotFoundException;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageInfo;
import android.content.pm.PackageInstaller;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;

import androidx.core.content.ContextCompat;
import androidx.core.content.pm.PackageInfoCompat;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Updates the app from DeskLink's GitHub releases. Android itself refuses a package that is not
 * signed with the key of the installed app, so a wrong file can never take its place.
 */
@CapacitorPlugin(name = "DeskLinkUpdate")
public class DeskLinkUpdatePlugin extends Plugin {

    private static final long MAX_APK_BYTES = 200L * 1024 * 1024;
    private static final int MAX_REDIRECTS = 5;

    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private BroadcastReceiver receiver;
    private volatile String readySha = "";

    private File apk() {
        return new File(new File(getContext().getCacheDir(), "update"), "DeskLink.apk");
    }

    private PackageInfo ownPackage() throws PackageManager.NameNotFoundException {
        return getContext().getPackageManager().getPackageInfo(getContext().getPackageName(), 0);
    }

    private boolean mayInstall() {
        return Build.VERSION.SDK_INT < Build.VERSION_CODES.O
                || getContext().getPackageManager().canRequestPackageInstalls();
    }

    @SuppressWarnings("deprecation")
    private boolean fromStore() {
        PackageManager packages = getContext().getPackageManager();
        String name = getContext().getPackageName();
        try {
            String source = Build.VERSION.SDK_INT >= Build.VERSION_CODES.R
                    ? packages.getInstallSourceInfo(name).getInstallingPackageName()
                    : packages.getInstallerPackageName(name);
            return "com.android.vending".equals(source);
        } catch (PackageManager.NameNotFoundException | IllegalArgumentException e) {
            return false;
        }
    }

    @PluginMethod
    public void info(PluginCall call) {
        try {
            JSObject result = new JSObject();
            result.put("version", ownPackage().versionName);
            result.put("store", fromStore());
            result.put("allowed", mayInstall());
            // From Android 12 an app may update itself without asking, once it is allowed to install.
            result.put("silent", mayInstall() && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S);
            call.resolve(result);
        } catch (PackageManager.NameNotFoundException e) {
            call.reject("io");
        }
    }

    /** Opens the one switch Android wants: may DeskLink install apps? */
    @PluginMethod
    public void allow(PluginCall call) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Intent intent = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    Uri.parse("package:" + getContext().getPackageName()));
            try {
                getActivity().startActivity(intent);
            } catch (ActivityNotFoundException e) {
                call.reject("io");
                return;
            }
        }
        call.resolve();
    }

    // ----- Downloading -----

    static boolean isGitHub(URL url) {
        String host = url.getHost().toLowerCase(Locale.ROOT);
        return "https".equals(url.getProtocol())
                && (host.equals("github.com") || host.endsWith(".githubusercontent.com"));
    }

    private static HttpURLConnection open(String address) throws IOException {
        URL url = new URL(address);
        for (int i = 0; i <= MAX_REDIRECTS; i++) {
            if (!isGitHub(url)) {
                throw new IOException("not_github");
            }
            HttpURLConnection connection = (HttpURLConnection) url.openConnection();
            connection.setInstanceFollowRedirects(false); // Every hop is checked above.
            connection.setConnectTimeout(20000);
            connection.setReadTimeout(30000);
            connection.setRequestProperty("User-Agent", "DeskLink");
            int status = connection.getResponseCode();
            if (status == 200) {
                return connection;
            }
            String next = connection.getHeaderField("Location");
            connection.disconnect();
            if (status < 300 || status >= 400 || next == null) {
                throw new IOException("status_" + status);
            }
            url = new URL(url, next);
        }
        throw new IOException("redirects");
    }

    private static String hex(byte[] bytes) {
        StringBuilder text = new StringBuilder();
        for (byte b : bytes) {
            text.append(String.format(Locale.ROOT, "%02x", b));
        }
        return text.toString();
    }

    private static MessageDigest sha256() throws IOException {
        try {
            return MessageDigest.getInstance("SHA-256");
        } catch (NoSuchAlgorithmException e) {
            throw new IOException(e);
        }
    }

    @PluginMethod
    public void download(PluginCall call) {
        String address = call.getString("url", "");
        String sha = call.getString("sha256", "").toLowerCase(Locale.ROOT);
        long expected = call.getData().optLong("size", 0);
        if (!sha.matches("[0-9a-f]{64}") || expected <= 0 || expected > MAX_APK_BYTES) {
            call.reject("package");
            return;
        }
        io.execute(() -> {
            File target = apk();
            readySha = "";
            try {
                File folder = target.getParentFile();
                if (folder == null || (!folder.isDirectory() && !folder.mkdirs())) {
                    throw new IOException("no_folder");
                }
                if (!fetch(address, target, expected).equals(sha)) {
                    throw new SecurityException("checksum");
                }
                if (!isNewerDeskLink(target)) {
                    throw new SecurityException("package");
                }
                readySha = sha;
                call.resolve();
            } catch (SecurityException e) {
                //noinspection ResultOfMethodCallIgnored
                target.delete();
                call.reject(e.getMessage());
            } catch (IOException e) {
                //noinspection ResultOfMethodCallIgnored
                target.delete();
                call.reject("network");
            }
        });
    }

    private String fetch(String address, File target, long expected) throws IOException {
        MessageDigest digest = sha256();
        HttpURLConnection connection = open(address);
        long received = 0;
        int shown = -1;
        try (InputStream in = connection.getInputStream(); OutputStream out = new FileOutputStream(target)) {
            byte[] block = new byte[64 * 1024];
            int count;
            while ((count = in.read(block)) > 0) {
                received += count;
                if (received > expected) {
                    throw new SecurityException("checksum");
                }
                digest.update(block, 0, count);
                out.write(block, 0, count);
                int percent = (int) (received * 100 / expected);
                if (percent != shown) {
                    shown = percent;
                    JSObject event = new JSObject();
                    event.put("percent", percent);
                    notifyListeners("progress", event);
                }
            }
        } finally {
            connection.disconnect();
        }
        return hex(digest.digest());
    }

    private boolean isNewerDeskLink(File file) {
        PackageInfo found = getContext().getPackageManager().getPackageArchiveInfo(file.getPath(), 0);
        try {
            return found != null && getContext().getPackageName().equals(found.packageName)
                    && PackageInfoCompat.getLongVersionCode(found)
                    > PackageInfoCompat.getLongVersionCode(ownPackage());
        } catch (PackageManager.NameNotFoundException e) {
            return false;
        }
    }

    // ----- Installing -----

    @PluginMethod
    public void install(PluginCall call) {
        boolean silent = Boolean.TRUE.equals(call.getBoolean("silent", false));
        if (!mayInstall()) {
            call.reject("not_allowed");
            return;
        }
        if (silent && Build.VERSION.SDK_INT < Build.VERSION_CODES.S) {
            call.reject("needs_user");
            return;
        }
        io.execute(() -> {
            if (readySha.isEmpty() || !apk().isFile()) {
                call.reject("package");
                return;
            }
            try {
                commit(silent);
                call.resolve(); // The result arrives as "installed"; on success Android ends this version.
            } catch (SecurityException | IOException | IllegalArgumentException e) {
                call.reject("io");
            }
        });
    }

    private void commit(boolean silent) throws IOException {
        PackageInstaller installer = getContext().getPackageManager().getPackageInstaller();
        PackageInstaller.SessionParams params =
                new PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL);
        params.setAppPackageName(getContext().getPackageName());
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
            params.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED);
        }
        int id = installer.createSession(params);
        try (PackageInstaller.Session session = installer.openSession(id)) {
            if (!copyInto(session).equals(readySha)) {
                session.abandon();
                throw new IOException("changed");
            }
            session.commit(resultIntent(silent).getIntentSender());
        }
    }

    private String copyInto(PackageInstaller.Session session) throws IOException {
        MessageDigest digest = sha256();
        File file = apk();
        try (InputStream in = new FileInputStream(file);
             OutputStream out = session.openWrite("DeskLink", 0, file.length())) {
            byte[] block = new byte[64 * 1024];
            int count;
            while ((count = in.read(block)) > 0) {
                digest.update(block, 0, count);
                out.write(block, 0, count);
            }
            session.fsync(out);
        }
        return hex(digest.digest());
    }

    private PendingIntent resultIntent(boolean silent) {
        Context context = getContext().getApplicationContext();
        String action = context.getPackageName() + ".UPDATE_RESULT";
        if (receiver != null) {
            context.unregisterReceiver(receiver);
        }
        receiver = new BroadcastReceiver() {
            @Override
            public void onReceive(Context from, Intent intent) {
                onResult(intent, silent);
            }
        };
        ContextCompat.registerReceiver(
                context, receiver, new IntentFilter(action), ContextCompat.RECEIVER_NOT_EXPORTED);
        // The system fills in the result, so this one has to be mutable; it only reaches this app.
        int flags = PendingIntent.FLAG_UPDATE_CURRENT
                | (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S ? PendingIntent.FLAG_MUTABLE : 0);
        return PendingIntent.getBroadcast(
                context, 1, new Intent(action).setPackage(context.getPackageName()), flags);
    }

    @SuppressWarnings("deprecation")
    private void onResult(Intent intent, boolean silent) {
        int status = intent.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE);
        String code = "failed";
        if (status == PackageInstaller.STATUS_PENDING_USER_ACTION) {
            Intent confirm = intent.getParcelableExtra(Intent.EXTRA_INTENT);
            if (confirm != null && !silent) {
                getActivity().startActivity(confirm);
                return;
            }
            code = "needs_user"; // Never put a window over whatever the person is doing now.
        } else if (status == PackageInstaller.STATUS_SUCCESS) {
            code = "ok";
        } else if (status == PackageInstaller.STATUS_FAILURE_ABORTED) {
            code = "cancelled";
        } else if (status == PackageInstaller.STATUS_FAILURE_CONFLICT
                || status == PackageInstaller.STATUS_FAILURE_INCOMPATIBLE) {
            code = "conflict";
        }
        JSObject event = new JSObject();
        event.put("code", code);
        notifyListeners("installed", event);
    }

    @Override
    protected void handleOnDestroy() {
        if (receiver != null) {
            getContext().getApplicationContext().unregisterReceiver(receiver);
            receiver = null;
        }
        io.shutdown();
    }
}
