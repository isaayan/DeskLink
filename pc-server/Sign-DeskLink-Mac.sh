#!/bin/bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
    echo "Usage: Sign-DeskLink-Mac.sh <output-zip>" >&2
    exit 2
fi

: "${APPLE_DEVELOPER_ID_P12_BASE64:?Set the Apple Developer ID certificate secret}"
: "${APPLE_DEVELOPER_ID_P12_PASSWORD:?Set the Apple certificate password secret}"
: "${APPLE_ID:?Set the Apple ID secret}"
: "${APPLE_APP_SPECIFIC_PASSWORD:?Set the Apple app-specific password secret}"
: "${APPLE_TEAM_ID:?Set the Apple Developer Team ID secret}"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
APP_PATH="$SCRIPT_DIR/dist-macos/DeskLink.app"
OUTPUT_ZIP="$1"
TEMP_BASE="${RUNNER_TEMP:-${TMPDIR:-/tmp}}"
TEMP_DIR="$(mktemp -d "$TEMP_BASE/desklink-signing.XXXXXX")"
KEYCHAIN_PATH="$TEMP_DIR/desklink-signing.keychain-db"
KEYCHAIN_PASSWORD="$(openssl rand -hex 32)"
CERTIFICATE_PATH="$TEMP_DIR/developer-id.p12"
NOTARIZATION_ZIP="$TEMP_DIR/desklink-notarization.zip"
KEYCHAIN_CREATED=0

cleanup() {
    local cleanup_failed=0
    if [[ $KEYCHAIN_CREATED -eq 1 ]]; then
        security default-keychain -d user -s "$HOME/Library/Keychains/login.keychain-db" || cleanup_failed=1
        security list-keychains -d user -s \
            "$HOME/Library/Keychains/login.keychain-db" \
            /Library/Keychains/System.keychain || cleanup_failed=1
        security delete-keychain "$KEYCHAIN_PATH" || cleanup_failed=1
    fi
    rm -rf "$TEMP_DIR" || cleanup_failed=1
    if [[ $cleanup_failed -ne 0 ]]; then
        echo "Failed to clean up temporary Apple signing credentials." >&2
        return 1
    fi
}
trap cleanup EXIT
umask 077

mkdir -p "$(dirname "$OUTPUT_ZIP")"
printf '%s' "$APPLE_DEVELOPER_ID_P12_BASE64" | base64 -D > "$CERTIFICATE_PATH"

security create-keychain -p "$KEYCHAIN_PASSWORD" "$KEYCHAIN_PATH"
KEYCHAIN_CREATED=1
security set-keychain-settings -lut 21600 "$KEYCHAIN_PATH"
security unlock-keychain -p "$KEYCHAIN_PASSWORD" "$KEYCHAIN_PATH"
security import "$CERTIFICATE_PATH" -k "$KEYCHAIN_PATH" \
    -P "$APPLE_DEVELOPER_ID_P12_PASSWORD" -T /usr/bin/codesign
security set-key-partition-list -S apple-tool:,apple:,codesign: \
    -s -k "$KEYCHAIN_PASSWORD" "$KEYCHAIN_PATH"
security list-keychains -d user -s \
    "$KEYCHAIN_PATH" \
    "$HOME/Library/Keychains/login.keychain-db" \
    /Library/Keychains/System.keychain
security default-keychain -d user -s "$KEYCHAIN_PATH"

SIGNING_IDENTITY="$(
    security find-identity -v -p codesigning "$KEYCHAIN_PATH" |
        sed -nE 's/.*"([^"]*Developer ID Application[^"]*)".*/\1/p' |
        head -n 1
)"
if [[ -z "$SIGNING_IDENTITY" ]]; then
    echo "No valid Developer ID Application identity was found in the supplied certificate." >&2
    exit 1
fi

export DESKLINK_CODESIGN_IDENTITY="$SIGNING_IDENTITY"
bash "$SCRIPT_DIR/Build-DeskLink-Mac.sh"

codesign --verify --deep --strict --verbose=2 "$APP_PATH"
ditto -c -k --sequesterRsrc --keepParent "$APP_PATH" "$NOTARIZATION_ZIP"

xcrun notarytool store-credentials "DeskLinkNotary" \
    --keychain "$KEYCHAIN_PATH" \
    --apple-id "$APPLE_ID" \
    --team-id "$APPLE_TEAM_ID" \
    --password "$APPLE_APP_SPECIFIC_PASSWORD"
xcrun notarytool submit "$NOTARIZATION_ZIP" \
    --keychain-profile "DeskLinkNotary" \
    --keychain "$KEYCHAIN_PATH" \
    --wait
xcrun stapler staple "$APP_PATH"
xcrun stapler validate "$APP_PATH"
codesign --verify --deep --strict --verbose=2 "$APP_PATH"
spctl --assess --type execute --verbose=4 "$APP_PATH"
ditto -c -k --sequesterRsrc --keepParent "$APP_PATH" "$OUTPUT_ZIP"
