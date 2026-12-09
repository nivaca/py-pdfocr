#!/usr/bin/env python3
# py-pdfocr: Copyright (C) 2026 Nicolas Vaughan <nicolasvaughan@proton.me>
# SPDX-License-Identifier: GPL-3.0-or-later (see LICENSE)
"""Instala py-pdfocr desde esta carpeta de su código fuente, para este usuario,
en Linux o macOS, para correr con Python (3.14 o posterior): no se construye
ningún binario.

    install/install.sh                    instalar, o actualizar
    install/install.sh --python PYTHON    con ese Python
    install/install.sh --uninstall        quitar lo que instaló

install.sh busca el Python y ejecuta este archivo con él; también puede
ejecutarse directamente con un Python 3.14 o posterior (python3.14
install/install.py). Hace un entorno virtual propio e instala en él
py-pdfocr, con PyMuPDF de PyPI (así que la primera vez necesita internet):
~/.local/share/py-pdfocr/venv en Linux, ~/Library/Application
Support/py-pdfocr/venv en macOS.

La orden py-pdfocr se enlaza en ~/bin, si esa carpeta existe, o si no en
~/.local/bin. Nada necesita root, nada se pone en otro lugar, y la
configuración y los modelos descargados nunca se tocan. Tesseract no lo
instala este programa: viene de los paquetes del sistema (o de Homebrew).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

MINIMUM = (3, 14)
if sys.version_info < MINIMUM:
    sys.exit("install.py: py-pdfocr needs Python 3.14 or later; this is %s (%s)"
             % (sys.version.split()[0], sys.executable))

NAME = "py-pdfocr"
# The description of --help (the module docstring is the Spanish one)
DESCRIPTION = ("Install py-pdfocr from this folder of its source, for this user, on Linux or macOS, "
               "to run with Python (3.14 or later): no binaries are built. It makes a virtual environment "
               "of its own, with PyMuPDF from PyPI (so it needs internet the first time), and links the "
               "command py-pdfocr in ~/bin (if that folder exists) or ~/.local/bin. Nothing needs root; the "
               "settings and the models downloaded are never touched. Tesseract is not installed by this: "
               "it comes from the system's packages (or Homebrew).")
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def say(text: str) -> None:
    print(f"==> {text}", flush=True)


def echo(text: str = "", error: bool = False) -> None:
    print(text, file=sys.stderr if error else sys.stdout, flush=True)


def die(text: str) -> None:
    raise SystemExit(f"install.py: {text}")


# ------------------------------------------------------------------ dónde

def system() -> str:
    """'linux' o 'macos'; en otro sistema, se detiene."""
    if sys.platform == "darwin":
        return "macos"
    if sys.platform.startswith("linux"):
        return "linux"
    die("this is for Linux and macOS; on Windows, use install\\install.bat")


def places(kind: str | None = None) -> dict[str, Path]:
    """The folders of the installation, for KIND ('linux' or 'macos')."""
    kind = kind or system()
    if kind == "macos":
        data = Path.home() / "Library" / "Application Support" / NAME
    else:
        # una XDG_DATA_HOME vacía cuenta como no puesta, como en el shell
        data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share") / NAME
    # ~/bin si existe; si no, ~/.local/bin
    home_bin = Path.home() / "bin"
    return {"data": data, "venv": data / "venv",
            "bin": home_bin if home_bin.is_dir() else Path.home() / ".local" / "bin"}


# ------------------------------------------------------------------ Python

def good_python(python: str) -> bool:
    """Whether PYTHON is a Python 3.14 or later, with venv and pip."""
    try:
        return subprocess.run([python, "-c", "import sys, venv, ensurepip; sys.exit(sys.version_info < (3, 14))"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    except OSError:
        return False


def no_python(kind: str) -> None:
    """Explain how to get a Python, and stop (as install.sh does)."""
    lines = ["install.py: py-pdfocr needs Python 3.14 or later, with venv and pip."]
    if kind == "macos":
        lines += ["  Install it from https://www.python.org/downloads/macos/ or with Homebrew",
                  "  (brew install python@3.14), and run this again."]
    else:
        lines += ["  Install it with the system's packages (Fedora: sudo dnf install python3;",
                  "  Debian and Ubuntu: sudo apt install python3.14 python3.14-venv, if the",
                  "  release has it), or with uv (uv python install 3.14), and run this again,",
                  "  giving it with --python if it isn't on the PATH as python3.14."]
    raise SystemExit("\n".join(lines))


def run(*command) -> None:
    """Run COMMAND; if it fails, stop with its exit code (as set -e did)."""
    result = subprocess.run([str(c) for c in command])
    if result.returncode:
        raise SystemExit(result.returncode)


# ------------------------------------------------------------------ instalar

def on_path(folder: Path) -> bool:
    # la carpeta tal cual, entre las del PATH (sin resolver enlaces)
    return str(folder) in os.environ.get("PATH", "").split(":")


def link_command(where: dict[str, Path]) -> None:
    """Link the command of the environment in the bin folder."""
    folder, target = where["bin"], where["venv"] / "bin" / NAME
    link = folder / NAME
    folder.mkdir(parents=True, exist_ok=True)
    if link.is_symlink():
        # otro enlace: se reemplaza, y se dice si apuntaba a otro sitio
        if os.readlink(link) != str(target):
            echo(f"  (replacing {link}, which pointed to {os.readlink(link)})")
        link.unlink()
        link.symlink_to(target)
    elif link.exists():
        echo(f"  {link} exists and is not a link: it was left as it is.", error=True)
        return
    else:
        link.symlink_to(target)
    echo(f"  the command: {link}")
    if not on_path(folder):
        echo(f"  ({folder} is not on your PATH: add it, or run {target})")


def tesseract_installed() -> bool:
    # en el PATH, o donde lo pone Homebrew en un Mac con Apple Silicon
    return bool(shutil.which("tesseract")) or os.access("/opt/homebrew/bin/tesseract", os.X_OK)


def tesseract_note(where: dict[str, Path], kind: str) -> None:
    """Tesseract's version and languages, or how to install it."""
    if tesseract_installed():
        # the first line of "py-pdfocr languages" (whatever the command answers)
        answer = subprocess.run([str(where["venv"] / "bin" / NAME), "languages"], stdout=subprocess.PIPE,
                                text=True)
        first = answer.stdout.splitlines()[0] if answer.stdout else ""
        echo(f"  tesseract: {first}")
        return
    echo()
    echo("Tesseract is not installed, and py-pdfocr needs it to read. Install it, with")
    echo("the languages of your documents:")
    if kind == "macos":
        echo("  brew install tesseract tesseract-lang")
    else:
        echo("  Fedora:            sudo dnf install tesseract tesseract-langpack-spa ...")
        echo("  Debian and Ubuntu: sudo apt install tesseract-ocr tesseract-ocr-spa ...")


def install(python: str | None) -> None:
    kind = system()
    if not ((ROOT / "pyproject.toml").is_file() and (ROOT / "src" / "py_pdfocr").is_dir()):
        die("run it from the folder of py-pdfocr's source (cloned, or the zip unpacked)")
    # el Python dado con --python, o el que corre este archivo
    if python is None:
        python = sys.executable
    elif not good_python(python):
        no_python(kind)
    where = places(kind)
    venv = where["venv"]
    version = subprocess.run([python, "-c", "import sys; print(sys.version.split()[0])"],
                             capture_output=True, text=True).stdout.strip()
    say(f"Python: {python} ({version})")
    say(f"Making the environment: {venv}")
    # el entorno se hace de nuevo cada vez (--clear), y así una actualización empieza limpia
    where["data"].mkdir(parents=True, exist_ok=True)
    run(python, "-m", "venv", "--clear", venv)
    say("Installing py-pdfocr and PyMuPDF in it")
    run(venv / "bin" / "python", "-m", "pip", "install", "--quiet", "--upgrade", "pip")
    # (PyMuPDF alone, without what it brings for its analysis of layouts, onnxruntime, numpy and
    # others, some 200 MB that py-pdfocr never uses)
    run(venv / "bin" / "python", "-m", "pip", "install", "--quiet", "--no-deps", "pymupdf>=1.26", ROOT)
    say("Checking that it starts")
    run(venv / "bin" / NAME, "--version")
    # el enlace de la orden, y lo que se sabe de Tesseract
    say("Installed:")
    link_command(where)
    tesseract_note(where, kind)
    echo()
    echo(f"Run it with: {NAME} file.pdf (see {NAME} --help).")
    echo("To update it, run this again after updating the source; to remove it,")
    echo(f"{os.path.relpath(HERE / 'install.sh')} --uninstall.")


# ------------------------------------------------------------------ quitar

def uninstall() -> None:
    where = places()
    venv, link = where["venv"], where["bin"] / NAME
    say("Removing py-pdfocr")
    # solo el enlace que apunta a este entorno
    if link.is_symlink() and os.readlink(link) == str(venv / "bin" / NAME):
        link.unlink()
        echo(f"  {link}")
    if venv.is_dir():
        shutil.rmtree(venv)
        echo(f"  {venv}")
    # (the models downloaded may be in the same folder: then it stays)
    try:
        where["data"].rmdir()
    except OSError:
        pass
    echo('The settings and the models downloaded were kept; see the README, "Settings".')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="install.sh", description=DESCRIPTION)
    parser.add_argument("--python", metavar="PYTHON",
                        help="make the environment with this Python (3.14 or later, with venv and pip)")
    parser.add_argument("--uninstall", action="store_true", help="remove what it installed")
    args, unknown = parser.parse_known_args(argv)
    # una opción desconocida se dice como antes, con su nombre
    if unknown:
        die(f"unknown option: {unknown[0]} (see --help)")
    if args.uninstall:
        uninstall()
    else:
        install(args.python)
    return 0


if __name__ == "__main__":
    sys.exit(main())
