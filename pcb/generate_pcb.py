#!/usr/bin/env python3
"""Genera la PCB del Tamagotchi (tamagochi.kicad_pcb) con la API Python de KiCad 7.

    python3 pcb/generate_pcb.py          (necesita el modulo `pcbnew` de KiCad)

Placa de 2 capas, 48 x 92 mm, todo THT (facil de soldar a mano):
  U1   Arduino Nano ESP32 soldado con sus tiras de pines, USB-C hacia arriba
  J1   tira hembra 1x8 para la pantalla ST7735 de 1.8" (queda sobre el Nano)
  SW1-3 pulsadores 6x6 mm (SCROLL, SELECT, BACK)
  BZ1  zumbador pasivo de 12 mm (paso 7.6 mm)
Bateria (opcional; sin estas piezas funciona igual por USB):
  J2   pads para cables: 5V y GND desde un modulo cargador LiPo con salida
       elevadora a 5 V, y BAT (positivo de la bateria) para medir la carga
  SW4  interruptor deslizante vertical (SS12D00, paso 2.0 o 2.54), por DETRAS
  D1   Schottky 1N5817: aisla el modulo cuando tambien hay USB conectado
  R1,R2 100k: divisor /2 de la tension de bateria hacia A0
Senales por la cara superior (VBUS y A0 por la inferior); GND en ambas caras.
Todas las cotas en mm, origen en la esquina superior izquierda de la placa.
"""
import math
import sys
from pathlib import Path
import pcbnew
from pcbnew import VECTOR2I, FromMM, ToMM

OUT = Path(__file__).resolve().parent / "tamagochi.kicad_pcb"

# ------------------------------------------------------------ parametros
W, H, CORNER = 48.0, 92.0, 4.0
CX = W / 2
HOLES = [(3, 3), (W - 3, 3), (3, H - 3), (W - 3, H - 3)]      # M2.5
HOLE_D = 2.7

NANO_TOP = 1.5                      # borde del Nano (lado USB)
NANO_LEN, NANO_W = 43.18, 17.78
NANO_PIN1_Y = NANO_TOP + 3.81
NANO_LEFT_X, NANO_RIGHT_X = CX - 7.62, CX + 7.62
NANO_LEFT = ["D13", "3V3", "B0", "A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7",
             "VBUS", "B1", "GND", "VIN"]
NANO_RIGHT = ["D12", "D11", "D10", "D9", "D8", "D7", "D6", "D5", "D4", "D3", "D2",
              "GND", "RST", "RX0", "TX1"]

# Pantalla: orden de pines de izquierda a derecha, mirando la placa de frente.
# Si tu modulo los tiene al reves, pon DISPLAY_PINS_REVERSED = True y regenera.
DISPLAY_PINS = ["VCC", "GND", "DIN", "CLK", "CS", "DC", "RST", "BL"]
DISPLAY_PINS_REVERSED = False
DISP_HDR_Y = 56.0
DISP_W, DISP_L, DISP_HDR_INSET = 34.0, 56.5, 2.5             # contorno del modulo (serigrafia)

BTN_Y = 68.0
BUTTONS = [("SW1", "SCROLL", CX - 13), ("SW2", "SELECT", CX), ("SW3", "BACK", CX + 13)]
BUZ = (CX, 83.0)
BUZ_PITCH = 7.6

# Alimentacion por bateria
J2_Y, J2_X = 86.5, [("5V", "5V_IN", 33.0), ("GND", "GND", 35.54), ("BAT", "BAT", 38.08)]
SW4 = (10.5, 84.0)                  # interruptor (cara inferior)
D1_K, D1_A = (5.6, 75.5), (15.76, 75.5)
R1 = ((41.5, 82.0), (41.5, 74.38))  # BAT -> A0
R2 = ((44.2, 74.38), (44.2, 82.0))  # A0 -> GND

# Que pin del Nano lleva cada senal (igual que en el video)
SIGNALS = {"3V3": "3V3", "A1": "DIN", "A2": "CLK", "A3": "CS", "A4": "DC", "A5": "RST",
           "A6": "BL", "VBUS": "VBUS", "A0": "BAT_SENSE", "D3": "SCROLL", "D4": "SELECT", "D5": "BACK", "D8": "BUZZER", "GND": "GND"}
NET_OF_DISPLAY = {"VCC": "3V3"}

TRACK, TRACK_PWR, CLEARANCE = 0.3, 0.5, 0.25

board = pcbnew.BOARD()
ds = board.GetDesignSettings()
ds.m_MinClearance = FromMM(0.2)
ds.m_TrackMinWidth = FromMM(0.2)
nets = {}


def net(name):
    if name not in nets:
        nets[name] = pcbnew.NETINFO_ITEM(board, name)
        board.Add(nets[name])
    return nets[name]


def P(x, y):
    return VECTOR2I(FromMM(x), FromMM(y))


def footprint(ref, value, x, y):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref)
    fp.SetValue(value)
    fp.SetPosition(P(x, y))
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.Value().SetLayer(pcbnew.F_Fab)
    board.Add(fp)
    return fp


def pad(fp, num, x, y, size, drill, netname=None, square=False, slot=None):
    p = pcbnew.PAD(fp)
    p.SetNumber(str(num))
    p.SetShape(pcbnew.PAD_SHAPE_RECT if square else pcbnew.PAD_SHAPE_CIRCLE)
    p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetLayerSet(pcbnew.PAD.PTHMask())
    p.SetSize(P(size, size))
    p.SetDrillSize(P(drill, drill))
    if slot:                                          # pad ovalado con ranura (ancho, alto)
        p.SetShape(pcbnew.PAD_SHAPE_OVAL)
        p.SetSize(P(size, slot[1] + 0.7))
        p.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG)
        p.SetDrillSize(P(*slot))
    p.SetPosition(P(x, y))
    p.SetPos0(p.GetPosition() - fp.GetPosition())     # posicion relativa (la que se guarda)
    if netname:
        p.SetNet(net(netname))
    fp.Add(p)
    return p


def npth(fp, x, y, d):
    p = pcbnew.PAD(fp)
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask())
    p.SetSize(P(d, d))
    p.SetDrillSize(P(d, d))
    p.SetPosition(P(x, y))
    p.SetPos0(p.GetPosition() - fp.GetPosition())
    fp.Add(p)


def line(x1, y1, x2, y2, layer=pcbnew.F_SilkS, w=0.15):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1))
    s.SetEnd(P(x2, y2))
    s.SetLayer(layer)
    s.SetWidth(FromMM(w))
    board.Add(s)


def rect(x1, y1, x2, y2, layer=pcbnew.F_SilkS, w=0.15):
    for a, b in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
        line(*a, *b, layer, w)


def circle(x, y, r, layer=pcbnew.F_SilkS, w=0.15):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetCenter(P(x, y))
    s.SetEnd(P(x + r, y))
    s.SetLayer(layer)
    s.SetWidth(FromMM(w))
    board.Add(s)


def arc(cx, cy, r, a0, a1, layer):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    pt = lambda a: P(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    s.SetArcGeometry(pt(a0), pt((a0 + a1) / 2), pt(a1))
    s.SetLayer(layer)
    s.SetWidth(FromMM(0.1))
    board.Add(s)


def text(s, x, y, size=1.0, layer=pcbnew.F_SilkS, angle=0, justify=None):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(P(size, size))
    t.SetTextThickness(FromMM(max(0.12, size * 0.15)))
    if angle:
        t.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    if justify is not None:
        t.SetHorizJustify(justify)
    if layer in (pcbnew.B_SilkS, pcbnew.B_Fab):
        t.SetMirrored(True)
    board.Add(t)


tracks = []          # (netname, x1, y1, x2, y2, width) para la comprobacion de reglas


def route(netname, pts, width=TRACK, chamfer=0.6, layer=pcbnew.F_Cu):
    """Pista siguiendo `pts` (cara superior por defecto), con las esquinas a 45 grados."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
        la, lc = math.dist((ax, ay), (bx, by)), math.dist((bx, by), (cx, cy))
        c = min(chamfer, la / 2, lc / 2)
        out.append((bx + (ax - bx) / la * c, by + (ay - by) / la * c))
        out.append((bx + (cx - bx) / lc * c, by + (cy - by) / lc * c))
    out.append(pts[-1])
    for (x1, y1), (x2, y2) in zip(out, out[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(x1, y1))
        t.SetEnd(P(x2, y2))
        t.SetWidth(FromMM(width))
        t.SetLayer(layer)
        t.SetNet(net(netname))
        board.Add(t)
        tracks.append((netname, x1, y1, x2, y2, width, layer))


# ---------------------------------------------------------------- contorno
E = pcbnew.Edge_Cuts
line(CORNER, 0, W - CORNER, 0, E, 0.1)
line(W, CORNER, W, H - CORNER, E, 0.1)
line(W - CORNER, H, CORNER, H, E, 0.1)
line(0, H - CORNER, 0, CORNER, E, 0.1)
arc(CORNER, CORNER, CORNER, 180, 270, E)
arc(W - CORNER, CORNER, CORNER, 270, 360, E)
arc(W - CORNER, H - CORNER, CORNER, 0, 90, E)
arc(CORNER, H - CORNER, CORNER, 90, 180, E)

for i, (x, y) in enumerate(HOLES):
    fp = footprint(f"H{i + 1}", "M2.5", x, y)
    npth(fp, x, y, HOLE_D)

# ------------------------------------------------------- U1 Arduino Nano ESP32
u1 = footprint("U1", "Arduino Nano ESP32", CX, NANO_TOP + NANO_LEN / 2)
pin_xy = {}
for col_x, names, first in ((NANO_LEFT_X, NANO_LEFT, 1), (NANO_RIGHT_X, NANO_RIGHT, 16)):
    for i, name in enumerate(names):
        y = NANO_PIN1_Y + 2.54 * i
        pad(u1, first + i, col_x, y, 1.7, 1.0, SIGNALS.get(name), square=(first + i == 1))
        pin_xy.setdefault(name, []).append((col_x, y))
        left = col_x < CX
        text(name, col_x + (1.3 if left else -1.3), y, 0.7,
             justify=pcbnew.GR_TEXT_H_ALIGN_LEFT if left else pcbnew.GR_TEXT_H_ALIGN_RIGHT)
rect(CX - NANO_W / 2, NANO_TOP, CX + NANO_W / 2, NANO_TOP + NANO_LEN)
rect(CX - 4.5, NANO_TOP - 1.2, CX + 4.5, NANO_TOP + 6.0)           # USB-C
text("USB", CX, NANO_TOP + 2.6, 0.9)
text("NANO ESP32", CX, NANO_TOP + 22, 1.0, angle=90)

# ------------------------------------------------------------ J1 pantalla
j1 = footprint("J1", "ST7735 1.8in 1x8", CX, DISP_HDR_Y)
disp_xy = {}
order = DISPLAY_PINS[::-1] if DISPLAY_PINS_REVERSED else DISPLAY_PINS
for k, name in enumerate(order):
    x = CX + (k - 3.5) * 2.54
    n = NET_OF_DISPLAY.get(name, name)
    pad(j1, DISPLAY_PINS.index(name) + 1, x, DISP_HDR_Y, 1.7, 1.0, n, square=(name == "VCC"))
    disp_xy[name] = (x, DISP_HDR_Y)
    text(name, x, DISP_HDR_Y + 1.5, 0.6, angle=90, justify=pcbnew.GR_TEXT_H_ALIGN_RIGHT)
rect(CX - 10.3, DISP_HDR_Y - 1.3, CX + 10.3, DISP_HDR_Y + 1.3)
d_bot = DISP_HDR_Y + DISP_HDR_INSET
rect(CX - DISP_W / 2, d_bot - DISP_L, CX + DISP_W / 2, d_bot, pcbnew.F_Fab, 0.1)   # modulo (referencia)
text("PANTALLA ST7735 1.8in", CX, 48.5, 0.8)

# -------------------------------------------------------------- pulsadores
btn_pad = {}
for ref, name, x in BUTTONS:
    fp = footprint(ref, f"Pulsador 6x6 {name}", x, BTN_Y)
    # Las dos patas de cada lado estan unidas dentro del pulsador: basta con
    # llevar la senal a una; la otra se deja sin red (solo sujecion mecanica).
    sig_dx = -3.25 if name == "BACK" else 3.25
    for dx in (-3.25, 3.25):
        pad(fp, 1, x + dx, BTN_Y - 2.25, 1.8, 1.0, name if dx == sig_dx else None)
        pad(fp, 2, x + dx, BTN_Y + 2.25, 1.8, 1.0, "GND")
    btn_pad[name] = (x + sig_dx, BTN_Y - 2.25)
    rect(x - 3, BTN_Y - 3, x + 3, BTN_Y + 3)
    circle(x, BTN_Y, 1.75)
    text(name, x, BTN_Y + 4.6, 0.9)

# ---------------------------------------------------------------- zumbador
bz = footprint("BZ1", "Zumbador pasivo 12mm", *BUZ)
buz_plus = (BUZ[0] + BUZ_PITCH / 2, BUZ[1])
pad(bz, 1, *buz_plus, 2.0, 1.0, "BUZZER", square=True)
pad(bz, 2, BUZ[0] - BUZ_PITCH / 2, BUZ[1], 2.0, 1.0, "GND")
circle(*BUZ, 6.0)
text("+", buz_plus[0] + 2.0, BUZ[1] - 1.6, 1.2)
text("BZ1", BUZ[0], BUZ[1], 0.9)

# ------------------------------------------------- alimentacion por bateria
j2 = footprint("J2", "Entrada bateria (cables)", J2_X[1][2], J2_Y)
for i, (label, netname, x) in enumerate(J2_X):
    pad(j2, i + 1, x, J2_Y, 1.7, 1.0, netname, square=(i == 0))
    text(label, x, J2_Y + 1.9, 0.6)
rect(J2_X[0][2] - 1.3, J2_Y - 1.3, J2_X[2][2] + 1.3, J2_Y + 1.3)

sw4 = footprint("SW4", "Interruptor SS12D00 (cara inferior)", *SW4)
pad(sw4, 1, SW4[0] + 2.27, SW4[1], 2.3, 0.9, "5V_SW", slot=(1.6, 0.9))   # valen paso 2.0 y 2.54
pad(sw4, 2, SW4[0], SW4[1], 1.5, 0.9, "5V_IN")
pad(sw4, 3, SW4[0] - 2.27, SW4[1], 2.3, 0.9, None, slot=(1.6, 0.9))
rect(SW4[0] - 4.3, SW4[1] - 2.2, SW4[0] + 4.3, SW4[1] + 2.2, pcbnew.B_SilkS)
rect(SW4[0] - 4.3, SW4[1] - 2.2, SW4[0] + 4.3, SW4[1] + 2.2, pcbnew.F_Fab, 0.1)
text("ON/OFF", SW4[0], SW4[1] - 2.6, 0.7)
text("(detras)", SW4[0], SW4[1] + 3.6, 0.6)

d1 = footprint("D1", "1N5817", (D1_K[0] + D1_A[0]) / 2, D1_K[1])
pad(d1, 1, *D1_K, 2.0, 0.9, "VBUS", square=True)
pad(d1, 2, *D1_A, 2.0, 0.9, "5V_SW")
rect(D1_K[0] + 2.4, D1_K[1] - 1.35, D1_A[0] - 2.4, D1_K[1] + 1.35)
line(D1_K[0] + 3.2, D1_K[1] - 1.35, D1_K[0] + 3.2, D1_K[1] + 1.35, w=0.4)     # banda del catodo
text("D1", (D1_K[0] + D1_A[0]) / 2 + 0.6, D1_K[1], 0.8)

for ref, (a, b), n1, n2 in (("R1", R1, "BAT", "BAT_SENSE"), ("R2", R2, "BAT_SENSE", "GND")):
    fp = footprint(ref, "100k", a[0], (a[1] + b[1]) / 2)
    pad(fp, 1, *a, 1.6, 0.8, n1)
    pad(fp, 2, *b, 1.6, 0.8, n2)
    rect(a[0] - 1.15, min(a[1], b[1]) + 1.2, a[0] + 1.15, max(a[1], b[1]) - 1.2)
text("R1 R2 100k", (R1[0][0] + R2[0][0]) / 2, 72.6, 0.6)

text("TAMAGOCHI v1.1", 24, H - 1.6, 1.0)

# ------------------------------------------------------------------ pistas
# Pantalla: salen por la izquierda del Nano, bajan en paralelo y entran a J1.
left_sigs = ["A6", "A5", "A4", "A3", "A2", "A1", "3V3"]         # de carril interior a exterior
for k, pin in enumerate(left_sigs):
    px, py = pin_xy[pin][0]
    lane = NANO_LEFT_X - 1.98 - k * 1.0 - (0.2 if pin == "3V3" else 0)
    turn_y = 44.0 + k
    disp_name = "VCC" if pin == "3V3" else SIGNALS[pin]
    tx, ty = disp_xy[disp_name]
    route(SIGNALS[pin], [(px, py), (lane, py), (lane, turn_y), (tx, turn_y), (tx, ty)],
          TRACK_PWR if pin == "3V3" else TRACK)
if DISPLAY_PINS_REVERSED:
    sys.exit("DISPLAY_PINS_REVERSED: hay que reordenar los carriles (left_sigs) a mano")

# Botones y zumbador: salen por la derecha del Nano y bajan.
for k, (pin, turn_y) in enumerate((("D3", 60.0), ("D4", 61.0), ("D5", 62.0))):
    px, py = pin_xy[pin][0]
    lane = NANO_RIGHT_X + 3.38 + k
    tx, ty = btn_pad[SIGNALS[pin]]
    route(SIGNALS[pin], [(px, py), (lane, py), (lane, turn_y), (tx, turn_y), (tx, ty)])
px, py = pin_xy["D8"][0]
lane = NANO_RIGHT_X + 6.38
route("BUZZER", [(px, py), (lane, py), (lane, BUZ[1]), buz_plus])

# Bateria: 5V del modulo -> interruptor -> D1 -> VBUS del Nano (este tramo por detras)
route("5V_IN", [(J2_X[0][2], J2_Y), (SW4[0], J2_Y), SW4], TRACK_PWR)
route("5V_SW", [D1_A, (D1_A[0], 80.5), (SW4[0] + 2.27, 80.5), (SW4[0] + 2.27, SW4[1])], TRACK_PWR)
vx, vy = pin_xy["VBUS"][0]
route("VBUS", [(vx, vy), (D1_K[0], vy), D1_K], TRACK_PWR, layer=pcbnew.B_Cu)
# Medida de bateria: BAT -> R1 -> A0 -> R2 -> GND
route("BAT", [(J2_X[2][2], J2_Y), (R1[0][0], J2_Y), R1[0]])
route("BAT_SENSE", [R1[1], R2[0]])
ax, ay = pin_xy["A0"][0]
route("BAT_SENSE", [R2[0], (R2[0][0], 42.6), (ax + 2.12, 42.6), (ax + 2.12, ay), (ax, ay)], layer=pcbnew.B_Cu)

# ------------------------------------------------------------- planos GND
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net("GND"))
    z.SetLocalClearance(FromMM(0.3))
    z.SetMinThickness(FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(FromMM(0.4))
    z.SetThermalReliefSpokeWidth(FromMM(0.6))
    o = z.Outline()
    o.NewOutline()
    for x, y in ((0, 0), (W, 0), (W, H), (0, H)):
        o.Append(FromMM(x), FromMM(y))
    board.Add(z)
# El relleno de zonas solo funciona sobre una placa cargada de disco.
pcbnew.SaveBoard(str(OUT), board)
board = pcbnew.LoadBoard(str(OUT))
pcbnew.ZONE_FILLER(board).Fill(board.Zones())

# ------------------------------------------------- comprobacion de reglas
def seg_dist(a, b):
    """Distancia minima entre dos segmentos (x1,y1,x2,y2); un punto es un segmento nulo."""
    def pt_seg(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
        return math.hypot(px - x1 - t * dx, py - y1 - t * dy)

    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    a1, a2, b1, b2 = a[:2], a[2:], b[:2], b[2:]
    if a1 != a2 and b1 != b2:
        if (cross(a1, a2, b1) * cross(a1, a2, b2) < 0) and (cross(b1, b2, a1) * cross(b1, b2, a2) < 0):
            return 0.0
    return min(pt_seg(*a1, *b), pt_seg(*a2, *b), pt_seg(*b1, *a), pt_seg(*b2, *a))


errors, worst = [], 99.0
objs = [(n, (x1, y1, x2, y2), w / 2, f"pista {n}", layer) for n, x1, y1, x2, y2, w, layer in tracks]
for fp in board.GetFootprints():
    for p in fp.Pads():
        x, y = ToMM(p.GetPosition().x), ToMM(p.GetPosition().y)
        r = ToMM(p.GetSize().x) / 2 * (1.4143 if p.GetShape() == pcbnew.PAD_SHAPE_RECT else 1)
        name = p.GetNetname() or f"sin-red-{fp.GetReference()}-{p.GetNumber()}-{x:.1f}-{y:.1f}"
        objs.append((name, (x, y, x, y), r, f"pad {fp.GetReference()}.{p.GetNumber()} ({name})", None))
        if not (r + 0.3 <= x <= W - r - 0.3 and r + 0.3 <= y <= H - r - 0.3):
            errors.append(f"pad demasiado cerca del borde: {fp.GetReference()}.{p.GetNumber()}")
for i, (n1, g1, r1, d1, l1) in enumerate(objs):
    for n2, g2, r2, d2, l2 in objs[i + 1:]:
        if n1 == n2 or (l1 is not None and l2 is not None and l1 != l2):   # los pads THT estan en ambas caras
            continue
        gap = seg_dist(g1, g2) - r1 - r2
        worst = min(worst, gap)
        if gap < CLEARANCE:
            errors.append(f"separacion {gap:.2f} mm entre {d1} y {d2}")
for n, x1, y1, x2, y2, w, _ in tracks:
    if min(x1, x2) < 1 or max(x1, x2) > W - 1 or min(y1, y2) < 1 or max(y1, y2) > H - 1:
        errors.append(f"pista {n} a menos de 1 mm del borde")

board.BuildConnectivity()
unconnected = board.GetConnectivity().GetUnconnectedCount(False)
if unconnected:
    errors.append(f"{unconnected} conexiones sin enrutar")
for name, n in nets.items():
    count = sum(1 for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetname() == name)
    if count < 2:
        errors.append(f"la red {name} solo tiene {count} pad")

pcbnew.SaveBoard(str(OUT), board)
print(f"{OUT.name}: {len(tracks)} segmentos, {len(nets)} redes, separacion minima {worst:.2f} mm, "
      f"sin enrutar: {unconnected}")
for name in sorted(nets):
    pads = [f"{fp.GetReference()}.{p.GetNumber()}" for fp in board.GetFootprints() for p in fp.Pads()
            if p.GetNetname() == name]
    print(f"  {name:8s} {' '.join(pads)}")
if errors:
    print("ERRORES:\n  " + "\n  ".join(errors))
    sys.exit(1)
print("Comprobacion de reglas OK")
