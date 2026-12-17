# LCU_H12 — design rules: stackup and net classes

**Status:** first values recorded. To be confirmed by the fab when the stackup is ordered.

---

## Stackup

Applied to `LCU_H12.kicad_pcb` as a real 6-layer build (Board Setup → Board Stackup):

| Layer | Function | Thickness |
|---|---|---|
| F.Mask | top solder mask | 0.020 mm |
| L1 `F.Cu` | signal | 0.035 mm |
| | dielectric 1 · **prepreg** | **0.200 mm** ← sets the microstrip reference |
| L2 `In1.Cu` | **GND plane** | 0.035 mm |
| | dielectric 2 · core | 0.360 mm |
| L3 `In2.Cu` | power plane | 0.035 mm |
| | dielectric 3 · **prepreg** | 0.240 mm |
| L4 `In3.Cu` | signal | 0.035 mm |
| | dielectric 4 · core | 0.360 mm |
| L5 `In4.Cu` | **GND plane** | 0.035 mm |
| | dielectric 5 · **prepreg** | 0.200 mm |
| L6 `B.Cu` | signal | 0.035 mm |
| B.Mask | bottom solder mask | 0.020 mm |
| **Total** | | **1.610 mm** |

Material FR-4, εr 4.3, tan δ 0.02, **ENIG** finish, 1 oz (35 µm) copper on every layer.

GND zones cover `In1.Cu` and `In4.Cu`, inset 0.5 mm from the board edge. They are **defined but
not filled** — KiCad fills them on *Edit → Fill All Zones* (B), which is what turns them into
copper and clears the GND `unconnected_items` in DRC.

`In2` is the power plane but is still empty: it has to carry `+3V3M`, `+3V3S`, `+5V` and `VBAT`,
so it will be **split** into four pours on the power sheet, not one net.

**Copper weight is settled: 1 oz (35 µm) on every layer.** The training notes' 70 µm (2 oz) applies
to the team's *power* boards, which carry the actuator currents and have their own stackup; the LCU
is a control board and 1 oz is enough for its rails. This is what keeps the LCU poolable at
Eurocircuits (pooling offers 18 or 35 µm inner copper, never 70 µm) — so do not "up" this to 2 oz
without accepting that the board drops out of pooling.

### Dual sourcing: NCAB and Eurocircuits

The stack in the table above is **NCAB's**. The goal is to be able to order the same board from
either NCAB or Eurocircuits, so the two are compared against what Eurocircuits actually publish
(checked 2026-11-15):

| | NCAB (as quoted) | Eurocircuits **pooling** | Eurocircuits **non-pooling** |
|---|---|---|---|
| 6-layer thickness | 1.610 mm | **1.550 mm, fixed** | any (calculator) |
| L1 → In1 prepreg | 0.200 mm | **0.120 mm** in their only impedance buildup | selectable |
| Copper, inner | 35 µm | **18 or 35 µm only** | 35 / 70 µm |
| Copper, outer | 35 µm | 18 or 35 µm | selectable |
| Base material | Tg170 | **Tg150** (FR4 improved) / IS400 | **Isola 370HR, Tg170** |
| Finish | ENIG | ENIG ✓ | ENIG ✓ |
| Lead time / cost | quoted | 5 wd, cheapest | quoted |

Three consequences, in order of importance:

1. **Impedance lives in L1 → In1, and pooling fixes it at 0.120 mm.** Their DEFINED IMPEDANCE
   pool for 6 layers is a *single* predefined buildup with 120 µm outer prepreg, reference on
   In1. At w = g = 0.20 mm that is **99 Ω** instead of 117 Ω. That is inside the ±20 % window in
   the net class table, so it is accepted, not a defect.
2. **Tg170 is a nice-to-have on this project, not a requirement** (confirmed with the team). So
   the Tg150 pooled material is acceptable and does *not* force non-pooling. Had Tg170 been
   mandatory, pooling would have been ruled out on its own, since High-Tg means Isola 370HR,
   which Eurocircuits run non-pooled only.
3. **2 oz (70 µm) inner layers are not poolable** (18/35 µm only). Does not bite: the LCU is a
   *control board* and runs 1 oz on every layer — 2 oz belongs to the team's power boards, which
   have their own stackup and are a separate design. This is the one item that would silently
   push the LCU out of pooling, so treat 1 oz as a requirement, not a default.

**Recommendation — one artwork, whichever fab is free:**

> 6 layers · **1.60 mm nominal** · **L1 → In1 = 0.200 mm** · 35 µm copper · ENIG
> (Tg170 preferred, Tg150 acceptable)

* **NCAB** builds this as quoted (the 1.610 mm stack above): Tg170, 117 Ω.
* **Eurocircuits pooled** builds it natively at 1.550 mm, Tg150, ~99 Ω — no special buildup, no
  engineering request, no extra paperwork, 5 working days.
* **Eurocircuits non-pooled** (Isola 370HR, 0.200 mm outer prepreg) only if a board specifically
  has to match NCAB's stackup exactly. Confirm the outer prepreg with their engineers in writing:
  the Buildup Editor's "special buildup" exposes only *core* thickness and *copper foil*.

Both pooled and NCAB builds are therefore **first-class options**, and the same artwork works on
either with no layout change. The only thing to record per order is which stackup the boards came
on, so that pooled and non-pooled boards are not mixed up later.

Sensitivity of the 0.20/0.20 pair to that prepreg thickness (same model as the next section).
Both vendor builds land inside the 120 Ω ±20 % window, which is why no layout fork is needed:

| L1 → In1 | Zdiff @ w=g=0.20 | verdict |
|---|---|---|
| **0.120 mm** | **99 Ω** | **EC pooling — −17 %, inside ±20 %, accepted** |
| 0.150 mm | 108 Ω | −10 % |
| 0.180 mm | 114 Ω | fine |
| **0.200 mm** | **117 Ω** | **NCAB, as drawn** |
| 0.220 mm | 120 Ω | fine |
| 0.250 mm | 124 Ω | fine |

The pair is already routed at 0.20/0.20, and re-gapping it to split the difference (0.24 mm would
give ~102 Ω pooled and ~120 Ω on NCAB) is not worth re-routing a finished sheet for a bus that
cannot tell the difference at 5 Mbit/s. If a build ever comes back with something outside the
window, the fix is local and single-variable: keep the 0.20 mm gap and narrow the trace
(0.16 mm at a 0.150 mm prepreg), never both at once, and re-check with the vendor's calculator.

Note that the 0.330 mm core suggested in an earlier revision of this page is *not* a stock FR-4
thickness. For a self-specified 1.550 mm build, cores 0.360 → 0.300 and the middle prepreg
0.240 → 0.300 land exactly on target with stock parts.

Finally, the training notes' **70 µm (2 oz) on the power layers** would put the total at 1.680 mm
and rule out pooling entirely — worth questioning that requirement first, since 1 oz planes
already carry several amps on this board's VBAT and 5 V rails.

## Layer assignment — what goes where

The stack is deliberately shaped like this: **two continuous GND planes sandwich the board**, so
both outer layers get a 0.200 mm reference, and the single inner signal layer is reserved for slow
traffic.

```
L1  F.Cu     signal   <- fast + impedance-controlled, 0.200 mm above GND
L2  In1.Cu   GND      <- solid, no routing, no splits
L3  In2.Cu   power    <- split pours, one per rail
L4  In3.Cu   signal   <- slow/general only (0.240 above it is the split power plane!)
L5  In4.Cu   GND      <- solid, no routing, no splits
L6  B.Cu     signal   <- secondary: analog, bulk power, leftover slow routing
```

| Layer | Role | What actually routes there |
|---|---|---|
| **L1** `F.Cu` | high-speed + controlled impedance | 100 Ω Ethernet MDI pairs, 120 Ω CAN pair, RMII (50 MHz), SDMMC 4-bit, both SPI links, buck converter switch loops, MCU fanout, top-side analog front ends |
| **L2** `In1.Cu` | **GND plane** | **nothing** — continuous copper, no cuts, no routing. Reference for everything on L1 |
| **L3** `In2.Cu` | **power plane** | split into `+3V3M` (Master region), `+3V3S` (Slave region), `+5V_LCU`, `VBAT` |
| **L4** `In3.Cu` | **slow signals only** | 16 × `LPU_PWM`, 10 × `LPU_RST`, 10 × `LPU_READY`, 10 × `LPU_FAULT`, 10 × `LPU_SHUNT`, USART2, LEDs, GPIO |
| **L5** `In4.Cu` | **GND plane** | **nothing** — continuous. Reference for L4 and L6 |
| **L6** `B.Cu` | secondary | bulk power distribution to connectors, remaining slow routing, bottom-side parts |

### Why L4 must not carry anything fast

Look at the dielectric thicknesses: L4 sits **0.240 mm below the power plane** (In2) and 0.360 mm
above the GND plane (In4). So its *nearest* reference plane is the **split power plane**, not GND,
and the return current splits roughly 60/40 between the two. A fast signal on L4 that crosses a
boundary between two power pours has nowhere for its return current to go — that is a slot
antenna. So: L4 is for nets whose edges are slow enough not to care (PWM at tens of kHz, status
lines, GPIO), and even then keep each run inside one rail region rather than crossing the split.

If congestion ever forces fast nets onto L4, that is the moment to add two layers, not to accept
the split crossing.

### Per-interface plan

* **Ethernet MDI** (KSZ8041 → magjack) — **L1 only**, over solid L2, no vias, no layer changes,
  pairs length-matched, kept as short as the placement allows. Geometry on this stack is
  **w = 0.22 mm, gap = 0.12 mm → 100 Ω** (0.20/0.10 also gives 101 Ω; 0.30/0.25 gives 100 Ω).
  Do **not** reuse the CAN geometry — same stack, different target.
* **CAN FD** — **L1**, 0.20/0.20 mm → 117 Ω. Already routed that way on the CAN sheet, all on
  `F.Cu` with no signal vias. Keep it that way when the sheet becomes a design block.
* **RMII** — **L1**, over L2, no vias, `REF_CLK`/`RXD0..1`/`TXD0..1`/`TX_EN` length-matched, short.
* **SDMMC 4-bit** — **L1** if the socket is on top, **L6** if it is underneath (both reference a
  GND plane at 0.200 mm). Match `CLK` against `D0..D3` + `CMD`, keep it away from the analog group.
* **SPI control + telemetry** — **L1**, short, point-to-point between the two MCUs. `TEL_CREDIT`
  is a discrete line, no timing constraint.
* **Analog** (8 × airgap `I_LOOP`, 4 × NTC, 10 × shunt) — **L1 over solid L2**, in their own
  region, never over the buck converters' switching loops and never next to the PWM bank. The
  16-bit airgap channels deserve the cleanest reference on the board; that is L2/L1, not L3/L4.
* **PWM / RESET / READY / FAULT / shunts** — **L4**. This is exactly the traffic that layer exists
  for: about 56 nets, all slow.
* **Buck converters (2 × LM5013)** — **L1**, minimal switch-node copper, input cap loop tight,
  GND return vias straight down to L2 within a couple of mm. Keep their radius clear of the
  analog group.
* **Power distribution** — pours on **L3**; thick traces on **L6** for the high-current paths into
  the LPU and Micro-Fit connectors.

### Non-negotiable rules

1. **L2 and L5 stay unbroken.** No routing, no plane cuts, no isolation slots. Everything else on
   this page depends on that.
2. **Every layer change gets a GND via next to it**, so the return current can follow. This matters
   most for RMII, SDMMC and SPI.
3. **No fast net over a split.** On L1/L6 that is automatic (L2/L5 are solid); the only risk is L4.
4. **Stitch L2 to L5** with a via ring at the board edge every 5–10 mm, plus dense stitching at
   every connector entry and around each MCU.
5. **Inner copper stays 0.4 mm off the board edge** (Eurocircuits inner-layer rule); the planes are
   already inset 0.5 mm.
6. If a rail split has to run underneath a fast L1 net, that is fine — L1's reference is L2, not
   L3. Splits only matter for L4.

## Impedance geometry

Edge-coupled **microstrip on L1 over the L2 plane**, εr 4.3, first-pass model
(Hammerstad-Jensen + Wadell coupling; ignores solder mask and copper thickness, so ±10 %).

Target 120 Ω differential (CAN bus impedance):

| Width | Gap | Zdiff |
|---|---|---|
| **0.20 mm** | **0.20 mm** | **117 Ω** ← chosen |
| 0.19 mm | 0.20 mm | 120 Ω |
| 0.20 mm | 0.25 mm | 123 Ω |

εr between 4.2 and 4.5 moves this geometry by only ±4 Ω, so it does not need to be precise.

For reference, the same stack at other targets — solve with KiCad's **PCB Calculator →
Transmission Lines → Differential Microstrip** before ordering, and ask the fab to confirm the
geometry back.

## Net classes

| Class | Nets | Width | Gap | Notes |
|---|---|---|---|---|
| `Default` | everything else | 0.2 mm | — | |
| `CAN_120R` | `CANT_P/N`, `CAN_P/N` (all CAN instances) | **0.20 mm** | **0.20 mm** | paired routing; 117 Ω on this stack |

**The requirement is 120 Ω ±20 % (96–144 Ω), not 120 Ω ±5 %.** That window is deliberate: it is
what lets one artwork be legal on both vendors' stackups — 117 Ω on a 0.200 mm outer prepreg,
~99 Ω on Eurocircuits' pooled 120 µm build. A tighter tolerance would turn a stackup choice into
a layout fork, which is exactly what we are trying to avoid. What the bus actually cares about at
5 Mbit/s is the 124 Ω split termination and short stubs, not a ±10 % impedance error.

**Do not reuse the Ethernet pair geometry.** The stack is specified for 100 Ω differential
because of Ethernet; a 120 Ω CAN pair is a different width/gap. If CAN is ever routed with the
Ethernet rule the bus sees roughly a 20 % mismatch, which is tolerable at 5 Mbit/s but wrong by
construction.

## CAN FD notes (5 Mbit/s)

`TJA1051T/3` is rated *"timing guaranteed for data rates up to 5 Mbit/s in the CAN FD fast
phase"* — 5 Mbit/s is at the limit, so anything higher requires a different transceiver.

Consequences for the CAN sheet at 5 Mbit/s, in order of importance:

1. **Fit the termination jumpers on exactly one module.** Two complete CAN instances each carry
   their own `2 × 62 Ω` split termination; both fitted puts 62 Ω on the bus instead of 124 Ω.
   The `J3`/`J4` headers exist to make this a build-time choice.
2. **Keep the stubs short.** Two modules with two connectors on one bus is a pair of T-junctions.
   Cluster them and keep each stub well under 10 cm.
3. **Split termination capacitor `C3` = 4.7 nF** puts the common-mode corner at about 1 Mbit/s
   (NXP). Acceptable at 5 Mbit/s; consider 1 nF if EMC measurements look poor in the fast phase.
4. **Bus capacitors 47 pF per line are fine.** With the 120 Ω termination the RC is about 3 ns
   against a 200 ns bit at 5 Mbit/s — no need to change them.
5. **Choke stray inductance < 500 nH** (NXP) still applies and remains unverified for the
   DLW43SH510XK2L. Low risk on a wire-wound bifilar part, but it is the one CAN item we could
   not confirm from the manufacturer documentation.

## Fabrication rules — Eurocircuits

`LCU_H12.kicad_dru` encodes the fab capability floor, so DRC checks it on every run whether or
not anyone remembers to open Board Setup. Eurocircuits publish no KiCad rule file (only Altium
and EAGLE), so this was written from their service pages, read 2026-11-15:

* `https://www.eurocircuits.com/services/standard-pool/`
* `https://www.eurocircuits.com/services/defined-impedance-pool/`

The numbers below are the pooling figures; non-pooling is slightly more capable (0.090 mm track
and gap) but nothing on this board uses that.

| Capability | Eurocircuits | This board | |
|---|---|---|---|
| min track width | 0.100 mm | 0.200 mm | ✓ |
| min copper spacing | 0.100 mm | 0.200 mm | ✓ |
| min drill | PTH 0.100 / NPTH 0.200 mm | 0.300 mm | ✓ |
| min outer PTH pad | hole + 0.300 mm | hole + 0.350 mm | ✓ |
| **min inner PTH pad** | **hole + 0.350 mm** | hole + 0.350 mm | ✓ |
| via annular ring | outer 0.150 / inner 0.175 mm | 0.175 mm | ✓ |
| copper to board edge | outer 0.250 / **inner 0.400** mm | 0.500 mm | ✓ |
| hole to hole | 0.250 mm | 0.250 mm | ✓ |
| min silk line width | 0.100 mm | 0.150 mm | ✓ |
| max board size | 500 × 425 mm | 240 × 160 mm | ✓ |
| finishes | ENIG, LF HAL, IM Ag (pooling) | ENIG | ✓ |
| copper weight, inner | pooling 18 or 35 µm | 35 µm | ✓ |

The rules are a **floor, not the design target**: the board works at 0.200 mm track and
clearance by net class, and where a net class is stricter than a rule, the stricter value wins,
so the `.kicad_dru` can never loosen the design. Board Setup was brought in line where it was
*below* the floor — `min_clearance` 0.0 → 0.1, `min_via_annular_width` 0.1 → 0.175,
`min_text_thickness` 0.08 → 0.1.

The one real layout consequence: **vias are 0.65 mm on a 0.30 mm drill, not the usual 0.60**,
because Eurocircuits size inner-layer pads from the finished hole (+0.350 mm) and are stricter
inside than outside (+0.300 mm). All nine vias on the CAN sheet were resized for this.

### KiCad `.kicad_dru` traps

All three of these fail **silently** — no error, no warning, DRC just runs with fewer rules than
you think:

* `(version 1)` is **mandatory**; without it the whole file is ignored.
* **A layer clause takes exactly one layer, or a wildcard.** `(layer "F.Cu" "B.Cu")`,
  `(layer "F&B.Cu")` and doubled clauses like `(layer "F.Cu") (layer "B.Cu")` are all invalid, and
  **one bad layer clause discards every other rule in the file**. Valid: `(layer "F.Cu")`,
  `(layer "*.Cu")`, `(layer "*.SilkS")`. That is why the inner-layer edge rules are written one
  per layer.
* **`annular_width` is evaluated for vias on the outer layers only**, so an inner-layer-scoped
  annular rule matches nothing, ever. Use the stricter inner figure (0.175) globally instead.
* Rules match whatever the condition says, not just copper: a silk rule needs `(layer "*.SilkS")`
  or it also fires on the 0.06 mm `${REFERENCE}` text on `F.Fab`.

**Always prove the file loads.** Because one bad rule silently kills all of them, a clean DRC
report proves nothing. Two-minute test:

1. Copy the board, project and `.kicad_dru` into a scratch directory.
2. Deliberately break something the rules must catch — e.g. shrink all vias to 0.50 mm.
3. `kicad-cli pcb drc` must now report the relevant `EC-xx` rule. If it reports nothing, the file
   is not being parsed.
4. Any single rule firing proves the *whole* file parsed, since one bad rule discards all of them.

## Ordering recipe — one artwork, two vendors

Nothing in the layout is vendor-specific. The only difference between an NCAB board and a pooled
Eurocircuits board is the stackup the fab supplies, and both land inside the impedance window
above. Keep this recipe with the fab files so a later order does not become a redesign.

**What goes with every order** (true regardless of vendor):

> 6 layers · 240.0 × 160.0 mm · 1.6 mm nominal · 1 oz (35 µm) copper · ENIG · green mask,
> white legend · no controlled-impedance requirement (the CAN pair is 120 Ω ±20 % by geometry,
> not by fab control) · min 0.20 mm track and clearance · vias 0.65 mm on 0.30 mm drill

**NCAB — one of two first-class options.** The 1.610 mm stack in this document, Tg170,
L1 → In1 = 0.200 mm, 117 Ω. This is the spec the layout was drawn against.

**Eurocircuits, pooled — equally valid, not just for prototypes.** Order as standard pooling:
1.550 mm, Tg150, 0.120 mm outer prepreg, 5 working days, no special buildup and no engineering
request. Differences against NCAB, all accepted: ~99 Ω on the CAN pair (inside the ±20 % window),
Tg150 instead of Tg170 (nice-to-have only), board 60 µm thinner (mechanically irrelevant).

Because both are acceptable, the cheapest/fastest available sponsor wins on any given order. What
must be recorded per build is simply **which stackup the boards came on** — vendor, thickness,
Tg — so that pooled and non-pooled boards are never mixed up in the same unit or on the same bus
list later.

**Eurocircuits, non-pooled — only if a board must match NCAB's stackup exactly.** Ask their
engineering department for a 1.60 mm build with **0.200 mm outer prepreg** on Isola 370HR (Tg170),
and get it in writing: the configurator's special-buildup mode exposes core thickness and copper
foil, never outer prepreg.

The one thing that must not drift: **vias are 0.65 mm, not 0.60 mm.** Eurocircuits size inner pads
as hole + 0.350 mm, so a 0.60/0.30 via is not manufacturable there. It looks like a rounding
detail and it is not — reverting it silently makes every EC order unbuildable.
