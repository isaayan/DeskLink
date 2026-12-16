<h1 align="center"><img src="website/icon.svg" width="72" alt=""><br>DeskLink</h1>

<p align="center"><b>Control your computer from your phone or another computer, and send files both ways, on your own Wi-Fi or from anywhere.</b><br>Free and open source. No account, no subscription, no time limit.</p>

<p align="center"><b>English</b> &nbsp;|&nbsp; <a href="README.tr.md">Türkçe</a></p>

<p align="center">
  <a href="https://isaayan.github.io/DeskLink/"><img src="website/images/button-demo-en.png" height="52" alt="Try the live demo"></a>
  &nbsp;
  <a href="https://github.com/isaayan/DeskLink/releases/latest"><img src="website/images/button-download-en.png" height="52" alt="Download"></a>
</p>

<p align="center">
  <a href="https://isaayan.github.io/DeskLink/"><img src="website/images/demo-en.gif" width="100%" alt="Animation: tapping, drawing and typing on a phone controls the computer next to it. Opens the live demo website."></a>
</p>

<p align="center">No download needed. <a href="https://isaayan.github.io/DeskLink/"><b>Open the live demo</b></a> and control a pretend computer from your browser.</p>

<p align="center">
  <a href="https://github.com/isaayan/DeskLink/actions/workflows/desktop-ci.yml"><img src="https://github.com/isaayan/DeskLink/actions/workflows/desktop-ci.yml/badge.svg?branch=main" alt="Tests"></a>
  <a href="https://github.com/isaayan/DeskLink/releases/latest"><img src="https://img.shields.io/github/v/release/isaayan/DeskLink?color=4B53E0" alt="Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-4B53E0" alt="MIT"></a>
</p>

## Features

| | |
| --- | --- |
| **Remote access** | Connect over mobile data or any Wi-Fi with an encrypted direct link. Pair once with a QR code or link; no need to be on the same network first. |
| **Files** | Get files you left on the computer, search them, and send files from your phone, or from another computer. Connect for files only, without the screen. You choose which folders are shared, what the phone may do and how big a file can be. Received files are only saved, never opened or run, and Windows marks them as downloaded from the internet. |
| **Send where you want** | Pick the folder on the computer before sending, for example photos to Pictures and PDFs to a work folder, or make a new one from the phone. A bar shows how far a batch has got. Received files land in a DeskLink folder on the Desktop unless you choose otherwise. |
| **Phone backup** | Back up photos and videos to the computer every day, week or month, only on the same Wi-Fi if you like. Each phone gets its own folder, sorted by month, and nothing is copied twice. The Android app finds new photos by itself; on other phones you pick them. |
| **Phone to phone** | Connect two phones with a QR code and send files, photos, text and links both ways, on any network and end-to-end encrypted. Works between the apps and the web app, so Android and iPhone can share too. |
| **Updates itself** | New versions install over the old one, with settings and paired phones kept. The computer app waits until no phone is connected and goes back by itself if the new version does not start. You can switch it off. [Details](docs/UPDATES.md). |
| **Always ready** | DeskLink starts with the computer and keeps running in the tray when you close the window, so the phone can connect without you opening anything. |
| **You say yes** | Every remote connection is approved on the computer. Phones you trust can connect while nobody is home, for files only or for everything. |
| **Power and wake** | Lock, sleep, restart or shut down the computer, and wake it again with Wake-on-LAN. |
| **Type by voice** | Tap the microphone and talk; your words are typed on the computer wherever the cursor is, for example a message to Claude. Optionally it presses Enter for you. Works in the browser app over https; elsewhere, use your keyboard's microphone. |
| **Control panel** | Live processor, memory, disk, network and graphics card load and temperatures, a big clock, and a deck of buttons for media, windows and editing. Add your own buttons for shortcuts, text or websites. Connect with **Panel only** and an old phone becomes a desk panel: no screen is sent at all. |
| **Second screen** | Add a free virtual screen to the computer and your phone shows it as a second display. See [how](docs/SECOND_SCREEN.md). |
| **Touch or touchpad** | Tap the screen directly, or use your phone as a laptop touchpad. Pinch to zoom up to 5x. |
| **Keyboard and shortcuts** | Type, copy and paste, switch tabs and windows, control volume and media. |
| **Presentation remote** | Large next and previous buttons, a timer and a black screen. |
| **Shared clipboard** | Move text between your phone and computer. |
| **PIN protection** | The PIN never crosses the network: on the same Wi-Fi, too, everything is end-to-end encrypted (SPAKE2, ChaCha20, HMAC-SHA256). Wrong PINs lock the device out, and other websites cannot connect. |
| **You stay in charge** | Switch to view-only or disconnect every phone from the computer. |
| **Saves battery and Wi-Fi** | Unchanged screens are not sent again. |
| **Three languages** | English, Turkish and German, in light or dark. |

<table>
  <tr>
    <td width="33%"><img src="website/images/panel-en.webp" alt="Control panel"></td>
    <td width="33%"><img src="website/images/voice-en.webp" alt="Type by voice"></td>
    <td width="33%"><img src="website/images/files-en.webp" alt="Files"></td>
  </tr>
  <tr align="center"><td>Control panel</td><td>Type by voice</td><td>Files</td></tr>
</table>

## Supported platforms

| Device | Support |
| --- | --- |
| Windows | x64 and ARM64 |
| macOS 12+ | Intel and Apple silicon |
| Linux | x64 and ARM64; X11/Xorg only, no Wayland |
| Android | App (APK) or browser |
| iPhone and iPad | Browser; an iPhone app is on its way to the App Store |

## Quick start

The website has a [step-by-step guide](https://isaayan.github.io/DeskLink/#how) you can click through first.

1. Get DeskLink from [Releases](https://github.com/isaayan/DeskLink/releases/latest), or [run it from source](#run-from-source).
2. Open it on your computer. Allow it through the firewall on **private networks** if asked.
3. On the **Connect** page, pick where your phone is and scan that QR code with your phone's camera, or with **Scan the QR code** in the DeskLink app. Typing the address and PIN works too.
   - **Same Wi-Fi** works while the phone is on the computer's Wi-Fi. The window names the network.
   - **Remote** works on mobile data, another Wi-Fi or at home. Turn it on once; the computer asks you to allow each connection. Read [how it works and how to wake the computer](docs/REMOTE_ACCESS.md).
4. Only need files or the control panel? Connect with **Files** or **Panel** instead of **Connect** on the phone. From another computer, open **Settings > Connect to another computer**, or the [web app](https://isaayan.github.io/DeskLink/app/) in any browser.

Each device gets its own settings on the computer: full control, watch only or files only, and whether it may connect while nobody is there. The file settings choose the shared folders, where received files go, the size limit and whether programs are refused. See [Files](docs/REMOTE_ACCESS.md#files) for the limits.

Downloads are not signed yet, so Windows and macOS may warn you on first launch. Read our [code signing policy](docs/CODE_SIGNING.md), which also covers privacy and how to uninstall.

> [!IMPORTANT]
> The page the phone opens on the same Wi-Fi is served over plain `http`, so someone who controls that network could change it. The connection itself is encrypted, but on Wi-Fi you do not trust, use the app or **Remote access**. Never expose port `8765` to the internet.

## How to use

Once connected, the phone shows the computer's screen. The bar at the bottom holds the keyboard, **Voice**, **Panel**, files, the clipboard and power.

| On the phone | On the computer |
| --- | --- |
| Tap | Click where you tapped |
| Tap twice quickly | Double click |
| Touch and hold, or tap with two fingers | Right click |
| Drag one finger | Drag, select text or move windows |
| Slide two fingers up, down or sideways | Scroll |
| Pinch | Zoom in and out; slide while zoomed to look around |

- **Double-click:** tap the same spot twice quickly.
- **Landscape:** turn the phone and the screen fills the height, with the buttons in a slim column on the side. The eye button shows only the computer's screen; tap the faint button in the corner to bring the buttons back.
- **Touch or touchpad:** the button at the top switches modes. In touchpad mode your finger moves the pointer like a laptop touchpad, and buttons appear for left, double and right click.
- **Sharp picture:** while you move, the picture stays fast. When the screen stops for a moment, a sharp frame follows, so zooming in on small text works.
- **Keyboard and Voice:** type with the phone's keyboard, or tap **Voice** and speak. The text is typed on the computer.
- **Panel:** live clock, processor, graphics card, memory, disk and network, with media, window and shortcut buttons. Add your own buttons for shortcuts, text or websites. To use an old phone only as a panel, connect with **Panel**; the computer then never captures the screen.
- **Files:** browse the shared folders, download, and send files or whole folders to the computer. **To:** chooses the folder they go to. Received files are only saved, never opened or run. For a folder to appear there, tick "The phone may also save files into this folder" for it on the computer.
- **Backup:** in Files, **Backup > Set up** picks how often. Backups go to Pictures > DeskLink Backup > phone > month.
- **Screens:** if the computer has more than one display, pick which one to see. A phone can also be [a second screen](docs/SECOND_SCREEN.md).
- **Power:** lock, sleep, restart or shut down. A sleeping computer can be woken with Wake-on-LAN; see [how to wake the computer](docs/REMOTE_ACCESS.md).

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

## Security

- DeskLink listens on port `8765` on all network interfaces for phones on the same Wi-Fi. Never forward this port on your router; **Remote access** opens no ports.
- The same Wi-Fi connection is encrypted end to end too, and the PIN never crosses the network. The phone proves it knows the PIN with SPAKE2; the screen, keyboard and files are encrypted with ChaCha20 and sealed with HMAC-SHA256. Someone listening on the network sees neither the PIN nor the picture, and wrong PIN attempts are counted and locked out.
- **Remote access** connections are WebRTC, encrypted end to end. The relay only introduces the two devices and never sees the screen or files. Each new device must be paired once, and the computer asks you to allow connections.
- Files from the phone are only saved, never opened or run. On Windows they are marked as downloaded from the internet, so SmartScreen warns before running them, and nothing can be written to startup folders.
- The phone keeps a key derived from the PIN, not the PIN itself.
- Settings, including the PIN, are stored in `%LOCALAPPDATA%\DeskLink\config.json` on Windows, `~/.config/DeskLink/config.json` on Linux and `~/Library/Application Support/DeskLink/config.json` on macOS, and are never uploaded.

Report security problems [privately](SECURITY.md).

## Contributing

Bug reports, ideas and pull requests are welcome, in English or Turkish. Start with [CONTRIBUTING.md](CONTRIBUTING.md). Report security problems [privately](SECURITY.md).

## Support

DeskLink is free and stays free. If it helps you, you can buy me a coffee or sponsor me on GitHub. It pays for code-signing certificates and more time for new features.

<a href="https://buymeacoffee.com/isaayan"><img src="website/images/button-coffee-en.png" height="48" alt="Buy me a coffee"></a>
&nbsp;
<a href="https://github.com/sponsors/isaayan"><img src="website/images/button-sponsor-en.png" height="48" alt="Sponsor on GitHub"></a>

## License

DeskLink is released under the [MIT license](LICENSE). You may use, change and share it, also commercially, as long as you keep the copyright notice. It comes without warranty.
