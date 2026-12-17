# Shared design blocks

KiCad 10 *design blocks*: reusable fragments of schematic (and optionally layout) that can be
dropped into any sheet. They are the right tool for the parts of the LCU_H12 that repeat:
ten LPU connectors, five LPU buffer packages, eight airgap channels.

A design block is a `.kicad_block` file created from KiCad with
**Tools > Save selection as design block**. This folder is registered in each board project by
a `design-block-lib-table` at the project root, the same way `sym-lib-table` and `fp-lib-table`
point at `libraries/symbols/` and `libraries/footprints/`.

## Planned blocks

| Block | Contents | Used |
|---|---|---|
| `lpu_connector` | 26-pin LPU connector, status pull resistors, series R and TVS on every line, the two per-LPU LEDs | ×10 |
| `lpu_buffer` | One `SN74AHCT541` package: 4 PWM + 2 RESET channels for two LPUs, series resistors, OE pull | ×5 |
| `airgap_channel` | Connector, 160 Ω sense, MCP6022, filter, protection | ×8 |
| `corner_ntc` | Connector, excitation pull-up, RC, TVS | ×4 |

The blocks carry no part references until they are placed; KiCad annotates on insertion.
