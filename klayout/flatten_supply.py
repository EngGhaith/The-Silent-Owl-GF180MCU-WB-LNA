"""Flatten the PG cells inside lna_core_supply.

The supply cell is built from PG_PLAIN* tiles -- 1713 placements, and the
cells behind them are 5296 of the 5709 cells in the whole block. That tiling
is invisible electrically (neighbouring tiles abut, so every strap is already
one conductor) but it is a lot of cells for an integrator to carry through a
chip assembly. Flattening them into `lna_core_supply` leaves 412.

--merge additionally unions each layer, which turns the straps into single
polygons (metal1 and metal2 one each, metal5 two). It is **off by default**,
and that is a deliberate choice rather than caution:

    supply metal stored as          KLayout DRC deep   flat
    PG tiles, hierarchical                 0             0
    PG tiles, flattened                    0             0
    merged into maximal polygons           1             0
    merged, then cut to trapezoids         1             -

The merged file draws one `M2.2b` ("space to wide metal2") violation in deep
mode that flat mode does not see, on geometry that is provably identical --
a top-cell XOR against the hierarchical file is empty on all 15 layers, and
the second edge of the reported pair (x = 117.86) is not drawn metal2 at all,
it belongs to the derived `wide_m` layer the rule builds by sizing. So it is
a deep-mode artifact, not a defect; but the sign-off deck runs deep, and the
integrator's will too, so the shipped file keeps the drawn rectangles.
Cutting the merged polygons into trapezoids does not help, so it is not the
2000-vertex polygons or their pinch points -- any re-partition of that metal
provokes it. LVS passes either way (28 devices / 22 nets, match uniquely).

Two things the first version of this script got wrong, both worth keeping in
mind when editing it:

* `Shapes#clear()` also removes **texts**. The supply cell carries 31 port
  labels on the 34/10, 36/10, 42/10, 46/10 and 81/10 layers; a Region never
  sees them, so clearing and re-inserting merged polygons would delete them
  silently and LVS would then fail pin matching. Only non-text shapes are
  erased here.
* the "before" picture has to come from a second, untouched Layout. Taking it
  from the same object and then mutating that object is not a check.

usage: python3 flatten_supply.py <in.gds> <out.gds> [--cell lna_core_supply] [--merge]
"""
import sys

import klayout.db as kdb

GDS, OUT = sys.argv[1], sys.argv[2]
CELL = "lna_core_supply"
if "--cell" in sys.argv:
    CELL = sys.argv[sys.argv.index("--cell") + 1]
MERGE = "--merge" in sys.argv

# GDS stores a record length in a signed 16-bit field, so a polygon has to stay
# under ~4000 points (8 bytes each) or the record overflows 0x8000 and readers
# have to guess at it. KLayout splits above this on write.
MAX_VERTEX = 4000


def texts_of(cell, ly):
    """(layer, string, x, y) of every text in `cell`, recursively"""
    out = []
    for li in ly.layer_indexes():
        it = cell.begin_shapes_rec(li)
        while not it.at_end():
            s = it.shape()
            if s.is_text():
                t = s.text.transformed(it.trans())
                out.append((str(ly.get_info(li)), t.string, t.x, t.y))
            it.next()
    return sorted(out)


ref = kdb.Layout()
ref.read(GDS)
ref_sup = ref.cell(CELL)
if ref_sup is None:
    raise SystemExit("no cell %s in %s" % (CELL, GDS))
before = {}
for li in ref.layer_indexes():
    r = kdb.Region(ref_sup.begin_shapes_rec(li))
    # count(), not is_empty(): a Region built from a RecursiveShapeIterator over a
    # text-only layer holds no polygons but still reports is_empty() == False.
    if r.count():
        before[str(ref.get_info(li))] = r
ref_texts = texts_of(ref_sup, ref)

ly = kdb.Layout()
ly.read(GDS)
sup = ly.cell(CELL)
cells_before = ly.cells()
insts_before = sum(i.size() for i in sup.each_inst())
bbox_before = sup.dbbox()

sup.flatten(-1, True)
flat_shapes = sum(sup.shapes(li).size() for li in ly.layer_indexes())

after = {}
for li in ly.layer_indexes():
    r = kdb.Region(sup.shapes(li))
    if not r.count():
        continue
    if MERGE:
        r.merge()
        doomed = [s for s in sup.shapes(li).each() if not s.is_text()]
        for s in doomed:
            sup.shapes(li).erase(s)
        sup.shapes(li).insert(r)
    after[str(ly.get_info(li))] = r

bad = []
for key in sorted(set(before) | set(after)):
    a = before.get(key, kdb.Region())
    b = after.get(key, kdb.Region())
    x = a ^ b
    if x.count():
        bad.append((key, x.count(), x.area() * ly.dbu * ly.dbu))

new_texts = texts_of(sup, ly)
ly.cleanup()

# ly.cells() still counts the orphaned PG cells at this point -- they go when the
# file is written. Count what is actually reachable from the top cell instead.
reach = set()
stack = [t.cell_index() for t in ly.top_cells()]
while stack:
    ci = stack.pop()
    if ci in reach:
        continue
    reach.add(ci)
    stack += [i.cell_index for i in ly.cell(ci).each_inst()]

w = kdb.SaveLayoutOptions()
w.gds2_max_vertex_count = MAX_VERTEX
w.write_context_info = False

print("%s: %d PG cell instances -> flat%s"
      % (CELL, insts_before, ", merged" if MERGE else ", shapes as drawn"))
print("  shapes in the cell          %d" % flat_shapes)
if MERGE:
    print("  polygons after merge        %d" % sum(r.count() for r in after.values()))
print("  cells reachable from top    %d -> %d" % (cells_before, len(reach)))
print("  top cells                   %d" % len(ly.top_cells()))
print("  bbox                        %s -> %s" % (bbox_before, sup.dbbox()))
print("  texts (port labels)         %d -> %d, %s"
      % (len(ref_texts), len(new_texts),
         "same layer/string/position" if ref_texts == new_texts else "CHANGED"))
print("  per-layer area (um2) and polygon count:")
for key in sorted(after):
    print("    %-10s %14.3f  %7d polys" % (key, after[key].area() * ly.dbu * ly.dbu,
                                           after[key].count()))
if bad or ref_texts != new_texts:
    for key, n, a in bad:
        print("  LAYER CHANGED: %s  %d polygons, %.6f um2" % (key, n, a))
    raise SystemExit("geometry or labels changed -- not written")
print("  XOR before/after            empty on all %d layers" % len(set(before) | set(after)))

ly.write(OUT, w)
print("wrote %s" % OUT)
