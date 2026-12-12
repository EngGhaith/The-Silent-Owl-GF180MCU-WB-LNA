"""Delete zero-area shapes.

lna_core_parts carries two of them, both zero-width boxes 0.000 x 7.000 um in
`lna_core_cs__LD2`: one on 201/0 at (90.000, 1.000) and one on 202/0 at
(90.000, -8.000). 201/0 and 202/0 are the openEMS simulation ports of the
coils, so these are a degenerate leftover of LD2's port, not drawn layout.
The same pair exists in the Chipalooza slot, where the cell is called
`NP_E2_lna_core_cs__LD2`; `chipalooza_sim/integration/drop_zero_area.py` is
the copy that lives on that branch.

Nothing on any manufacturing layer is affected -- a scan of every layer and
every cell found zero-area shapes on 201/0 and 202/0 only, and neither deck
reads those layers (Magic reports them as "Unknown layer/datatype"). A
zero-area shape covers no area, so removing it cannot change the layout; the
script proves that by XOR-ing every layer of the top cell before and after,
and refuses to write if any layer, the bounding box, the cell count or any
label moves.

usage: python3 drop_zero_area.py <in.gds[.gz]> <out.gds[.gz]> <topcell>
                                 [--layers 201/0,202/0] [--all]
       --all    delete zero-area shapes on every layer, not just --layers
"""
import sys

import klayout.db as kdb

GDS, OUT, TOP = sys.argv[1], sys.argv[2], sys.argv[3]
ALL = "--all" in sys.argv
LAYERS = ["201/0", "202/0"]
if "--layers" in sys.argv:
    LAYERS = sys.argv[sys.argv.index("--layers") + 1].split(",")


def area_of(s):
    """area in dbu^2, or None for a text"""
    if s.is_text():
        return None
    if s.is_box():
        return s.box.area()
    if s.is_polygon():
        return s.polygon.area()
    if s.is_simple_polygon():
        return s.simple_polygon.area()
    if s.is_path():
        return s.path.polygon().area()
    return None


def snapshot(ly, top):
    """per-layer region, label list and bbox -- everything the edit must not change"""
    regs, texts = {}, []
    for li in ly.layer_indexes():
        key = str(ly.get_info(li))
        r = kdb.Region(top.begin_shapes_rec(li))
        if r.count():
            regs[key] = r
        it = top.begin_shapes_rec(li)
        while not it.at_end():
            s = it.shape()
            if s.is_text():
                t = s.text.transformed(it.trans())
                texts.append((key, t.string, t.x, t.y))
            it.next()
    return regs, sorted(texts), top.dbbox()


ref = kdb.Layout()
ref.read(GDS)
ref_top = ref.cell(TOP)
if ref_top is None:
    raise SystemExit("no cell %s in %s" % (TOP, GDS))
before, ref_texts, ref_bbox = snapshot(ref, ref_top)
cells_before = ref.cells()

ly = kdb.Layout()
ly.read(GDS)
top = ly.cell(TOP)
dbu = ly.dbu

doomed = []
for c in ly.each_cell():
    for li in ly.layer_indexes():
        key = str(ly.get_info(li))
        if not ALL and key not in LAYERS:
            continue
        for s in c.shapes(li).each():
            if area_of(s) == 0:
                b = s.box if s.is_box() else s.bbox()
                doomed.append((c.name, key, li, s,
                               (b.left * dbu, b.bottom * dbu,
                                b.width() * dbu, b.height() * dbu)))

print("zero-area shapes found: %d" % len(doomed))
for name, key, _, _, g in doomed:
    print("   %-28s %-7s  %.4f x %.4f um at (%.3f, %.3f)"
          % (name, key, g[2], g[3], g[0], g[1]))

for name, key, li, s, _ in doomed:
    ly.cell(name).shapes(li).erase(s)

after, new_texts, new_bbox = snapshot(ly, top)

bad = []
for key in sorted(set(before) | set(after)):
    x = before.get(key, kdb.Region()) ^ after.get(key, kdb.Region())
    if x.count():
        bad.append((key, x.count(), x.area() * dbu * dbu))

print("  cells                       %d -> %d" % (cells_before, ly.cells()))
print("  top cells                   %d" % len(ly.top_cells()))
print("  bbox                        %s -> %s" % (ref_bbox, new_bbox))
print("  labels                      %d -> %d, %s"
      % (len(ref_texts), len(new_texts),
         "same layer/string/position" if ref_texts == new_texts else "CHANGED"))
if bad or ref_texts != new_texts or ref_bbox != new_bbox or cells_before != ly.cells():
    for key, n, a in bad:
        print("  LAYER CHANGED: %s  %d polygons, %.6f um2" % (key, n, a))
    raise SystemExit("something other than the zero-area shapes changed -- not written")
print("  XOR before/after            empty on all %d layers" % len(set(before) | set(after)))

w = kdb.SaveLayoutOptions()
w.write_context_info = False
ly.write(OUT, w)
print("wrote %s" % OUT)
