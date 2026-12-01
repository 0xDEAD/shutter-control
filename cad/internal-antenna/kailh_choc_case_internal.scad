// ============================================================================
// Ultra-Shallow Snap-Fit Wall Case — INTERNAL ANTENNA VARIANT (17.5 -> 20.5 mm)
// ============================================================================
// Side-by-side internal-antenna layout (solid uninterrupted top wall!):
//   - Left  (X = -29.0 mm): E07-M1101D-SMA (CC1101) + internal stubby 433 MHz
//                           SMA antenna (up to ~38 mm) tucked inside the case
//                           through a 12 x 45 mm PCB cutout notch.
//   - Right (X = +21.5 mm): Wemos / Lolin ESP32-S2 Mini with offset bottom
//                           USB-C slot (mates with kailh_choc_usbc_plug.stl)
//                           and a 22 x 8 mm copper-free RF window behind its
//                           2.4 GHz Wi-Fi antenna.
//
// Designed to mate with:
//   - kailh_choc_frontplate_internal.stl (clean screwless 8-tab front-plate)
//   - kailh_choc_flat_keycap.stl         (6x flat flush 18.2 mm keycaps)
//   - kailh_choc_usbc_plug.stl           (snap-in plug for bottom USB-C slot)
//
// Internal Stack-Up (from outer flat back wall Z = 0 to front face Z = 20.5):
//   Z =  0.0 ..  2.0 mm : Flat back wall (3M tape OR 2x recessed wall screws)
//   Z =  2.0 .. 12.5 mm : 10.5 mm module zone (ESP32-S2 Mini + E07-M1101D-SMA)
//   Z = 12.5 .. 14.1 mm : Custom 1-sided notched PCB (70 x 70 x 1.6 mm)
//   Z = 14.1 .. 19.3 mm : Kailh Choc V1 switch bodies (5.2 mm)
//   Z = 19.3 .. 20.5 mm : Front-plate recessed switch bay floor (1.2 mm)
//
// Print orientation:
//   - Print BACK-DOWN (Z = 0 flat wall side on the build plate) at 0.2 mm.
//   - 100% support-free (snap pockets have 45-deg roof chamfers).
// ============================================================================

/* [Outer Case Dimensions] */
case_w           = 80.0;   // Matches German light switch frame & front-plate
case_h           = 80.0;
outer_corner_r   = 3.0;
wall_thick       = 2.8;    // -> 74.4 x 74.4 mm inner cavity
back_wall_thick  = 2.0;    // Flat wall-facing back
case_depth       = 17.5;   // 17.5 mm case + 3.0 mm front-plate = 20.5 mm total

/* [Snap-Fit Catch Pockets (8x total, bottom right shifted to clear USB-C)] */
snap_pocket_w    = 8.6;    // 8.0 mm tab + 0.6 mm clearance
snap_pocket_d    = 0.75;   // Recessed into 2.8 mm wall (leaves 2.05 mm outer)
snap_offset      = 22.0;   // +/-22 mm on Top, Left, Right walls
snap_bot_xs      = [-22.0, 2.0]; // Bottom pockets clear of USB-C at X = +21.5
snap_z0          = 13.4;   // Bottom of catch pocket
snap_z1          = 15.2;   // Top of catch pocket (45-deg roof chamfer above)

/* [PCB Support Ledges (clear of left antenna bay, E07, S2 Mini & snap pockets)] */
pcb_back_z       = 12.5;   // Back surface of 1.6 mm PCB (10.5 mm above floor)

/* [Bottom USB-C Opening (Y = -40 mm, offset right for ESP32-S2 Mini)] */
usbc_x           = 21.5;   // Matches right-side ESP32-S2 Mini center
usbc_z           = 8.2;    // Fits S2 Mini on 2.54 mm male header (Z=4.2..12.2)
usbc_w           = 13.5;   // Mates with existing kailh_choc_usbc_plug.stl
usbc_h           = 8.0;

/* [Bottom Pry Notch (hidden on bottom mating rim, between bottom snap tabs)] */
pry_x            = -8.0;
pry_w            = 6.0;
pry_h            = 1.2;    // Z = 16.3 .. 17.5 mm
pry_d            = 1.5;    // Recessed into outer bottom rim

/* [Rear Cable Pass-Through (Back Wall, open corridor between E07 & S2 Mini)] */
rear_cable_x     = -6.0;
rear_cable_y     = -2.0;
rear_cable_w     = 14.0;
rear_cable_h     = 9.0;

/* [Flat Back Wall-Mounting Holes (2x level countersunk, clear of modules)] */
wall_hole_xs     = [-12.0, 18.0];
wall_hole_y      = 20.0;
wall_hole_d      = 4.0;    // Fits 3.5-4.0 mm wall screws
wall_hole_csk_d  = 7.2;    // Flush inside 2.0 mm back wall (Z = 0.4..2.0)

$fn = 48;

module rounded_rect(w, h, r) {
    offset(r = r)
        square([w - 2 * r, h - 2 * r], center = true);
}

module stadium_2d(w, h) {
    r = h / 2;
    hull() {
        translate([-(w - h) / 2, 0]) circle(r = r);
        translate([(w - h) / 2, 0])  circle(r = r);
    }
}

// Support-free internal snap catch pocket (45-deg top roof chamfer)
module snap_pocket() {
    rotate([90, 0, 90])
        translate([0, 0, -snap_pocket_w / 2])
            linear_extrude(height = snap_pocket_w)
                polygon(points = [
                    [-0.5,          snap_z0],
                    [snap_pocket_d, snap_z0],
                    [snap_pocket_d, snap_z1],
                    [-0.5,          snap_z1 + snap_pocket_d + 0.5]
                ]);
}

module ledge_box(x0, x1, y0, y1) {
    translate([x0, y0, back_wall_thick - 0.1])
        cube([x1 - x0, y1 - y0, pcb_back_z - back_wall_thick + 0.1]);
}

module case_body() {
    inner_w = case_w - 2 * wall_thick;
    inner_h = case_h - 2 * wall_thick;
    inner_r = max(1.0, outer_corner_r - wall_thick * 0.5);
    inner_edge = case_w / 2 - wall_thick; // 37.2 mm

    difference() {
        union() {
            // 1. Hollow outer shell (SOLID uninterrupted top wall — no SMA hole!)
            difference() {
                linear_extrude(height = case_depth)
                    rounded_rect(case_w, case_h, outer_corner_r);
                translate([0, 0, back_wall_thick])
                    linear_extrude(height = case_depth - back_wall_thick + 0.1)
                        rounded_rect(inner_w, inner_h, inner_r);
            }

            // 2. 5x repositioned PCB support ledges (Z = 2.0 .. 12.5 mm)
            //    Completely clear of left antenna bay, E07, S2 Mini & snap pockets
            intersection() {
                linear_extrude(height = pcb_back_z)
                    rounded_rect(case_w - 0.2, case_h - 0.2, outer_corner_r);
                union() {
                    // Top-Right corner (overlaps PCB +31.5..+35.0)
                    ledge_box( 31.5, inner_edge + 0.5,  31.5, inner_edge + 0.5);
                    // Top-Mid-Left (right of PCB notch & top-left snap pocket)
                    ledge_box(-16.5, -10.5,             33.0, inner_edge + 0.5);
                    // Bottom-Left (below E07 Y=-31.0, supports notched PCB base)
                    ledge_box(-inner_edge - 0.5, -28.0, -inner_edge - 0.5, -33.2);
                    // Bottom-Center (between E07 & S2 Mini, between bottom snaps)
                    ledge_box(-14.0,  -7.0,             -inner_edge - 0.5, -33.0);
                    // Right-Mid (above S2 Mini Y=-1.2, below right-top snap pocket)
                    ledge_box( 33.0, inner_edge + 0.5,   4.0,  11.0);
                }
            }
        }

        // 3. 8x internal snap-fit catch pockets
        //    Top (ang=0), Left (ang=90), Right (ang=270): symmetric at +/-22 mm
        for (ang = [0, 90, 270]) {
            rotate([0, 0, ang]) {
                for (ox = [-snap_offset, snap_offset]) {
                    translate([ox, inner_edge, 0])
                        snap_pocket();
                }
            }
        }
        //    Bottom (ang=180): pockets at Case X = -22.0 and +2.0
        //    Note: rotate([0,0,180]) maps local X -> -Case_X, so pass -cx!
        rotate([0, 0, 180]) {
            for (cx = snap_bot_xs) {
                translate([-cx, inner_edge, 0])
                    snap_pocket();
            }
        }

        // 4. Bottom USB-C plug slot (offset right at X = +21.5 mm)
        translate([usbc_x, -case_h / 2 - 1.0, usbc_z])
            rotate([-90, 0, 0])
                linear_extrude(height = wall_thick + 2.0)
                    stadium_2d(usbc_w, usbc_h);

        // 5. Subtle bottom pry notch on mating rim
        translate([pry_x, -case_h / 2 + pry_d / 2 - 0.05, case_depth - pry_h / 2 + 0.05])
            cube([pry_w, pry_d + 0.1, pry_h + 0.1], center = true);

        // 6. Rear cable pass-through slot in flat back wall
        translate([rear_cable_x, rear_cable_y, -0.1])
            linear_extrude(height = back_wall_thick + 0.2)
                stadium_2d(rear_cable_w, rear_cable_h);

        // 7. 2x level wall-mounting holes countersunk flush on inside floor
        for (wx = wall_hole_xs) {
            translate([wx, wall_hole_y, -0.1])
                cylinder(h = back_wall_thick + 0.2, d = wall_hole_d);
            translate([wx, wall_hole_y, back_wall_thick - 1.6])
                cylinder(h = 1.65, d1 = wall_hole_d, d2 = wall_hole_csk_d);
        }
    }
}

case_body();
