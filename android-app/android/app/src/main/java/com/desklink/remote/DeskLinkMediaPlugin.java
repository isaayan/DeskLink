package com.desklink.remote;

import android.Manifest;
import android.content.ContentResolver;
import android.content.ContentUris;
import android.database.Cursor;
import android.net.Uri;
import android.os.Build;
import android.provider.MediaStore;
import android.util.Base64;

import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;

import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Backing up photos and videos: lists the ones added since the last backup and
 * reads them piece by piece, so the page can send them to the computer.
 * Only reads; never changes or deletes anything on the phone.
 */
@CapacitorPlugin(
        name = "DeskLinkMedia",
        permissions = {
                @Permission(alias = "media", strings = {
                        Manifest.permission.READ_MEDIA_IMAGES,
                        Manifest.permission.READ_MEDIA_VIDEO,
                }),
                @Permission(alias = "storage", strings = { Manifest.permission.READ_EXTERNAL_STORAGE }),
        }
)
public class DeskLinkMediaPlugin extends Plugin {

    private static final int MAX_ITEMS = 5000;
    private static final int MAX_CHUNK = 512 * 1024;

    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private final Map<String, Reader> readers = new HashMap<>();

    private static final class Reader {
        final InputStream stream;
        long position = 0;

        Reader(InputStream stream) {
            this.stream = stream;
        }
    }

    private String alias() {
        return Build.VERSION.SDK_INT >= 33 ? "media" : "storage";
    }

    private boolean allowed() {
        return getPermissionState(alias()) == PermissionState.GRANTED;
    }

    @PluginMethod
    public void access(PluginCall call) {
        if (allowed()) {
            JSObject result = new JSObject();
            result.put("granted", true);
            call.resolve(result);
            return;
        }
        requestPermissionForAlias(alias(), call, "accessAnswered");
    }

    @PermissionCallback
    private void accessAnswered(PluginCall call) {
        JSObject result = new JSObject();
        result.put("granted", allowed());
        call.resolve(result);
    }

    /** A whole number from the page. getLong alone ignores every number small enough to be an int. */
    static long whole(PluginCall call, String name) {
        return Math.max(0L, call.getData().optLong(name, 0L));
    }

    /** Photos and videos added after "since" (seconds), oldest first. */
    @PluginMethod
    public void list(PluginCall call) {
        if (!allowed()) {
            call.reject("not_allowed");
            return;
        }
        final long since = whole(call, "since");
        io.execute(() -> {
            try {
                JSArray items = new JSArray();
                listFrom(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, since, items);
                listFrom(MediaStore.Video.Media.EXTERNAL_CONTENT_URI, since, items);
                JSObject result = new JSObject();
                result.put("items", items);
                call.resolve(result);
            } catch (Exception e) {
                call.reject("io");
            }
        });
    }

    private void listFrom(Uri collection, long since, JSArray items) {
        String[] columns = {
                MediaStore.MediaColumns._ID,
                MediaStore.MediaColumns.DISPLAY_NAME,
                MediaStore.MediaColumns.SIZE,
                MediaStore.MediaColumns.DATE_ADDED,
                MediaStore.MediaColumns.DATE_MODIFIED,
                MediaStore.MediaColumns.MIME_TYPE,
        };
        String where = MediaStore.MediaColumns.DATE_ADDED + " > ?";
        String[] args = { String.valueOf(since) };
        String order = MediaStore.MediaColumns.DATE_ADDED + " ASC";
        ContentResolver resolver = getContext().getContentResolver();
        try (Cursor cursor = resolver.query(collection, columns, where, args, order)) {
            if (cursor == null) {
                return;
            }
            while (cursor.moveToNext() && items.length() < MAX_ITEMS) {
                long id = cursor.getLong(0);
                long size = cursor.getLong(2);
                if (size <= 0) {
                    continue;
                }
                JSObject item = new JSObject();
                item.put("uri", ContentUris.withAppendedId(collection, id).toString());
                item.put("name", cursor.getString(1));
                item.put("size", size);
                item.put("added", cursor.getLong(3));
                item.put("modified", cursor.getLong(4));
                item.put("mime", cursor.getString(5));
                items.put(item);
            }
        }
    }

    /** One piece of a photo or video, as base64. Reads go forward; a jump back starts over. */
    @PluginMethod
    public void read(PluginCall call) {
        final String uri = call.getString("uri", "");
        final long offset = whole(call, "offset");
        final int length = Math.max(1, Math.min(MAX_CHUNK, call.getInt("length", 65536)));
        if (!allowed() || !uri.startsWith("content://media/")) {
            call.reject("not_allowed");
            return;
        }
        io.execute(() -> {
            try {
                Reader reader = readers.get(uri);
                if (reader == null || reader.position > offset) {
                    close(uri);
                    InputStream stream = getContext().getContentResolver().openInputStream(Uri.parse(uri));
                    if (stream == null) {
                        call.reject("io");
                        return;
                    }
                    reader = new Reader(stream);
                    readers.put(uri, reader);
                }
                while (reader.position < offset) {
                    long skipped = reader.stream.skip(offset - reader.position);
                    if (skipped <= 0) {
                        break;
                    }
                    reader.position += skipped;
                }
                byte[] buffer = new byte[length];
                int filled = 0;
                while (filled < length) {
                    int count = reader.stream.read(buffer, filled, length - filled);
                    if (count < 0) {
                        break;
                    }
                    filled += count;
                }
                reader.position += filled;
                if (filled < length) {
                    close(uri); // The end of the file.
                }
                JSObject result = new JSObject();
                result.put("data", Base64.encodeToString(buffer, 0, filled, Base64.NO_WRAP));
                call.resolve(result);
            } catch (IOException | SecurityException e) {
                close(uri);
                call.reject("io");
            }
        });
    }

    @PluginMethod
    public void done(PluginCall call) {
        final String uri = call.getString("uri", "");
        io.execute(() -> {
            close(uri);
            call.resolve();
        });
    }

    private void close(String uri) {
        Reader reader = readers.remove(uri);
        if (reader != null) {
            try {
                reader.stream.close();
            } catch (IOException ignored) {
                // Already closed.
            }
        }
    }
}
