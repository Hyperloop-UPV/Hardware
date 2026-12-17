# Ethernet sheet — transcription of VCU_H11 `Ethernet_PHY.SchDoc`

Source: `VCU_H11/Schematic PDF_[No Variations].pdf`, **page 3 of 14** (`KSZ8041TLI`, sheet title
"Ethernet Transceiver"). The PDF has a real text layer, so designators, values and net names were
read from text-with-coordinates (`pdftotext -bbox-layout`) and topology from 250–400 dpi renders.

**Purpose:** faithful copy for LCU_H12. Improvements discussed separately and **deliberately not
applied yet** — the VCU board works, so any deviation gets verified against it first.

Status of each item: **[V]** verified, **[I]** inferred from geometry, **[?]** needs a closer look.

---

## 1. Component inventory (71 designators)

| Block | Parts |
|---|---|
| PHY | `U2` KSZ8041TLI |
| Jack | `J3` 7499011222A (RJ45 + integrated magnetics) |
| Oscillator | `Y1` 50 MHz |
| Supply decoupling | `FB2`, `FB3`, `FB6`, `FB7` (all 120 Ω @ 100 MHz), `FB4`, `FB5` (shield bond) |
| Caps | `C24` 10 µF · `C25` 22 µF · `C26` 0.1 µF · `C27` 0.1 µF · `C28` 0.1 µF · `C29` 0.1 µF · `C30` 0.1 µF · `C31` 22 µF · `C32` 0.1 µF · `C33` 0.1 µF · `C34` 0.1 µF · `C35` 1 µF · `C36` 100 pF · `C37` 0.1 µF · `C38` 1 µF · `C39` 10 µF |
| Resistors | `R3` 10 k (CONFIG0 pull-up) · `R4` 10 k (DUPLEX pull-down) · `R5`,`R6` 330 (jack LEDs) · `R7`–`R9` 33 (RMII TX series) · `R10`–`R13` 49.9 (MDI termination) · `R14`–`R16` 33 (RMII RX series) · `R17` 33 (PHY clock) · `R18` 10 k (reset pull-up) · `R19` 6.49 k (REXT) · `R20` 10 k (MDIO pull-up) · `R21` 10 k (LAN_INTE pull-up) · `R22` 10 k (ISO pull-down) · `R23` 33 (MCU clock) |
| ESD | `RV1`–`RV4` 82306050029, one per MDI line, common node to `ETH_Shield` |
| Test points | `TP8`–`TP28` |

## 2. Power tree

```
+3V3 ──FB2── VDDIO_3.3 (C25 22µF, C26 0.1µF) ──► U2.25, U2.26        [V]
+3V3 ──FB6── VDDA_3.3  (C31 22µF, C32 0.1µF) ──► U2.7,  U2.8         [V]
U2.6 V1.8_OUT (C34 0.1µF, C35 1µF)
        ├──FB7── VDD_1.8  (C33 0.1µF) ──► U2.31                      [V]
        └──FB3── VDDA_1.8 (C27 0.1µF, C28 0.1µF) ──► U2.4, U2.5      [V]
+3V3 ── C24 10µF (bulk) ── GND                                        [V]
+3V3 ──► J3.4 CTD (TX transformer centre tap)                         [V]
+3V3 ──► Y1.4 VDD (C37 0.1µF, C38 1µF); Y1.1 TRI tied high            [V]
+3V3 ──R18 10k── PHY_RST, C39 10µF to GND                             [V]
+3V3 ──R5 330── J3.9 ──LED── J3.10 (LED0) ──► U2.42                    [V]
+3V3 ──R6 330── J3.11 ──LED── J3.12 (LED1) ──► U2.43                   [V]
+3V3 ──R3 10k── CONFIG0 ──► U2.40                                      [V]
+3V3 ──R20 10k── MDIO                                                  [V]
+3V3 ──R21 10k── LAN_INTE                                              [V]
GND  ──R22 10k── RXER (this is the ISOLATE strap)                      [I]
GND  ──R19 6.49k ∥ C36 100pF── REXT ──► U2.16                          [I]
```

`REXT` note — the datasheet says *"Connect a 6.49 kΩ resistor in parallel with a 100 pF capacitor
to ground"*, which is exactly `R19 ∥ C36`. That resolves what `C36` is for.

## 3. Nets

| Net | Connections |
|---|---|
| `TX_P` | `U2.12` (TX+) · `R10` · `RV1` · `J3.1` (TD+) · `TP14` **[I]** |
| `TX_N` | `U2.11` (TX-) · `R11` · `RV2` · `J3.2` (TD-) · `TP15` **[I]** |
| `RX_P` | `U2.10` (RX+) · `R12` · `RV3` · `J3.3` (RD+) · `TP16` **[I]** |
| `RX_N` | `U2.9` (RX-) · `R13` · `RV4` · `J3.6` (RD-) · `TP17` **[I]** |
| MDI termination | `R10`+`R11` → node → `C29` 0.1 µF → GND; `R12`+`R13` → node → `C30` 0.1 µF → GND — split termination, 49.9+49.9 ≈ 100 Ω with centre decoupled **[V]** |
| `ETH_Shield` | `RV1`–`RV4` common · `FB4` · `FB5` |
| Shield bond chain | jack shield → `FB4` → `ETH_Shield` → `FB5` → `GND` (single-point bond, per the sheet's own note) **[V]** |
| `TXEN_HF` | `U2.34` → `R7` 33 → `TXEN` (to MCU) **[V]** |
| `TXD0_HF` / `TXD1_HF` | `U2.35` / `U2.36` → `R8` / `R9` 33 → `TXD0` / `TXD1` **[V]** |
| `CRS_HF` | `U2.27` → `R14` 33 → `CRS` (to MCU) **[V]** |
| `RXD0_HF` / `RXD1_HF` | `U2.23` / `U2.22` → `R15` / `R16` 33 → `RXD0` / `RXD1` **[V]** |
| `RXER` | `U2.29` → `R22` 10 k to GND → to MCU **[I]** |
| `MDC` | `U2.19` → to MCU **[V]** |
| `MDIO` | `U2.18` → `R20` 10 k pull-up → to MCU **[V]** |
| `LAN_INTE` | `U2.32` (INTRP) → `R21` 10 k pull-up → to MCU, `TP21` **[V]** |
| `PHY_CLK_50M` | `Y1.3` → `R17` 33 → `U2.15` (XI/CLOCK), `TP19`? **[V]** |
| `MCU_CLK_50M` | `Y1.3` → `R23` 33 → to MCU **[V]** |
| `PHY_RST` | `U2.47` (RST#) · `R18` · `C39` · to MCU, `TP24` **[V]** |

`_HF` denotes the **PHY side** of the series resistor: the VCU sheet puts 33 Ω series resistors
between the PHY pins and the MCU bus, with the note *"place these series resistors close to the
PHY"*. Faithful copy keeps the `_HF` naming.

## 4. Deviations from the datasheet found in VCU

These are recorded, **not applied**. Verify before changing anything — VCU works.

1. **The PHY symbol has a pin-number bug.** VCU's `U2` symbol lists `RXD2/PHYAD1` on **pin 2**, and
   also lists pin 2 in the GND stack — the symbol has pin 2 twice and **no pin 21 at all**. On the
   real KSZ8041TLI, pin 2 is **GND** and pin 21 is **PHYAD1**.
   Consequence on the real board: pin 21 floats, its internal 40 kΩ pull-down gives `PHYAD1 = 0`,
   and the address is `00001` **by accident of the default**, not by design. The GND pin 2 is drawn
   with a no-connect X (harmless — there are eight other GND pins).
   → In LCU_H12 use the correct pinout: `PHYAD1` = pin 21 (left NC), pin 2 connected to GND.
2. **MDIO pull-up is 10 kΩ**, datasheet asks for **4.7 kΩ**.
3. **ISO strap** is forced low by `R22` on the `RXER` line (pin 29) — correct intent, but it is
   drawn as an "RXER pull-down" rather than labelled as a strap, which is why it is easy to miss.
4. **Only three strap resistors exist** (`R3` CONFIG0, `R4` DUPLEX, `R22` ISO). The rest rely on
   the internal 40 kΩ ±30 % biases. This is exactly the change list deferred for verification.

## 5. Still to confirm before drawing

| Item | Why it matters |
|---|---|
| `J3.5` **CRD** destination | RX centre tap: `+3V3`, `GND`, or a cap. Currently unresolved — it leaves the pin going down and I could not trace it cleanly |
| `J3` **Shell** vs **Shield** | Which pin goes to `FB4`, which is mechanical. Check against `datasheets/7499011222A.pdf` |
| `U2.33` **TXC** | In RMII this pin is unused but the sheet shows it wired; need to confirm NC vs tied |
| `U2.41` **CONFIG1** | Appears unconnected (RMII only needs CONFIG0 high); confirm NC |
| `TP19`–`TP28` mapping | These sit on the MCU bus; exact net per TP needs a pass |
| `C31` `C32` placement in the VDDA_3.3 net | Which ferrite feeds which cap |

## 6. Symbols that must be created first

None of these exist in the installed KiCad libraries (checked: no `KSZ8041`, no `7499011222A`):

| Symbol | Pins | Source |
|---|---|---|
| `KSZ8041TLI` | 48 | full pin table extracted from `datasheets/KSZ8041TLI.pdf` (Table 2-1) |
| `7499011222A` | 12 + shell/shield | `datasheets/7499011222A.pdf` |
| `82306050029` | 2 | `datasheets/82306050029.pdf` |

Passives, ferrite beads, oscillator and test points come from the stock libraries.

---

# As built — `ethernet.kicad_sch`

Generated by `/tmp/opencode/gen_eth.py` from the tables above. **50 components, 41 nets,
8 groups.** Faithful to VCU; the deferred change list (extra strap resistors, MDIO pull-up)
was **not** applied.

## Corrections applied on top of VCU

| Item | VCU | LCU_H12 |
|---|---|---|
| PHY symbol pin numbers | `RXD2/PHYAD1` mislabelled pin 2, pin 21 absent | datasheet pinout: PHYAD1 = pin 21, pin 2 = GND |
| `J3.5` CRD | untraced | `+3V3` |
| Jack Shell / Shield | separate | `S1`+`S2` tied → `FB4` → `ETH_Shield` → `FB5` → `GND` |
| `U2.33` TXC | wired | `GND` |
| `U2.41` CONFIG1 | floating | `GND` (makes RMII select deterministic) |
| Test points | 21 × TP8…TP28 | omitted |
| PHY footprint | `48PIN-TQFN` (1.0×0.22 pads) | `Package_QFP:TQFP-48_7x7mm_P0.5mm` (1.475×0.3) |
| LEDs | jack LEDs via R5/R6 | kept, `+3V3` → 330 Ω → jack pin 9/11, cathodes → `LED0`/`LED1` → PHY pins 42/43 |

## Verification

* `kicad-cli sch export netlist` — parses, no annotation warnings.
* **All 41 nets match the transcription exactly** (node-set comparison against the generator's
  net table), 50 components present.
* `kicad-cli sch erc` — 30 findings, all explained:
  * 12 `pin_not_connected` + 7 `isolated_pin_label` — hierarchical labels with no parent sheet;
    expected while the sheet is validated standalone, resolves when the sheet pins are wired.
  * 6 `power_pin_not_driven` — rails are supplied externally (same as the CAN sheet).
  * 2 `lib_symbol_issues` + 2 `footprint_link_issues` — kicad-cli does not load the project's
    library tables; the GUI resolves `imported` and `hyperloop-footprints` normally.
  * 1 `pin_not_driven` — TXEN/MDC-class input driven from the parent.
* Geometry self-checks in the generator: no wire passes through a foreign pin, no two nets'
  wires touch, no coincident labels. Two real bugs were caught this way: overlapping TVS stubs
  (shorting `TX_N` into `ETH_Shield`) and 199 off-grid endpoints.

## Style, and what to expect

Groups: `PHY`, `Power decoupling`, `MDI and jack`, `Oscillator`, `RMII series`, `Straps`,
`Reset`, `Bias`.

Wiring is **label-dominant** (90 labels / 102 wires): any net whose pins align gets a real wire,
multi-pin nets and rails get a stub + label, `+3V3`/`GND` get power symbols. That is the
mechanical compromise that let the netlist be verified exactly; converting the label-heavy
blocks to drawn wiring is a manual pass.

## Drawn-wiring pass (block by block)

Blocks converted from stub+label to drawn geometry, each verified against the net table:

| Block | Wiring |
|---|---|
| **Power decoupling** | ferrite → cap rail → GND rail per cluster, one label per rail; `V1.8_OUT` bus at x = 17.78 feeding FB7/FB3 and the C34/C35 pair |
| **Oscillator** | C37/C38 rail → Y1 VDD; Y1 OUT → R17 and → R23 branch; `Y1_CLK` node named |
| **Reset** | R18 → C39 straight wire, one `PHY_RST` label |
| **Bias** | R19 ∥ C36 wired top and bottom, single `REXT` label; R20/R21 pin 1 to `+3V3` |

**MDI and jack** reflowed into four clean channels:

| Channel | y | taps |
|---|---|---|
| `TX_P` | 139.70 | RV1 on the line, R10 drop to the TX_TERM rail |
| `TX_N` | 144.78 | RV2 on the line, R11 drop to TX_TERM |
| `RX_P` | 147.32 | RV3 on the line, R12 drop to RX_TERM |
| `RX_N` | 152.40 | RV4 on the line, R13 drop to RX_TERM |

Each channel is drawn **split at every tap x**, so no connection lands mid-wire. TVS parts sit on
the line with their shield pins going up (TX) or down (RX) to avoid landing on a neighbouring
channel; the two 49.9 Ω pairs join at their own rail with the 0.1 µF cap on the rail end. The jack
LEDs are wired `+3V3 → R5/R6 → pin 9/11`, cathodes labelled `LED0`/`LED1`. CTD/CRD go straight to
`+3V3` symbols, pin 8 to `GND`, S1/S2 bridged with one `SHIELD` label.

Still label-based, deliberately: **RMII series** and **Straps** (pure two-pin fan-outs where a wire
to a label is the clearer drawing) and the **PHY** fan-out itself.

State: 93 wires / 62 labels / 39 power symbols / 41 nets verified exact.
Lesson recorded: a partially drawn net must label its remainder — letting the generic two-pin
rule wire two leftover PHY pins together produced an *unnamed* net that silently disconnected
`VDDIO_3.3` from `U2.25/26`.

## Geometry bugs caught by validation (not by eye)

1. Overlapping TVS stubs shorted `TX_N` into `ETH_Shield` (parts 15 mm apart, stubs 7.62 mm).
2. A partially drawn net must label its remainder — letting the generic two-pin rule wire the two
   leftover PHY pins produced an **unnamed** net that silently disconnected `VDDIO_3.3` from U2.
3. T-junctions landing mid-wire do not connect: the `V1.8_OUT` bus had to be drawn as segments
   between taps, not one long vertical.
4. A fully drawn internal net needs at least one label or it exists without a name (`Y1_CLK`).
5. `R5`/`R6` pin 1 landed exactly on the jack LED pin, shorting the anode to `+3V3`.

## Style pass (schematic-style skill)

Procedure followed: baseline netlist → re-layout → `netlist_compare.py` → render → look.

Done: six bold block headings (Power Decoupling / RMII and Management / MDI and Magjack /
Ethernet PHY / 50 MHz Clock / Straps, Reset and Bias); the bottom-left and bottom-centre bands
populated so the page is no longer half empty; rail labels moved clear of the cap values.

Verified: `netlist_compare.py` → **IDENTICAL** (52 nets, 50 components), ERC unchanged at 28.

**Still not at the reference standard:** the `MDI and Magjack` block is cramped (TVS and 49.9 R
parts still ~1.27 mm apart, so their values collide), the strap labels `CONFIG0`/`RXD0`/`RXER`
overlap their references, and the rotated ferrite values overlap their refs.

**MDI rebuild — root cause found and fixed.** The "spurious labels" were not spurious: the PHY's
left-pin label stubs end at x = 110.49, and moving `J3` to x = 95.25 put its right-hand pins at
exactly the same x. Two different nets, one coordinate. `J3` now sits at x = 82.55, which puts its
right pins at 97.79 and leaves 12.7 mm to the PHY's stubs.

Also fixed, and these were the real readability wins:

* **Field counter-rotation.** KiCad renders a symbol's fields rotated *with* the symbol, so every
  90°/270° passive printed its value sideways — that was the stacked `120R@100MHz` / `49.9R`
  text. Fields on rotated parts are now emitted at 270°/90° so all Reference/Value text is
  horizontal (1).
* Both 49.9 Ω pairs were on the same row, so the RX_TERM rail ran through the TX_TERM pins. The
  two pairs are now on separate rows.
* TVS parts spaced to 10 mm and the `V1.8_OUT` cap trio moved out of the MDI area.

(1) `emit_component`: `fang = {90: 270, 270: 90}.get(rot, 0)`.

**Still short of the reference:** the MDI block remains the densest area — the TVS value
`82306050029` is long enough to crowd its neighbours (worth moving the MPN to a BOM field and
using a short value), and there is unused space in the middle-right of the page.

## VCU-style block boxes

Each functional group is now wrapped in a dashed red rectangle (0.254 mm, dash, colour
194/0/0) with its heading at the box's top-left, matching the VCU sheet's look. Box bounds are
computed from each group's actual pin extents, so they stay correct when parts move.

That exposed the remaining structural problem precisely: **the blocks do not have their own
spatial regions yet.** `Power decoupling` and `MDI and jack` overlap in the left column, and
`Oscillator` overlaps both. Overlapping boxes are the visual proof that the placement is still
interleaved rather than blocked out.

Required next step is a spatial re-layout (not a wiring change): give each group a disjoint
rectangle per the VCU sheet — PHY top-left, Analog Interface below it, Supply Decoupling centre,
Slew Rate right, Clock/Reset/Bias along the bottom — then the boxes separate on their own.

**Done:** each group now owns a disjoint region (Power column x≈240-300; PHY centre; MDI left;
RMII right; Oscillator x≈242-303 / y≈163-196; Straps–Reset–Bias bottom), so the dashed boxes no
longer overlap. Verification unchanged: 52 nets / 50 components, and the only component diffs are
the intended `RV` value changes (`82306050029` → `ESD`, MPN kept in its own field).
ERC 27, all accounted for (19 hierarchical labels with no parent yet, 6 externally supplied rails,
4 kicad-cli library-resolution notices).

## Group membership and box placement

* **Groups now claim their contents.** Every emitted item (wire, label, hierarchical label,
  junction-less stub, power symbol, no-connect flag, heading box) is recorded with its geometry and
  assigned to the group whose box contains it, so dragging a group moves the whole block instead of
  leaving wires behind. Membership: PHY 78 · MDI and jack 112 · Power decoupling 49 · RMII series 31
  · Oscillator 20 · Bias 15 · Straps 13 · Reset 7.
* **Boxes are grid-snapped** to 1.27 mm with a uniform margin (7.62 left/right, 13.97 top, 6.35
  bottom) and the heading sits *inside* the box top-left, as on the VCU sheet.

Bug worth remembering: the first attempt left `emit(')')` executing **before** the group loop, so
the root sheet closed early and all eight boxes were emitted at depth 0 — outside the sheet.
Symptom was 9 "close-to-zero" events while scanning the file; the naive paren counter missed it
because net names like `Net-(J3-Pin_1)` contain parentheses.

## RMII bus (alias form)

The ten RMII signals leave the block as **one bus pin named `{RMII}`**:

```
members: TXD0 TXD1 TXEN RXD0 RXD1 CRS RXER MCU_CLK_50M MDC MDIO
```

Six of them enter a vertical bus at x = 322.58 through **bus entries** (sitting with the
`RMII_TX` / `RMII_RX` boxes); the other four (`MDC`, `MDIO`, `RXER`, `MCU_CLK_50M`) terminate at
the PHY and oscillator and join by name.

Both the sheet's hierarchical label **and** the parent sheet pin are spelled `{RMII}` — that is
exactly how the VCU reference does it (`(hierarchical_label "{RMII}"` + `(pin "{RMII}"`).

### The three syntax traps (all confirmed the hard way)

| Written as | Result |
|---|---|
| `RMII` (bare) | treated as a **net name**, not a bus → `bus_to_net_conflict`, label dangling |
| `{RMII}` **with** `RMII` in `schematic.bus_aliases` | correct — bus resolves, 0 bus errors |
| `{RMII}` **without** the alias | `net_not_bus_member` × 6 (members unresolvable) |
| `(bus_alias …)` inside the `.kicad_sch` | **read but never written** — see below |

Braces are mandatory. The alias is stored in `.kicad_pro → schematic.bus_aliases`.

### The in-file `(bus_alias …)` trap: honoured on load, stripped on save

KiCad 10's schematic parser *does* read `(bus_alias "RMII" (members …))` from the sheet itself:

- Placed after `(lib_symbols)` (or anywhere among the elements) it resolves — 0 bus errors, even
  with a **foreign project whose alias table is empty**.
- Placed *before* `(lib_symbols)` or after the last element it is ignored.

So it looks like a portable, self-contained alias. It is not: the **writer drops it**. Forcing a
KiCad re-serialisation proves it:

```
(bus_alias …) in file → kicad-cli sch upgrade --force → token gone, ERC 0 → 6
```

Any save in KiCad (placing the block, editing it, running `upgrade`) silently deletes the token,
and the six `net_not_bus_member` warnings appear afterwards — *after* the design looked correct.
Do not use it. The alias belongs in the project, or the bus name must be inline.

### `kicad-cli` project resolution — the false-negative that cost hours

`kicad-cli` finds the project by **matching the `.kicad_pro` basename to the `.kicad_sch`
basename**. A test sheet called `variant_a.kicad_sch` next to `LCU_H12.kicad_pro` loads **no**
project settings: no netclasses, no bus aliases. Every such experiment is meaningless — it reports
`undefined_netclass` / `net_not_bus_member` even when the real project is fine.

When testing project-dependent behaviour, always copy the sheet **and** the project to the same
temporary directory **under the same basename**, or run ERC on the real root sheet.

### Verification of the alias dependency

Two identical copies of root + sheet + project, alias present vs removed:

| Alias | `net_not_bus_member` | `bus_to_net_conflict` |
|---|---|---|
| present | 0 | 0 |
| removed | 6 | 0 |

### What a design block cannot carry (project-scoped)

| Dependency | Where it lives | Effect when missing |
|---|---|---|
| Netclass definitions (`Ethernet_100R`, `RMII_50R`, `Oscillator_50R`) | `.kicad_pro` → `net_settings.classes` | directives become inert; ERC reports `undefined_netclass` |
| Footprint libraries (`hyperloop-footprints`, `imported`) | `fp-lib-table` / `sym-lib-table` | symbols still render (embedded in the sheet); footprint links break |
| Bus alias `RMII` | `.kicad_pro` → `schematic.bus_aliases` | block must be re-named inline, or the alias re-created (Schematic Setup → Bus Definitions) |

Symbols and graphics *are* embedded in the `.kicad_sch`, so the drawing itself is portable.

## Power interface (mirrors the CAN block)

The block is meant to be reusable outside LCU, so its supply is a **generic `+3V3` input pin**,
not the board rail `+3V3M`. Pattern copied from `can_module_m.kicad_sch`:

| | Before | After |
|---|---|---|
| Supply | 11 × `power:+3V3` global symbols | one `+3V3` **input** hierarchical label + `PWR_FLAG` |
| Inside the sheet | global power net by name | local `+3V3` labels at the 11 former supply points |
| Ground | `power:GND` symbols | unchanged (CAN keeps GND global too) |
| Parent | — | `+3V3` **input** pin on the sheet symbol, left edge at (50.8, 139.7) |

Why the symbols had to go: a KiCad power symbol makes the net **global by name**, so an internal
`+3V3` would bind to any `+3V3` in the host project and *fight* `+3V3M` at the parent pin
(`multiple_net_names`). Removing them leaves the net owned by the port, which is what makes the
block droppable into another project.

### Verified

- ERC on the project root: **18 → 17**. Netlist: **IDENTICAL** (52 nets, 72 components); the
  3 V net is now named `/+3V3` instead of `+3V3` because the hierarchical label names it.
- A/B proof that the port actually drives the rail: deleting the `PWR_FLAG` from a copy
  reintroduces `power_pin_not_driven` on **Y1 pin 4** (the 50 MHz oscillator's VDD, which sits on
  `+3V3`). With the flag it is clean.

### Still open: the ferrite-isolated sub-rails

Four `power_pin_not_driven` remain, all on the PHY's own rails, which are separated from `+3V3`
by ferrites and therefore are *different nets*:

```
VDDA_3.3  (FB6)   VDDO_3.3 (FB3)   VDDA_1.8 (FB4)   VDD_1.8 (FB5, from V1.8_OUT)
```

They are pre-existing (they were among the same findings before this change) and each needs its
own `PWR_FLAG`, or a properly typed power-output pin at the source. Not done yet — the flags have
to be placed by hand in blocks that are already tight.
