#!/usr/bin/env bash
# Regeneruje rysunki do książki (SVG -> PNG) oraz szablon płyty 1:1 na A4 (PDF).
# Wymaga: python3, rsvg-convert (librsvg), czcionki DejaVu Sans Condensed.
set -euo pipefail
cd "$(dirname "$0")"
python3 figs_a.py
python3 figs_b.py
python3 fig6.py
R=../../docs/book/rys
for f in "$R"/fig0[1-5]*.svg; do rsvg-convert -w 1300 "$f" -o "${f%.svg}.png"; done
rsvg-convert -d 150 -p 150 "$R/fig06_szablon_plyty.svg" -o "$R/fig06_szablon_plyty.png"
rsvg-convert -f pdf "$R/fig06_szablon_plyty.svg" -o ../../hardware/Szablon_plyty_A4_1do1.pdf
echo "OK"
