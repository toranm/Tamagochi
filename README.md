# Tamagochi – Mi Mascota Virtual

Mascota virtual de bolsillo basada en el tutorial *How To Build Your Own Virtual Pet* (Coco):
Arduino Nano ESP32 + pantalla ST7735 de 1.8" + 3 botones + zumbador pasivo, **alimentado por batería LiPo** (o por USB).
Este repositorio contiene las tres partes: **firmware**, **PCB** y **carcasa imprimible en 3D**.

| Pantallas (simulación del firmware real) | PCB | Carcasa |
|---|---|---|
| ![pantallas](docs/pantallas.png) | ![pcb](docs/pcb.png) | ![carcasa](docs/carcasa.png) |

## Contenido

| Carpeta | Qué hay |
|---|---|
| `firmware/VirtualPet/` | Sketch de Arduino (`VirtualPet.ino`) y los 4 sprites (`pet.h`, `icecream.h`, `burger.h`, `ball.h`) |
| `pcb/` | `tamagochi.kicad_pcb` (KiCad 7), `tamagochi-gerbers.zip` listo para fabricar, vistas SVG y el script que la genera |
| `case/` | Dos carcasas paramétricas (v1 y `v2/`), sus STL, `medidas.scad` y `PENDIENTE.md` |
| `tools/` | Generador de sprites y simulador del firmware para PC |

## Materiales

| Cant. | Componente | Notas |
|---|---|---|
| 1 | Arduino Nano ESP32 (con tiras de pines) | se suelda directamente a la PCB |
| 1 | Pantalla LCD 1.8" ST7735, 128×160, 8 pines `VCC GND DIN CLK CS DC RST BL` | tipo Waveshare, con tira macho de 2.54 mm |
| 1 | Tira hembra 1×8, 2.54 mm, 8.5 mm de alto | zócalo de la pantalla (J1) |
| 3 | Pulsador táctil 6×6×5 mm, 4 patas THT | SW1–SW3 |
| 1 | Zumbador **pasivo** 12 mm, paso 7.6 mm | BZ1 |
| 4 | Tornillo M2.5 × 16 mm | rosca directa en el plástico |
| 1 | PCB (`pcb/tamagochi-gerbers.zip`) | 48 × 92 mm, 2 capas, 1.6 mm |

Para la batería (opcional: sin estas piezas funciona igual enchufado por USB):

| Cant. | Componente | Notas |
|---|---|---|
| 1 | Batería LiPo 1S 3.7 V con protección, p. ej. 503450 (~1000 mAh, 34 × 50 × 5 mm) | cabe bajo la PCB |
| 1 | Módulo cargador LiPo **con salida elevadora a 5 V** (carga + protección + boost), con USB-C | hasta ~20 × 30 × 5 mm; pads `B+ B−` y `OUT 5V/GND` |
| 1 | Interruptor deslizante vertical SS12D00 (3 pines) | SW4, se suelda por **detrás** |
| 1 | Diodo Schottky 1N5817 | D1 |
| 2 | Resistencia 100 kΩ | R1, R2 (medida de batería) |

## Conexiones (las mismas del vídeo)

| Señal | Pin del Nano | GPIO |
|---|---|---|
| Pantalla VCC / GND | 3V3 / GND | – |
| Pantalla DIN / CLK / CS | A1 / A2 / A3 | 2 / 3 / 4 |
| Pantalla DC / RST / BL | A4 / A5 / A6 | 11 / 12 / 13 |
| Botón SCROLL / SELECT / BACK | D3 / D4 / D5 (a GND al pulsar) | 6 / 7 / 8 |
| Zumbador (+) | D8 | 17 |

## Alimentación por batería

```
LiPo ── B+/B− [módulo cargador + elevador 5 V] OUT+ ── J2 "5V" ── SW4 ── D1 ──► VBUS del Nano
                                               OUT− ── J2 "GND"
LiPo (+) ───────────────────────────────────────────── J2 "BAT" ── R1 ──┬── A0
                                                                  R2 ──┴── GND
```

- El módulo sube los 3.7 V de la LiPo a 5 V y entra por el pin **VBUS** del Nano, igual que si viniera
  del USB (el pin VIN del Nano ESP32 necesita 6 V o más, así que no sirve una LiPo directa).
- **SW4** enciende y apaga. **D1** evita que el USB del Nano y el módulo se alimenten entre sí, de modo
  que puedes programar por USB con la batería puesta.
- La batería se carga por el USB **del módulo** (abertura en la parte inferior de la carcasa); el USB-C
  del Nano (arriba) es solo para programar.
- El cable **BAT** es opcional: con él aparece un icono de batería en la pantalla de la mascota y en
  *Estado* (rojo por debajo del 15 %). Si no lo conectas, no se dibuja. Si no montas R1/R2, pon
  `BATTERY_SENSE_ENABLED 0` en el sketch.
- Para ahorrar, la retroiluminación se apaga tras 60 s sin pulsar nada (`SCREEN_SLEEP_MS`); cualquier
  botón la enciende y la mascota sigue viva mientras tanto. La CPU va a 80 MHz.
- Autonomía orientativa (no medida): unos 90 mA con pantalla encendida → alrededor de 8–10 h con 1000 mAh.

A tener en cuenta al elegir el módulo: algunos elevadores tipo *power bank* (p. ej. basados en IP5306)
se apagan solos con consumos bajos, y esta placa consume poco con la pantalla apagada; elige uno sin
apagado automático. SW4 corta la salida del módulo, no la batería, así que el módulo y el divisor
R1/R2 (~20 µA) siguen gastando un poco en reposo.

## Firmware

1. En el IDE de Arduino instala las librerías **Adafruit GFX Library** y **Adafruit ST7735 and ST7789 Library**, y el soporte de placa *Arduino ESP32 Boards*.
2. Abre `firmware/VirtualPet/VirtualPet.ino`, elige la placa **Arduino Nano ESP32** y sube.

Funciona como en el vídeo: pantalla de título con melodía → mascota paseando → menú (SCROLL) con
**Estado** (hambre, diversión, felicidad; bajan 1 punto cada 15 s en la pantalla de la mascota),
**Comida** (helado: +8 hambre, +20 felicidad; hamburguesa: +25 / +5, con animación de comer) y
**Jugar** (pelota: +15 diversión y felicidad, con animación de botes). BACK vuelve atrás.

El código usa los nombres de pin de la placa (`A1`, `D3`…), así que funciona con cualquiera de las dos
numeraciones de pines del Nano ESP32. Ajustes rápidos al principio del sketch: `DISPLAY_ROTATION`
(pon `2` si la imagen sale boca abajo) y `DISPLAY_TAB` (si aparecen bordes de colores).

**Cambiar el arte:** edita los PNG de 40×40 de `docs/sprites/` (fondo blanco puro = transparente) y ejecuta
`python3 tools/make_sprites.py --from-png`, o convierte los tuyos con image2cpp como en el vídeo.

**Simulador:** `tools/sim/run.sh /ruta/a/Adafruit-GFX-Library` compila el sketch para PC con la librería
GFX real, recorre todas las pantallas comprobando la lógica y regenera `docs/pantallas.png`.

## PCB

- Todo es de agujero pasante. El Nano va en la cara superior con el USB-C hacia arriba; la pantalla se
  enchufa en J1 y queda *encima* del Nano; debajo están los tres botones y el zumbador.
- Señales por la cara superior (0.3 mm; alimentación a 0.5 mm), VBUS y A0 por la inferior, y plano de GND en ambas caras.
- Abajo están la entrada de batería J2 (pads para soldar cables), D1, R1/R2 y, por detrás, el interruptor
  SW4 (sus pads ranurados admiten paso de 2.0 y de 2.54 mm).
- Para fabricar sube `pcb/tamagochi-gerbers.zip` (JLCPCB, PCBWay…): 2 capas, 1.6 mm, opciones por defecto.
- `pcb/export.sh` regenera la placa y los gerbers desde `generate_pcb.py`. El script comprueba
  separaciones entre pistas/pads y que no queden redes sin conectar.

Orden de soldadura recomendado: R1, R2 y D1 (la banda hacia la marca) → pulsadores → zócalo J1 →
zumbador (el **+** hacia la marca) → Nano ESP32 → SW4 por detrás → cables de J2. Corta las patas a ras
por detrás, que debajo va la batería.

## Carcasas

> **Estado: pendientes de medidas.** Las dos carcasas dependen de medidas que todavía son supuestas
> (pantalla, pulsadores, batería, módulo cargador e interruptor). Están todas en `case/medidas.scad` y
> la lista de qué falta medir, en [`case/PENDIENTE.md`](case/PENDIENTE.md). Los STL actuales son
> provisionales: tras medir, se cambian los valores y `case/exportar.sh` regenera ambas versiones.

Las dos comparten PCB, interior y montaje; solo cambia el exterior.

| v2 – estilo actual (`case/v2/`) | v1 – original (`case/`) |
|---|---|
| ![v2](docs/carcasa_v2.png) | ![v1](docs/carcasa.png) |

**v2** (`case/v2/tamagochi_case_v2.scad`, STL en `case/v2/stl/`): cantos achaflanados, pantalla tras un
rebaje para una lente de metacrilato ahumado de 1 mm (opcional; plantilla en `v2_lente.dxf`), botones
casi enrasados y cóncavos dentro de una isla tipo píldora, altavoz de tres ranuras, junta vista entre
las dos mitades y aberturas redondeadas para los USB. Pensada para imprimir en dos colores
(frontal claro, trasera oscura, botones de acento).

**v1** (`case/tamagochi_case.scad`, STL en `case/stl/`): la caja sencilla de cantos rectos.

En ambas: tres piezas (frontal, trasera y botón × 3), PLA o PETG, capa de 0.2 mm, sin soportes; la
frontal ya viene orientada boca abajo. Medidas exteriores 52.8 × 96.8 × 30.1 mm.

La tapa trasera aloja la batería (bajo la pantalla, sujeta con cinta de doble cara) y el módulo cargador
(abajo, con su USB asomando por la abertura inferior). La palanca de SW4 queda en un rebaje de la tapa
trasera y se mueve con la uña.

Montaje: batería y módulo pegados en la tapa trasera y cableados a J2 → PCB sobre los postes →
colocar los tres capuchones sobre los pulsadores → tapa frontal → 4 tornillos M2.5×16 desde atrás
(atraviesan la PCB y roscan en las torretas del frontal). Un trocito de espuma adhesiva entre el Nano y
la pantalla evita que el extremo libre de ésta se mueva.

| Interior del frontal (v1) | Tapa trasera (v2) | Sección |
|---|---|---|
| ![interior](docs/carcasa_frontal_interior.png) | ![trasera](docs/carcasa_v2_trasera.png) | ![seccion](docs/carcasa_seccion.png) |

## ⚠️ Comprobar antes de pedir la PCB o imprimir

No he podido consultar la hoja de dimensiones del módulo de pantalla ni probar en hardware real, así que
estas cosas hay que verificarlas con las piezas en la mano:

1. **Orden de los pines de la pantalla.** La PCB asume que, mirando la pantalla de frente con los pines
   abajo, el orden de izquierda a derecha es `VCC GND DIN CLK CS DC RST BL` (está serigrafiado en J1).
   Si tu módulo los tiene en espejo o en otro orden (los módulos rojos genéricos usan
   `LED SCK SDA A0 RESET CS GND VCC`), **no lo enchufes**: hay que cambiar `DISPLAY_PINS` y los carriles
   en `pcb/generate_pcb.py`.
2. **Pinout del Nano.** Cada pad lleva su nombre en la serigrafía (USB arriba: `D13, 3V3, B0, A0…` a la
   izquierda y `D12, D11…` a la derecha); compáralo con tu placa.
3. **Medidas de la pantalla para la carcasa.** La ventana supone un módulo de 34 × 56.5 mm con el área
   visible de 28 × 35 mm casi centrada. Mide el tuyo y ajusta `win_w`, `win_h`, `win_dy` y `disp_top_z`
   en `case/medidas.scad`; lo mismo con `switch_top` si tus pulsadores no son de 5 mm de alto.

4. **Batería, módulo cargador e interruptor.** Los módulos cargador-elevador no tienen un tamaño estándar:
   mide el tuyo y ajusta `chg_x`, `chg_w`, `chg_h` (abertura del USB de carga) y `batt` en `case/medidas.scad`.
   El rebaje del interruptor supone un SS12D00 con cuerpo de 4.7 mm y palanca de 3 mm (`sw_body_h`,
   `sw_lever_h`); con palanca de 4–5 mm es más cómodo. Comprueba con un polímetro que el módulo da 5 V
   antes de conectarlo a J2.

Lo que sí está verificado: el firmware compila y se ejecuta en el simulador con la librería GFX real
(no se ha compilado para el ESP32 en este entorno), la PCB pasa la comprobación de reglas y conectividad
del script, y la carcasa se ha revisado en sección con todos los componentes.
