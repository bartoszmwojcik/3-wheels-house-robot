#!/usr/bin/env bash
# Skleja rozdziały w jeden plik MD i buduje PDF (docs/Robot_domowy_ksiazka.pdf).
# Wymaga: pandoc, xelatex, czcionki DejaVu Sans / DejaVu Sans Mono.
set -euo pipefail
cd "$(dirname "$0")/book"
cat 01_wstep_inwentaryzacja_testy.md 02_skladanie.md 03_sterowanie.md 04_siec.md 05_utrzymanie_dodatki.md > Robot_domowy_ksiazka.md
pandoc Robot_domowy_ksiazka.md -o ../Robot_domowy_ksiazka.pdf --pdf-engine=xelatex --toc --toc-depth=2 \
  -V mainfont="DejaVu Sans" -V monofont="DejaVu Sans Mono" -V geometry:margin=2cm -V fontsize=10pt \
  -V colorlinks=true -V lang=pl --resource-path=.
echo "OK: docs/Robot_domowy_ksiazka.pdf"
