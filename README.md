# Tamagochi – Mi Mascota Virtual

Mascota virtual de bolsillo basada en el tutorial *How To Build Your Own Virtual Pet* (Coco):
Arduino Nano ESP32 + pantalla ST7735 de 1.8" + 3 botones + zumbador pasivo.
Este repositorio contiene las tres partes: **firmware**, **PCB** y **carcasa imprimible en 3D**.

| Pantallas (simulación del firmware real) | PCB | Carcasa |
|---|---|---|
| ![pantallas](docs/pantallas.png) | ![pcb](docs/pcb.png) | ![carcasa](docs/carcasa.png) |

## Contenido

| Carpeta | Qué hay |
|---|---|
| `firmware/VirtualPet/` | Sketch de Arduino (`VirtualPet.ino`) y los 4 sprites (`pet.h`, `icecream.h`, `burger.h`, `ball.h`) |
| `pcb/` | `tamagochi.kicad_pcb` (KiCad 7), `tamagochi-gerbers.zip` listo para fabricar, vistas SVG y el script que la genera |
| `case/` | `tamagochi_case.scad` (paramétrico) y los STL en `case/stl/` |
| `tools/` | Generador de sprites y simulador del firmware para PC |

## Materiales

| Cant. | Componente | Notas |
|---|---|---|
| 1 | Arduino Nano ESP32 (con tiras de pines) | se suelda directamente a la PCB |
| 1 | Pantalla LCD 1.8" ST7735, 128×160, 8 pines `VCC GND DIN CLK CS DC RST BL` | tipo Waveshare, con tira macho de 2.54 mm |
| 1 | Tira hembra 1×8, 2.54 mm, 8.5 mm de alto | zócalo de la pantalla (J1) |
| 3 | Pulsador táctil 6×6×5 mm, 4 patas THT | SW1–SW3 |
| 1 | Zumbador **pasivo** 12 mm, paso 7.6 mm | BZ1 |
| 4 | Tornillo M2.5 × 12 mm | rosca directa en el plástico |
| 1 | PCB (`pcb/tamagochi-gerbers.zip`) | 48 × 92 mm, 2 capas, 1.6 mm |

## Conexiones (las mismas del vídeo)

| Señal | Pin del Nano | GPIO |
|---|---|---|
| Pantalla VCC / GND | 3V3 / GND | – |
| Pantalla DIN / CLK / CS | A1 / A2 / A3 | 2 / 3 / 4 |
| Pantalla DC / RST / BL | A4 / A5 / A6 | 11 / 12 / 13 |
| Botón SCROLL / SELECT / BACK | D3 / D4 / D5 (a GND al pulsar) | 6 / 7 / 8 |
| Zumbador (+) | D8 | 17 |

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
- Señales por la cara superior (0.3 mm; 3V3 a 0.5 mm) y plano de GND en ambas caras.
- Para fabricar sube `pcb/tamagochi-gerbers.zip` (JLCPCB, PCBWay…): 2 capas, 1.6 mm, opciones por defecto.
- `pcb/export.sh` regenera la placa y los gerbers desde `generate_pcb.py`. El script comprueba
  separaciones entre pistas/pads y que no queden redes sin conectar.

Orden de soldadura recomendado: pulsadores → zócalo J1 → zumbador (el **+** hacia la marca) → Nano ESP32.

## Carcasa

Tres piezas (`case/stl/`): `carcasa_frontal.stl`, `carcasa_trasera.stl` y `boton_x3.stl` (imprimir 3).
PLA o PETG, capa de 0.2 mm, sin soportes; la frontal ya viene orientada boca abajo. Medidas exteriores
52.8 × 96.8 × 24.6 mm.

Montaje: PCB sobre los postes de la tapa trasera → colocar los tres capuchones sobre los pulsadores →
tapa frontal → 4 tornillos M2.5×12 desde atrás (atraviesan la PCB y roscan en las torretas del frontal).
Un trocito de espuma adhesiva entre el Nano y la pantalla evita que el extremo libre de ésta se mueva.

![interior](docs/carcasa_frontal_interior.png)

## ⚠️ Comprobar antes de pedir la PCB o imprimir

No he podido consultar la hoja de dimensiones del módulo de pantalla ni probar en hardware real, así que
estas tres cosas hay que verificarlas con las piezas en la mano:

1. **Orden de los pines de la pantalla.** La PCB asume que, mirando la pantalla de frente con los pines
   abajo, el orden de izquierda a derecha es `VCC GND DIN CLK CS DC RST BL` (está serigrafiado en J1).
   Si tu módulo los tiene en espejo o en otro orden (los módulos rojos genéricos usan
   `LED SCK SDA A0 RESET CS GND VCC`), **no lo enchufes**: hay que cambiar `DISPLAY_PINS` y los carriles
   en `pcb/generate_pcb.py`.
2. **Pinout del Nano.** Cada pad lleva su nombre en la serigrafía (USB arriba: `D13, 3V3, B0, A0…` a la
   izquierda y `D12, D11…` a la derecha); compáralo con tu placa.
3. **Medidas de la pantalla para la carcasa.** La ventana supone un módulo de 34 × 56.5 mm con el área
   visible de 28 × 35 mm casi centrada. Mide el tuyo y ajusta `win_w`, `win_h`, `win_dy` y `disp_top_z`
   en `case/tamagochi_case.scad`; lo mismo con `switch_top` si tus pulsadores no son de 5 mm de alto.

Lo que sí está verificado: el firmware compila y se ejecuta en el simulador con la librería GFX real
(no se ha compilado para el ESP32 en este entorno), la PCB pasa la comprobación de reglas y conectividad
del script, y la carcasa se ha revisado en sección con todos los componentes.
