# The-Silent-Owl-GF180MCU-WB-LNA
The Silent Owl is an open-source LNA designed in GF180MCU for Chipathon 2026

Branch: `main` — the Chipathon 2026 submission.


# Sign-off files

| | path | notes |
|---|---|---|
| **Sign-off GDS** | [`klayout/lna_core_parts.gds`](klayout/lna_core_parts.gds) | top cell `lna_core_parts`, 1110 × 1110 µm. **This is the file to hand to integration**, and the one [`lvs_config.json`](lvs_config.json) points at. Shipped **unfilled**: per Chipathon issue #202 projects ship without dummy fill and the top level adds it, so this file carries `IND_MK` (151/5) and `OTP_MK` (173/5) fill keep-out markers instead. |
| **Sign-off schematic (LVS top)** | [`xschem/lna_core_parts.sch`](xschem/lna_core_parts.sch) | top cell `lna_core_parts`; hierarchy: `lna_core_input_match`, `lna_core_cg`, `lna_core_cs`, `lna_core_output_match` |
| Pad resistor models | [`xschem/pad_res.lib`](xschem/pad_res.lib) | one subcircuit per pad type, pulled in by `.lib ... lvsrm`; the 44 pad metal resistors that break each pad away from the core net |
| LVS reference netlist | [`xschem/lna_core_parts_lvs.spice`](xschem/lna_core_parts_lvs.spice) | generated from the schematic above by `lvs/make_lvs_netlist.py` (called by `lvs/run_lvs.sh`); regenerate it after any schematic change |
| LVS configuration | [`lvs_config.json`](lvs_config.json) | `TOP_SOURCE`/`TOP_LAYOUT` = `lna_core_parts`, `LAYOUT_FILE` = the sign-off GDS above, `LVS_SPICE_FILES` = the netlist above, `EXTRACT_TYPE` left at the default |
| ~~GDS (filled)~~ | ~~`klayout/lna_core_parts_filled.gds`~~ | **Stale — do not use.** Last rebuilt 2026-12-02 (`9ba2c77`), before the PG flatten, the supply merge, the #73 layer moves and the pad resistors. It still has 5709 cells, the on-air `1002/0` pin text, no `PR_bndry`/`Metal2_Label` remap and none of the pad resistors. Kept only for reference. |

Verification status of the sign-off GDS (see [`lvs/README.md`](lvs/README.md) for how to reproduce):

| check | result |
|---|---|
| KLayout DRC | 0 violations over 757 rules, empty report. Run with the `density` and `dummy_comp` decks excluded, since this block ships unfilled — see the note below. |
| Magic DRC | 0 violations |
| LVS | match uniquely — 50 devices / 38 nets / 21 pins, in both magic extraction modes |

Reproduced on a fresh clone of `main`, full extraction; `lna_core_parts_lvs.spice` regenerates
byte-identical from the schematic.

With the `density` and `dummy_comp` decks included, KLayout DRC reports exactly the fill rules the
chip-level fill exists to satisfy — `DCF.1a` ×11, `DCF.1b` and `PL.8` (dummy COMP and dummy poly2
density) — and nothing else: no spacing, enclosure, antenna or connectivity rule fires. That count is
unchanged from before the pad resistors were added.

**`EXTRACT_TYPE` is left at the default.** Each pad's fingers are strapped together by a single
metal2 polygon, so a pad is one net whichever way magic is run; LVS passes both with
`EXTRACT_TYPE` = `analog` (`extract unique notopports`) and with it empty (`extract unique`),
giving the same 21-pin interface and no `_uq<N>` names. Chip-level integration does not override
the extract type, so nothing here depends on it.

The 21 pins are exactly the 21 pads. `open_dummy_lvs` — the open far end of the `deemb_o` feed
resistor — was a pin only because it carried a label in the top cell; that label is gone and the
schematic marks the node with a `no_connect` symbol. `vdd_t_3_open`, the deliberately unconnected
second supply pad, was removed entirely — pad metal, metal resistor and labels — together with its
LVS-only companion node `vdd_open_lvs`, so **a DEF regenerated from `info.yaml` will have 21 pads
where the current `A38_A.def` has 22**.

Both GDS files are written **without KLayout PCell/library context information** (`Store PCell and library
context information` off, i.e. `SaveLayoutOptions.write_context_info = False`). Every cell is a static cell,
so reopening the file with the PDK libraries loaded can no longer regenerate the pcells and silently revert
the hand-applied layout fixes listed in `lvs/README.md`. The consequence is that those cells have no pcell
parameter dialog any more — edit a pre-freeze copy if a pcell parameter has to change.


# Papers about LNA

| Title | Technology | Architecture | Gain | NF | BW | IIP3 | Power | Supply | Area | Reference | Notes | S11 | S22 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|
| An Ultra-Wide-Band 0.4–10-GHz LNA in 0.18 µm CMOS | 180 nm CMOS | 3 stages: CG with degeneration + cascoded CS + buffer | 12.4 dB | 4.4–6.5 dB | 0.4–10 GHz | −6.0 dBm | 12.00 mW | 1.8 V | 0.42 mm² | [IEEE](https://ieeexplore.ieee.org/document/4132952) | Inductive degeneration cancels the parasitics in M1. The input impedance is approximately 1/gm and becomes less dependent on parasitics, supporting wideband input matching. | S11 > −10 dB from 0–2 GHz; S11 < −10 dB above 2 GHz. | S22 < −10 dB over the full band. |
| A 180 nm CMOS dual-mode LNA with current reuse and double-resonance load for 2.4 GHz and 3.1–10.6 GHz wireless communication | 180 nm CMOS | Single-stage inductively degenerated CS | 17.9 dB | 3.8 dB | 2.4 GHz narrowband | −18.3 dBm | 25.41 mW | 1.8 V | 0.71 mm² | [ResearchGate](https://www.researchgate.net/publication/390026477_A_180_nm_CMOS_dual-mode_LNA_with_current_reuse_and_double-resonance_load_for_24_GHz_and_31-106_GHz_wireless_communication) | The narrowband LNA employs a single-stage inductively degenerated CS configuration with current reuse. | S11: −16.8 to −15.8 dB. | S22: −15.9 to −14.9 dB. |
| A 180 nm CMOS dual-mode LNA with current reuse and double-resonance load for 2.4 GHz and 3.1–10.6 GHz wireless communication | 180 nm CMOS | Two-stage architecture: CG + CS | 17.5 dB | 5.9 dB | 3.1–10.6 GHz UWB | −14.9 dBm | 14.79 mW | 1.8 V | 0.71 mm² | [ResearchGate](https://www.researchgate.net/publication/390026477_A_180_nm_CMOS_dual-mode_LNA_with_current_reuse_and_double-resonance_load_for_24_GHz_and_31-106_GHz_wireless_communication) | The UWB LNA uses a two-stage architecture with a double-resonance load network and resistive shunt feedback to ensure wide bandwidth and flat gain. | S11: −19 to −14 dB. | S22: −14 to −11 dB. |
| An Ultra-Wideband Resistive-Feedback LNA with Noise Cancellation in 0.18 µm Digital CMOS | 180 nm CMOS | 1st stage resistive-feedback LNA + 2nd stage M3 source follower + M4 CS | 12.5 dB | 3.5–4.2 dB | 0.7–6.5 GHz | −5.0 dBm @ 5 GHz | 11.10 mW | 1.8 V | 0.78 mm × 0.68 mm = 0.53 mm² | [IEEE](https://ieeexplore.ieee.org/document/4446295?arnumber=4446295) | M4 is connected to M1 for noise cancellation. | S11 < −11 dB. | S22 mostly < −10 dB, but degrades near the band edges. |
| Design and analysis of a UWB LNA in the 0.18 µm CMOS process | 180 nm CMOS | CG + cascoded CS + buffer | 12.4–14.5 dB | 4.2–5.4 dB | 3.1–10.6 GHz | −7.2 dBm @ 6 GHz | 9.00 mW | 1.8 V | 0.88 mm² | [IEEE](https://ieeexplore.ieee.org/document/1606978) | A 2nd-order Chebyshev filter is chosen for input matching. LG2 and Cg couple the output of the first stage to the second stage. | S11 < −9.4 dB. | S22 < −12 dB. |
| An Inductor-less LNA for high gain and low noise figure dedicated for future wireless application | 180 nm CMOS | CG + CS | 18.1 dB | 1.01 dB | 3.0–13.0 GHz | −9.3 dBm | 3.5 mW | 1.8 V | — | [IEEE](https://ieeexplore.ieee.org/document/10931979/) | CS and CG stages are used with noise cancellation. | S11 < −15 dB. | S22 < −5 dB overall; S22 < −10 dB from 4.5–12.5 GHz. |

# Papers about ESD

| Title | Reference | Notes |
|---|---|---|
| Design and theoretical comparison of input ESD devices in 180 nm CMOS with focus on low capacitance | [ResearchGate](https://www.researchgate.net/publication/322363855_Design_and_theoretical_comparison_of_input_ESD_devices_in_180_nm_CMOS_with_focus_on_low_capacitance) |
| Design of an ESD Protected Ultra-Wideband LNA in Nanoscale CMOS for Full Band Mobile TV Tuners | [IEEE](https://ieeexplore.ieee.org/document/4783014) |
| ESD Protection circuits for advanced CMOS Technologies | [IEEE](https://ieeexplore.ieee.org/document/11408826) |
| Low Capacitance SCR with Waffle Layout Structure for On-Chip ESD Protection in RFICs | [IEEE](https://ieeexplore.ieee.org/document/4266539) |
