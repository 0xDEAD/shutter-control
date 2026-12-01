// ============================================================================
// Screwless Snap-Fit Kailh Choc V1 Front-Plate — INTERNAL ANTENNA VARIANT
// ============================================================================
// Clean, zero-visible-screw front face (80 x 80 mm) with NO top SMA tongue
// (mates with solid-top kailh_choc_case_internal.stl).
//
// Bottom snap-fit tabs are positioned to match kailh_choc_case_internal.scad
// (Case X = -22.0 and +2.0 mm -> mirrored to Plate X = +22.0 and -2.0 mm
// because the plate prints face-down and flips 180 deg around Y onto the case).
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
cols             = 3;      // 3x2 grid
rows             = 2;
pitch_x          = 19.0;   // Center-to-center spacing (mm)
pitch_y          = 19.0;
switch_hole      = 14.0;   // 13.8 mm spec + 0.2 mm FDM PLA tolerance
bay_floor_thick  = 1.2;    // Kailh Choc V1 snap-clip thickness (6x 0.2 mm layers)
bay_margin       = 3.0;    // Clearance around outer cutouts on back
bay_corner_r     = 2.0;    // Inner corner radius of recessed back bay

/* [Snap-Fit Tabs (Mates with kailh_choc_case_internal.scad)] */
case_wall_thick  = 2.8;
snap_clearance   = 0.2;    // Radial clearance inside case cavity (mm)
snap_tab_w       = 8.0;    // Tab width (mm)
snap_tab_thick   = 1.4;    // Cantilever wall thickness (mm)
snap_tab_h       = 4.5;    // Height protruding behind front-plate (Z = 3.0..7.5)
snap_tab_offset  = 22.0;   // +/-22 mm on Top, Left, Right sides
snap_bot_case_xs = [-22.0, 2.0]; // Case-frame X coords (auto-mirrored below!)
snap_barb        = 0.55;   // Outward catch barb depth (45-deg ramps)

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

        // 4. 8x snap-fit tabs (NO top SMA tongue — solid-top internal variant!)
        //    Top (ang=0), Left (ang=90), Right (ang=270): symmetric at +/-22 mm
        for (ang = [0, 90, 270]) {
            rotate([0, 0, ang]) {
                for (ox = [-snap_tab_offset, snap_tab_offset]) {
                    translate([ox, inner_edge, 0])
                        snap_tab();
                }
            }
        }
        //    Bottom (ang=180): flipping 180 deg around Y maps Plate_X -> -Case_X.
        //    Inside rotate([0,0,180]), local X maps to -Plate_X = +Case_X!
        //    So passing cx directly puts the tab at Plate_X = -cx -> Case_X = +cx!
        rotate([0, 0, 180]) {
            for (cx = snap_bot_case_xs) {
                translate([cx, inner_edge, 0])
                    snap_tab();
            }
        }
    }
}

front_plate();
