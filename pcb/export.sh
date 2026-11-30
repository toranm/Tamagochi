#!/bin/sh
# Regenera la placa y todos los ficheros de fabricacion (necesita KiCad 7+).
set -e
cd "$(dirname "$0")"
python3 generate_pcb.py
rm -rf gerbers && mkdir gerbers
kicad-cli pcb export gerbers -o gerbers/ -l F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts tamagochi.kicad_pcb
kicad-cli pcb export drill -o gerbers/ --format excellon --excellon-separate-th tamagochi.kicad_pcb
kicad-cli pcb export svg -o tamagochi_frontal.svg -l F.Cu,F.SilkS,Edge.Cuts --exclude-drawing-sheet --page-size-mode 2 tamagochi.kicad_pcb
kicad-cli pcb export svg -o tamagochi_trasera.svg -l B.Cu,B.SilkS,Edge.Cuts --exclude-drawing-sheet --page-size-mode 2 tamagochi.kicad_pcb
rm -f tamagochi-gerbers.zip && (cd gerbers && zip -q ../tamagochi-gerbers.zip *)
