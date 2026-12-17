# Cambios

Los cambios de py-pdfocr que importan. Las versiones, con sus wheels, ZIP y
AppImages, están en
[GitHub](https://github.com/nivaca/py-pdfocr/releases).

## Sin publicar

- El depósito de Zenodo lleva el código de la etiqueta en un `.zip`
  (`py-pdfocr-VERSIÓN-source.zip`, hecho con `git archive`), con su firma,
  un `SHA256SUMS` firmado y la clave pública; antes era un `.tar.gz`.
  `tools/zenodo.py` sigue aceptando un depósito con `.tar.gz`, como los
  borradores de antes.

## 1.0.7 — 2026-12-09

- El guion de publicación (`tools/release.py`) pone la etiqueta con
  nicolasvaughan@proton.me, la dirección de la clave de firma, como la de
  quien etiqueta, para que GitHub la muestre como verificada; los commits
  conservan la suya.
- El instalador para Linux y macOS está ahora en Python: `install/install.sh`
  solo busca un Python 3.14 o posterior (o toma el de `--python`) y ejecuta
  con él `install/install.py`, que hace el entorno y el enlace de la orden,
  y los quita con `--uninstall`, como lo hacía el guion de shell.

## 1.0.6 — 2026-12-01

- Las versiones se publican solo en GitHub; el repositorio de Codeberg ya
  no se mantiene al día.
- De una versión solo se guardan aquí, en `dist/`, el paquete de fuentes
  (`.tar.gz`) y el ZIP, el más nuevo de cada uno: `tools/release.py` hace y
  firma la rueda, el paquete de fuentes, el ZIP, la AppImage y `SHA256SUMS`
  en `build/release/`, y el depósito para Zenodo en `build/zenodo/`, los
  publica desde allí, copia esos dos a `dist/` (en lugar de los viejos) y al
  final borra las dos carpetas. `tools/bundle-appimage.py` escribe por omisión en
  `build/release/`.
- `tools/zenodo.py`: la descripción del depósito deja fuera la línea que
  lleva a los README en otras lenguas y la sección Screenshots, cuyas
  imágenes Zenodo no muestra.
- `tools/release.py` publica ahora cada versión en Zenodo
  (`tools/zenodo.py upload --publish`), en vez de dejar un borrador;
  `--zenodo-draft` todavía lo deja. `tools/zenodo.py publish` publica un
  borrador que ya está allí (por omisión, el que espera con el título del
  proyecto).
- `tools/bundle-appimage.py`: la prueba que corre la AppImage después de
  hacerla la llama por su ruta absoluta, porque corre desde otra carpeta,
  donde una ruta relativa de `--output` no se encontraba.
- Documentación en español: «línea de comandos», en vez de «línea de
  órdenes».

## 1.0.5 — 2026-11-25

- `tools/zenodo.py`: la descripción del depósito es ahora el README entero
  de la etiqueta, en HTML. El borrador recibe además el colaborador (el
  director del proyecto), los idiomas, el copyright, el repositorio en
  GitHub, el lenguaje de programación y el estado del desarrollo; estos
  últimos, por la API de registros de Zenodo, porque la de depósitos no los
  admite. El token puede guardarse en el llavero del escritorio
  (`secret-tool store --label="Zenodo token" service zenodo`) en vez de en
  `$ZENODO_TOKEN`; `tools/zenodo.py check-token` dice si hay uno.

- **Versiones firmadas.** La etiqueta de cada versión va firmada, y cada
  archivo publicado lleva su firma (`ARCHIVO.asc`), con `SHA256SUMS`,
  firmado también, y la clave pública `packaging/RPM-GPG-KEY-py-pdfocr`,
  todo adjunto a la versión. `tools/release.py` los firma
  (`tools/sign_release.py`) y comprueba cada firma con solo esa clave antes
  de publicar nada; una etiqueta sin firma que ya esté en el commit se firma
  y se sube de nuevo.
- `tools/zenodo.py` prepara el depósito de una versión en Zenodo. `collect`
  deja en `dist/zenodo/` el árbol de la etiqueta como
  `py-pdfocr-VERSIÓN-source.tar.gz`, con su firma, un `SHA256SUMS` del
  depósito, firmado, y la clave pública, y comprueba cada firma con solo esa
  clave (`--packages` añade los archivos de la versión). `upload` lo sube a
  Zenodo como borrador, versión nueva del depósito si ya lo hay, y nunca lo
  publica. `tools/release.py` reúne ahora el depósito después de la etiqueta
  y lo sube como borrador, salvo con `--no-zenodo`. Los metadatos están en
  `.zenodo.json`.
- Las pruebas corren en paralelo, cada archivo en su proceso
  (`tools/test.py`), también en la publicación.

## 1.0.4 — 2026-11-21

- El software libre que usa py-pdfocr, con la licencia de cada uno, está en
  `docs/TERCEROS_es.md` (en inglés, `docs/THIRD-PARTY.md`), y los README
  enlazan a esa lista.

## 1.0.3 — 2026-11-21

La primera versión publicada.

- `py-pdfocr read` (o solo `py-pdfocr ARCHIVO.pdf`): el texto de las páginas
  escaneadas, leído por tesseract y escrito bajo sus imágenes, invisible; en
  una copia, en el mismo archivo (`-i`) o en una carpeta (`--output-dir`);
  las páginas elegidas (`--pages`), giradas antes si están de lado
  (`--rotate`), leídas a una resolución (`--dpi`), varias a la vez (`-j`), y
  las palabras dudosas listadas (`--report`, `--doubtful`). Muestra en la
  terminal cuánto ha leído y pide la contraseña de un PDF protegido si no
  se da.
- `py-pdfocr images`: un PDF hecho de imágenes, y luego leído.
- `py-pdfocr scanned`: qué páginas son escaneos sin texto.
- `py-pdfocr languages`, `download`, `remove`: los idiomas de tesseract y
  sus modelos más precisos (tessdata_best), descargados, actualizados o
  quitados.
- `py-pdfocr settings`: los idiomas que se leen por omisión y el idioma de
  la interfaz (inglés, español).
- Un PDF protegido (AES-256) conserva su texto y sus imágenes al guardarse
  de nuevo: la clave ya no se estropea al preguntar, después de abrirlo con
  ella, si el archivo necesita contraseña.
- Tesseract se encuentra donde lo ponen sus instaladores para Windows y
  macOS, aunque no esté en el PATH.
- Instaladores para Linux, macOS y Windows (`install/`), probados en los
  tres sistemas, y una AppImage para Linux; ambos con PyMuPDF solo, sin las
  bibliotecas que trae para analizar la disposición de las páginas, que
  py-pdfocr no usa.
