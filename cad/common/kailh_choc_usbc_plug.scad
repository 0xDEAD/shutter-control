// ============================================================================
// Snap-In Blanking Plug for Bottom USB-C Opening (kailh_choc_case.scad)
// ============================================================================
// Cleanly closes the 13.5 x 8.0 mm bottom USB-C slot when powering the unit
// through the rear cable pass-through. Two flexing C-jaws with 0.3 mm barbs
// click behind the 2.8 mm bottom wall and can be popped out anytime.
//
// Print orientation:
//   - Print OUTER FACE DOWN (Z = 0 on the build plate) at 0.2 mm.
//   - 100% support-free (~2 min print time).
// ============================================================================

/* [Matches kailh_choc_case.scad USB-C Slot] */
slot_w           = 13.5;
slot_h           = 8.0;
wall_thick       = 2.8;

/* [Plug Dimensions] */
clearance        = 0.15;   // Per-side fit clearance inside slot (mm)
flange_overlap   = 0.5;    // Overlap around opening seam (mm)
flange_thick     = 0.6;    // Thin flush outer cap thickness (mm)
flange_bevel     = 0.3;    // Subtle 45-deg edge bevel (mm)
plug_wall        = 1.3;    // Flexing jaw wall thickness (mm)
flex_gap         = 2.0;    // Center split allowing left/right jaws to flex
barb_protrusion  = 0.30;   // Snap retention barb behind 2.8 mm wall

$fn = 48;

module stadium_2d(w, h) {
    r = h / 2;
    hull() {
        translate([-(w - h) / 2, 0]) circle(r = r);
        translate([(w - h) / 2, 0])  circle(r = r);
    }
}

module usbc_plug() {
    pw = slot_w - 2 * clearance;       // 13.2 mm
    ph = slot_h - 2 * clearance;       // 7.7 mm
    fw = slot_w + 2 * flange_overlap;  // 14.5 mm
    fh = slot_h + 2 * flange_overlap;  // 9.0 mm
    z_wall_back = flange_thick + wall_thick; // 3.4 mm
    z_top = z_wall_back + 0.7;               // 4.1 mm (only 0.7 mm inside inner wall)

    union() {
        // 1. Thin beveled outer cap flange (Z = 0 .. 0.6 mm)
        hull() {
            linear_extrude(height = 0.01)
                stadium_2d(fw - 2 * flange_bevel, fh - 2 * flange_bevel);
            translate([0, 0, flange_bevel])
                linear_extrude(height = flange_thick - flange_bevel)
                    stadium_2d(fw, fh);
        }

        // 2. Split flexing body + end snap barbs (Z = 0.6 .. 4.1 mm)
        difference() {
            union() {
                // Main stadium sleeve
                translate([0, 0, flange_thick - 0.01])
                    linear_extrude(height = z_top - flange_thick + 0.01)
                        stadium_2d(pw, ph);

                // Subtle 45-deg snap barbs on left & right ends behind wall
                hull() {
                    translate([0, 0, z_wall_back - 0.05])
                        linear_extrude(height = 0.01)
                            stadium_2d(pw, ph);
                    translate([0, 0, z_wall_back + 0.20])
                        linear_extrude(height = 0.20)
                            stadium_2d(pw + 2 * barb_protrusion, ph);
                    translate([0, 0, z_top - 0.01])
                        linear_extrude(height = 0.01)
                            stadium_2d(pw - 0.3, ph - 0.3);
                }
            }

            // Hollow core so walls flex inward smoothly
            translate([0, 0, flange_thick + 0.2])
                linear_extrude(height = z_top)
                    stadium_2d(pw - 2 * plug_wall, ph - 2 * plug_wall);

            // Center split slots top & bottom so left/right jaws flex freely
            translate([0, 0, flange_thick + 0.2 + z_top / 2])
                cube([flex_gap, ph + 2.0, z_top], center = true);
        }
    }
}

usbc_plug();
