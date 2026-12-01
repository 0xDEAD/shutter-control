// ============================================================================
// Ultra-Shallow Snap-Fit Wall Case (17.5 mm -> 20.5 mm Assembled!)
// ============================================================================
// Designed to mate with:
//   - kailh_choc_frontplate.stl  (screwless 8-tab snap-fit front-plate)
//   - kailh_choc_flat_keycap.stl (6x flat flush 18.2 mm keycaps)
//   - kailh_choc_usbc_plug.stl   (snap-in plug for bottom USB-C slot)
//
// Internal Stack-Up (from outer flat back wall Z = 0 to front face Z = 20.5):
//   Z =  0.0 ..  2.0 mm : Flat back wall (3M tape OR 2x recessed wall screws)
//   Z =  2.0 .. 12.5 mm : 10.5 mm module zone (ESP32-S2 Mini + E07-M1101D-SMA)
//   Z = 12.5 .. 14.1 mm : Custom 1-sided PCB (70.0 x 70.0 x 1.6 mm)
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

/* [Snap-Fit Catch Pockets (8x symmetric, matches front-plate tabs)] */
snap_pocket_w    = 8.6;    // 8.0 mm tab + 0.6 mm clearance
snap_pocket_d    = 0.75;   // Recessed into 2.8 mm wall (leaves 2.05 mm outer)
snap_offset      = 22.0;   // +/-22 mm from center on all 4 sides
snap_z0          = 13.4;   // Bottom of catch pocket
snap_z1          = 15.2;   // Top of catch pocket (45-deg roof chamfer above)

/* [Corner PCB Support Ledges (for 70 x 70 mm 1-sided PCB)] */
pcb_back_z       = 12.5;   // Back surface of 1.6 mm PCB (10.5 mm above floor)
ledge_inner_xy   = 31.5;   // Supports PCB corners (+/-35 mm), clear of snap tabs

/* [Top SMA-K Stepped Vertical Drop-In U-Slot (Y = +40 mm)] */
sma_x            = 9.5;    // Fix A: +9.5 mm clears Top-Middle Choc switch by +2.97 mm
sma_z            = 9.2;    // Matches E07-M1101D on 2.54 mm male header behind PCB
sma_d            = 7.0;    // Snug 6.35 mm SMA-K cradle (+0.65 mm clearance)
sma_slot_w       = 10.0;   // Stepped upper slot accepting front-plate closing tongue

/* [Bottom USB-C Opening (Y = -40 mm, mates with kailh_choc_usbc_plug.stl)] */
usbc_x           = 0.0;
usbc_z           = 8.2;    // Fits both flush & 2.54 mm header S2 Mini (Z=4.2..12.2)
usbc_w           = 13.5;   // Standard USB-C plug boot width
usbc_h           = 8.0;    // Standard USB-C plug boot height

/* [Bottom Pry Notch (hidden on bottom mating rim)] */
pry_w            = 6.0;
pry_h            = 1.2;    // Z = 16.3 .. 17.5 mm
pry_d            = 1.5;    // Recessed into outer bottom rim

/* [Rear Cable Pass-Through (Back Wall, centered between S2 Mini & E07)] */
rear_cable_x     = 0.0;
rear_cable_y     = 2.0;    // Sits in open 9.7 mm gap between modules
rear_cable_w     = 14.0;
rear_cable_h     = 9.0;

/* [Flat Back Wall-Mounting Holes (2x recessed countersunk)] */
wall_hole_x      = 28.0;   // Clear of modules & PCB center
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

module case_body() {
    inner_w = case_w - 2 * wall_thick;
    inner_h = case_h - 2 * wall_thick;
    inner_r = max(1.0, outer_corner_r - wall_thick * 0.5);
    inner_edge = case_w / 2 - wall_thick; // 37.2 mm

    difference() {
        union() {
            // 1. Hollow outer shell
            difference() {
                linear_extrude(height = case_depth)
                    rounded_rect(case_w, case_h, outer_corner_r);
                translate([0, 0, back_wall_thick])
                    linear_extrude(height = case_depth - back_wall_thick + 0.1)
                        rounded_rect(inner_w, inner_h, inner_r);
            }

            // 2. 4x corner PCB support ledges (Z = 2.0 .. 12.5 mm)
            intersection() {
                linear_extrude(height = pcb_back_z)
                    rounded_rect(case_w - 0.2, case_h - 0.2, outer_corner_r);
                for (sx = [-1, 1], sy = [-1, 1]) {
                    x0 = (sx > 0) ? ledge_inner_xy : -inner_edge - 0.5;
                    x1 = (sx > 0) ? inner_edge + 0.5 : -ledge_inner_xy;
                    y0 = (sy > 0) ? ledge_inner_xy : -inner_edge - 0.5;
                    y1 = (sy > 0) ? inner_edge + 0.5 : -ledge_inner_xy;
                    translate([x0, y0, back_wall_thick - 0.1])
                        cube([x1 - x0, y1 - y0, pcb_back_z - back_wall_thick + 0.1]);
                }
            }
        }

        // 3. 8x symmetric internal snap-fit catch pockets
        for (ang = [0, 90, 180, 270]) {
            rotate([0, 0, ang]) {
                for (ox = [-snap_offset, snap_offset]) {
                    translate([ox, inner_edge, 0])
                        snap_pocket();
                }
            }
        }

        // 4. Top SMA-K stepped vertical drop-in U-slot (100% support-free)
        //    Lower half: snug Ø7.0 mm semicircular cradle at Z = sma_z
        translate([sma_x, case_h / 2 - wall_thick - 1.0, sma_z])
            rotate([-90, 0, 0])
                cylinder(h = wall_thick + 2.0, d = sma_d);
        //    Upper half: 10.0 mm wide vertical channel up to rim Z = case_depth
        translate([sma_x - sma_slot_w / 2, case_h / 2 - wall_thick - 1.0, sma_z])
            cube([sma_slot_w, wall_thick + 2.0, case_depth - sma_z + 0.2]);

        // 5. Bottom USB-C plug slot
        translate([usbc_x, -case_h / 2 - 1.0, usbc_z])
            rotate([-90, 0, 0])
                linear_extrude(height = wall_thick + 2.0)
                    stadium_2d(usbc_w, usbc_h);

        // 6. Subtle bottom pry notch on mating rim
        translate([0, -case_h / 2 + pry_d / 2 - 0.05, case_depth - pry_h / 2 + 0.05])
            cube([pry_w, pry_d + 0.1, pry_h + 0.1], center = true);

        // 7. Rear cable pass-through slot in flat back wall
        translate([rear_cable_x, rear_cable_y, -0.1])
            linear_extrude(height = back_wall_thick + 0.2)
                stadium_2d(rear_cable_w, rear_cable_h);

        // 8. 2x wall-mounting holes countersunk flush on inside floor
        for (sx = [-1, 1]) {
            translate([sx * wall_hole_x, 0, -0.1])
                cylinder(h = back_wall_thick + 0.2, d = wall_hole_d);
            translate([sx * wall_hole_x, 0, back_wall_thick - 1.6])
                cylinder(h = 1.65, d1 = wall_hole_d, d2 = wall_hole_csk_d);
        }
    }
}

case_body();
