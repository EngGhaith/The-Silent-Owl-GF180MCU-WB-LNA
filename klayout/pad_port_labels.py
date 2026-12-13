"""Make each port name live at its pad, and rename the open-pad stub label.

With the pad metal resistors in place, a port label on the *core* side of the
resistor names the wrong node: the chip connects at the pad. The ten signal
pads carried their original label there -- `rf_in_pad` on 81/10 at
(14.160, 741.545), `vbias_cg` on 42/10 at (62.355, 1098.915), the five
`deemb_*` on 42/10 at x ~ 11.7 -- all past the 10 um neck, while the new pad
labels sit on 36/0 at the die edge.

That also breaks the extraction. `EXTRACT_TYPE=analog` runs magic with
`extract unique notopports`, i.e. "top ports connected by name", so two
labels with the same name on opposite sides of a resistor merge into one net
and short it out. Keeping each name in one place -- at the pad -- is both the
correct model and what lets analog extraction work.

So: for the ten signal pads, drop every label that is not on Metal2 36/0.
`vdd`, `vss` and `open_dummy_lvs` are untouched.

`vdd_open` is also renamed to `vdd_open_lvs`: it is the far side of the
deliberately-open vdd_t_3_open pad, an LVS-only node with no pad of its own,
and the name should say so -- like `open_dummy_lvs`.

usage: python3 pad_port_labels.py <in.gds> <out.gds> <topcell>
"""
import sys

import klayout.db as kdb

GDS, OUT, TOP = sys.argv[1], sys.argv[2], sys.argv[3]
DROP_SUPPLY = "--drop-supply" in sys.argv

PAD_LAYER = (36, 0)
SIGNAL_PADS = {"rf_in_pad", "rf_out_pad", "vbias_cg", "vbias_cs", "vbias_cas",
               "deemb_o", "deemb_s", "deemb_r", "deemb_2r", "deemb_0p5r"}
RENAME = {"vdd_open": "vdd_open_lvs"}
# With --drop-supply the top-cell vdd/vss labels go too, which removes them
# from the pin list. Off by default: they are ordinary net labels, and the
# supply already reaches the pads through the pad resistors, so there is no
# name clash to resolve.
# The supply reaches the block only through its pads, so an abstract `vdd` /
# `vss` pin is fictional: the 24-pin interface is the 22 pads plus the two
# LVS-only nodes. Every distinct label name in the top cell becomes a port, so
# the top-cell vdd/vss labels are dropped to keep them out of the pin list.
# The copies inside lna_core_supply and lna_core_cg__LD4 stay -- child-cell
# labels name nets without creating top-level ports.
DROP_TOP_LEVEL = set()          # --drop-supply adds {"vdd","vss"}

ly = kdb.Layout()
ly.read(GDS)
top = ly.cell(TOP)
if top is None:
    raise SystemExit("no cell %s" % TOP)
dbu = ly.dbu
li_pad = ly.layer(*PAD_LAYER)
if DROP_SUPPLY:
    DROP_TOP_LEVEL = {"vdd", "vss"}

dropped, renamed = [], []
for c in ly.each_cell():
    for li in ly.layer_indexes():
        on_pad_layer = (ly.get_info(li).layer, ly.get_info(li).datatype) == PAD_LAYER
        doomed = []
        for s in c.shapes(li).each():
            if not s.is_text():
                continue
            name = s.text.string
            if name in SIGNAL_PADS and not on_pad_layer:
                doomed.append((s, name, str(ly.get_info(li))))
            elif name in DROP_TOP_LEVEL and c.name == TOP:
                doomed.append((s, name, str(ly.get_info(li))))
            elif name in RENAME:
                t = s.text
                t.string = RENAME[name]
                s.text = t
                renamed.append((name, RENAME[name], c.name))
        for s, name, info in doomed:
            dropped.append((name, info, c.name,
                            s.text.x * dbu, s.text.y * dbu))
            c.shapes(li).erase(s)

import collections as _c
_sum = _c.Counter((n, i) for n, i, _, _, _ in dropped)
for (name, info), n in sorted(_sum.items()):
    print("  dropped %-14s %-7s x%d" % (name, info, n))
print("labels dropped: %d" % len(dropped))
for old, new, cell in renamed:
    print("  renamed %s -> %s in %s" % (old, new, cell))

# what remains, per name
left = {}
for c in ly.each_cell():
    for li in ly.layer_indexes():
        for s in c.shapes(li).each():
            if s.is_text():
                left.setdefault(s.text.string, []).append(str(ly.get_info(li)))
bad = []
for name in sorted(SIGNAL_PADS):
    got = left.get(name, [])
    layers = sorted(set(got))
    print("  %-12s %d label(s) on %s" % (name, len(got), ",".join(layers) or "nothing"))
    if not got:
        bad.append("%s lost every label" % name)
    if any(l != "%d/%d" % PAD_LAYER for l in layers):
        bad.append("%s still has a label off %d/%d" % (name, PAD_LAYER[0], PAD_LAYER[1]))
if "vdd_open" in left:
    bad.append("vdd_open still present")
print("  vdd_open_lvs: %d label(s)" % len(left.get("vdd_open_lvs", [])))
names = set()
for c in ly.each_cell():
    if c.name != TOP:
        continue
    for li in ly.layer_indexes():
        for sh in c.shapes(li).each():
            if sh.is_text():
                names.add(sh.text.string)
print("  distinct top-cell label names (= the pin list): %d" % len(names))
print("   ", ", ".join(sorted(names)))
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
