// =====================================================================
//  Carcasa v2 del Tamagotchi - estilo actual
//
//  Misma PCB y mismo interior que la v1, con otro lenguaje de diseno:
//  cantos achaflanados, pantalla enrasada tras un rebaje para lente,
//  botonera en una isla tipo "pildora", altavoz de ranuras y junta vista.
//  ESTADO: PENDIENTE de las medidas reales (ver ../PENDIENTE.md).
//
//  Piezas:  part = "front" | "back" | "button" | "lens" | "assembly"
//  Imprimir sin soportes: frontal boca abajo (ya sale girada), trasera
//  tal cual, 3 x boton. "lens" es la plantilla 2D de la lente (DXF/SVG)
//  para cortar metacrilato ahumado de 1 mm; es opcional.
//  Tornilleria: 4 x M2.5 x 16 mm.
// =====================================================================
part = "assembly";
$fn = 64;
include <../medidas.scad>

chamfer = 2.5;            // chaflan de los cantos exteriores
lens_margin = 3.5;        // cuanto sobresale el rebaje de la lente alrededor de la ventana
lens_t = 1.0;             // profundidad del rebaje (grosor de la lente)
island_d = 0.6;           // profundidad de la isla de botones
btn_stick2 = 0.2;         // el boton sobresale esto de la cara (casi enrasado)
seam = 0.6;               // junta vista entre las dos mitades

g = clr + wall;
depth = floor_t + back_gap + pcb_t;
top = front_h + face;
function Y(y) = pcb_h - y;

module outline(grow) {            // contorno de la PCB engordado `grow` mm
  offset(r = grow) hull() for (x = [pcb_r, pcb_w - pcb_r], y = [pcb_r, pcb_h - pcb_r])
    translate([x, y]) circle(r = pcb_r);
}
module slab(grow, h) { linear_extrude(h) outline(grow); }
module rrect2d(w, h, r) { offset(r = r) square([w - 2 * r, h - 2 * r], center = true); }
module stadium(l, d, h) { hull() for (s = [-1, 1]) translate([s * (l - d) / 2, 0, 0]) cylinder(d = d, h = h); }

// cuerpo macizo con chaflan en la cara exterior (z = h)
module shell_solid(h) {
  hull() {
    slab(g, h - chamfer);
    translate([0, 0, h - 0.01]) slab(g - chamfer, 0.01);
  }
}

win_cy = disp_bottom - disp_l / 2 + win_dy;
btn_bottom = switch_top - btn_recess;
tube_bottom = btn_bottom + btn_flange_t + 0.4;
btn_span = buttons_x[2] - buttons_x[0];

module front() {
  difference() {
    union() {
      difference() {
        shell_solid(top);
        translate([0, 0, -0.01]) slab(clr, front_h + 0.01);
      }
      for (h = holes) translate([h[0], Y(h[1]), 0]) cylinder(d = boss_d, h = front_h + 0.1);
      for (h = holes) translate([h[0], Y(h[1]), 0])
        rotate([0, 0, atan2(Y(h[1]) - pcb_h / 2, h[0] - pcb_w / 2)])
          translate([0, -1, 0]) cube([3.6, 2, front_h]);
      for (x = buttons_x) translate([x, Y(button_y), tube_bottom])
        cylinder(d = btn_hole + 2.4, h = front_h - tube_bottom + 0.1);
    }
    // junta vista
    translate([0, 0, -0.01]) difference() { slab(g + 1, seam); slab(g - seam, seam + 1); }
    // rebaje de la lente y ventana de esquinas redondeadas
    translate([pcb_w / 2, Y(win_cy), top - lens_t])
      linear_extrude(lens_t + 1) rrect2d(win_w + 2 * lens_margin, win_h + 2 * lens_margin, 3);
    translate([pcb_w / 2, Y(win_cy), front_h - 1]) linear_extrude(face + 2) rrect2d(win_w, win_h, 1.5);
    // isla de botones
    translate([pcb_w / 2, Y(button_y), top - island_d]) stadium(btn_span + 12.5, 12.5, island_d + 1);
    for (x = buttons_x) translate([x, Y(button_y), 1]) cylinder(d = btn_hole, h = top + 1);
    // altavoz: tres ranuras
    for (dy = [-2.6, 0, 2.6]) translate([buzzer[0], Y(buzzer[1]) + dy, front_h - 1])
      stadium(dy == 0 ? 9 : 6.5, 1.4, face + 2);
    // USB-C del Nano (programacion)
    translate([usb_x, pcb_h - 1, 5.5]) rotate([-90, 0, 0]) stadium(13, 8, g + 2);
    for (h = holes) translate([h[0], Y(h[1]), -0.1]) cylinder(d = pilot_d, h = 10);
  }
}

module back() {
  sw_floor_z = -(pcb_t + sw_body_h + 0.8);
  difference() {
    union() {
      difference() {
        mirror([0, 0, 1]) shell_solid(depth);
        translate([0, 0, -depth + floor_t]) slab(clr, depth);
      }
      for (h = holes) translate([h[0], Y(h[1]), -depth + 0.1]) cylinder(d = 6.4, h = floor_t + back_gap - 0.1);
      translate([sw_pos[0] - sw_pocket[0] / 2 - 1.2, Y(sw_pos[1]) - sw_pocket[1] / 2 - 1.2, -depth + 0.1])
        cube([sw_pocket[0] + 2.4, sw_pocket[1] + 2.4, sw_floor_z + depth - 0.1]);
      translate([8, Y(batt_y + batt[1] + 1.5), -depth + 0.1]) cube([32, 1.2, floor_t + batt[2]]);
    }
    translate([0, 0, -seam + 0.01]) difference() { slab(g + 1, seam); slab(g - seam, seam + 1); }
    for (h = holes) translate([h[0], Y(h[1]), -depth - 0.1]) {
      cylinder(d = screw_d, h = depth + 1);
      cylinder(d = head_d, h = head_h + 0.1);
    }
    // interruptor: rebaje tipo pildora y ranura
    translate([sw_pos[0], Y(sw_pos[1]), -depth - 0.1]) stadium(sw_pocket[0], sw_pocket[1], sw_floor_z - 1.2 + depth + 0.1);
    translate([sw_pos[0] - sw_slot[0] / 2, Y(sw_pos[1]) - sw_slot[1] / 2, -depth]) cube([sw_slot[0], sw_slot[1], depth]);
    // puerto de carga
    translate([chg_x, -g - 1, -depth + floor_t + chg_h / 2]) rotate([-90, 0, 0]) stadium(chg_w, chg_h, g + 2);
  }
}

module button() {      // de pie, base ancha en la cama; cara superior concava
  len = (top - island_d + island_d + btn_stick2) - btn_bottom;
  difference() {
    union() {
      cylinder(d = btn_flange_d, h = btn_flange_t);
      cylinder(d = btn_d, h = len);
    }
    translate([0, 0, -0.01]) cylinder(d = 3.9, h = btn_recess);
    translate([0, 0, len + 11.4]) sphere(r = 12, $fn = 96);     // plato de 0.6 mm
  }
}

module lens2d() { rrect2d(win_w + 2 * lens_margin - 0.3, win_h + 2 * lens_margin - 0.3, 2.85); }

module mock_parts() {
  color("darkgreen") translate([0, 0, -pcb_t]) slab(0, pcb_t);
  color("teal") translate([usb_x - 8.9, Y(1.5 + 43.18), 2.5]) cube([17.8, 43.18, 1.6]);
  color("silver") translate([usb_x - 4.5, Y(1.5 + 7), 4.1]) cube([9, 8.2, 3.2]);
  color("navy") translate([pcb_w / 2 - disp_w / 2, Y(disp_bottom), 11]) cube([disp_w, disp_l, 1.6]);
  color("black") translate([pcb_w / 2 - 15.5, Y(disp_bottom - 8), 12.6]) cube([31, 44, disp_top_z - 12.6]);
  color("dimgray") translate([pcb_w / 2 - 10.2, Y(56) - 1.27, 0]) cube([20.4, 2.54, 11]);
  for (x = buttons_x) translate([x, Y(button_y), 0]) {
    color("dimgray") translate([-3, -3, 0]) cube([6, 6, 3.5]);
    color("black") cylinder(d = 3.5, h = switch_top);
    color("#ff7a59") translate([0, 0, btn_bottom]) button();
  }
  color("black") translate([buzzer[0], Y(buzzer[1]), 0]) cylinder(d = 12, h = 9.5);
  zf = -(pcb_t + back_gap);
  color("silver") translate([pcb_w / 2 - batt[0] / 2, Y(batt_y + batt[1]), zf]) cube(batt);
  color("royalblue") translate([chg_x - chg_mod[0] / 2, Y(pcb_h) + 0.2, zf + 0.3]) cube(chg_mod);
  color("dimgray") translate([sw_pos[0] - 4.3, Y(sw_pos[1]) - 2.2, -pcb_t - sw_body_h]) cube([8.6, 4.4, sw_body_h]);
  color("white") translate([sw_pos[0] - 2, Y(sw_pos[1]) - 1, -pcb_t - sw_body_h - sw_lever_h]) cube([2, 2, sw_lever_h]);
  color([0.1, 0.1, 0.12, 0.75]) translate([pcb_w / 2, Y(win_cy), top - lens_t]) linear_extrude(lens_t) lens2d();
}

if (part == "front") translate([0, pcb_h, top]) rotate([180, 0, 0]) front();
else if (part == "back") translate([0, 0, depth]) back();
else if (part == "button") button();
else if (part == "lens") lens2d();
else { color("#f2efe9") front(); color("#2f3640") back(); mock_parts(); }
