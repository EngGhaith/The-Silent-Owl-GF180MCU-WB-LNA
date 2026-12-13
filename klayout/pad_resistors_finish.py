"""Finish the pad metal resistors: add RES_MK, and move the DEF pin text to Metal2.

Two steps, both needed before the pad resistors do anything.

1. RES_MK (110/5).
   Magic only builds a metal resistor where RES_MK overlaps the metal marker
   (110/11..15) **and the metal itself, all three in the same cell**. The
   `metal_resistor*` cells do not ship with RES_MK -- that is why
   `lvs/apply_lvs_layout_fixes.py` had to add it to the seven coil cells --
   so the pad resistors drawn on top of them have the marker but no RES_MK
   and extract as plain metal. This copies each Metal2/3/5_Res shape onto
   110/5 in whichever cell owns it:

       lna_core_parts      24 x Metal2_Res 110/12   the vss pads, vss_0, vdd_t_3_open
       metal_resistor$23    1 x Metal3_Res 110/13   placed 5x, the deemb pads
       metal_resistor$26    1 x Metal3_Res 110/13   placed 3x, the vbias pads
       metal_resistor$31    1 x Metal3_Res 110/13   placed 4x, vdd_t_2 M3 W=10.25
       metal_resistor$32    1 x Metal3_Res 110/13   placed 2x, vdd_t_2 M3 W=9.5
       metal_resistor$24    1 x Metal5_Res 110/15   placed 2x, rf_in_pad / rf_out_pad
       metal_resistor$28    1 x Metal5_Res 110/15   placed 4x, vdd_t_2 M5 W=10.25
       metal_resistor$27    1 x Metal5_Res 110/15   placed 2x, vdd_t_2 M5 W=9.5

2. The DEF pin text, 1002/0 -> Metal2 36/0, as asked in
   sscs-chipathon-2026#73 ("Change METAL2 PIN/(1002/0)/(2/2) to Metal2").
   This is the right target and not Metal2_Label: in the Magic tech,

       layer MET2     allm2 ... labels allm2 noport   calma 36 0
       layer MET2TXT        ... labels allm2 port     calma 36 10

   so text on 36/0 names a net without creating a top-level port, while text
   on 36/10 would create one. With the pad resistors breaking each pad off
   the plane, every pad becomes its own net and the 36/0 label names it --
   and the .subckt keeps its 13 pins instead of gaining twelve supply pins
   that the source netlist does not have. The 172 pin rectangles stay on
   Metal2_Label 36/10 (moved there in 4cc08f0); 36/10 is a text layer, so
   polygons on it are inert and add no metal.

usage: python3 pad_resistors_finish.py <in.gds> <out.gds> <topcell>
"""
import sys

import klayout.db as kdb

GDS, OUT, TOP = sys.argv[1], sys.argv[2], sys.argv[3]

RES_MK = (110, 5)
MARKERS = [(110, 12), (110, 13), (110, 15)]
TEXT_FROM, TEXT_TO = (1002, 0), (36, 0)
PIN_RECTS = (36, 10)
FAR_SIDE = {"vdd_open"}

ly = kdb.Layout()
ly.read(GDS)
top = ly.cell(TOP)
if top is None:
    raise SystemExit("no cell %s" % TOP)
dbu = ly.dbu
A = lambda r: r.area() * dbu * dbu

li_res = ly.layer(*RES_MK)

# ---- 1. RES_MK over every metal resistor marker, in the marker's own cell ----
added = 0
per_cell = []
for c in ly.each_cell():
    have = kdb.Region(c.shapes(li_res))
    for mn, md in MARKERS:
        li = ly.find_layer(mn, md)
        if li is None:
            continue
        mk = kdb.Region(c.shapes(li))
        if not mk.count():
            continue
        missing = (mk - have).merged()
        if not missing.count():
            continue
        for p in missing.each():
            c.shapes(li_res).insert(p)
            added += 1
        per_cell.append((c.name, "%d/%d" % (mn, md), missing.count(), A(missing)))
for name, mk, n, a in per_cell:
    print("  RES_MK + %-7s in %-22s %3d shapes  %9.3f um2" % (mk, name, n, a))
print("RES_MK shapes added: %d" % added)

# ---- 2. one pad label per metal2 finger, at the pad side, on Metal2 36/0 ----
# The DEF text sat at each pin centre, and the centre of a two-finger pad is the
# 5.16 um gap between the fingers -- 20 of the 24 labelled no metal at all. Each
# finger gets its own label with the pad's signal name instead. Magic unique-ifies
# the duplicate (vss_l_1, vss_l_1_uq<N>, as it did with vss_uq19/vss_uq31 in
# lvs/README.md item 5), which is harmless: 36/0 is `labels allm2 noport`, so these
# name nets without creating pins, and Netgen matches on topology.
li_from, li_to = ly.find_layer(*TEXT_FROM), ly.layer(*TEXT_TO)
li_pin = ly.find_layer(*PIN_RECTS)
m2 = kdb.Region(top.begin_shapes_rec(ly.find_layer(36, 0)))
m2.merge()
U = lambda v: int(round(v / dbu))

src = []
if li_from is not None:
    it = top.begin_shapes_rec(li_from)
    while not it.at_end():
        sh = it.shape()
        if sh.is_text():
            t = sh.text.transformed(it.trans())
            src.append((t.string, t.x * dbu, t.y * dbu))
        it.next()

pin_boxes = []
if li_pin is not None:
    it = top.begin_shapes_rec(li_pin)
    while not it.at_end():
        sh = it.shape()
        if not sh.is_text():
            pin_boxes.append(sh.polygon.bbox() if sh.is_polygon() else sh.box)
        it.next()

placed, report = 0, []
for name, lx, ly_ in src:
    if name in FAR_SIDE:                      # already on its own metal, keep as drawn
        top.shapes(li_to).insert(kdb.Text(name, kdb.Trans(U(lx), U(ly_))))
        placed += 1
        report.append((name, 1, "kept"))
        continue
    mine = [b for b in pin_boxes
            if min((b.center().x * dbu - lx) ** 2 + (b.center().y * dbu - ly_) ** 2,
                   float("inf")) < 45 ** 2]
    if not mine:
        raise SystemExit("no pin rectangles found for %s" % name)
    span = kdb.Region()
    for b in mine:
        span.insert(b)
    bb = span.bbox()
    west = bb.left * dbu < 2
    if west:
        strip = kdb.Box(U(0), bb.bottom, U(0.6), bb.top)
        at = lambda p: (0.3, p.bbox().center().y * dbu)
    else:
        strip = kdb.Box(bb.left, U(1109.4), bb.right, U(1110))
        at = lambda p: (p.bbox().center().x * dbu, 1109.7)
    fingers = (m2 & kdb.Region(strip)).merged()
    if not fingers.count():
        raise SystemExit("no metal2 at the die edge for %s" % name)
    for p in fingers.each():
        px, py = at(p)
        top.shapes(li_to).insert(kdb.Text(name, kdb.Trans(U(px), U(py))))
        placed += 1
    report.append((name, fingers.count(), "west" if west else "north"))

for name, n, where in sorted(report):
    print("  %-14s %-6s %d label(s)" % (name, where, n))
print("pad labels placed on %d/%d: %d" % (TEXT_TO[0], TEXT_TO[1], placed))

if li_from is not None:
    for c in ly.each_cell():
        c.shapes(li_from).clear()

# ---- verification ----
bad = []
for c in ly.each_cell():
    have = kdb.Region(c.shapes(li_res))
    for mn, md in MARKERS:
        li = ly.find_layer(mn, md)
        if li is None:
            continue
        mk = kdb.Region(c.shapes(li))
        if mk.count() and (mk - have).count():
            bad.append("%s: %d/%d not fully under RES_MK" % (c.name, mn, md))
left = 0
if li_from is not None:
    left = sum(c.shapes(li_from).size() for c in ly.each_cell())
if left:
    bad.append("%d shapes still on %d/%d" % (left, TEXT_FROM[0], TEXT_FROM[1]))

# every label must sit on metal2, or Magic drops it
off = []
for sh in top.shapes(li_to).each():
    if not sh.is_text():
        continue
    t = sh.text
    probe = kdb.Region(kdb.Box(t.x - 20, t.y - 20, t.x + 20, t.y + 20))
    if not m2.interacting(probe).count():
        off.append((t.string, t.x * dbu, t.y * dbu))
if off:
    for n, x, y in off:
        print("  LABEL ON NO METAL: %s at (%.3f, %.3f)" % (n, x, y))
    bad.append("%d label(s) not on metal2" % len(off))
else:
    print("every pad label sits on metal2")

names = sorted(s.text.string for s in top.shapes(li_to).each() if s.is_text())
print("texts now on %d/%d in %s: %d  %s" % (TEXT_TO[0], TEXT_TO[1], TOP, len(names), names))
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
