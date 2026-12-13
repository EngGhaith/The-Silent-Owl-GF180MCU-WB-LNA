"""Copy the pad labels from Metal2 36/0 onto Metal2_Label 36/10.

sscs-chipathon-2026#73 asked for the DEF pin text on `Metal2` (36/0). That
names the nets but cannot make them pins: in the Magic tech

    layer MET2     allm2 ... labels allm2 noport   calma 36 0
    layer MET2TXT        ... labels allm2 port     calma 36 10

so 36/0 is `noport`. Measured both ways on this layout: analog extraction
gives 5 pins and digital 11, and in neither does a pad name appear unless it
also has a label on a port layer. Every other pin in this design is named on
a `*_label` layer (34/10, 42/10, 46/10, 81/10), so 36/10 is the consistent
place for ours.

Keeping both means the integrator gets exactly the layering he asked for on
36/0, and the pads still become pins from 36/10. The two labels name the same
net, so they merge -- no conflict.

usage: python3 mirror_pad_labels.py <in.gds> <out.gds> <topcell>
"""
import collections
import sys

import klayout.db as kdb

GDS, OUT, TOP = sys.argv[1], sys.argv[2], sys.argv[3]
FROM, TO = (36, 0), (36, 10)

ly = kdb.Layout()
ly.read(GDS)
top = ly.cell(TOP)
if top is None:
    raise SystemExit("no cell %s" % TOP)
dbu = ly.dbu
li_from, li_to = ly.find_layer(*FROM), ly.layer(*TO)

have = {(s.text.string, s.text.x, s.text.y)
        for s in top.shapes(li_to).each() if s.is_text()}
src = [s.text for s in top.shapes(li_from).each() if s.is_text()]
added = collections.Counter()
for t in src:
    if (t.string, t.x, t.y) in have:
        continue
    top.shapes(li_to).insert(t)
    added[t.string] += 1

print("mirrored %d/%d -> %d/%d: %d labels"
      % (FROM[0], FROM[1], TO[0], TO[1], sum(added.values())))
for nm, n in sorted(added.items()):
    print("   %-16s x%d" % (nm, n))

after = collections.Counter()
for s in top.shapes(li_to).each():
    if s.is_text():
        after[s.text.string] += 1
print("texts now on %d/%d: %d over %d names" % (TO[0], TO[1], sum(after.values()), len(after)))
print("   ", ", ".join(sorted(after)))
print("distinct names = the pin list in analog mode: %d" % len(after))

# every mirrored label must sit on metal2, or Magic drops it
m2 = kdb.Region(top.begin_shapes_rec(li_from))
m2.merge()
off = [(s.text.string, s.text.x * dbu, s.text.y * dbu)
       for s in top.shapes(li_to).each() if s.is_text()
       and not m2.interacting(kdb.Region(kdb.Box(s.text.x - 20, s.text.y - 20,
                                                 s.text.x + 20, s.text.y + 20))).count()]
if off:
    for nm, x, y in off:
        print("  LABEL ON NO METAL: %s at (%.3f, %.3f)" % (nm, x, y))
    raise SystemExit("not written")
print("every label on %d/%d sits on metal2" % (TO[0], TO[1]))
print("top cells %d   cells %d   bbox %s" % (len(ly.top_cells()), ly.cells(), top.dbbox()))

w = kdb.SaveLayoutOptions()
w.gds2_max_vertex_count = 4000
w.write_context_info = False
ly.write(OUT, w)
print("wrote %s" % OUT)
