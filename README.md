# DeskLink

<p align="center">
  <a href="https://isaayan.github.io/DeskLink/"><img src="website/images/banner.png" alt="DeskLink" width="100%"></a>
</p>

<p align="center"><b>See and control your computer from your phone, over your own Wi-Fi.</b><br>Free and open source. No account, no cloud, no time limit.</p>

<p align="center">
  <a href="https://github.com/isaayan/DeskLink/actions/workflows/desktop-ci.yml"><img src="https://github.com/isaayan/DeskLink/actions/workflows/desktop-ci.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-4B53E0" alt="Windows, macOS, Linux">
  <img src="https://img.shields.io/badge/Android%20%7C%20iPhone-4B53E0" alt="Android, iPhone">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-62D5D0" alt="MIT"></a>
</p>

<p align="center"><b>English</b> · <a href="README.tr.md">Türkçe</a><br><a href="https://isaayan.github.io/DeskLink/">Website</a> · <a href="https://github.com/isaayan/DeskLink/releases">Download</a> · <a href="#quick-start">Quick start</a> · <a href="CONTRIBUTING.md">Contribute</a></p>

<table>
  <tr>
    <td width="33%"><img src="website/images/remote-en.png" alt="Control"></td>
    <td width="33%"><img src="website/images/present-en.png" alt="Present"></td>
    <td width="33%"><img src="website/images/settings-en.png" alt="Settings"></td>
  </tr>
  <tr align="center"><td>Control</td><td>Present</td><td>Settings</td></tr>
</table>

## Features

| | |
| --- | --- |
| **Touch or touchpad** | Tap the screen directly, or use your phone as a laptop touchpad. Pinch to zoom up to 5x. |
| **Keyboard and shortcuts** | Type, copy and paste, switch tabs and windows, control volume and media. |
| **Presentation remote** | Large next and previous buttons, a timer and a black screen. |
| **Shared clipboard** | Move text between your phone and computer. |
| **PIN protection** | Wrong PINs lock the device out, and other websites cannot connect. |
| **You stay in charge** | Switch to view-only or disconnect every phone from the computer. |
| **Saves battery and Wi-Fi** | Unchanged screens are not sent again. |
| **Three languages** | English, Turkish and German, in light or dark. |

## Supported platforms

| Device | Support |
| --- | --- |
| Windows | x64 and ARM64 |
| macOS 12+ | Intel and Apple silicon |
| Linux | x64 and ARM64; X11/Xorg only, no Wayland |
| Android | App (APK) or browser |
| iPhone and iPad | Browser |

## Quick start

1. Get DeskLink from [Releases](https://github.com/isaayan/DeskLink/releases), or [run it from source](#run-from-source).
2. Open it on your computer. Allow it through the firewall on **private networks** if asked.
3. Scan the QR code with your phone, on the same Wi-Fi.

> [!IMPORTANT]
> The connection is not encrypted. Use DeskLink only on Wi-Fi you trust, and never expose port `8765` to the internet.

## Run from source

You need Python 3.10 or later.

**Windows:** double-click `Baslat.bat`. The first run installs the dependencies and builds DeskLink.

**macOS and Linux:**

```bash
git clone https://github.com/isaayan/DeskLink.git
cd DeskLink/pc-server
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python desktop_app.py
```

- **macOS:** allow Screen Recording and Accessibility for Terminal (or DeskLink) in System Settings, then restart it. Use a Python with Tk support.
- **Linux:** use an X11/Xorg session. You may need your distribution's Tk package, and `xclip` or `xsel` for the shared clipboard.

<details>
<summary><b>Build the Android app</b></summary>

You need Node.js 22 and JDK 21.

```bash
cd android-app
npm ci
npm run cap:sync
cd android
./gradlew assembleDebug
```

The debug APK is for testing. It cannot be updated to a release signed with another key.

</details>

<details>
<summary><b>Build desktop packages</b></summary>

- macOS: `bash pc-server/Build-DeskLink-Mac.sh`
- Linux: `bash pc-server/Build-DeskLink-Linux.sh`
- Windows: `scripts\windows\Build-DeskLink.bat`

Maintainers: see [publishing a release](docs/RELEASING.md).

</details>

## Contributing

Bug reports, ideas and pull requests are welcome, in English or Turkish. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems [privately](SECURITY.md).

## License

[MIT](LICENSE)
