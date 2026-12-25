#!/bin/bash
# The Linux AppImage (the program with Python inside), made in Ubuntu 22.04 so that it runs on any distribution with glibc 2.35 or later.
# Needs podman (or CONTAINER=docker):   tools/build_appimage.sh [version]   ->  dist/eden-to-switch-<version>-x86_64.AppImage
set -euo pipefail
cd "$(dirname "$0")/.."; V=${1:-$(git describe --tags --always)}; mkdir -p dist; W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
git archive HEAD | tar -x -C "$W"
"${CONTAINER:-podman}" run --rm --memory=3g -v "$W:/w" -v "$PWD/dist:/out" -w /w docker.io/library/ubuntu:22.04 bash -euc '
    export DEBIAN_FRONTEND=noninteractive; apt-get update -qq; apt-get install -y -qq --no-install-recommends python3 python3-pip python3-tk libpython3.10 binutils file curl ca-certificates > /dev/null 2>&1
    pip install -q pyinstaller==6.16.0 2> /dev/null
    pyinstaller --noconfirm --onedir --name eden-to-switch --add-data plugin:plugin --add-data CREDITS.md:. --hidden-import edenlib.window eden_to_switch.py > build.log 2>&1 || { tail -20 build.log; exit 1; }
    A=AppDir; mkdir -p $A/usr; cp -r dist/eden-to-switch $A/usr/lib; cp README.md README.es.md CREDITS.md LICENSE $A/; cp tools/icon.png $A/eden-to-switch.png
    printf "[Desktop Entry]\nType=Application\nName=eden-to-switch\nComment=Eden Project for the Switch game\nExec=eden-to-switch\nIcon=eden-to-switch\nCategories=AudioVideo;\nTerminal=false\n" > $A/eden-to-switch.desktop
    printf "#!/bin/sh\nexec \"\$(dirname \"\$(readlink -f \"\$0\")\")/usr/lib/eden-to-switch\" \"\$@\"\n" > $A/AppRun; chmod +x $A/AppRun
    curl -fsSL -o tool https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage; chmod +x tool
    ARCH=x86_64 ./tool --appimage-extract-and-run $A "/out/eden-to-switch-'"$V"'-x86_64.AppImage" > tool.log 2>&1 || { tail tool.log; exit 1; }'
ls -la dist; sha256sum "dist/eden-to-switch-$V-x86_64.AppImage"
