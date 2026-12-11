# DeskLink

**English** | [Türkçe](README.tr.md)

![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux%20%7C%20Android-4F46E5?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-6366F1?style=flat-square)

Open-source remote desktop for controlling a Windows, macOS, or Linux PC from an Android device or mobile browser over your local Wi-Fi network. DeskLink runs on your LAN without a cloud relay or account.

> **Network security:** DeskLink listens on your local network using HTTP/WebSocket without transport encryption. Use it only on a trusted private network; do not expose port `8765` to the internet or configure router port forwarding.

## Features

- Live desktop streaming and remote mouse/keyboard input on supported platforms.
- Android app and mobile-browser client; no mobile installation is required when using the browser.
- Touch and touchpad control modes, zoom, keyboard shortcuts, and reconnect support.
- Pinch to zoom, two-finger scrolling, and a presentation remote with a timer.
- Shared clipboard: move text between the phone and the computer.
- QR-code connection with a configurable PIN, lockout after repeated wrong PINs, and protection against other websites connecting.
- View-only mode and one-click disconnect for all phones on the computer.
- Unchanged screens are not sent again, which saves battery and Wi-Fi bandwidth.
- Turkish, English, and German interface translations.
- Windows desktop launcher with setup/start scripts.
- Linux X11/Xorg support. Wayland input control is not supported.

## Supported platforms

| Platform | Architecture / notes |
| --- | --- |
| Windows | x64 and ARM64 |
| macOS | Intel (x64) and Apple Silicon (ARM64) |
| Linux | x64 and ARM64; X11/Xorg only |
| Android | APK |
| Mobile browser | Install-free client on the same local network |

## Quick start

### Windows

Requirements: Python 3.10 or later.

1. Clone this repository and open its folder:

   ```bash
   git clone https://github.com/isaayan/DeskLink.git
   cd DeskLink
   ```
2. Double-click `Baslat.bat`. The first run installs the dependencies and builds DeskLink; later runs start it directly.
3. Allow DeskLink through Windows Firewall on **Private networks** when prompted.
4. Scan the QR code shown by the desktop app with your phone. Both devices must be on the same Wi-Fi network.

### macOS

Requirements: macOS 12 or later and Python 3.10 or later with Tk support.

```bash
cd pc-server
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r build-requirements.txt
python desktop_app.py
```

Grant Screen Recording permission for screen capture and Accessibility permission for mouse/keyboard control. When running from source, grant these permissions to Terminal/Python. Restart DeskLink after changing permissions.

To build a local app bundle, run `bash pc-server/Build-DeskLink-Mac.sh` from the repository root. The local bundle is unsigned; Gatekeeper may show a warning.

### Linux

Requirements: 64-bit Linux, Python 3.10 or later, and an X11/Xorg desktop session.

```bash
cd pc-server
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r build-requirements.txt
python desktop_app.py
```

Wayland sessions are not supported. Depending on your distribution, Tk and X11 runtime libraries may also be required. Install `xclip` or `xsel` to share the clipboard.

### Android

Install the Android APK from the repository's **Releases** page when one is available. For a local build, install Node.js 22 and JDK 21, then run:

```bash
cd android-app
npm ci
npm run cap:sync
cd android
./gradlew assembleDebug
```

The debug APK is intended for testing and sideloading. For stable releases and seamless upgrades, sign Android release builds with a project-owned release key. Never commit that key or its password.

## Releases

When published, the **Releases** page provides platform-specific downloads:

- `DeskLink-Windows-x64.exe`
- `DeskLink-Windows-arm64.exe`
- `DeskLink-macOS-x64.zip` and `DeskLink-macOS-arm64.zip`
- `DeskLink-Linux-x64.tar.gz` and `DeskLink-Linux-arm64.tar.gz`
- `DeskLink-Android.apk`
- `SHA256SUMS.txt` to verify downloaded release assets

Pushing a version tag such as `v2.1.0` starts the GitHub Actions release workflow. Windows and macOS release signing requires the repository's SignPath and Apple Developer credentials to be configured first. By default the workflow does not publish unsigned Windows/macOS desktop packages. To publish before signing is available, set the repository Actions variable `ALLOW_UNSIGNED_RELEASE` to `true`; those files end in `-unsigned`, and Windows SmartScreen or macOS Gatekeeper will warn about them.

Android updates only install over the previous version when both are signed with the same key. Add `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, and `ANDROID_KEY_PASSWORD` as Actions secrets before the first public release; without them the release stops, unless `ALLOW_UNSIGNED_RELEASE` is `true`, which publishes `DeskLink-Android-debug.apk`.

## Contributing

Bug reports, tests, documentation improvements, and code contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

Do not commit local PIN configuration, `.env` files, signing certificates, private keys, Android keystores, passwords, or tokens. Store release credentials only in GitHub Actions secrets/variables.

## License

DeskLink is licensed under the [MIT License](LICENSE).
