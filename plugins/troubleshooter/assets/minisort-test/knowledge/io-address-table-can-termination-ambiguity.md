# MiniSort IO Address Table CAN Termination Ambiguity

source_set: `minisort-test-pt-0004`
case_count: 1 focused IO/CAN documentation-quality case
status: runtime guidance for ALLCAN-4 termination and same-bus table ambiguity

## Symptoms

- M131 debugging material does not state which ALLCAN-4 `120R` switch position
  enables or disables termination.
- `9352-1` / `9352-2` or `BUS-1-1` / `BUS-1-2` presentation makes one CAN line
  look like separate buses.
- Technicians cannot map the IO table to endpoint, intermediate-node, and
  termination roles.

## Reviewed Evidence

- Current Feishu revision 253 has exactly one screenshot and the cited
  `M131_IO地址变量表_V01.xlsx`.
- The original 1928x1616 screenshot shows the spreadsheet and separate
  `1#9352 BUS-1-1` / `1#9352 BUS-1-2` tabs.
- V01 contains 15 sheets. `1#9352 BUS-1-1` repeatedly declares
  `总线归属：1*9352 BUS-1`; all three ALL CAN-4 entries in
  `1#9352 BUS-1-2` also declare `1*9352 BUS-1`.
- V01 records ALL CAN-4 node IDs 10, 11, and 12 at 1 MBit/s but contains no
  terminal-resistor or DIP-state instruction.
- An embedded equipment photo shows ALLCAN-4 boards with a `120R` switch label;
  it does not define which physical position enables termination.
- This case contains no CAN logs, node-scan result, resistance measurement, or
  runtime fault evidence.

## Logs And Files To Inspect

- Exact `M131_IO地址变量表_V01.xlsx` revision, especially
  `1#9352 BUS-1-1`, `1#9352 BUS-1-2`, and the shared CAN-ID explanation.
- Original screenshots and embedded ALLCAN-4 equipment photos, preserving their
  resolution and context.
- Revised table diff, wiring/topology drawing, de-energized resistance record,
  node scan, and CAN capture when available.
- Search terms: `M131`, `ALLCAN-4`, `120R`, `终端电阻`, `9352-1`, `9352-2`,
  `BUS-1-1`, `BUS-1-2`, `总线归属`, `1*9352 BUS-1`.

## Fault Tree

1. Documentation/topology ambiguity first.
   - Termination state is omitted.
   - Same-line nodes are split across sheet names.
2. Physical topology is open.
   - Endpoint and intermediate-node roles are absent.
   - A table or photograph cannot establish actual wiring order.
3. CAN failure is a downstream possibility, not a finding.
   - Incorrect termination can cause instability, discovery, heartbeat, or SDO
     symptoms.
   - None is demonstrated here.
4. Documentation closure is open.
   - The source proposes a change but supplies no revised file or validation.

## First Checks

1. Obtain the exact table revision and physical wiring/topology for the affected
   `9352` CAN line.
2. Read the bus-membership cells, not only sheet names. If both partitions say
   `1*9352 BUS-1`, treat them as one documented bus until wiring proves otherwise.
3. Identify physical endpoints and intermediate nodes.
4. Obtain the authoritative ALLCAN-4 mapping from switch position to
   termination enabled/disabled; do not infer it from orientation or `120R`.
5. With power removed, compare measured bus resistance to the documented
   termination design before changing switches.
6. If runtime symptoms exist, then inspect node scan, heartbeat, SDO/NMT, error
   counters, and CAN capture evidence.

## Diagnostic Rules

- Route IO-table/termination ambiguity to documentation and topology checks
  before hardware replacement or protocol debugging.
- `BUS-1-1` and `BUS-1-2` are document partitions when their cells assign both
  to `1*9352 BUS-1`; suffixes alone do not prove separate physical buses.
- A `120R` hardware label proves switch purpose, not enabled position.
- Complete instructions name physical bus, node order, endpoint role, switch
  position, electrical result, and expected de-energized resistance.
- Same-line nodes belong in one sheet or require an explicit shared-bus map and
  cross-reference.
- A proposed documentation fix is not closure until the revised artifact and
  field validation are available.

## Likely Causes

- The IO table was organized by signal/device content rather than an explicit
  physical CAN topology.
- The table omitted the mapping from ALLCAN-4 switch position to termination
  enabled/disabled.
- Separate sheet names obscured the shared `1*9352 BUS-1` membership recorded
  inside the sheets.

## Evidence Needed

- Revised spreadsheet or before/after diff showing the applied change.
- Authoritative `1*9352 BUS-1` wiring/topology with endpoint roles.
- ALLCAN-4 switch-position legend for termination enabled/disabled.
- De-energized resistance measurement and, when symptoms exist, node-scan and
  CAN evidence.
- Field-debug confirmation that the revised instructions remove ambiguity.

## Exclusion Checks

- Do not claim CAN failure without heartbeat, SDO/NMT, capture, node-scan, or
  electrical evidence.
- Do not claim which switch position is on/off from the equipment photo.
- Do not declare separate buses from `9352-1`/`9352-2` or sheet suffixes alone.
- Do not treat equipment-layout images as wiring topology.
- Do not treat the source's proposed fix as a verified published revision.
- Do not confuse the unrelated lift-resistor over-temperature IO item with CAN
  termination.

## Confirmed Examples

- `minisort-test-pt-0004`: revision 253 and the recovered V01 workbook confirm
  that `BUS-1-1` and `BUS-1-2` are separately presented while their cells assign
  both to `1*9352 BUS-1`. V01 has no termination-state instruction. The source
  therefore supports documentation ambiguity, not a measured CAN fault.

## Unresolved Examples

- `minisort-test-pt-0004`: revised-document publication, switch-position
  semantics, physical endpoint order, electrical measurement, and field
  validation remain unavailable.

## Unknowns

- Actual node order and endpoint roles.
- Exact ALLCAN-4 switch-position semantics.
- Whether the field unit had incorrect termination or a runtime CAN symptom.
- Whether the proposed revised document was published and validated.

## Specialist Routing

- Start with `can-bus` for topology, termination design, resistance, and runtime
  evidence boundaries.
- Add `vision-media` for table, screenshot, and switch-label inspection.
- Add `embedded-software` only when IO mapping affects generated configuration
  or CAN application behavior.
