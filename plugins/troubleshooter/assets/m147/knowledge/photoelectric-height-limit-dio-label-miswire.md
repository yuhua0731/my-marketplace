# Photoelectric Height-Limit Harness Label And DIO Misconnection

## Symptoms

- A photoelectric height-limit sensor is labeled or connected to a DIO port that conflicts with the project IO table.
- A connector physically fits and the board powers normally, but the intended sensor input is absent or appears on another channel.
- The issue may be described across several projects even though only one project's table and field photos are available.

## Fault Tree

1. Engineering mapping
   - Confirm project, revision, device, input function, DI/DIO address, board type, bus, and node ID from the authoritative IO table or schematic.
2. Harness and label identity
   - Record harness part/revision, both endpoint labels, pinout, label template, BOM, ECN, and supplier/assembly batch.
   - A label is an identity claim, not proof of the cable's electrical endpoint.
3. Actual socket and continuity
   - Preserve the as-found state and readable board silkscreen.
   - Trace the cable continuously or use continuity testing under safe isolation.
4. Effective runtime mapping
   - Verify software/gateway mapping when runtime configuration can differ from the engineering table.
5. Functional behavior
   - Trigger the sensor and record expected and adjacent input states before and after correction.
6. Cross-project and production containment
   - Verify each project separately, then identify affected serials, WIP/inventory, label source, supplier/assembly lots, and rework/QA scope.

## Key Rules

- Trace four independent identities: engineering function/IO table -> harness part/label -> continuous cable/actual socket -> live input state.
- A physically compatible connector does not establish semantic correctness.
- Photograph both endpoints and readable socket names, or perform a controlled continuity trace; a close photo of loose labels alone cannot prove insertion.
- Do not infer that every same-part-number DIO label is wrong; separate leads or endpoints may legitimately differ.
- Preserve the untouched wiring before replugging and follow electrical/safety isolation requirements.
- Close the case only after corrected label/connection, expected input transition, adjacent-input exclusion, restart/regression, and production containment.

## Evidence Needed

- Project/revision-specific IO table, schematic, harness drawing/BOM, pinout, ECN, and authoritative label template.
- Clear as-found and corrected photos with cable continuity and board silkscreen visible.
- Continuity or endpoint trace identifying the sensor lead.
- Before/after live input states while triggering the sensor.
- Effective runtime IO mapping if software/gateway configuration can override the table.
- Project-specific evidence for every named project or model.
- Affected serial/batch, WIP/inventory scope, supplier/assembly records, rework instruction, and QA result.

## Logs And Files To Inspect

- IO address table and running gateway/input configuration.
- Harness drawing, connector pinout, BOM, ECN, label print template, and work instruction.
- Original-resolution field photos showing labels, both cable endpoints, board silkscreen, and connector state.
- Gateway input monitor or logs captured during a controlled sensor trigger.
- CAN/node frames only when needed to prove input transport after physical identity is known.
- Corrective-action and production-containment records.

## Likely Causes

- Wrong connector identifier in the label template or harness drawing.
- Stale project variant or ECN not propagated to labels, work instructions, or runtime mapping.
- Assembly followed an incorrect label into a physically compatible socket.
- Harness endpoints, labels, or parts were swapped during manufacture or rework.
- Running IO mapping differs from the engineering table.

## Exclusion Checks

- Do not infer actual socket insertion from loose-label photos without readable silkscreen or continuity.
- Do not infer a cable's function from its label alone.
- Do not replace the sensor before mapping function, harness, socket, and live input.
- Do not change firmware or CAN wiring to compensate for an unverified physical identity mismatch.
- Do not infer runtime effect or adjacent-channel function without input-state evidence.
- Do not extend a finding to another project from a shared title or part number alone.
- Do not claim correction or safety closure without functional retest and containment.

## Confirmed Examples

Case `m147-pt-0177` provides these bounded facts:

- The M147 IO table maps `限高光电传感器` to DI02 on feeder-segment ALL CAN-4, `9352 BUS-1`, 1 MHz, CAN ID 12.
- Two field photos show `DIO2` and `DIO3` labels under visible part number `M001-K51-224B`, but do not independently identify which lead is the sensor or which socket it occupies.
- The source states the height-limit signal lead should be on DIO2 but was labeled and connected as DIO3.
- The title also names M149, but no M149 table, field photo, batch, or confirmation exists.

The reusable conclusion is to trace engineering identity through the harness and actual socket before runtime diagnosis. Actual insertion, runtime effect, correction, M149 scope, and production containment remain unverified.

## Unresolved Examples

- `m147-pt-0177`: clear socket/cable trace, drawings and label source, DI02/DI03 trigger state, corrected state, M149 evidence, affected serial/batch, and QA containment are absent.

## Specialist Routing

- `vision-media`: original label, cable, connector, socket, and before/after physical-state inspection.
- `hardware`: harness identity, pinout, continuity, connector mapping, ECN/BOM/label process, and safe rework validation.
- `embedded-software`: add when effective runtime IO mapping differs from or can override the engineering table.
- `can-bus`: add only when live node/input transport evidence is needed after physical mapping is established.
