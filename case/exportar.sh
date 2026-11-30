#!/bin/sh
# Regenera los STL de las dos carcasas a partir de medidas.scad (necesita OpenSCAD).
set -e
cd "$(dirname "$0")"
for p in front:carcasa_frontal back:carcasa_trasera button:boton_x3; do
  openscad -q -D "part=\"${p%%:*}\"" -o "stl/${p##*:}.stl" tamagochi_case.scad
  openscad -q -D "part=\"${p%%:*}\"" -o "v2/stl/v2_${p##*:}.stl" v2/tamagochi_case_v2.scad
done
openscad -q -D 'part="lens"' -o v2/stl/v2_lente.dxf v2/tamagochi_case_v2.scad
