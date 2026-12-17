# Shared design blocks

A KiCad design block library is a **directory whose name ends in `.kicad_blocks`**, and each
block inside it is a file ending in `.kicad_block`. The directory name is the library name, so
`hyperloop.kicad_blocks` is the library and appears as such in the Design Blocks panel.

Registered per project by a `design-block-lib-table` at the project root, the same way
`sym-lib-table` and `fp-lib-table` point at `libraries/symbols/` and `libraries/footprints/`.

| Block | Contents | Used |
|---|---|---|
| `lpu_connector` | 26-pin LPU connector, status pull resistors, series R and TVS, the two per-LPU LEDs | ×10 |
| `lpu_buffer` | One `SN74AHCT541`: 4 PWM + 2 RESET channels for two LPUs | ×5 |
| `airgap_channel` | Connector, 160 ohm sense, MCP6022, filter, protection | ×8 |
| `corner_ntc` | Connector, excitation pull-up, RC, TVS | ×4 |

## The label trap

Design blocks are **copies, not instances**. Local labels connect anything with the same name
*within one sheet*, so if a block carries a local label `SHUNT`, ten copies placed in the same
bank sheet all join one net and every channel short-circuits together.

So the blocks must be built with **no net labels inside them** — symbols and wire stubs only —
and the indexed labels (`LPU_SHUNT1` … `LPU_SHUNT10`, `LPU_READY1` …) get attached at the bank
level after placement. That keeps the components free (which is the error-prone part) and leaves
exactly one place where the index lives.

The alternative, if you would rather have the naming inside the block, is to insert each copy
into its own new subsheet, where local labels are scoped per sheet. That works, but it means
hierarchical pins again, which is what the bank approach was avoiding.
