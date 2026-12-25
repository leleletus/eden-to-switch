#!/bin/bash
# The Windows .zip (the program with Python inside), made on Linux with Wine and a Windows Python that has tkinter and PyInstaller:
#   WINEPREFIX=<a prefix of its own> PYWIN=<its python.exe> tools/build_windows.sh [version]   ->  dist/eden-to-switch-<version>-windows.zip
set -euo pipefail
cd "$(dirname "$0")/.."; HERE=$PWD; : "${WINEPREFIX:?}" "${PYWIN:?}"; PYWIN=$(realpath "$PYWIN"); export WINEPREFIX WINEDEBUG=-all
V=${1:-$(git describe --tags --always)}; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT; mkdir -p dist
git archive HEAD | tar -x -C "$W"; cd "$W"
wine "$PYWIN" -m PyInstaller --noconfirm --clean --onedir --windowed --name eden-to-switch --add-data 'plugin;plugin' --add-data 'CREDITS.md;.' \
    --hidden-import edenlib.window eden_to_switch.py > build.log 2>&1 || { tail -20 build.log; exit 1; }
cp README.md README.es.md CREDITS.md LICENSE dist/eden-to-switch/
python3 -I -c "import shutil, sys; shutil.make_archive(sys.argv[1], 'zip', 'dist', 'eden-to-switch')" "$HERE/dist/eden-to-switch-$V-windows"
cd "$HERE"; ls -la dist; sha256sum "dist/eden-to-switch-$V-windows.zip"
