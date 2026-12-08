"""Flatten the PG cells inside lna_core_supply.

The supply cell is built from PG_PLAIN* tiles -- 1713 placements, and the
cells behind them are 5296 of the 5709 cells in the whole block. That tiling
is invisible electrically (neighbouring tiles abut, so every strap is already
one conductor) but it is a lot of cells for an integrator to carry through a
chip assembly. Flattening them into `lna_core_supply` leaves 412.

--merge additionally unions each layer, which turns the straps into single
polygons (metal1 and metal2 one each, metal5 two), and applies the one slot
repair described below. Merging on its own produces exactly one DRC
violation, always at the same place:

    supply metal stored as          KLayout DRC deep   flat
    PG tiles, hierarchical                 0             0
    PG tiles, flattened                    0             0
    merged into maximal polygons           1             0
    merged, 8191-vertex (unsplit)          1             -
    merged, cut to simple trapezoids       1             -
    merged, cut to h-trapezoids            1             -
    merged, cut to v-trapezoids            1             -
    merged + REPAIR                        0             0

`M2.2b` is "space to wide metal2 >= 0.3 um", and it does not compare metal
to metal: it compares metal2 against `wide_m`, which the deck derives by
opening metal2 by 5 um. In the first supply slot row below the north pad
band there is a 2 x 2 um slot at (116,783)-(118,785) in this cell's frame
(top cell (164,1094)-(166,1096)). `wide_m` ends 0.14 um short of that slot's
right wall, because KLayout chamfers corners when it sizes -- so the rule
pairs our drawn slot wall at x = 118 against a computed edge at x = 117.86.

The two are therefore not two edges of our metal and no re-partitioning can
merge them: five different partitions of the merged metal all report the
byte-identical edge pair, and only the drawn overlapping rectangles report
nothing. What removes it is closing the 0.14 um near-miss in the geometry,
keeping the slot rectangular: REPAIR moves that one slot's right wall onto
x = 117.86 so the two edges become collinear and `without_touching_edges`
drops the pair. That is 0.28 um2 of metal2 added, to one slot of the 892
2 x 2 um slots in this cell. Filling the slot outright, or widening it by
0.5 um, also clears the rule; this is the smallest of the three.

LVS passes with or without any of it (28 devices / 22 nets, match uniquely).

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

# The slot repair, in this cell's frame. SLOT is the 2 x 2 um opening as drawn;
# REPAIR_STRIP is the 0.14 x 2 um sliver of metal2 added along its right wall so
# that wall lands on x = 117.86, collinear with the wide_m edge. See the module
# docstring. Both are asserted below, so if the supply geometry ever moves this
# fails loudly instead of silently patching the wrong place.
REPAIR_LAYER = (36, 0)
SLOT = (116.0, 783.0, 118.0, 785.0)
REPAIR_STRIP = (117.86, 783.0, 118.0, 785.0)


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

U = lambda v: int(round(v / ly.dbu))
box = lambda t: kdb.Region(kdb.Box(U(t[0]), U(t[1]), U(t[2]), U(t[3])))

repaired = False
after = {}
for li in ly.layer_indexes():
    r = kdb.Region(sup.shapes(li))
    if not r.count():
        continue
    if MERGE:
        r.merge()
        if (ly.get_info(li).layer, ly.get_info(li).datatype) == REPAIR_LAYER:
            if (r & box(SLOT)).count():
                raise SystemExit("the slot at %s is not open on %d/%d -- geometry moved, "
                                 "re-derive the repair" % (SLOT, REPAIR_LAYER[0], REPAIR_LAYER[1]))
            r += box(REPAIR_STRIP)
            r.merge()
            if (r & box(REPAIR_STRIP)).area() != box(REPAIR_STRIP).area():
                raise SystemExit("the repair strip did not take")
            repaired = True
        doomed = [s for s in sup.shapes(li).each() if not s.is_text()]
        for s in doomed:
            sup.shapes(li).erase(s)
        sup.shapes(li).insert(r)
    after[str(ly.get_info(li))] = r
if MERGE and not repaired:
    raise SystemExit("layer %d/%d not found -- the slot repair was not applied"
                     % (REPAIR_LAYER[0], REPAIR_LAYER[1]))

REPAIR_KEY = "%d/%d" % REPAIR_LAYER
bad = []
for key in sorted(set(before) | set(after)):
    a = before.get(key, kdb.Region())
    b = after.get(key, kdb.Region())
    x = a ^ b
    if MERGE and key == REPAIR_KEY:
        # the repair strip is the one difference this script is allowed to make;
        # XOR-ing it back out must leave nothing
        x = x ^ box(REPAIR_STRIP)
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
print("  XOR before/after            empty on all %d layers%s"
      % (len(set(before) | set(after)),
         " (apart from the %g x %g um repair strip on %s)"
         % (REPAIR_STRIP[2] - REPAIR_STRIP[0], REPAIR_STRIP[3] - REPAIR_STRIP[1], REPAIR_KEY)
         if MERGE else ""))

ly.write(OUT, w)
print("wrote %s" % OUT)
