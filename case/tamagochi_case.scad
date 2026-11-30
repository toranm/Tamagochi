// =====================================================================
//  Carcasa v1 del Tamagotchi (Nano ESP32 + ST7735 1.8") - OpenSCAD
//
//  ESTADO: PENDIENTE de las medidas reales (ver PENDIENTE.md y medidas.scad).
//
//  Piezas:  part = "front" | "back" | "button" | "assembly"
//    openscad -D 'part="front"'  -o stl/carcasa_frontal.stl tamagochi_case.scad
//  Imprimir: frontal boca abajo (ya sale girada), trasera tal cual,
//  3 x boton. PLA/PETG, capa 0.2 mm, sin soportes.
//  Tornilleria: 4 x M2.5 x 16 mm (rosca directa en el plastico).
//  La tapa trasera aloja la bateria LiPo y el modulo cargador/elevador.
//
//  Coordenadas iguales que en la PCB: origen esquina superior izquierda,
//  X a la derecha, Y hacia abajo (aqui se invierte Y). Z=0 = cara
//  superior de la PCB.
// =====================================================================
part = "assembly";
$fn = 48;

include <medidas.scad>

g = clr + wall;
function Y(y) = pcb_h - y;

module rrect(inset, h) {       // contorno de la carcasa; inset<0 crece
  r = pcb_r - inset;
  hull() for (x = [pcb_r, pcb_w - pcb_r], y = [pcb_r, pcb_h - pcb_r])
    translate([x, y, 0]) cylinder(r = r, h = h);
}

module front() {
  btn_bottom = switch_top - btn_recess;
  tube_bottom = btn_bottom + btn_flange_t + 0.4;
  win_cy = disp_bottom - disp_l / 2 + win_dy;
  difference() {
    union() {
      difference() {
        rrect(-g, front_h + face);
        translate([0, 0, -0.01]) rrect(-clr, front_h + 0.01);
      }
      for (h = holes) translate([h[0], Y(h[1]), 0]) cylinder(d = boss_d, h = front_h + 0.1);
      // refuerzos que unen cada torreta a la pared
      for (h = holes) translate([h[0], Y(h[1]), 0])
        rotate([0, 0, atan2(Y(h[1]) - pcb_h / 2, h[0] - pcb_w / 2)])
          translate([0, -1, 0]) cube([3.6, 2, front_h]);
      for (x = buttons_x) translate([x, Y(button_y), tube_bottom])
        cylinder(d = btn_hole + 2.4, h = front_h - tube_bottom + 0.1);
    }
    // ventana de la pantalla, con bisel
    translate([pcb_w / 2, Y(win_cy), front_h - 0.1]) hull() {
      translate([-win_w / 2, -win_h / 2, 0]) cube([win_w, win_h, 0.1]);
      translate([-win_w / 2 - face, -win_h / 2 - face, face + 0.1]) cube([win_w + 2 * face, win_h + 2 * face, 0.1]);
    }
    // botones
    for (x = buttons_x) translate([x, Y(button_y), 1]) cylinder(d = btn_hole, h = front_h + face + 1);
    // rejilla del zumbador
    for (a = [0 : 60 : 300]) translate([buzzer[0] + 3 * cos(a), Y(buzzer[1]) + 3 * sin(a), front_h - 1])
      cylinder(d = 1.6, h = face + 2);
    translate([buzzer[0], Y(buzzer[1]), front_h - 1]) cylinder(d = 1.6, h = face + 2);
    // USB-C (pared superior)
    translate([usb_x - 6.5, pcb_h - 1, 1.5]) cube([13, g + 2, 8]);
    // agujeros piloto de los tornillos
    for (h = holes) translate([h[0], Y(h[1]), -0.1]) cylinder(d = pilot_d, h = 10);
  }
}

module back() {
  depth = floor_t + back_gap + pcb_t;
  // cara interior del suelo bajo el interruptor: 0.8 mm por debajo de su cuerpo
  sw_floor_z = -(pcb_t + sw_body_h + 0.8);
  difference() {
    union() {
      difference() {
        translate([0, 0, -depth]) rrect(-g, depth);
        translate([0, 0, -depth + floor_t]) rrect(-clr, depth);
      }
      for (h = holes) translate([h[0], Y(h[1]), -depth + 0.1]) cylinder(d = 6.4, h = floor_t + back_gap - 0.1);
      // macizo bajo el interruptor (el suelo sube hasta casi tocar su cuerpo)
      translate([sw_pos[0] - sw_pocket[0] / 2 - 1.2, Y(sw_pos[1]) - sw_pocket[1] / 2 - 1.2, -depth + 0.1])
        cube([sw_pocket[0] + 2.4, sw_pocket[1] + 2.4, sw_floor_z + depth - 0.1]);
      // tope que separa la bateria del modulo cargador
      translate([8, Y(batt_y + batt[1] + 1.5), -depth + 0.1]) cube([32, 1.2, floor_t + batt[2]]);
    }
    // rebaje y ranura de la palanca del interruptor
    translate([sw_pos[0] - sw_pocket[0] / 2, Y(sw_pos[1]) - sw_pocket[1] / 2, -depth - 0.1])
      cube([sw_pocket[0], sw_pocket[1], sw_floor_z - 1.2 + depth + 0.1]);
    translate([sw_pos[0] - sw_slot[0] / 2, Y(sw_pos[1]) - sw_slot[1] / 2, -depth]) cube([sw_slot[0], sw_slot[1], depth]);
    // puerto de carga (pared inferior)
    translate([chg_x - chg_w / 2, -g - 1, -depth + floor_t]) cube([chg_w, g + 2, chg_h]);
    for (h = holes) translate([h[0], Y(h[1]), -depth - 0.1]) {
      cylinder(d = screw_d, h = depth + 1);
      cylinder(d = head_d, h = head_h + 0.1);
    }
  }
}

module button() {      // se imprime de pie, con la base ancha en la cama
  len = (front_h + face + btn_stick) - (switch_top - btn_recess);
  difference() {
    union() {
      cylinder(d = btn_flange_d, h = btn_flange_t);
      cylinder(d = btn_d, h = len - 0.6);
      translate([0, 0, len - 0.6]) cylinder(d1 = btn_d, d2 = btn_d - 1.2, h = 0.6);
    }
    translate([0, 0, -0.01]) cylinder(d = 3.9, h = btn_recess);
  }
}

module mock_parts() {  // solo para la vista de conjunto
  color("darkgreen") translate([0, 0, -pcb_t]) difference() {
    rrect(0, pcb_t);
    for (h = holes) translate([h[0], Y(h[1]), -1]) cylinder(d = 2.7, h = 4);
  }
  color("teal") translate([usb_x - 8.9, Y(1.5 + 43.18), 2.5]) cube([17.8, 43.18, 1.6]);          // Nano
  color("silver") translate([usb_x - 4.5, Y(1.5 + 7) , 4.1]) cube([9, 8.2, 3.2]);                 // USB-C
  color("navy") translate([pcb_w / 2 - disp_w / 2, Y(disp_bottom), 11]) cube([disp_w, disp_l, 1.6]);
  color("black") translate([pcb_w / 2 - 15.5, Y(disp_bottom - 8), 12.6]) cube([31, 44, disp_top_z - 12.6]);
  color("dimgray") translate([pcb_w / 2 - 10.2, Y(56) - 1.27, 0]) cube([20.4, 2.54, 11]);          // zocalo
  for (x = buttons_x) translate([x, Y(button_y), 0]) {
    color("dimgray") translate([-3, -3, 0]) cube([6, 6, 3.5]);
    color("black") cylinder(d = 3.5, h = switch_top);
    color("orange") translate([0, 0, switch_top - btn_recess]) button();
  }
  color("black") translate([buzzer[0], Y(buzzer[1]), 0]) cylinder(d = 12, h = 9.5);
  zf = -(pcb_t + back_gap);   // suelo interior
  color("silver") translate([pcb_w / 2 - batt[0] / 2, Y(batt_y + batt[1]), zf]) cube(batt);       // bateria
  color("royalblue") translate([chg_x - chg_mod[0] / 2, Y(pcb_h) + 0.2, zf + 0.3]) cube(chg_mod);  // cargador
  color("dimgray") translate([sw_pos[0] - 4.3, Y(sw_pos[1]) - 2.2, -pcb_t - sw_body_h]) cube([8.6, 4.4, sw_body_h]);
  color("white") translate([sw_pos[0] - 2, Y(sw_pos[1]) - 1, -pcb_t - sw_body_h - sw_lever_h]) cube([2, 2, sw_lever_h]);
}

if (part == "front") translate([0, pcb_h, front_h + face]) rotate([180, 0, 0]) front();
else if (part == "back") translate([0, 0, floor_t + back_gap + pcb_t]) back();
else if (part == "button") button();
else if (part == "section") difference() {
  union() { front(); back(); mock_parts(); }
  translate([pcb_w / 2, -10, -20]) cube([60, 120, 60]);
}
else { color("plum", 0.55) front(); color("mediumpurple") back(); mock_parts(); }
