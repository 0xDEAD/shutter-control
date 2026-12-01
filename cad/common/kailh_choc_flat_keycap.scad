// ============================================================================
// Flat Flush Keycap for Kailh Choc V1 (PG1350) — 19 x 19 mm Grid
// ============================================================================
// Designed to pair with kailh_choc_frontplate.scad (19.0 mm switch pitch).
// Outer size is 18.2 x 18.2 mm, leaving a crisp 0.8 mm flush seam between
// neighbouring caps with zero rubbing or binding.
//
// Print orientation:
//   - Print FLAT FACE-DOWN (Z = 0 on the build plate) for a dead-flat matte
//     texture matching the front-plate and 100% support-free printing.
//   - Recommended: 0.16 mm or 0.20 mm layer height, 3 perimeters (makes the
//     1.2 mm stem legs and 1.1 mm skirt 100% solid walls).
// ============================================================================

/* [Outer Dimensions] */
cap_w            = 18.2;   // 19.0 mm pitch - 0.8 mm flush gap (mm)
cap_h            = 18.2;   // Symmetric square (works in 3x2 or 2x3)
corner_r         = 1.2;    // Outer XY corner fillet radius (mm)
top_bevel        = 0.4;    // 45-deg top chamfer (hides elephant's foot)
deck_thick       = 1.6;    // Solid flat top thickness for zero flex (mm)
skirt_wall       = 1.1;    // Skirt wall thickness -> 16.0 mm inner clearance
cap_height       = 4.0;    // Total body height (2.4 mm skirt; 0.4 mm margin
                           // above plate at full 3.0 mm Choc travel)

/* [Kailh Choc V1 Stem (PG1350)] */
stem_spacing     = 5.7;    // Center-to-center distance between legs (mm)
stem_thick       = 1.20;   // Leg thickness X (tune 1.15-1.25 for fit)
stem_width       = 2.95;   // Leg width Y (3.0 mm nominal slot)
stem_length      = 3.4;    // Leg protrusion below top deck ceiling (mm)
stem_tip_chamfer = 0.25;   // Lead-in chamfer at leg tips for easy insertion

/* [Optional Subtle Debossed Icon on Flat Face] */
icon             = "none"; // ["none", "up", "down", "stop"]
icon_depth       = 0.4;    // 2 layers at 0.2 mm (support-free face-down)

/* [Batch Export] */
print_set_of_6   = false;  // Set true to lay out 6 caps spaced for printing

$fn = 36;

module rounded_rect(w, h, r) {
    offset(r = r)
        square([w - 2 * r, h - 2 * r], center = true);
}

module choc_stem_leg() {
    // Straight main shaft + 45-deg lead-in tip chamfer at top (Z = stem_length)
    hull() {
        linear_extrude(height = stem_length - stem_tip_chamfer)
            square([stem_thick, stem_width], center = true);
        translate([0, 0, stem_length - 0.01])
            linear_extrude(height = 0.01)
                square([stem_thick - 2 * stem_tip_chamfer,
                        stem_width - 2 * stem_tip_chamfer], center = true);
    }
}

module icon_cutout(kind) {
    if (kind == "up") {
        polygon(points = [[0, 3.2], [-3.2, -2.0], [3.2, -2.0]]);
    } else if (kind == "down") {
        polygon(points = [[0, -3.2], [-3.2, 2.0], [3.2, 2.0]]);
    } else if (kind == "stop") {
        square([4.6, 4.6], center = true);
    }
}

module flat_choc_keycap() {
    inner_w = cap_w - 2 * skirt_wall;
    inner_h = cap_h - 2 * skirt_wall;
    inner_r = max(0.3, corner_r - skirt_wall * 0.6);

    union() {
        difference() {
            // Outer body with subtle 45-deg top bevel at Z = 0
            hull() {
                linear_extrude(height = 0.01)
                    rounded_rect(cap_w - 2 * top_bevel,
                                 cap_h - 2 * top_bevel,
                                 max(0.2, corner_r - top_bevel));
                translate([0, 0, top_bevel])
                    linear_extrude(height = cap_height - top_bevel)
                        rounded_rect(cap_w, cap_h, corner_r);
            }

            // Inner hollow cavity clearing the 15.0 x 15.0 mm Choc housing
            translate([0, 0, deck_thick])
                linear_extrude(height = cap_height - deck_thick + 0.1)
                    rounded_rect(inner_w, inner_h, inner_r);

            // Optional debossed icon on the flat front face (Z = 0)
            if (icon != "none") {
                translate([0, 0, -0.05])
                    linear_extrude(height = icon_depth + 0.05)
                        icon_cutout(icon);
            }
        }

        // Two Kailh Choc V1 stem prongs rising from the deck ceiling
        for (sx = [-1, 1]) {
            translate([sx * stem_spacing / 2, 0, deck_thick - 0.01])
                choc_stem_leg();
        }
    }
}

if (print_set_of_6) {
    for (c = [0 : 2], r = [0 : 1]) {
        translate([c * (cap_w + 3.0), r * (cap_h + 3.0), 0])
            flat_choc_keycap();
    }
} else {
    flat_choc_keycap();
}
