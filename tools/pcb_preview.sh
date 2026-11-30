#!/bin/sh
# Regenera docs/pcb.png a partir de los SVG de pcb/ (necesita node + playwright).
set -e
cd "$(dirname "$0")/.."
node - <<'JS'
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const svgs = ['pcb/tamagochi_frontal.svg', 'pcb/tamagochi_trasera.svg'];
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1040, height: 960 }, deviceScaleFactor: 2 });
  await p.setContent('<body style="margin:0;background:#103c2c;display:flex">' + svgs.map(s => '<div style="width:520px;height:960px;padding:10px;box-sizing:border-box">' + fs.readFileSync(s, 'utf8').replace(/<\?xml[^>]*>|<!DOCTYPE[^>]*>/g, '').replace(/<svg /, '<svg style="width:100%;height:100%" ') + '</div>').join('') + '</body>');
  await p.screenshot({ path: 'docs/pcb.png' }); await b.close();
})();
JS
python3 - <<'PY'
from PIL import Image, ImageChops
im = Image.open('docs/pcb.png').convert('RGB')
bgc = im.getpixel((im.width - 1, im.height - 1))
halves = []
for x0 in (0, im.width // 2):
    h = im.crop((x0, 0, x0 + im.width // 2, im.height))
    bb = ImageChops.difference(h, Image.new('RGB', h.size, bgc)).getbbox()
    halves.append(h.crop((bb[0] - 10, bb[1] - 10, bb[2] + 10, bb[3] + 10)))
out = Image.new('RGB', (sum(h.width for h in halves) + 20, max(h.height for h in halves)), bgc)
x = 0
for h in halves:
    out.paste(h, (x, 0)); x += h.width + 20
out.resize((out.width * 2, out.height * 2), Image.LANCZOS).save('docs/pcb.png')
PY
