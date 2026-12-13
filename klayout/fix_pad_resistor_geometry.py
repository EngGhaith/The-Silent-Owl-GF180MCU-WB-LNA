"""Two corrections to the pad metal resistors.

1. vdd_t_3_open has no metal under its markers.
   Its metal2 is two pieces -- the pad at y 1107.720..1110.000 and the stub at
   y 1106.440..1106.720 -- with a 1.000 um void at y 1106.720..1107.720, which
   is exactly where the Metal2_Res / RES_MK markers sit. Magic builds a metal
   resistor from the metal *under* the marker, so it built nothing: the pad
   extraction came back with 44 pad resistors instead of 46, and the pad and
   the stub were not connected at all. Filling the void with metal2 makes it
   vdd_t_3_open -- 2 x rm2 -- vdd_open, like every other pad. 39.160 um2,
   which is precisely the marker area that measured as "not over metal".

2. One vdd_t_2 M3 resistor instance is 0.02 um off its finger.
   Five of the six are exact; `metal_resistor$31` at x 243.740..253.990 should
   be at 243.760..254.010. Being shifted left it overhangs into the finger gap
   on one side and leaves a 0.02 um sliver of metal3 on the other, which is
   all four DRC violations on the file: M3.1 (min width 0.28) once and M3.2a
   (min spacing 0.28) three times, the last of them reported from
   lna_core_supply, whose frame is offset by (+48, +311).

usage: python3 fix_pad_resistor_geometry.py <in.gds> <out.gds> <topcell>
"""
import sys

import klayout.db as kdb

GDS, OUT, TOP = sys.argv[1], sys.argv[2], sys.argv[3]

GAP_FILL = [(1045.340, 1106.720, 1064.920, 1107.720),
            (1070.080, 1106.720, 1089.660, 1107.720)]
SHIFT_CELL = "metal_resistor$31"
SHIFT_FROM_X = 243.740          # marker left edge of the misplaced placement
SHIFT_BY = 0.020
VDD_T2_FINGERS = [(231.36, 240.86), (243.76, 254.01), (255.61, 265.86),
                  (269.14, 279.39), (280.99, 291.24), (294.14, 303.64)]

ly = kdb.Layout()
ly.read(GDS)
top = ly.cell(TOP)
dbu = ly.dbu
U = lambda v: int(round(v / dbu))
A = lambda r: r.area() * dbu * dbu
li_m2, li_12, li_13 = ly.layer(36, 0), ly.find_layer(110, 12), ly.find_layer(110, 13)

# ---- 1. fill the void under the vdd_t_3_open markers ----
mk = kdb.Region(kdb.Box(U(1040), U(1104), U(1095), U(1111))) & kdb.Region(top.shapes(li_12))
before = A(mk & kdb.Region(top.begin_shapes_rec(li_m2)))
for x0, y0, x1, y1 in GAP_FILL:
    top.shapes(li_m2).insert(kdb.Box(U(x0), U(y0), U(x1), U(y1)))
m2 = kdb.Region(top.begin_shapes_rec(li_m2))
m2.merge()
after = A(mk & m2)
print("vdd_t_3_open markers over metal2: %.3f -> %.3f um2 of %.3f" % (before, after, A(mk)))
if abs(after - A(mk)) > 1e-6:
    raise SystemExit("markers still not fully over metal2")

# ---- 2. nudge the one misplaced vdd_t_2 M3 resistor ----
tgt = ly.cell(SHIFT_CELL)
if tgt is None:
    raise SystemExit("no cell %s" % SHIFT_CELL)
mkc = kdb.Region(tgt.shapes(li_13))
moved = 0
for inst in top.each_inst():
    if inst.cell_index != tgt.cell_index():
        continue
    x0 = mkc.transformed(kdb.ICplxTrans(inst.trans)).bbox().left * dbu
    if abs(x0 - SHIFT_FROM_X) < 1e-6:
        # pre-multiply in the parent frame so the nudge is +x regardless of the
        # instance's own rotation (these cells are placed rotated)
        inst.trans = kdb.Trans(kdb.Vector(U(SHIFT_BY), 0)) * inst.trans
        moved += 1
print("vdd_t_2 M3 instances nudged by %+.3f um: %d" % (SHIFT_BY, moved))
if moved != 1:
    raise SystemExit("expected exactly one misplaced instance, found %d" % moved)

# ---- verify every vdd_t_2 marker now lands on its finger ----
bad = []
allmk = kdb.Region(top.begin_shapes_rec(li_13)) + kdb.Region(top.begin_shapes_rec(li_12))
win = kdb.Region(kdb.Box(U(225), U(1099), U(310), U(1104)))
for p in sorted((allmk & win).merged().each(), key=lambda q: q.bbox().left):
    b = p.bbox()
    x0, x1 = b.left * dbu, b.right * dbu
    hit = [f for f in VDD_T2_FINGERS if abs(f[0] - x0) < 1e-6 and abs(f[1] - x1) < 1e-6]
    print("   vdd_t_2 marker x %9.3f..%-9.3f  %s" % (x0, x1, "on its finger" if hit else "OFF"))
    if not hit:
        bad.append("marker at %.3f..%.3f is not on a finger" % (x0, x1))

print("top cells %d   cells %d   bbox %s" % (len(ly.top_cells()), ly.cells(), top.dbbox()))
if bad:
    for b in bad:
        print("  PROBLEM: %s" % b)
    raise SystemExit("not written")

w = kdb.SaveLayoutOptions()
w.gds2_max_vertex_count = 4000
w.write_context_info = False
ly.write(OUT, w)
print("wrote %s" % OUT)
