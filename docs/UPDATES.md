# Updates

**English** | [Türkçe](UPDATES.tr.md)

From version 3.6.0 on, DeskLink updates itself. Versions up to 3.5.1 cannot do this yet: install 3.6.0 over them by hand once. On Android, open the new APK without removing the app.

| Device | What happens | Switch off |
| --- | --- | --- |
| Windows, Linux | Downloads the new version and installs it when the window is closed and no phone has been connected for three minutes. | **Settings > Updates** |
| macOS | Tells you and installs with one click. macOS ties Screen Recording and Accessibility to the app's signature, so as long as DeskLink has no Apple signature it may ask for both again after an update. Signed versions update like Windows. | **Settings > Updates** |
| Android 12 and newer | Downloads on Wi-Fi and installs when you leave the app. Android asks once whether DeskLink may install apps. | Bottom of the connect screen |
| Older Android | Downloads on Wi-Fi; tap **Update** and confirm. | Bottom of the connect screen |
| iPhone | The App Store installs updates. DeskLink only says when one is out. | App Store settings |
| Web app | Always the newest version. | |

Settings and paired phones are kept.

## What is checked

- Downloads come only from DeskLink's releases on GitHub, over HTTPS.
- A package is used only when its SHA-256 matches. The computer app compares the release's `SHA256SUMS.txt` with the value GitHub shows; both must agree.
- Android refuses an update that is not signed with the same key as the installed app.
- Once the computer app is signed, it only accepts updates signed by the same publisher. Until then, the checks above show that a file is the one in the GitHub release, not who built it.

## When something goes wrong

The old version waits until the new one has started. If it does not start within two minutes, the old one is put back and opened again, and that version is not tried again by itself.

DeskLink leaves its folder alone when it may not write there, or when you keep other files in DeskLink's folder on Linux. It then shows a link to the download page. On a Mac, move DeskLink to Applications first; macOS runs fresh downloads from a read-only copy.
