// ============================================================================
// Modular Snap-In 22-Deg Tilted Desk Stand Cradle (Option B)
// ============================================================================
// Converts EITHER wall-mount controller into a stable tabletop switch pad
// with ZERO changes to the PCB, front-plate, keycaps, or back case:
//   - Works with kailh_choc_case_internal.stl (internal stubby antenna)
//   - Works with kailh_choc_case.stl          (external top SMA antenna)
//
// Features:
//   - 22-deg backward ergonomic tilt, anti-tip 84.9 x 60.0 mm base footprint
//   - Seamless enclosed sculptural wedge rear shell (zero ugly back cutouts)
//   - Wide open access cavity behind the docked case for easy installation of:
//       1) Standard 10-16 mm USB-C 5V/PD female breakout PCB at lower rear
//          (wire 5V + GND up into the case's existing rear cable slot -> PWR_5V/GND)
//       2) Ballast weight bin in the floor (M8/M10 nuts, washers, or coins)
//   - 2x M2 pilot bosses + optional printable clamp bar for the USB-C breakout
//   - Optional 2x M3 screw holes on the upper back-rest aligned with
//     kailh_choc_case_internal.stl wall-mount holes (-12, +20) & (+18, +20)
//   - Clearance reliefs in cradle floor for kailh_choc_usbc_plug.stl at BOTH
//     X = +21.5 mm (internal variant) and X = 0 mm (external-SMA variant)
//   - 4x Ø10.5 mm shallow bottom dimples for stick-on silicone anti-slip pads
//
// Print orientation:
//   - Print BASE-DOWN (Z = 0 on the build plate) at 0.2 mm layer height.
//   - 100% support-free! (All slopes <= 22 deg from vertical.)
// ============================================================================

/* [Ergonomics & Case Fit] */
tilt_deg         = 22.0;   // Backward tilt from vertical (15..25 deg recommended)
case_w           = 80.0;   // Matches kailh_choc_case*.scad
case_h           = 80.0;
case_r           = 3.0;    // Outer XY corner radius of case
case_depth       = 17.5;   // Back case depth (front-plate adds 3.0 mm -> 20.5)
plate_thick      = 3.0;
fit_clear        = 0.25;   // Per-side slip-fit clearance around 80 mm case

/* [Stand Envelope] */
cheek_thick      = 2.2;    // Side cheek wall thickness -> 84.9 mm outer width
shell_thick      = 3.0;    // Enclosed rear/top wedge shell thickness
base_y_front     = -22.5;  // Front toe (3.5 mm proud of tilted front bezel)
base_y_rear      = 37.5;   // Rear heel -> 60.0 mm deep anti-tip footprint
base_floor       = 2.4;    // Solid desk bottom floor
case_lift_z      = 4.5;    // Lowest case corner height above Z = 0 desk
cheek_max_yc     = 8.0;    // Side cheeks hug case from bottom up to yc = +8 mm
back_max_yc      = 24.0;   // Rear spine supports back up to yc = +24 mm (above M3 holes)
rear_wall_h      = 24.0;   // Vertical rear wall height before tapering to spine (18 deg!)

/* [Rear USB-C Breakout Bay (Centered at X = 0, Y = base_y_rear)] */
usbc_slot_w      = 10.2;   // Fits standard USB-C female metal shell
usbc_slot_h      = 4.4;
usbc_recess_w    = 14.5;   // Outer cable boot recess on rear wall
usbc_recess_h    = 8.8;
usbc_recess_d    = 1.2;
usbc_z           = 8.0;    // Center of USB-C receptacle above desk Z = 0
usbc_pcb_w       = 16.5;   // Internal breakout PCB pocket width (fits 10-16 mm)
usbc_pcb_d       = 15.0;   // Internal breakout PCB pocket depth
usbc_pcb_shelf_z = 4.8;    // Shelf height (4.8 + 1.6 PCB + 1.6 half-shell = 8.0)
usbc_boss_dx     = 10.5;   // +/-10.5 mm M2 pilot holes for clamp bar / screws

/* [Bottom Silicone Foot Dimples] */
foot_d           = 10.5;   // Fits standard 8-10 mm stick-on silicone pads
foot_depth       = 0.6;

/* [Optional Printable USB-C Clamp Bar] */
include_clamp_bar = false; // Set true to export clamp bar beside the stand

$fn = 48;

// Exact case-to-desk transform:
//   Maps Case Bottom-Back (0, -40, 0) -> Desk (0, 0, case_lift_z)
//   Case +X -> Desk +X (user's right)
//   Case +Y -> Up & tilted backward by tilt_deg
//   Case +Z -> Forward (-Y, toward user) & slightly up
module in_case_frame() {
    dy = (case_h / 2) * sin(tilt_deg);
    dz = (case_h / 2) * cos(tilt_deg) + case_lift_z;
    translate([0, dy, dz])
        rotate([90 - tilt_deg, 0, 0])
            children();
}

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

// 2D Side profile (Y-Z plane) of outer wedge stand body
module stand_outer_profile_2d() {
    dy_top = (back_max_yc + case_h / 2) * sin(tilt_deg);
    dz_top = (back_max_yc + case_h / 2) * cos(tilt_deg) + case_lift_z;
    y_bf = -(case_depth + plate_thick) * cos(tilt_deg);
    z_bf = case_lift_z + (case_depth + plate_thick) * sin(tilt_deg);
    y_lip = y_bf - 1.8 * cos(tilt_deg) + 3.0 * sin(tilt_deg);
    z_lip = z_bf + 1.8 * sin(tilt_deg) + 3.0 * cos(tilt_deg);

    polygon(points = [
        [base_y_front,  0],
        [base_y_rear,   0],
        [base_y_rear,   rear_wall_h],
        [dy_top + 4.5,  dz_top],
        [dy_top - 0.5,  dz_top],
        [y_lip,         z_lip],
        [base_y_front,  z_bf - 1.5],
    ]);
}

// 2D Inner hollow cavity profile (offset cleanly inside the rear/top/floor shell!)
module wedge_cavity_profile_2d() {
    dy_top = (back_max_yc - 9.0 + case_h / 2) * sin(tilt_deg);
    dz_top = (back_max_yc - 9.0 + case_h / 2) * cos(tilt_deg) + case_lift_z;
    dy_bot = (-32.0 + case_h / 2) * sin(tilt_deg);
    dz_bot = (-32.0 + case_h / 2) * cos(tilt_deg) + case_lift_z;
    // Keep 3.0 mm rear wall & 3.0 mm sloping roof shell intact (zero top holes!)
    polygon(points = [
        [dy_bot - 1.0,                 base_floor],
        [base_y_rear - shell_thick,    base_floor],
        [base_y_rear - shell_thick,    rear_wall_h - 1.0],
        [dy_top + 1.2,                 dz_top],
        [dy_top - 2.0,                 dz_top],
        [dy_bot - 2.0,                 dz_bot],
    ]);
}

// Outer contoured side cheek profile (hugs lower half of case up to cheek_max_yc)
module cheek_profile_2d() {
    dy_c = (cheek_max_yc + case_h / 2) * sin(tilt_deg);
    dz_c = (cheek_max_yc + case_h / 2) * cos(tilt_deg) + case_lift_z;
    y_cf = dy_c - (case_depth - 1.0) * cos(tilt_deg);
    z_cf = dz_c + (case_depth - 1.0) * sin(tilt_deg);
    y_bf = -(case_depth + plate_thick) * cos(tilt_deg);
    z_bf = case_lift_z + (case_depth + plate_thick) * sin(tilt_deg);

    polygon(points = [
        [base_y_front,  0],
        [base_y_rear,   0],
        [base_y_rear,   rear_wall_h],
        [dy_c + 4.5,    dz_c],
        [y_cf,          z_cf],
        [y_bf - 1.5,    z_bf + 2.5],
        [base_y_front,  z_bf - 1.5],
    ]);
}

module desk_stand() {
    inner_w = case_w + 2 * fit_clear;               // 80.5 mm
    outer_w = inner_w + 2 * cheek_thick;            // 84.9 mm
    cav_w   = 56.0;                                 // Leaves 14.5 mm solid side cheeks/rests

    difference() {
        union() {
            // 1. Main seamless wedge body (spans inner_w + 0.4 so zero coplanar faces with cheeks!)
            rotate([90, 0, 90])
                translate([0, 0, -(inner_w + 0.4) / 2])
                    linear_extrude(height = inner_w + 0.4)
                        stand_outer_profile_2d();

            // 2. Sculpted side cheeks (overlap 1.0 mm inward so case pocket cuts cleanly!)
            for (sx = [-1, 1]) {
                x0 = (sx > 0) ? (inner_w / 2 - 1.0) : -outer_w / 2;
                rotate([90, 0, 90])
                    translate([0, 0, x0])
                        linear_extrude(height = cheek_thick + 1.0)
                            cheek_profile_2d();
            }
        }

        // 3. Exact tilted drop-in cradle pocket for the 80 x 80 x 20.5 mm wall case
        in_case_frame() {
            translate([0, 0, -fit_clear])
                linear_extrude(height = case_depth + plate_thick + 8.0)
                    hull() {
                        rounded_rect(inner_w, case_h + 2 * fit_clear, case_r + fit_clear);
                        translate([0, 35.0])
                            rounded_rect(inner_w, case_h + 2 * fit_clear, case_r + fit_clear);
                    }

            // Shallow bottom-edge reliefs for kailh_choc_usbc_plug.stl (protrudes 0.6 mm
            // below yc = -40 mm) at BOTH X = +21.5 (internal) and X = 0 (external-SMA)
            for (ux = [0.0, 21.5]) {
                translate([ux, -case_h / 2 - 1.1, 8.2])
                    cube([15.5, 2.2, 9.8], center = true);
            }
        }

        // 4. Enclosed hollow wedge cavity (accessible from the front when case is lifted out!)
        //    Preserves a continuous 3.0 mm rear & sloping top shell, 2.4 mm floor,
        //    USB-C breakout shelf + M2 clamp bosses, and ballast weight well!
        difference() {
            rotate([90, 0, 90])
                translate([0, 0, -cav_w / 2])
                    linear_extrude(height = cav_w)
                        wedge_cavity_profile_2d();

            // Keep USB-C breakout shelf solid at rear bottom (top exactly at usbc_pcb_shelf_z = 4.8 mm!)
            translate([0, base_y_rear - shell_thick - usbc_pcb_d / 2 + 0.5, (usbc_pcb_shelf_z + 1.0) / 2 - 0.5])
                cube([usbc_pcb_w + 12.0, usbc_pcb_d + 1.5, usbc_pcb_shelf_z + 1.0], center = true);

            // Keep 2x M2 clamp screw bosses flanking the USB-C breakout PCB
            for (sx = [-1, 1]) {
                translate([sx * usbc_boss_dx, base_y_rear - shell_thick - 6.5, usbc_pcb_shelf_z + 3.0])
                    cube([5.2, 9.0, 6.4], center = true);
            }
        }

        // 5. Rear USB-C Female Breakout Opening & Outer Cable-Boot Recess
        translate([0, base_y_rear - shell_thick - 2.0, usbc_z])
            rotate([-90, 0, 0])
                linear_extrude(height = shell_thick + 4.0)
                    stadium_2d(usbc_slot_w, usbc_slot_h);
        translate([0, base_y_rear - usbc_recess_d, usbc_z])
            rotate([-90, 0, 0])
                linear_extrude(height = usbc_recess_d + 1.0)
                    stadium_2d(usbc_recess_w, usbc_recess_h);
        // M2 self-tapping pilot holes on the two flanking clamp bosses
        for (sx = [-1, 1]) {
            translate([sx * usbc_boss_dx, base_y_rear - shell_thick - 6.5, usbc_pcb_shelf_z - 1.5])
                cylinder(h = 10.0, d = 1.8);
        }

        // 6. 4x shallow bottom dimples for stick-on silicone anti-slip pads
        for (fx = [-31.0, 31.0], fy = [base_y_front + 9.5, base_y_rear - 9.5]) {
            translate([fx, fy, -0.1])
                cylinder(h = foot_depth + 0.1, d = foot_d);
        }

        // 7. Optional 2x M3 pass-through holes on upper back-rest aligned with
        //    kailh_choc_case_internal.stl wall-mount holes (-12, +20) & (+18, +20)
        in_case_frame() {
            for (wx = [-12.0, 18.0]) {
                translate([wx, 20.0, -10.0])
                    cylinder(h = 12.0, d = 3.4);
            }
        }
    }
}

// Optional simple clamp bar to hold any 10-16 mm USB-C breakout PCB down with 2x M2 screws
module usbc_clamp_bar() {
    difference() {
        union() {
            cube([usbc_boss_dx * 2 + 5.0, 6.0, 2.4], center = true);
            translate([0, 0, -1.2])
                cube([10.0, 6.0, 2.4], center = true);
        }
        for (sx = [-1, 1]) {
            translate([sx * usbc_boss_dx, 0, -3.0])
                cylinder(h = 6.0, d = 2.4);
        }
    }
}

desk_stand();

if (include_clamp_bar) {
    translate([0, base_y_rear + 14.0, 1.2])
        rotate([180, 0, 0])
            usbc_clamp_bar();
}
