#!/bin/sh
# Uso: tools/sim/run.sh /ruta/a/Adafruit-GFX-Library
# Compila el sketch para PC, ejecuta las comprobaciones y genera docs/pantallas.png
set -e
GFX="${1:?indica la carpeta de Adafruit-GFX-Library}"
cd "$(dirname "$0")"
mkdir -p out
g++ -std=c++17 -DARDUINO=200 -Wall -Wno-unused -x c++ -Ishim -I"$GFX/src" sim.cpp "$GFX/src/Adafruit_GFX.cpp" -o out/sim
./out/sim
python3 - <<'PY'
from PIL import Image
import glob
fs = sorted(glob.glob("out/*.ppm"))
cols = 6; rows = (len(fs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 138 + 10, rows * 170 + 10), (40, 40, 48))
for i, f in enumerate(fs):
    sheet.paste(Image.open(f), (10 + (i % cols) * 138, 10 + (i // cols) * 170))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
sheet.save("../../docs/pantallas.png")
PY
