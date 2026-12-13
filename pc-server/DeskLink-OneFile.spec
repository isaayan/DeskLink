# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path
from PyInstaller.utils.hooks import collect_all

project_dir = Path(SPECPATH)
datas = [
    (str(project_dir.parent / "mobile-web"), "mobile-web"),
    (str(project_dir / "assets" / "desklink-icon.png"), "assets"),
    (str(project_dir / "assets" / "desklink-icon.ico"), "assets"),
    (str(project_dir / "assets" / "fonts"), "assets/fonts"),
]
binaries = []
hiddenimports = []

for package in ("uvicorn", "websockets", "mss", "qrcode", "aiortc", "aioice", "av", "pylibsrtp", "google_crc32c", "pystray"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

analysis = Analysis(
    ["desktop_app.py"],
    pathex=[str(project_dir)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(analysis.pure)
exe = EXE(
    pyz,
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    [],
    name="DeskLink",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(project_dir / "assets" / "desklink-icon.ico"),
    version=str(project_dir / "DeskLink-version.txt"),
)
