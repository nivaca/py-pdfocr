"""install/install.sh e install/install.py, el instalador desde el código fuente (Linux y macOS): el guion que
busca el Python, las carpetas que elige install.py, el enlace de la orden, lo que dice de Tesseract y lo que
quita, todo en una carpeta personal hecha para la prueba. No hace el entorno ni llama a pip: eso lo prueba
installers.yml."""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SH = ROOT / "install" / "install.sh"
PY = ROOT / "install" / "install.py"
pytestmark = pytest.mark.skipif(not PY.is_file(), reason="the installers are not here")


@pytest.fixture
def installer(tmp_path, monkeypatch):
    """The module install.py, with a home folder of the test's own."""
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    monkeypatch.setenv("PATH", str(tmp_path / "nothing"))  # (no tesseract)
    (tmp_path / "home").mkdir()
    spec = importlib.util.spec_from_file_location("installer", PY)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_starter(tmp_path):
    """install.sh only finds a Python and runs install.py with it, which does the rest."""
    assert subprocess.run(["bash", "-n", str(SH)]).returncode == 0
    assert os.access(SH, os.X_OK) and os.access(PY, os.X_OK)
    assert 'exec "$PYTHON" "$HERE/install.py" "$@"' in SH.read_text()
    r = subprocess.run(["bash", str(SH), "--help"], capture_output=True, text=True)
    assert r.returncode == 0 and "--uninstall" in r.stdout and "#" not in r.stdout
    env = {"HOME": str(tmp_path), "PATH": os.environ["PATH"]}
    r = subprocess.run(["bash", str(SH), "--unisntall"], capture_output=True, text=True, env=env)
    assert r.returncode == 1 and "unknown option: --unisntall" in r.stderr
    r = subprocess.run(["bash", str(SH), "--python"], capture_output=True, text=True)
    assert r.returncode == 1 and "--python needs a Python" in r.stderr
    r = subprocess.run(["bash", str(SH), "--python", str(tmp_path / "none")], capture_output=True, text=True,
                       env=env)
    assert r.returncode == 1 and "3.14 or later" in r.stderr
    # with no Python at all on the PATH (only what the starter itself needs)
    tools = tmp_path / "tools"
    tools.mkdir()
    for name in ("uname", "dirname"):
        (tools / name).symlink_to(shutil.which(name))
    r = subprocess.run(["/bin/bash", str(SH)], capture_output=True, text=True,
                       env={"HOME": str(tmp_path), "PATH": str(tools)})
    assert r.returncode == 1 and "needs Python 3.14 or later" in r.stderr and "uv python install" in r.stderr
    assert not (tmp_path / ".local").exists()  # (nothing made)


def test_places(installer, tmp_path, monkeypatch):
    home = tmp_path / "home"
    where = installer.places("linux")
    assert where["venv"] == home / ".local/share/py-pdfocr/venv" and where["bin"] == home / ".local/bin"
    # ~/bin, when it exists; XDG_DATA_HOME, unless empty
    (home / "bin").mkdir()
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    where = installer.places("linux")
    assert where["bin"] == home / "bin" and where["venv"] == tmp_path / "data/py-pdfocr/venv"
    monkeypatch.setenv("XDG_DATA_HOME", "")
    assert installer.places("linux")["data"] == home / ".local/share/py-pdfocr"
    assert installer.places("macos")["venv"] == home / "Library/Application Support/py-pdfocr/venv"


def test_good_python(installer, tmp_path):
    assert installer.good_python(sys.executable)
    assert not installer.good_python(str(tmp_path / "none"))


def test_link(installer, capsys):
    where = installer.places("linux")
    installer.link_command(where)
    link = where["bin"] / "py-pdfocr"
    assert os.readlink(link) == str(where["venv"] / "bin/py-pdfocr")
    assert "is not on your PATH" in capsys.readouterr().out
    # a link elsewhere is replaced; a file is left alone
    link.unlink()
    link.symlink_to("/elsewhere")
    installer.link_command(where)
    assert os.readlink(link) == str(where["venv"] / "bin/py-pdfocr")
    assert "which pointed to /elsewhere" in capsys.readouterr().out
    link.unlink()
    link.write_text("mine")
    installer.link_command(where)
    assert link.read_text() == "mine" and "is not a link" in capsys.readouterr().err


def test_tesseract_note(installer, capsys, monkeypatch):
    where = installer.places("linux")
    monkeypatch.setattr(installer, "tesseract_installed", lambda: False)
    installer.tesseract_note(where, "linux")
    assert "sudo dnf install tesseract" in capsys.readouterr().out
    installer.tesseract_note(where, "macos")
    assert "brew install tesseract tesseract-lang" in capsys.readouterr().out
    # with Tesseract, the first line of "py-pdfocr languages", from the environment
    command = where["venv"] / "bin/py-pdfocr"
    command.parent.mkdir(parents=True)
    command.write_text("#!/bin/sh\necho \"Tesseract 5.5. 3 languages\"\necho second\n")
    command.chmod(0o755)
    monkeypatch.setattr(installer, "tesseract_installed", lambda: True)
    installer.tesseract_note(where, "linux")
    assert capsys.readouterr().out == "  tesseract: Tesseract 5.5. 3 languages\n"


def test_uninstall(installer, capsys):
    where = installer.places("linux")
    installer.link_command(where)
    (where["venv"] / "bin").mkdir(parents=True)
    # the models downloaded keep the folder
    (where["data"] / "models").mkdir()
    installer.uninstall()
    out = capsys.readouterr().out
    assert not (where["bin"] / "py-pdfocr").is_symlink() and not where["venv"].exists()
    assert (where["data"] / "models").is_dir() and "models downloaded were kept" in out
    # a link that is not its own stays
    (where["bin"] / "py-pdfocr").symlink_to("/elsewhere/py-pdfocr")
    installer.uninstall()
    assert (where["bin"] / "py-pdfocr").is_symlink()


def test_options(installer):
    with pytest.raises(SystemExit, match="unknown option: --unisntall"):
        installer.main(["--unisntall"])
    with pytest.raises(SystemExit, match="needs Python 3.14 or later"):
        installer.install("/nonexistent/python")
