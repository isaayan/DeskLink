# Publishing the iPhone app

The iPhone app lives in `android-app/ios`. It is the same web app as Android, wrapped with Capacitor. GitHub builds it on a Mac for every change (**Build DeskLink iPhone app**), so you never need Xcode for a normal release.

## One-time setup

1. **App ID.** In [Certificates, Identifiers & Profiles](https://developer.apple.com/account/resources/identifiers/list), add an App ID with the bundle ID `com.desklink.remote`. If that ID is taken, pick another, and change `PRODUCT_BUNDLE_IDENTIFIER` in `android-app/ios/App/App.xcodeproj/project.pbxproj` and `appId` in `android-app/capacitor.config.json`.
2. **App record.** In [App Store Connect](https://appstoreconnect.apple.com), choose **Apps > New App**, platform iOS, name DeskLink, the bundle ID above, SKU `desklink`.
3. **API key.** In App Store Connect, open **Users and Access > Integrations > App Store Connect API** and create a key with the **Admin** role (the build needs it to create signing certificates). Download the `.p8` file; Apple shows it only once.
4. **GitHub secrets.** In the repository, open **Settings > Secrets and variables > Actions** and add:

   | Secret | Value |
   | --- | --- |
   | `APPLE_TEAM_ID` | Your 10-character Team ID (Membership details) |
   | `ASC_KEY_ID` | The key's ID |
   | `ASC_ISSUER_ID` | The Issuer ID shown above the keys |
   | `ASC_KEY_P8_BASE64` | The `.p8` file as base64 |

   To make the base64 value on Windows:

   ```powershell
   [Convert]::ToBase64String([IO.File]::ReadAllBytes("AuthKey_XXXXXXXXXX.p8")) | Set-Clipboard
   ```

   On a Mac: `base64 -i AuthKey_XXXXXXXXXX.p8 | pbcopy`. Never commit the key or paste it anywhere else.

## Each release

Pushing a `v*` tag builds, signs and uploads the app to TestFlight. You can also start it by hand: **Actions > Build DeskLink iPhone app > Run workflow**, and tick **Upload to TestFlight**.

Then, in App Store Connect:

1. Test the build in TestFlight on your own iPhone.
2. Fill in the listing: description, keywords, support URL (`https://github.com/isaayan/DeskLink/issues`), privacy policy URL (`https://github.com/isaayan/DeskLink/blob/main/docs/CODE_SIGNING.md`), screenshots (6.9" and 13" iPad).
3. **App Privacy:** DeskLink collects no data. Nothing leaves the phone except to the user's own computer or to a phone the user connects to.
4. **Export compliance:** the app encrypts the link to the user's own computer with standard algorithms. Answer the questions for your case; this usually qualifies for the exemption for standard encryption.
5. **Notes for the reviewer:** explain that the app controls the reviewer's own computer, that **Connect to another phone** works with the web app and needs no computer, link the free desktop download and the [live demo](https://isaayan.github.io/DeskLink/#demo), and attach a short screen recording of a real connection.
6. Submit for review.

## What the app may use

| Permission | Why |
| --- | --- |
| Local network | Reaching the computer on the same Wi-Fi |
| Camera | Scanning the QR code in the DeskLink window |
| Microphone and speech | **Voice**, typing on the computer by speaking |
| Photos | Sending photos and videos the user picks |

Downloads are saved in the Files app under **On My iPhone > DeskLink > Downloads**.
