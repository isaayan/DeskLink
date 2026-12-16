# Publishing a release

**English** | [Türkçe](RELEASING.tr.md)

Pushing a version tag such as `v2.1.0` starts the GitHub Actions release workflow. Windows and macOS release signing requires the repository's SignPath and Apple Developer credentials to be configured first. By default the workflow does not publish unsigned Windows/macOS desktop packages. To publish before signing is available, set the repository Actions variable `ALLOW_UNSIGNED_RELEASE` to `true`; those files end in `-unsigned`, and Windows SmartScreen or macOS Gatekeeper will warn about them.

Android updates only install over the previous version when both are signed with the same key. Add `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS`, and `ANDROID_KEY_PASSWORD` as Actions secrets before the first public release; without them the release stops, unless `ALLOW_UNSIGNED_RELEASE` is `true`, which publishes `DeskLink-Android-debug.apk`.

Installed apps update themselves from the latest release, so its file names and `SHA256SUMS.txt` must stay as they are. The release stays a draft until every file is uploaded. A wrong release reaches everyone within hours: fix it with a new, higher version, because apps never go back to a lower one. See [Updates](UPDATES.md).

The Turkish guide lists every signing secret and how to create it.

## Relay for remote access

The relay is not part of the release workflow. Deploy it once, and again only when `relay/` changes, with `npx wrangler deploy` as described in [relay/README.md](../relay/README.md). Its address must match `DEFAULT_RELAY` in `pc-server/remote.py` and `mobile-web/transport.js`. The phone app at `/app/` is published with the website by the Pages workflow.
