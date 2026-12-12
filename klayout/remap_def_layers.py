"""Move the DEF guide layers onto the PDK layers the integrator asked for.

`integration/new/add_def_guides.py` drew the integrator's A38_A.def into the
layout on three layers outside anything gf180mcuD uses:

    1000/0   the DEF DIEAREA rectangle
    1001/0   the 22 pin shapes, 172 Metal2 rects as the DEF gives them
    1002/0   a text at each pin centre with the signal name

sscs-chipathon-2026#73 asks for them on PDK layers:

    OUTLINE      (1000/0)  ->  PR_bndry        0/0
    METAL2 label (1001/0)  ->  Metal2_Label    36/10
    METAL2 PIN   (1002/0)  ->  Metal2          36/0

This script does the first two. **1002/0 is deliberately left alone.** Magic
takes labels from the metal drawing layer as well as the label layer, so
moving that text onto either would turn all 22 names into top-level ports.
Ten of them match our netlist, but twelve do not -- `vdd_t_2`,
`vdd_t_3_open`, `vss_0`, `vss_l_1..6`, `vss_t_7..9` -- because the DEF splits
the supply into 13 pads while `lna_core_parts` has a single `vdd` and a
single `vss`. Those twelve would become ports with no counterpart in the
source netlist, which is the "Top level cell failed pin matching" failure.
The integrator's own chip-level run already reports `Cell pin lists are
equivalent` for our 13 pins, so adding twelve would break what works. The
`A38_vss_l_1`-style names in that report are chip-level nets, not pins of
this block.

0/0 is not a manufacturing layer and 36/10 is a text layer, so neither target
adds drawn metal: the 172 rectangles cover 526.400 um2, of which 20.320 um2
(8 strips of 2.54 x 1.00 um at the top die edge, on the `vdd_t_3_open` pad)
lies outside the existing metal2. Had 1001/0 gone to Metal2 36/0 instead,
that 20.320 um2 would have become real metal and extended that pad to the
die boundary.

usage: python3 remap_def_layers.py <in.gds> <out.gds> <topcell>
"""
import sys

import klayout.db as kdb

GDS, OUT, TOP = sys.argv[1], sys.argv[2], sys.argv[3]

MOVES = [((1000, 0), (0, 0), "OUTLINE -> PR_bndry"),
         ((1001, 0), (36, 10), "METAL2 pin shapes -> Metal2_Label")]
KEEP = (1002, 0)


def regions(ly, top):
    out = {}
    for li in ly.layer_indexes():
        r = kdb.Region(top.begin_shapes_rec(li))
        if r.count():
            out[str(ly.get_info(li))] = r
    return out


def texts(ly, top):
    out = []
    for li in ly.layer_indexes():
        it = top.begin_shapes_rec(li)
        while not it.at_end():
            s = it.shape()
            if s.is_text():
                t = s.text.transformed(it.trans())
                out.append((str(ly.get_info(li)), t.string, t.x, t.y))
            it.next()
    return sorted(out)


ref = kdb.Layout()
ref.read(GDS)
ref_top = ref.cell(TOP)
if ref_top is None:
    raise SystemExit("no cell %s in %s" % (TOP, GDS))
before, ref_texts, ref_bbox, ref_cells = regions(ref, ref_top), texts(ref, ref_top), \
    ref_top.dbbox(), ref.cells()

ly = kdb.Layout()
ly.read(GDS)
top = ly.cell(TOP)
dbu = ly.dbu

moved = {}
for (sn, sd), (dn, dd), what in MOVES:
    src = ly.find_layer(sn, sd)
    if src is None:
        raise SystemExit("source layer %d/%d not in the layout" % (sn, sd))
    dst = ly.layer(dn, dd)
    n = 0
    for c in ly.each_cell():
        shapes = list(c.shapes(src).each())
        for s in shapes:
            c.shapes(dst).insert(s)
            n += 1
        c.shapes(src).clear()
    moved[(sn, sd)] = (n, (dn, dd), what)
    print("%-34s %6d shapes  %d/%d -> %d/%d" % (what, n, sn, sd, dn, dd))

keep = ly.find_layer(*KEEP)
print("%-34s %6d shapes  left in place (see the module docstring)"
      % ("DEF pin text", sum(c.shapes(keep).size() for c in ly.each_cell())
         if keep is not None else 0))

after, new_texts, new_bbox = regions(ly, top), texts(ly, top), top.dbbox()

bad = []
for (sn, sd), (n, (dn, dd), _) in moved.items():
    skey, dkey = "%d/%d" % (sn, sd), "%d/%d" % (dn, dd)
    if after.get(skey, kdb.Region()).count():
        bad.append("%s still holds shapes" % skey)
    want = before.get(dkey, kdb.Region()) + before.get(skey, kdb.Region())
    if (after.get(dkey, kdb.Region()) ^ want).count():
        bad.append("%s is not the union of its old self and %s" % (dkey, skey))
untouched = set(before) | set(after)
for key in sorted(untouched):
    if key in ("0/0", "36/10", "1000/0", "1001/0"):
        continue
    if (before.get(key, kdb.Region()) ^ after.get(key, kdb.Region())).count():
        bad.append("%s changed and should not have" % key)

print("  cells                       %d -> %d" % (ref_cells, ly.cells()))
print("  top cells                   %d" % len(ly.top_cells()))
print("  bbox                        %s -> %s" % (ref_bbox, new_bbox))
print("  texts                       %d -> %d, %s"
      % (len(ref_texts), len(new_texts),
         "same layer/string/position" if ref_texts == new_texts else "CHANGED"))
if bad or ref_texts != new_texts or ref_bbox != new_bbox or ref_cells != ly.cells():
    for b in bad:
        print("  PROBLEM: %s" % b)
    raise SystemExit("not written")
print("  every other layer           unchanged")

w = kdb.SaveLayoutOptions()
w.gds2_max_vertex_count = 4000
w.write_context_info = False
ly.write(OUT, w)
print("wrote %s" % OUT)
