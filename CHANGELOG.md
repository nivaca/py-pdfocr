# Changelog

All notable changes to py-pdfocr. The releases, with their wheels, ZIPs
and AppImages, are on
[GitHub](https://github.com/nivaca/py-pdfocr/releases).

## Unreleased

- The Zenodo deposit holds the source of the tag as a `.zip`
  (`py-pdfocr-VERSION-source.zip`, made by `git archive`), with its
  signature, a signed `SHA256SUMS` and the public key; before, it was a
  `.tar.gz`. `tools/zenodo.py` still takes a deposit with a `.tar.gz`, as
  older drafts have.

## 1.0.7 — 2026-12-09

- The release script (`tools/release.py`) makes the tag with
  nicolasvaughan@proton.me, the address of the signing key, as the
  tagger's, so that GitHub shows the tag as verified; the commits keep
  their own address.
- The installer for Linux and macOS is now in Python: `install/install.sh`
  only looks for a Python 3.14 or later (or takes the one of `--python`)
  and runs `install/install.py` with it, which makes the environment and
  the link of the command, and removes them with `--uninstall`, as the
  shell script did.

## 1.0.6 — 2026-12-01

- Releases are published on GitHub only; the Codeberg repository is no
  longer kept up to date.
- Of a release, only the source package (`.tar.gz`) and the ZIP are kept
  here, in `dist/`, the newest of each: `tools/release.py` makes and signs
  the wheel, the source package, the ZIP, the AppImage and `SHA256SUMS` in
  `build/release/`, and the deposit for Zenodo in `build/zenodo/`,
  publishes them from there, copies those two to `dist/` (in place of older
  ones) and deletes both folders at the end. `tools/bundle-appimage.py` writes to `build/release/` by
  default.
- `tools/zenodo.py`: the description of the deposit leaves out the line
  that points to the README in other languages and the Screenshots section,
  whose images Zenodo does not show.
- `tools/release.py` now publishes each release on Zenodo
  (`tools/zenodo.py upload --publish`), instead of leaving a draft;
  `--zenodo-draft` still leaves one. `tools/zenodo.py publish` publishes a
  draft already there (by default the one waiting with the project's title).
- `tools/bundle-appimage.py`: the test that runs the AppImage after
  building it calls it by its absolute path, since it runs from another
  folder, where a relative `--output` path was not found.
- Spanish documentation: «línea de comandos» for the command line, instead
  of «línea de órdenes».

## 1.0.5 — 2026-11-25

- `tools/zenodo.py`: the description of the deposit is now the whole
  README of the tag, in HTML. The draft also gets the contributor (the
  project leader), the languages, the copyright, the repository on GitHub,
  the programming language and the development status, these last through
  Zenodo's records API (its deposit API doesn't take them). The token can
  be kept in the desktop keyring (`secret-tool store --label="Zenodo
  token" service zenodo`) instead of `$ZENODO_TOKEN`; `tools/zenodo.py
  check-token` says whether there is one.

- **Signed releases.** The tag of each release is signed, and every file
  published has its signature (`FILE.asc`), with `SHA256SUMS`, signed too,
  and the public key `packaging/RPM-GPG-KEY-py-pdfocr`, all attached to the
  release. `tools/release.py` signs them (`tools/sign_release.py`) and
  checks every signature with only that key before anything is published; an
  unsigned tag already on the commit is signed and pushed again.
- `tools/zenodo.py` prepares the deposit of a release for Zenodo. `collect`
  puts in `dist/zenodo/` the tree of the tag as
  `py-pdfocr-VERSION-source.tar.gz`, with its signature, a signed
  `SHA256SUMS` of the deposit and the public key, and checks every signature
  with only that key (`--packages` adds the files of the release). `upload`
  sends it to Zenodo as a draft, a new version of the deposit if there is
  one already, and never publishes it. `tools/release.py` now collects the
  deposit after the tag and uploads it as a draft, unless `--no-zenodo`. The
  metadata are in `.zenodo.json`.
- The tests run in parallel, each file in a process of its own
  (`tools/test.py`), also in the release.

## 1.0.4 — 2026-11-21

- The open-source software py-pdfocr uses, with the licence of each, is
  listed in `docs/THIRD-PARTY.md` (in Spanish, `docs/TERCEROS_es.md`), and
  the READMEs link to it.

## 1.0.3 — 2026-11-21

The first release.

- `py-pdfocr read` (or just `py-pdfocr FILE.pdf`): the text of the scanned
  pages, read by tesseract and written under their pictures, invisible;
  into a copy, the file itself (`-i`) or a folder (`--output-dir`); the
  pages chosen (`--pages`), turned first if they lie sideways (`--rotate`),
  read at a resolution (`--dpi`), several at once (`-j`), and the doubtful
  words listed (`--report`, `--doubtful`). It shows how far it has got on
  the terminal, and asks for the password of a protected PDF when it is
  not given.
- `py-pdfocr images`: a PDF made of pictures, then read.
- `py-pdfocr scanned`: which pages are scans without text.
- `py-pdfocr languages`, `download`, `remove`: tesseract's languages, and
  its more accurate models (tessdata_best) downloaded, updated or removed.
- `py-pdfocr settings`: the languages read by default, and the language of
  the interface (English, Spanish).
- A protected PDF (AES-256) keeps its text and its pictures when it is
  saved again: the key is no longer spoilt by asking whether the file needs
  a password after it has been opened with it.
- Tesseract is found where its installers for Windows and macOS put it,
  also when it is not on the PATH.
- Installers for Linux, macOS and Windows (`install/`), tested on the three
  systems, and an AppImage for Linux; both with PyMuPDF alone, without the
  libraries it brings for its analysis of layouts, which py-pdfocr does not
  use.
