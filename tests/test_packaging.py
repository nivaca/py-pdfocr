"""The version is the same everywhere it is written: pyproject.toml, the package, the changelogs and the
Spanish description."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import py_pdfocr

ROOT = Path(__file__).resolve().parent.parent


def test_one_version():
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    assert py_pdfocr.__version__ == version
    for changelog in ("CHANGELOG.md", "CHANGELOG_es.md"):
        headings = re.findall(r"^## (.+)$", (ROOT / changelog).read_text(encoding="utf-8"), flags=re.MULTILINE)
        # Una sección "Unreleased" / "Sin publicar" puede ir primero, antes de la versión
        if headings and headings[0].strip() in ("Unreleased", "Sin publicar"):
            headings = headings[1:]
        assert headings and headings[0].split()[0] == version, changelog
    title = (ROOT / "docs" / "DESCRIPCIÓN_es.md").read_text(encoding="utf-8").splitlines()[0]
    assert title == f"# py-pdfocr {version}: descripción"
    for readme in ("README.md", "README_es.md"):
        assert version in (ROOT / readme).read_text(encoding="utf-8"), readme


def load_release():
    import importlib.util

    spec = importlib.util.spec_from_file_location("release", ROOT / "tools" / "release.py")
    release = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(release)
    return release


def test_keep_in_dist(tmp_path):
    """dist/ keeps the newest source package and ZIP, in place of older ones; anything else there stays."""
    release = load_release()
    (tmp_path / "build" / "release").mkdir(parents=True)
    for made, _ in release.KEPT:
        (tmp_path / made).write_text("new")
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "py_pdfocr-0.0.1.tar.gz").write_text("old")
    (dist / "py-pdfocr-0.0.1.zip").write_text("old")
    (dist / ".gitignore").write_text("*")
    assert release.keep_in_dist(tmp_path) == 0
    names = sorted(p.name for p in dist.iterdir())
    assert names == sorted([".gitignore", Path(release.SDIST).name, Path(release.ZIP).name])


def test_keep_in_dist_needs_the_files(tmp_path):
    """Without the files in build/release/, it fails."""
    assert load_release().keep_in_dist(tmp_path) == 1
