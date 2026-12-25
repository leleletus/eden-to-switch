#!/bin/sh
# Linux and macOS / Linux y macOS
cd "$(dirname "$0")" || exit 1
command -v python3 >/dev/null || { echo "Python 3.9+ is needed / Hace falta Python 3.9 o posterior: https://www.python.org/downloads/"; exit 1; }
exec python3 eden_to_switch.py "$@"
