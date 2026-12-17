# LCU_H12 — sheet architecture

**Status:** block diagram drawn (9 sheets, no electrical content yet). Design block library
scaffolded. Bus plan defined, not yet drawn.

Every sheet currently has **zero hierarchical pins**, so this is still a documentation diagram:
nine isolated islands. That is a valid starting point and it should stay that way until the pin
list below is agreed, because pins added piecemeal turn into rework.

---

## 1. The split

| Sheet | File | Carries | Design blocks |
|---|---|---|---|
| Master | `master.kicad_sch` | STM32H723, decoupling, RMII, SDMMC, both SPI links, FDCAN, SWD, bootloader header, board LEDs | — |
| Slave | `slave.kicad_sch` | STM32H723, decoupling, 6 PWM timers, shunts, SWD, bootloader header, board LEDs | — |
| LPU Bank | `lpus.kicad_sch` | Everything per-LPU: connectors, buffer packages, reset fan-out, status pulls, per-LPU LEDs | `lpu_connector` ×10, `lpu_buffer` ×5 |
| Airgap Bank | `airgaps.kicad_sch` | 8 × current-loop front end and connector | `airgap_channel` ×8 |
| Aux Temperature | `aux_temp.kicad_sch` | 4 corner NTC connectors with excitation and filtering | `corner_ntc` ×4 |
| Can Bus Interface | `can.kicad_sch` | 2 × TJA1051 and the CAN connector | — |
| Ethernet Interface | `ethernet_module.kicad_sch` | KSZ8041, 50 MHz XO, magnetics jack, straps | — (design block) |
| Brake Safety Override | `brakes.kicad_sch` | 2-pin daisy chain, conditioning, the enable-override gate | — |
| Power | *to add* | VIN → buck → LDOs → +3V3M / +3V3S, +5V_LCU | — |

Two changes from the initial draft, both applied: the orphan `buffer` and `lpu_connector` sheets
are gone (their content becomes design blocks inside the LPU Bank), and `Slave.kicad_sch` is now
`slave.kicad_sch` to match every other filename.

**Why the bank, not per-pair sheets.** One `SN74AHCT541` serves two LPUs — 4 PWM + 2 RESET
channels — so a per-pair *sheet* would be a hierarchy that exists only to satisfy a package
boundary. A design block per package, dropped five times inside one flat bank sheet, gets the
same repetition with none of the pin overhead. The bank sheet is where the ten connectors and
five packages are wired together, and that wiring is genuinely individual because every net
name carries an index.

**Per-LPU LEDs go in the LED block**, not in `leds.kicad_sch`. They are driven directly from
`READY_n`/`FAULT_n`, i.e. from nets that already exist at the connector. In a separate sheet
those twenty nets would cross two boundaries to light an LED. `leds.kicad_sch` keeps the five
firmware-controlled board LEDs inherited from LCU_H11; consider renaming it *Board LEDs*.

---

## 2. Bus plan

The crossing count is what makes or breaks this sheet split: wired pin by pin the root needs
around a hundred nets, most of them ten-fold parallel. Buses collapse that to about fourteen.

KiCad expands a vector bus `LPU_RST[1..10]` into `LPU_RST1` … `LPU_RST10`; a group bus
`SPI_CTRL{SCK MOSI MISO READY}` expands into the four named members. Both work as hierarchical
sheet pins, so a bank sheet can present one bus pin instead of ten.

| Bus | Members | Between |
|---|---|---|
| `LPU_PWM_A[1..10]` | one per LPU | Slave → LPU Bank |
| `LPU_PWM_B[1..10]` | one per LPU | Slave → LPU Bank |
| `LPU_RST[1..10]` | one per LPU | Master → LPU Bank |
| `LPU_READY[1..10]` | status in | LPU Bank → Master |
| `LPU_FAULT[1..10]` | status in | LPU Bank → Master |
| `LPU_SHUNT[1..10]` | current sense | LPU Bank → Slave |
| `LPU_VBAT[1..10]` | battery sense | LPU Bank → Master |
| `LPU_TEMP[1..10]` | NTC, LPU_H11 only | LPU Bank → Master |
| `LPU_EN` | buffer enable, one net | Slave → LPU Bank |
| `LPU_RST_GATE` | brake override | Brake → LPU Bank |
| `AGP[1..8]` | conditioned 4-20 mA | Airgap Bank → Slave |
| `NTC_AUX[1..4]` | corner NTC | Aux Temp → Slave |
| `SPI_CTRL{SCK MOSI MISO READY}` | 4 | Master ↔ Slave |
| `SPI_TEL{SCK MOSI MISO CREDIT}` | 4 | Master ↔ Slave |
| `RMII{TXD0 TXD1 TXEN RXD0 RXD1 CRS RXER MCU_CLK_50M MDC MDIO}` | 10 | Master ↔ Ethernet |
| `RMII_MDI{P N}` | 2 | Ethernet → jack |
| `FDCAN{RX TX}` | 2 × 2 | Master, Slave → CAN |
| `+3V3` | 1 | Power → Ethernet (generic supply input; the parent ties it to `+3V3M`) |

`LPU_TEMP` deserves a note: the ten NTC channels exist only if the pod runs LPU_H11. With
LPU_H10 those connector contacts carry nothing, and the four corner NTCs in `aux_temp` cover
the requirement instead. Both paths are fitted; which one is used is a build decision, not a
board change.

---

## 3. Sheet pins, derived from the model

`arch/lcu_h12.json` already holds every net, every MCU pin and every interface. The sheet pin
list should be **generated from it**, not invented, so that a sheet pin and a Phase 0
requirement cannot disagree. The mapping is mechanical:

| Sheet | Bus pins in/out |
|---|---|
| Master | `LPU_READY`, `LPU_FAULT`, `LPU_VBAT`, `LPU_TEMP`, `LPU_RST`, `SPI_CTRL`, `SPI_TEL`, `RMII`, `FDCAN`, `NTC_AUX` |
| Slave | `LPU_PWM_A`, `LPU_PWM_B`, `LPU_SHUNT`, `LPU_EN`, `AGP`, `SPI_CTRL`, `SPI_TEL`, `FDCAN` |
| LPU Bank | the eight `LPU_*` buses plus `LPU_EN` and `LPU_RST_GATE` |
| Airgap Bank | `AGP`, and `+3V3 analog` |
| Aux Temperature | `NTC_AUX`, and `+3V3` |
| Brake | `LPU_RST_GATE`, and the 2-pin chain |
| CAN / Ethernet | `FDCAN`, `RMII` |
| Power | `VIN` in, `+5V_LCU`, `+3V3M`, `+3V3S`, `+3V3 analog` out |

Write these once, at the root, and let the child sheets grow into them.

---

## 4. Power

LCU_H10 has **2 × LM5013-Q1 and 2 × LT1963AEST-3.3**, with separate `+3V3M` and `+3V3S` rails —
one buck plus one LDO per MCU. Keeping that structure is the recommendation: the isolation is
worth more than the two parts it costs, and it is proven on this form factor.

The reason it matters here is the Slave's ADC, not tidiness. Its 16-bit airgap and shunt
conversions reference `VDDA`, and the Master's load is bursty in exactly the wrong way: an SD
card write pulls hundreds of milliamps and the PHY switches continuously. On a shared 3.3 V rail
that lands on the Slave as a gain error during the write. A separate LDO with its own bulk
capacitance rides it out.

Two points to settle when drawing the Power sheet:

- **`VREF+` must reference the same node as the airgap front end.** The measurement is
  ratiometric: 160 Ω turns 4–20 mA into 0.64–3.2 V, and if the AFE sits on one rail while
  `VREF+` sits on another, any difference appears as gain error. Either put the AFE on the
  Slave's `+3V3S` and tie `VREF+` to it, or give both a dedicated `+3V3 analog` LDO and tie
  `VREF+` to that. `VREF+` appears in both H10 and H11, so confirm what it is actually tied to
  before assuming.
- **Sequencing.** The Master resets the Slave through `NRST`. If the Slave's rail comes up after
  the Master releases reset, the Slave starts before its supply is valid. Keep the reset
  released only once both rails are good.

---

## 5. Next

1. Agree this pin and bus list.
2. Draw `lpu_connector` as a design block first — it is the most repeated (×10) and it fixes the
   net naming for everything else.
3. Then `lpu_buffer` (×5), then the bank wiring between them.
4. The remaining sheets are conventional and can follow in any order.
