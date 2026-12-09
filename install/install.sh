#!/usr/bin/env bash
# Installs py-pdfocr from this folder of its source, for this user, on Linux
# or macOS, to run with Python (3.14 or later): no binaries are built.
#
#     install/install.sh                    install, or update
#     install/install.sh --python PYTHON    with that Python
#     install/install.sh --uninstall        remove what it installed
#
# This script only finds a Python 3.14 or later, with venv and pip (or takes
# the one given with --python), and runs install.py with it, which does the
# rest (see there): a virtual environment of its own in
# ~/.local/share/py-pdfocr/venv (Linux) or ~/Library/Application
# Support/py-pdfocr/venv (macOS), with PyMuPDF from PyPI (so it needs
# internet the first time), and the command py-pdfocr linked in ~/bin, if
# that folder exists, or else in ~/.local/bin. Nothing needs root; the
# settings and the models downloaded are never touched. Tesseract is not
# installed by this: it comes from the system's packages (or Homebrew).
#
# py-pdfocr: Copyright (C) 2026 Nicolas Vaughan <nicolasvaughan@proton.me>
# SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)

set -euo pipefail

HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)

die() {
    echo "install.sh: $*" >&2
    exit 1
}

case "$(uname -s)" in
    Linux) SYSTEM=linux ;;
    Darwin) SYSTEM=macos ;;
    *) die "this is for Linux and macOS; on Windows, use install\\install.bat" ;;
esac

# Is $1 a Python 3.14 or later, with venv and pip?
good_python() {
    "$1" -c 'import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 14))' >/dev/null 2>&1
}

find_python() {
    local candidate
    for candidate in python3.16 python3.15 python3.14 python3 \
        /opt/homebrew/bin/python3 /usr/local/bin/python3 \
        /Library/Frameworks/Python.framework/Versions/3.1[4-9]/bin/python3; do
        if command -v "$candidate" >/dev/null 2>&1 && good_python "$candidate"; then
            command -v "$candidate"
            return
        fi
    done
    return 1
}

no_python() {
    echo "install.sh: py-pdfocr needs Python 3.14 or later, with venv and pip." >&2
    if [[ "$SYSTEM" == macos ]]; then
        echo "  Install it from https://www.python.org/downloads/macos/ or with Homebrew" >&2
        echo "  (brew install python@3.14), and run this again." >&2
    else
        echo "  Install it with the system's packages (Fedora: sudo dnf install python3;" >&2
        echo "  Debian and Ubuntu: sudo apt install python3.14 python3.14-venv, if the" >&2
        echo "  release has it), or with uv (uv python install 3.14), and run this again," >&2
        echo "  giving it with --python if it isn't on the PATH as python3.14." >&2
    fi
    exit 1
}

# The Python of --python, if given; every option goes on to install.py as it came.
PYTHON=""
previous=""
for arg in "$@"; do
    if [[ "$previous" == --python ]]; then
        PYTHON=$arg
    fi
    case "$arg" in
        --python=*) PYTHON=${arg#--python=} ;;
    esac
    previous=$arg
done
[[ "$previous" == --python ]] && die "--python needs a Python"

if [[ -z "$PYTHON" ]]; then
    PYTHON=$(find_python) || no_python
elif ! good_python "$PYTHON"; then
    no_python
fi
exec "$PYTHON" "$HERE/install.py" "$@"
