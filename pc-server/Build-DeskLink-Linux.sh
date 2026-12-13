#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

if [[ "$(uname -s)" != "Linux" ]]; then
    echo "This build script must run on Linux." >&2
    exit 1
fi

PYTHON="${PYTHON:-python3}"
case "$(uname -m)" in
    x86_64) ARCH_SUFFIX="x64" ;;
    aarch64|arm64) ARCH_SUFFIX="arm64" ;;
    *)
        echo "Unsupported Linux architecture: $(uname -m)" >&2
        exit 1
        ;;
esac

"$PYTHON" -m PyInstaller \
    --noconfirm \
    --clean \
    --windowed \
    --name DeskLink \
    --add-data "../mobile-web:mobile-web" \
    --add-data "assets/desklink-icon.png:assets" \
    --collect-all uvicorn \
    --collect-all websockets \
    --collect-all mss \
    --collect-all qrcode \
    --collect-all pynput \
    --collect-all pystray \
    --hidden-import input_controller_linux \
    --distpath dist-linux \
    --workpath build-linux/work \
    desktop_app.py

tar -C "$SCRIPT_DIR/dist-linux" \
    -czf "$SCRIPT_DIR/dist-linux/DeskLink-Linux-$ARCH_SUFFIX.tar.gz" \
    DeskLink

printf 'Built archive: %s\n' "$SCRIPT_DIR/dist-linux/DeskLink-Linux-$ARCH_SUFFIX.tar.gz"
