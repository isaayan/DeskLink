# Use your phone as a second screen

DeskLink already shows any screen the computer has. To give your phone a screen of its own, add a virtual screen to the computer, then pick it on the phone. The computer treats it like a real monitor: drag windows onto it, and see and use them on the phone by touch.

This works best on the same Wi-Fi, where the picture is quickest. It also works from anywhere.

## Windows 10 and 11

1. Install the free, open-source [Virtual Display Driver](https://github.com/VirtualDrivers/Virtual-Display-Driver). Its installers are signed through SignPath. Either:
   - download the installer from its [releases page](https://github.com/VirtualDrivers/Virtual-Display-Driver/releases/latest), or
   - run this in a terminal:

     ```powershell
     winget install --id=VirtualDrivers.Virtual-Display-Driver -e
     ```

   DeskLink has both under **Settings > Use your phone as a second screen**.
2. Open **Settings > System > Display** in Windows. The new screen is there; choose **Extend these displays**, and set its resolution. A phone held sideways suits 1920 x 1080 or 2400 x 1080.
3. On the phone, connect with DeskLink, tap the screen button (**Display 1**) in the quick controls and pick the new screen.

To remove it later, uninstall Virtual Display Driver from **Settings > Apps**.

## macOS

1. Install the free [BetterDisplay](https://github.com/waydabber/BetterDisplay) app and create a new virtual screen in it.
2. In **System Settings > Displays**, arrange it next to your main screen.
3. On the phone, tap the screen button and pick the new screen.

## Linux

How to add a virtual screen depends on the desktop and graphics driver:

- **X11 with Intel graphics:** `xrandr` often lists a `VIRTUAL1` output. Add a mode for it and turn it on, for example `xrandr --newmode`, `--addmode VIRTUAL1` and `--output VIRTUAL1 --mode ... --right-of ...`.
- **Other setups:** the [EVDI](https://github.com/DisplayLink/evdi) kernel module adds virtual screens on many systems.

Then pick the new screen with the screen button on the phone.

## Good to know

- DeskLink only shows the screen; the driver or app above creates it. DeskLink does not install drivers by itself.
- A watch-only phone sees the second screen but cannot use it.
