"""Drop the top-cell `open_dummy_lvs` label.

sscs-chipathon-2026#73: the node is the deliberately open far end of the
deemb_o feed resistor. It is a real circuit node but not a pad, and it only
became a top-level *port* because it carried a label in the top cell -- every
distinct top-cell label name becomes a port. Removing that one label takes it
out of the pin list while leaving the node itself untouched.

The copy inside the `Open` cell stays: a child-cell label names the net
without creating a top-level port, so the net keeps a readable name.

Refuses to write unless everything else is identical.

usage: python3 drop_open_dummy_label.py <in.gds> <out.gds> <topcell>
"""
import sys

import klayout.db as kdb

GDS, OUT, TOP = sys.argv[1], sys.argv[2], sys.argv[3]
NAME = "open_dummy_lvs"


def snapshot(ly, top):
    """Everything that must survive: per-layer shape/text counts and the labels."""
    shapes, texts = {}, set()
    for li in ly.layer_indexes():
        key = str(ly.get_info(li))
        n = t = 0
        for c in ly.each_cell():
            for s in c.shapes(li).each():
                if s.is_text():
                    t += 1
                    texts.add((c.name, key, s.text.string, s.text.x, s.text.y))
                else:
                    n += 1
        shapes[key] = (n, t)
    return shapes, texts, ly.cells(), str(top.dbbox())


ly = kdb.Layout()
ly.read(GDS)
top = ly.cell(TOP)
if top is None:
    raise SystemExit("no cell %s" % TOP)
dbu = ly.dbu

before = snapshot(ly, top)

removed = []
for li in ly.layer_indexes():
    doomed = [s for s in top.shapes(li).each()
              if s.is_text() and s.text.string == NAME]
    for s in doomed:
        removed.append((str(ly.get_info(li)), s.text.x * dbu, s.text.y * dbu))
        top.shapes(li).erase(s)

for info, x, y in removed:
    print("removed from %s: %s %s at (%.3f, %.3f)" % (TOP, NAME, info, x, y))
if len(removed) != 1:
    raise SystemExit("expected exactly 1 top-cell label, removed %d" % len(removed))

after = snapshot(ly, top)

# the only permitted difference is that one text
lost = before[1] - after[1]
gained = after[1] - before[1]
if gained:
    raise SystemExit("labels appeared: %s" % sorted(gained))
if len(lost) != 1 or next(iter(lost))[2] != NAME:
    raise SystemExit("wrong labels lost: %s" % sorted(lost))

for key in set(before[0]) | set(after[0]):
    bn, bt = before[0].get(key, (0, 0))
    an, at = after[0].get(key, (0, 0))
    if bn != an:
        raise SystemExit("geometry changed on %s: %d -> %d" % (key, bn, an))
    if bt - at not in (0, 1):
        raise SystemExit("text count changed oddly on %s: %d -> %d" % (key, bt, at))
if before[2] != after[2]:
    raise SystemExit("cell count changed: %d -> %d" % (before[2], after[2]))
if before[3] != after[3]:
    raise SystemExit("bbox changed: %s -> %s" % (before[3], after[3]))
print("guards pass: geometry, cells (%d), bbox %s all unchanged" % (after[2], after[3]))

kept = [(c.name, str(ly.get_info(li)), s.text.x * dbu, s.text.y * dbu)
        for c in ly.each_cell() for li in ly.layer_indexes()
        for s in c.shapes(li).each()
        if s.is_text() and s.text.string == NAME]
for c, i, x, y in kept:
    print("kept: %s in cell %s %s at (%.3f, %.3f)" % (NAME, c, i, x, y))

names = {s.text.string for li in ly.layer_indexes()
         for s in top.shapes(li).each() if s.is_text()}
print("distinct top-cell label names (= the pin list): %d" % len(names))
print("   ", ", ".join(sorted(names)))

w = kdb.SaveLayoutOptions()
w.gds2_max_vertex_count = 4000
w.write_context_info = False
ly.write(OUT, w)
print("wrote %s" % OUT)
