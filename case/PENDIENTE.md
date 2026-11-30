# Carcasas: medidas pendientes

Las dos carcasas (v1 en `tamagochi_case.scad`, v2 en `v2/`) usan `medidas.scad`. Los valores de abajo
son **supuestos**; hasta medirlos en las piezas reales, los STL son provisionales y no conviene imprimirlos
en definitivo. Al cambiar un valor en `medidas.scad` se actualizan las dos versiones (`./exportar.sh`).

| Medida | Variable | Valor supuesto | Cómo medirla |
|---|---|---|---|
| Placa del módulo de pantalla (ancho × largo) | `disp_w`, `disp_l` | 34 × 56.5 mm | calibre sobre la placa |
| Borde inferior del módulo respecto a la fila de pines | `disp_bottom` (= 56 + distancia pines-borde) | 58.5 (2.5 mm) | del centro de los pines al borde de la placa |
| Altura del cristal sobre la PCB con el módulo enchufado | `disp_top_z` | 15.6 mm | con el zócalo J1 montado |
| Área visible de la pantalla | `win_w`, `win_h` | 29 × 36 mm | zona que se ilumina + 0.5 mm por lado |
| Descentrado del área visible respecto a la placa del módulo | `win_dy` | −1.5 mm | negativo = hacia el lado contrario a los pines |
| Altura total del pulsador (base a punta del actuador) | `switch_top` | 5.0 mm | calibre |
| Batería (ancho, largo, grosor) | `batt` | 34 × 50 × 5.5 mm | calibre |
| Módulo cargador: posición y tamaño de su conector USB | `chg_x`, `chg_w`, `chg_h` | centro x = 28; 13 × 7 mm | con el módulo apoyado en el suelo de la tapa |
| Interruptor: alto del cuerpo y largo de la palanca | `sw_body_h`, `sw_lever_h` | 4.7 y 3.0 mm | calibre |

También pendiente en la PCB (no es de la carcasa, pero depende de las mismas piezas): confirmar el
**orden de pines** del módulo de pantalla y el **paso del zumbador** (7.6 mm).
