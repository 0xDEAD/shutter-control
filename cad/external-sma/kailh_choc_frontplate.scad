// ============================================================================
// Screwless Snap-Fit Kailh Choc V1 (PG1350) 6-Button Front-Plate
// ============================================================================
// Clean, zero-visible-screw front face (80 x 80 mm) matching a German light
// switch frame. Snaps into kailh_choc_case.stl with 8 symmetric snap-fit tabs
// (2 per side at +/-22 mm), so rotating 90 deg works for both 3x2 and 2x3!
//
// Print orientation:
//   - Print FACE-DOWN (Z = 0 on the build plate) at 0.2 mm layer height.
//   - 100% support-free (all snap barbs use 45-deg overhangs).
// ============================================================================

/* [Plate Dimensions] */
plate_w          = 80.0;   // Standard German switch frame width (mm)
plate_h          = 80.0;   // Standard German switch frame height (mm)
plate_thickness  = 3.0;    // Rigid perimeter thickness (mm)
outer_corner_r   = 3.0;    // Outer XY corner fillet radius (mm)

/* [Kailh Choc V1 Switch Grid] */
cols             = 3;      // 3x2 (rotate 90 deg for 2x3)
rows             = 2;
pitch_x          = 19.0;   // Center-to-center spacing (mm)
pitch_y          = 19.0;
switch_hole      = 14.0;   // 13.8 mm spec + 0.2 mm FDM PLA tolerance
bay_floor_thick  = 1.2;    // Kailh Choc V1 snap-clip thickness (6x 0.2 mm layers)
bay_margin       = 3.0;    // Clearance around outer cutouts on back
bay_corner_r     = 2.0;    // Inner corner radius of recessed back bay

/* [Symmetric Snap-Fit Tabs (Mates with kailh_choc_case.scad)] */
case_wall_thick  = 2.8;
snap_clearance   = 0.2;    // Radial clearance inside case cavity (mm)
snap_tab_w       = 8.0;    // Tab width (mm)
snap_tab_thick   = 1.4;    // Cantilever wall thickness (mm)
snap_tab_h       = 4.5;    // Height protruding behind front-plate (Z = 3.0..7.5)
snap_tab_offset  = 22.0;   // +/-22 mm from center (clear of SMA & USB-C)
snap_barb        = 0.55;   // Outward catch barb depth (45-deg ramps)

/* [Top SMA Closing Tongue (Mates with kailh_choc_case.scad U-Slot)] */
case_depth       = 17.5;   // Must match kailh_choc_case.scad
sma_x            = 9.5;    // Fix A: matches sma_x in kailh_choc_case.scad (note: mirrored X when flipped!)
sma_z_from_wall  = 9.2;    // Must match sma_z in kailh_choc_case.scad
sma_d            = 7.0;    // Snug Ø7.0 mm upper semicircular saddle
sma_slot_w       = 10.0;   // Matches case U-slot width
sma_tongue_clear = 0.15;   // Per-side X clearance in slot (tongue = 9.7 mm)
sma_tip_clear    = 0.20;   // Vertical margin above case shelf at Z_case = 9.2

/* [Quick Fit-Test Mode] */
test_swatch_only = false;  // Set true to print a 26x26 mm 1-switch test piece

$fn = 48;

bay_w = (cols - 1) * pitch_x + switch_hole + 2 * bay_margin;
bay_h = (rows - 1) * pitch_y + switch_hole + 2 * bay_margin;

module rounded_rect(w, h, r) {
    offset(r = r)
        square([w - 2 * r, h - 2 * r], center = true);
}

// Single snap-fit tab centered on X=0, outer face at Y=0, inner at Y=-snap_tab_thick
// Extends from Z = plate_thickness to plate_thickness + snap_tab_h
module snap_tab() {
    z0 = plate_thickness - 0.01;
    z_b0 = plate_thickness + 2.4;                // 5.4 mm
    z_b1 = z_b0 + snap_barb;                     // 5.95 mm (45 deg outward)
    z_b2 = z_b1 + 0.5;                           // 6.45 mm (crest)
    z_b3 = z_b2 + snap_barb;                     // 7.00 mm (45 deg inward)
    z_top = plate_thickness + snap_tab_h;        // 7.50 mm

    rotate([90, 0, 90])
        translate([0, 0, -snap_tab_w / 2])
            linear_extrude(height = snap_tab_w)
                polygon(points = [
                    [-snap_tab_thick, z0],
                    [0,               z0],
                    [0,               z_b0],
                    [snap_barb,       z_b1],
                    [snap_barb,       z_b2],
                    [0,               z_b3],
                    [-0.3,            z_top],
                    [-snap_tab_thick, z_top]
                ]);
}

// Top closing tongue that drops straight into the case's stepped SMA U-slot
// and completes a 360-deg Ø7.0 mm ring around the SMA-K barrel (support-free!)
// Note: front-plate prints face-down; flipping 180 deg around Y onto the case
// maps x_plate -> -x_case, so we place the tongue at x_plate = -sma_x!
module sma_closing_tongue() {
    total_h = plate_thickness + case_depth;      // 20.5 mm assembled
    z_sma_center = total_h - sma_z_from_wall;    // 11.3 mm in plate coords
    z_tongue_top = z_sma_center - sma_tip_clear; // 11.1 mm (0.2 mm shelf gap)
    tongue_w = sma_slot_w - 2 * sma_tongue_clear;// 9.7 mm
    tx = -sma_x;                                 // Mirrors to +sma_x when flipped

    difference() {
        translate([tx - tongue_w / 2, plate_h / 2 - case_wall_thick, plate_thickness - 0.01])
            cube([tongue_w, case_wall_thick, z_tongue_top - plate_thickness + 0.01]);

        // Semicircular saddle facing upward when printing face-down (zero overhang!)
        translate([tx, plate_h / 2 - case_wall_thick - 1.0, z_sma_center])
            rotate([-90, 0, 0])
                cylinder(h = case_wall_thick + 2.0, d = sma_d);
    }
}

module front_plate() {
    inner_edge = plate_w / 2 - case_wall_thick - snap_clearance; // 37.0 mm

    union() {
        difference() {
            // 1. Clean screwless outer plate body
            linear_extrude(height = plate_thickness)
                rounded_rect(plate_w, plate_h, outer_corner_r);

            // 2. Recessed 1.2 mm switch bay on back side
            translate([0, 0, bay_floor_thick])
                linear_extrude(height = plate_thickness - bay_floor_thick + 0.1)
                    rounded_rect(bay_w, bay_h, bay_corner_r);

            // 3. 6x Kailh Choc V1 square cutouts
            for (c = [0 : cols - 1], r = [0 : rows - 1]) {
                x = (c - (cols - 1) / 2) * pitch_x;
                y = (r - (rows - 1) / 2) * pitch_y;
                translate([x, y, -0.1])
                    linear_extrude(height = bay_floor_thick + 0.2)
                        square([switch_hole, switch_hole], center = true);
            }
        }

        // 4. 8x symmetric snap-fit tabs (2 per side)
        for (ang = [0, 90, 180, 270]) {
            rotate([0, 0, ang]) {
                for (ox = [-snap_tab_offset, snap_tab_offset]) {
                    translate([ox, inner_edge, 0])
                        snap_tab();
                }
            }
        }

        // 5. Top SMA closing tongue (completes 360-deg SMA ring & locks X shear)
        sma_closing_tongue();
    }
}

module single_switch_test_swatch() {
    difference() {
        linear_extrude(height = plate_thickness)
            rounded_rect(26, 26, 2.0);
        translate([0, 0, bay_floor_thick])
            linear_extrude(height = plate_thickness - bay_floor_thick + 0.1)
                rounded_rect(20, 20, 1.5);
        translate([0, 0, -0.1])
            linear_extrude(height = bay_floor_thick + 0.2)
                square([switch_hole, switch_hole], center = true);
    }
}

if (test_swatch_only) {
    single_switch_test_swatch();
} else {
    front_plate();
}
