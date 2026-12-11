#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

PYTHON="${PYTHON:-python3}"
ICONSET_DIR="$SCRIPT_DIR/build-macos/DeskLink.iconset"
ICON_PATH="$SCRIPT_DIR/build-macos/desklink-icon.icns"
mkdir -p "$ICONSET_DIR"

make_icon() {
    local size="$1"
    local filename="$2"
    sips --resampleHeightWidth "$size" "$size" \
        "$SCRIPT_DIR/assets/desklink-icon.png" \
        --out "$ICONSET_DIR/$filename" >/dev/null
}

make_icon 16 icon_16x16.png
make_icon 32 icon_16x16@2x.png
make_icon 32 icon_32x32.png
make_icon 64 icon_32x32@2x.png
make_icon 128 icon_128x128.png
make_icon 256 icon_128x128@2x.png
make_icon 256 icon_256x256.png
make_icon 512 icon_256x256@2x.png
make_icon 512 icon_512x512.png
make_icon 1024 icon_512x512@2x.png
iconutil -c icns "$ICONSET_DIR" -o "$ICON_PATH"

SIGNING_ARGS=()
if [[ -n "${DESKLINK_CODESIGN_IDENTITY:-}" ]]; then
    SIGNING_ARGS+=(--codesign-identity "$DESKLINK_CODESIGN_IDENTITY")
fi

"$PYTHON" -m PyInstaller \
    --noconfirm \
    --clean \
    --windowed \
    ${SIGNING_ARGS[@]+"${SIGNING_ARGS[@]}"} \
    --name DeskLink \
    --osx-bundle-identifier com.desklink.remote \
    --icon "$ICON_PATH" \
    --add-data "../mobile-web:mobile-web" \
    --add-data "assets/desklink-icon.png:assets" \
    --collect-all uvicorn \
    --collect-all websockets \
    --collect-all mss \
    --collect-all qrcode \
    --collect-all Quartz \
    --hidden-import input_controller_macos \
    --hidden-import Quartz \
    --distpath dist-macos \
    --workpath build-macos/work \
    desktop_app.py

printf 'Built app: %s\n' "$SCRIPT_DIR/dist-macos/DeskLink.app"
