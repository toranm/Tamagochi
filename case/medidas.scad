// =====================================================================
//  Medidas compartidas por las dos carcasas (v1 y v2).
//  Las marcadas PENDIENTE son supuestas: hay que medirlas en las piezas
//  reales antes de imprimir. Ver PENDIENTE.md.
// =====================================================================
// ---- PCB (debe coincidir con pcb/generate_pcb.py)
pcb_w = 48;  pcb_h = 92;  pcb_t = 1.6;  pcb_r = 4;
holes = [[3, 3], [45, 3], [3, 89], [45, 89]];
buttons_x = [11, 24, 37];  button_y = 68;
buzzer = [24, 83];
usb_x = 24;

// ---- Pantalla  >>> PENDIENTE DE MEDIR <<<
disp_w = 34;  disp_l = 56.5;          // placa del modulo
disp_bottom = 58.5;                   // Y del borde inferior del modulo (lado de los pines)
disp_top_z = 15.6;                    // altura del cristal sobre la PCB (zocalo 8.5 + tira 2.5 + modulo)
win_w = 29;  win_h = 36;              // ventana = area visible (28 x 35 mm) + margen
win_dy = -1.5;                        // desplazamiento de la ventana respecto al centro del modulo (- = arriba)

// ---- Carcasa
clr = 0.4;        // holgura PCB-pared
wall = 2.0;
face = 2.0;       // grosor de la cara frontal
floor_t = 2.0;
back_gap = 8.5;   // hueco bajo la PCB: soldaduras (2) + bateria/modulo (hasta 6)
front_h = 16.0;   // hueco interior sobre la PCB
boss_d = 5.2;  pilot_d = 2.1;  screw_d = 2.9;  head_d = 5.2;  head_h = 1.6;

// ---- Bateria, cargador e interruptor  >>> PENDIENTE DE MEDIR <<<
batt = [34, 50, 5.5];          // LiPo 503450 (ancho, largo, grosor); va bajo la pantalla
batt_y = 4;                    // Y (PCB) del borde superior de la bateria
chg_x = 28;                    // centro del puerto de carga del modulo (pared inferior)
chg_w = 13;  chg_h = 7;        // hueco para el conector USB de carga
chg_mod = [18, 28, 4.5];       // modulo cargador (solo para la vista de conjunto)
sw_pos = [10.5, 84];           // interruptor SW4 (cara inferior de la PCB)
sw_body_h = 4.7;               // alto del cuerpo del interruptor (SS12D00)
sw_lever_h = 3.0;              // largo de la palanca (G3 = 3 mm, G4 = 4 mm...)
sw_pocket = [11.5, 7.5];       // rebaje exterior para llegar a la palanca con la una
sw_slot = [7.5, 3.6];

// ---- Botones
btn_d = 7.0;  btn_hole = 7.5;  btn_flange_d = 9.0;  btn_flange_t = 1.2;
switch_top = 5.0;      // PENDIENTE: altura del actuador del pulsador (6x6x5 mm)
btn_recess = 1.0;      // el capuchon abraza el actuador
btn_stick = 1.2;       // cuanto sobresale el boton

