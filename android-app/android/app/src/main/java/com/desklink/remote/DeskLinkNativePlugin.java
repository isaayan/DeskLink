package com.desklink.remote;

import android.content.ContentResolver;
import android.content.ContentValues;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;
import android.util.Base64;
import android.webkit.MimeTypeMap;
import android.widget.Toast;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * What a web page cannot do on its own: send a Wake-on-LAN packet, and save
 * downloaded files into the phone's Downloads folder.
 */
@CapacitorPlugin(name = "DeskLinkNative")
public class DeskLinkNativePlugin extends Plugin {

    private static final int MAX_FILE_NAME = 180;
    private static final int MAX_SAVES = 4;
    private static final long MAX_SAVE_BYTES = 4L * 1024 * 1024 * 1024;
    private static final java.util.regex.Pattern IPV4 = java.util.regex.Pattern.compile(
            "^(25[0-5]|2[0-4]\\d|1?\\d?\\d)(\\.(25[0-5]|2[0-4]\\d|1?\\d?\\d)){3}$");

    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private final Map<String, Save> saves = new HashMap<>();

    private static final class Save {
        final OutputStream stream;
        final Uri uri;
        final String name;
        final File file;
        long limit = MAX_SAVE_BYTES;
        long written = 0;

        Save(OutputStream stream, Uri uri, String name, File file) {
            this.stream = stream;
            this.uri = uri;
            this.name = name;
            this.file = file;
        }
    }

    // ----- Wake-on-LAN -----

    static byte[] magicPacket(String mac) {
        String digits = mac == null ? "" : mac.replaceAll("[^0-9A-Fa-f]", "");
        if (digits.length() != 12) {
            throw new IllegalArgumentException("bad_mac");
        }
        byte[] address = new byte[6];
        for (int i = 0; i < 6; i++) {
            address[i] = (byte) Integer.parseInt(digits.substring(i * 2, i * 2 + 2), 16);
        }
        byte[] packet = new byte[6 + 16 * 6];
        for (int i = 0; i < 6; i++) {
            packet[i] = (byte) 0xFF;
        }
        for (int i = 6; i < packet.length; i += 6) {
            System.arraycopy(address, 0, packet, i, 6);
        }
        return packet;
    }

    @PluginMethod
    public void wake(PluginCall call) {
        String mac = call.getString("mac");
        String host = call.getString("host", "255.255.255.255");
        // Only a plain IPv4 address: no name lookups, no other ports.
        if (host == null || !IPV4.matcher(host).matches()) {
            call.reject("bad_host");
            return;
        }
        io.execute(() -> {
            try (DatagramSocket socket = new DatagramSocket()) {
                byte[] packet = magicPacket(mac);
                socket.setBroadcast(true);
                InetAddress target = InetAddress.getByName(host);
                for (int port : new int[] {9, 7}) {
                    for (int i = 0; i < 3; i++) {
                        socket.send(new DatagramPacket(packet, packet.length, target, port));
                    }
                }
                call.resolve();
            } catch (IllegalArgumentException e) {
                call.reject("bad_mac");
            } catch (IOException e) {
                call.reject("send_failed");
            }
        });
    }

    // ----- Saving downloads -----

    static String safeName(String raw) {
        String name = raw == null ? "" : raw.replace('\\', '/');
        name = name.substring(name.lastIndexOf('/') + 1).replaceAll("[\\x00-\\x1F<>:\"|?*]", "").trim();
        if (name.isEmpty() || name.startsWith(".")) {
            name = "file" + name;
        }
        return name.length() > MAX_FILE_NAME ? name.substring(0, MAX_FILE_NAME) : name;
    }

    private static String mimeFor(String name) {
        int dot = name.lastIndexOf('.');
        String type = dot < 0 ? null
                : MimeTypeMap.getSingleton().getMimeTypeFromExtension(name.substring(dot + 1).toLowerCase());
        return type == null ? "application/octet-stream" : type;
    }

    private Save open(String name) throws IOException {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            ContentResolver resolver = getContext().getContentResolver();
            ContentValues values = new ContentValues();
            values.put(MediaStore.Downloads.DISPLAY_NAME, name);
            values.put(MediaStore.Downloads.MIME_TYPE, mimeFor(name));
            values.put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS + "/DeskLink");
            values.put(MediaStore.Downloads.IS_PENDING, 1);
            Uri uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values);
            if (uri == null) {
                throw new IOException("no_uri");
            }
            OutputStream stream = resolver.openOutputStream(uri);
            if (stream == null) {
                throw new IOException("no_stream");
            }
            return new Save(stream, uri, name, null);
        }
        // Older Android: the app's own Downloads folder needs no permission.
        File folder = new File(getContext().getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS), "DeskLink");
        if (!folder.isDirectory() && !folder.mkdirs()) {
            throw new IOException("no_folder");
        }
        File file = new File(folder, name);
        int number = 1;
        while (file.exists()) {
            int dot = name.lastIndexOf('.');
            String stem = dot > 0 ? name.substring(0, dot) : name;
            String ext = dot > 0 ? name.substring(dot) : "";
            file = new File(folder, stem + " (" + number++ + ")" + ext);
        }
        return new Save(new FileOutputStream(file), Uri.fromFile(file), file.getName(), file);
    }

    @PluginMethod
    public void saveStart(PluginCall call) {
        String name = safeName(call.getString("name"));
        Double declared = call.getDouble("size");
        io.execute(() -> {
            synchronized (saves) {
                if (saves.size() >= MAX_SAVES) {
                    call.reject("busy");
                    return;
                }
            }
            try {
                Save save = open(name);
                if (declared != null && declared >= 0 && declared < MAX_SAVE_BYTES) {
                    save.limit = declared.longValue();
                }
                String id = UUID.randomUUID().toString();
                synchronized (saves) {
                    saves.put(id, save);
                }
                JSObject result = new JSObject();
                result.put("id", id);
                call.resolve(result);
            } catch (IOException | SecurityException e) {
                call.reject("io");
            }
        });
    }

    @PluginMethod
    public void saveChunk(PluginCall call) {
        String id = call.getString("id");
        String data = call.getString("data", "");
        io.execute(() -> {
            Save save;
            synchronized (saves) {
                save = saves.get(id);
            }
            if (save == null) {
                call.reject("bad_id");
                return;
            }
            try {
                byte[] bytes = Base64.decode(data, Base64.DEFAULT);
                if (save.written + bytes.length > save.limit) {
                    // More than the computer announced: stop and remove the file.
                    synchronized (saves) {
                        saves.remove(id);
                    }
                    discard(save);
                    call.reject("too_large");
                    return;
                }
                save.stream.write(bytes);
                save.written += bytes.length;
                call.resolve();
            } catch (IOException | IllegalArgumentException e) {
                call.reject("io");
            }
        });
    }

    private void discard(Save save) {
        try {
            save.stream.close();
        } catch (IOException ignored) {
            // Removing the file below is what matters.
        }
        try {
            if (save.file != null) {
                //noinspection ResultOfMethodCallIgnored
                save.file.delete();
            } else {
                getContext().getContentResolver().delete(save.uri, null, null);
            }
        } catch (SecurityException ignored) {
            // Nothing more can be done; the pending entry expires on its own.
        }
    }

    @PluginMethod
    public void saveAbort(PluginCall call) {
        String id = call.getString("id");
        io.execute(() -> {
            Save save;
            synchronized (saves) {
                save = saves.remove(id);
            }
            if (save != null) {
                discard(save);
            }
            call.resolve();
        });
    }

    @Override
    protected void handleOnDestroy() {
        synchronized (saves) {
            for (Save save : saves.values()) {
                discard(save);
            }
            saves.clear();
        }
        io.shutdown();
    }

    @PluginMethod
    public void saveEnd(PluginCall call) {
        String id = call.getString("id");
        io.execute(() -> {
            Save save;
            synchronized (saves) {
                save = saves.remove(id);
            }
            if (save == null) {
                call.reject("bad_id");
                return;
            }
            try {
                save.stream.close();
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    ContentValues values = new ContentValues();
                    values.put(MediaStore.Downloads.IS_PENDING, 0);
                    getContext().getContentResolver().update(save.uri, values, null, null);
                }
                getActivity().runOnUiThread(() -> Toast.makeText(
                        getContext(), "Downloads/DeskLink/" + save.name, Toast.LENGTH_SHORT).show());
                call.resolve();
            } catch (IOException e) {
                call.reject("io");
            }
        });
    }
}
