# M111 Feeder Panel J5 No Voltage From Missing J6 Power Wiring

source_set: `m111-pt-0034`
case_count: 1 Mini/M111 feeder-panel voltage and IO-location mismatch case
status: runtime guidance with source-claim and image-observation boundaries preserved

## Symptoms

- Mini/M111 feeder retrofit adds an overheight detection sensor / `超高检测传感器`.
- The project IO definition points the sensor to CAN node 11 feeder conveyor panel J5.
- After connection, the sensor shows no voltage; field staff report no output at the port by multimeter.
- Drawing review is reported to show that panel J6 has no power wire.
- Moving the sensor to the CAN node 10 panel is used as a workaround, and the ALLCAN-4/CANIO device-location definition needs correction.

## Evidence Boundary

- Current source revision 151 contains the IO-table assignment, meter result, drawing-review conclusion, node-10 workaround, and documentation follow-up as field claims.
- One current-source image shows an energized HC ROBOTICS ALLCAN-4 board with active red/green LEDs, harnesses, and visible J5/J2 V+/V- headers; it does not identify node 10/11 or show a voltage measurement.
- A second image shows an energized `PARCEL CONVEYOR PANEL`, green `CAN-STATE`, an unoccupied J4 V-/V+ header, and a populated J8 48V connector; J5, J6, node identity, and the claimed missing J6 wire are not visible.
- The IO table, electrical drawing, meter record, CANIO state evidence, corrected revision, and post-fix retest are unavailable. Missing-J6 wiring is therefore an actionable source conclusion, not an independently image-confirmed root cause.

## Fault Tree

1. Confirm the failed boundary is connector power.
   - Measure the exact target V+/V- or VCC/GND endpoints, with instrument mode, power state, and load recorded.
   - A lit ALLCAN-4 or panel LED does not prove usable voltage at the target connector.
2. Trace the physical supply chain.
   - Verify the project/revision drawing for the panel input, claimed J6 feed, target J5 output, fuse/protection, polarity, connector mating, and continuity.
   - Keep missing feed, open harness, wrong pinout, loose mating, and project-variant wiring as separate branches.
3. Reconcile logical and physical identity.
   - Compare IO definition, electrical drawing, harness/BOM, physical node label, connector silkscreen, and live CANIO input.
   - Do not infer that a physically compatible connector belongs to node 10 or 11 from prose or an unlabelled photo.
4. Separate sensor failure.
   - Test the same sensor/cable on a verified compatible powered input only after voltage and polarity are known.
5. Verify the complete correction.
   - After wiring or mapping changes, confirm connector voltage, sensor transition at the intended CANIO input, approved document revision, and repeated operation.

## Diagnostic Rules

- For `J5没有电压`, `没有电压显示`, or an overheight sensor with no supply, inspect the named connector-power chain before replacing the sensor or changing firmware.
- Board/node indicators prove local energization or state only; they do not prove power at J5 under load.
- Treat IO table, drawing, harness/BOM, physical node label, connector silkscreen, and live input as one end-to-end identity chain.
- A temporary move from CAN node 11 to node 10 is not permanent closure without approved wiring/mapping correction and same-condition input-state validation.
- Do not use the two case photos to prove the J6-to-J5 relationship or the missing wire; that needs the correct drawing and endpoint measurements.
- Start with `hardware`, `embedded-software`, and `vision-media`; add `can-bus` only after physical node identity is established and raw CAN/CANIO evidence exists.

## Evidence Needed

- Project/revision-specific IO definition before and after correction, including CAN node, panel connector, and device-location description.
- Electrical drawing showing panel input, J6/J5 relation, polarity, fuse/protection, and harness part/revision.
- Meter record for named input and output endpoints, including mode/range, reference, power state, load, and exact values.
- Photos that identify physical node, panel revision, J5/J6 mating, and as-found harness routing before changes.
- CANIO input-state capture proving the intended sensor toggles after correction.
- Approved wiring/IO revision and repeated post-fix operation under the original condition.

## Logs And Files To Inspect

- Project/revision IO definition and change history for CAN node 10/11, J5, J6, and the overheight input.
- Matching electrical drawing, harness/BOM, connector pinout, panel revision, and approved ECN or rework record.
- As-found full-panel and connector photos with readable node, board, J5/J6, harness, and meter-endpoint labels.
- Meter worksheet or capture with named endpoints, mode/range, reference, power/load state, and exact values.
- CANIO raw input-state capture before and after correction; add raw bus data only when physical node identity is already established.
- Post-fix same-condition test record proving connector voltage and intended sensor-state transition.

## Likely Causes

- Missing or open panel power feed leaves the assigned sensor connector without voltage.
- IO definition points the sensor to a physical node/panel/connector that is not powered for the installed project variant.
- Harness pinout, mating, BOM, drawing, or physical node identity is inconsistent across engineering and field installation.

## Exclusion Checks

- Do not call the sensor faulty solely because it is dead on an unpowered connector.
- Do not exclude a local feed fault because board or `CAN-STATE` LEDs are active.
- Do not call CAN transport or firmware the primary cause without physical node identity and raw node/input evidence.
- Exclude package-slide, multi-package, conveyor-recovery, load, and throw branches unless their own movement or log symptoms appear.
- Do not close on the node-10 workaround alone; preserve the corrected mapping/wiring revision and post-fix sensor-state test.

## Confirmed Examples

- None. `m111-pt-0034` supplies an operationally useful field conclusion and workaround, but the underlying drawing, endpoint measurements, and post-fix evidence are absent.

## Unresolved Examples

- `m111-pt-0034`: field staff report that node 11 panel J5 had no voltage, drawing review found J6 unwired, and node 10 was used temporarily. The exact build/document mismatch and permanent correction remain unverified.

## Specialist Routing

- `hardware`: connector supply chain, harness/BOM/pinout, continuity, polarity, and as-found wiring.
- `embedded-software`: IO definition, CANIO mapping, effective device location, and input-state validation.
- `vision-media`: node/panel labels, connector mating, harness routing, and meter endpoint capture.
- `can-bus`: conditional after physical node identity; inspect node/input state or raw transport only when that evidence exists.
