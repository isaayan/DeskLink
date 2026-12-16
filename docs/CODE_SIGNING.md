**English** | [Türkçe](CODE_SIGNING.tr.md)

# Code signing policy

DeskLink's Windows downloads are not signed yet. We plan to apply to the [SignPath Foundation](https://signpath.org/) open source program. If it is approved, this page will say:

> Free code signing provided by [SignPath.io](https://about.signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).

## How releases are built

- Every release is built by [GitHub Actions](../.github/workflows/release.yml) from the tagged source code in this repository. Nothing is built or uploaded by hand.
- DeskLink signs only files built from its own source code. The Windows app includes the Python runtime and open source libraries it is built with, which are not signed by DeskLink.
- Each release is checked and approved by hand before it is signed.
- [SHA256SUMS.txt](https://github.com/isaayan/DeskLink/releases/latest) on each release lists the checksum of every file.

## Team roles

| Role | Members |
| --- | --- |
| Committers and reviewers | [isaayan](https://github.com/isaayan) |
| Approvers | [isaayan](https://github.com/isaayan) |

Contributions from anyone else come in as pull requests, and [CODEOWNERS](../.github/CODEOWNERS) requires a review from the owner before they are merged. Team members use multi-factor authentication for GitHub and SignPath.

## Privacy policy

This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it.

DeskLink only sends your screen, input and files between your computer and the phones you connect, or between two phones you connect to each other. It has no account, no analytics and no telemetry. It opens a web address only when you ask it to from your phone.

**Updates:** while automatic updates are on, the computer app and the Android app ask GitHub a few times a day whether there is a new version, and download it from there. The iPhone app asks the App Store. GitHub and Apple see your IP address, as with any visit to their sites; nothing about you or your computer is sent. Switch it off under **Settings > Updates** on the computer, or at the bottom of the connect screen in the Android app. See [Updates](UPDATES.md).

**Phone to phone** uses the same relay as remote access, only while its screen is open.

**Remote access** is off until you turn it on. While it is on, the computer stays connected to a relay server that introduces phones to it. The relay sees the computer's id and the IP addresses involved, never the screen, input or files, which travel encrypted end to end. Details are in [Remote access](REMOTE_ACCESS.md#privacy).

## Install and uninstall

DeskLink is a single app and has no installer. It starts in the background with your computer; you can switch that off under **Settings > Running in the background**, which also removes its start entry.

To remove it:

1. Close DeskLink and delete the app you downloaded.
2. Delete its settings, which hold your PIN and preferences:
   - **Windows:** the `%LOCALAPPDATA%\DeskLink` folder (DeskLink 3.1 and older kept `config.json` next to `DeskLink.exe`; newer versions move it)
   - **macOS:** `~/Library/Application Support/DeskLink`
   - **Linux:** `~/.config/DeskLink`
3. If you allowed DeskLink through the firewall, you can remove that rule in your firewall settings.
4. On Android, uninstall the DeskLink app like any other app.
