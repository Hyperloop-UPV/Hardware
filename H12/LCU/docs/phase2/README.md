# LCU_H12 — Phase 2: Schematic

**Status:** step 1 (library and symbol synthesis) under way. 11 of 21 parts verified against
the KiCad 10 libraries, 3 are reference-only, 7 still have to be created or sourced.
0 failures.

| File | Contents |
|---|---|
| `lib/library.json` | Part-to-symbol-to-footprint mapping, with sources and blockers. Source of truth. |
| `lib/build.py` | Resolves every BOM part, parses the KiCad files, cross-checks pins against pads. |
| `lib/discover.py` | Queries the official KiCad repositories to find candidate parts. |
| `docs/phase2/generated/library-status.md` | One row per part with counts and verdict. |
| `docs/phase2/generated/library-gaps.md` | What is missing and what it is waiting for. |

```sh
python lib/build.py            # verify and regenerate
python lib/build.py --check    # exit 1 on a real failure
```

---

## 1. Where the libraries come from

The shared HL UPV libraries under `libraries/` were empty, and this machine had KiCad 10
installed without the library package, so there was nothing to resolve against at all. The
fix is one command:

```sh
sudo pacman -S kicad-library        # 224 symbol libraries, 155 footprint libraries
sudo pacman -S kicad-library-3d     # optional, 3D models
```

Both are now installed. The project tables still point at the shared folders for HL-specific
parts: `libraries/symbols/hyperloop.kicad_sym` and `libraries/footprints/hyperloop.pretty`.

## 2. What the verifier checks

The useful check is not "does the file exist" but **do the pin numbers match the pad numbers**.
A 48-pin symbol against a 49-pad footprint, or a pad named `SH` that no pin maps to, survives
review and fails at assembly. Symbols and footprints are parsed as S-expressions and compared
set against set.

Two things that check found immediately, both in the tooling rather than the parts:

- **`extends` inheritance.** Much of the KiCad catalogue is aliases: `74AHCT541` has no pins of
  its own and inherits all twenty from `74LS541`; `MCP6022` inherits from `LM2904`; `RJ45`
  inherits from `8P8C`. Reading only the named symbol reported zero pins and looked like four
  broken libraries. The resolver now follows the chain.
- **`generic` is a system source too.** Connectors mapped to generic symbols were being looked
  for in the project library because the source string was `generic`, not `official`.

## 3. Verified parts (11)

| Part | Pins / pads | Note |
|---|---|---|
| `STM32H723ZGT6` | 144 / 144 | LQFP-144 without exposed pad. The `-1EP` variants are for other packages. |
| `ASE-50.000MHZ-LR-T` | 4 / 4 | |
| `TJA1051T/3` | 8 / 8 | The `-3` suffix is the 3.3 V logic variant. |
| `SN74AHCT541` | 20 / 20 | Used five times. Symbol exposes OE1 and OE2 separately, matching the part. |
| `MCP6022-E/SN` | 8 / 8 | Dual, so one package serves two airgap channels. |
| `LT1963AEST-3.3` | 3 / 3 | |
| `160R-0603-0.1pct` | 2 / 2 | |
| `82306050029` | 2 / 2 | 0603 two-pad suppressor, lands on the 0603 capacitor footprint. |
| `SM712-02HTG` | 3 / 3 | Check the `D_TVS_Dual_AAC` wiring matches how it protects CAN_H/CAN_L. |
| `VLMTG1300-GS08`, `VLMS1300-GS08` | 2 / 2 | |

## 4. To create (7)

| Part | Symbol | Footprint | Waiting on |
|---|---|---|---|
| `KSZ8041TLI` | create, 48 pins | official LQFP-48 | datasheet — **now in `datasheets/`** |
| `7499011222A` | create, 13 pins | official Würth 7499010121A | pin assignment 1222A vs 0121A |
| `TE-5499922-6` | create, 26 named | official 2×13 header | LPU_H11 pinout transcription |
| `MOLEX-206832-0401` | official generic | **create** | Molex drawing (12 uses on the board) |
| `TE-1939115-1` | create | **create** | TE drawing |
| `LM5013-Q1` | create, 14 pins | official HTSSOP-14 | datasheet (verify variant) |
| `ICM-42688-P` | create, 14 pins | official Bosch LGA-14 | datasheet; unpopulated so lowest priority |

Reference-only, kept for traceability of the comparison: `SN74AHCT367`, `SN74LVC541APWR`,
`TPS62130`.

### 4.1 Why the Würth connector is not "generic"

The generic `Connector:RJ45` symbol has 8 pins; the Würth footprint has 13 pads — 8 signal and
centre taps, 4 LED, and a shield. The count check flagged it, which is exactly what it is for.
The part needs a real 13-pin symbol.

## 5. Sourcing: what works and what does not

Manufacturer sites are uniformly hostile to scripted downloads: Microchip 403, Würth 403, TE 403,
Molex HTTP/2 stream reset then hangs, ST HTTP/2 reset. The workarounds that do work:

- **`datasheet.octopart.com` serves PDFs directly** and the URL form is
  `https://datasheet.octopart.com/<MPN>-<Manufacturer>-datasheet-<id>.pdf`. The ids are not
  guessable, but the **Altium LiveBOM in `LCU_H11/LCU_H11.zip` carries them in its `DATASHEETS`
  field**, so several were mined from there rather than searched for.
- **`assets.testequity.com` mirrors manufacturer PDFs** and was the only host that served a Molex
  document.
- The KiCad GitLab API is fully usable for discovery, and raw file URLs work for individual
  symbols and footprints.

Fetched this session, now in `datasheets/`: `KSZ8041TLI` (1.4 MB, the real family datasheet),
`7499011222A`, `82306050029`, `SM712-02HTG`, plus `206832-series` which is only the two-page
product sheet and carries no PCB layout.

That lifts Phase 1's datasheet coverage from 1 of 7 to 5 of 11, so `MCP6022`, `TJA1051T/3`,
`LT1963` and the buffer now have real parameter data available.

Still blocked, and all of them need a browser rather than a script: the Molex 206832 and
TE 1939115 drawings, the TE 5499922 drawing, the LM5013 and ICM-42688 datasheets.

## 6. Correction carried over from Phase 1

`D-02` was wrong and is now fixed in the BOM. The microSD socket in the VCU_H11 design is
**TE 1939115-1**. The earlier pick, Molex `216571-2002`, was chosen because it had a verified
footprint and an embedded 3D model in the VCU design — both true, and irrelevant, because
`216571-2002` is a **2-position Micro-Fit+ header**: the power connector that shares the SD
sheet, not the card socket. Confirmed against distributor listings: *"CONN MICRO SD CARD R/A
SMD"*, 8 contacts plus detect, push-push.

## 7. Next step

Create the five symbols that do not depend on a missing drawing: `KSZ8041TLI` (datasheet in
hand), `WURTH_7499011222A`, `LPU_Connector_26`, `LM5013Q1` and the microSD. `KSZ8041TLI` goes
first because it is the largest and its datasheet has arrived.

The two Molex footprints are the only items that cannot progress without a manual download,
and `206832-0401` is used twelve times, so it is the more valuable of the two.
