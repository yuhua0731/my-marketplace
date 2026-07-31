# Lift-To-Feeder Transfer Detector Missing Or Uncommissioned

status: runtime diagnosis for parcel-loss alarms when an M111 lift/feeder transfer detector is absent or its detection chain is incomplete

## Symptoms

- A Mini/M111 feeder installation or retrofit cannot complete throwing.
- The packet reports a missing Keyence light curtain or other parcel-presence detector at the lift-to-feeder boundary.
- `包裹丢失` appears when a parcel reaches the source-named `拉锯段`.
- Operation is reported normal after a detector is installed or commissioned.

## Evidence Boundary

- A photo with red boxes or apparently empty mounting areas localizes the physical inspection. It does not prove the project design requirement, detector model/topology, complete absence, wiring state, or causal mechanism.
- Alarm text and operator chronology do not identify the exact missing input edge or package-tracing predicate without synchronized input and state logs.
- Normal operation after an installation change supports the altered detection boundary operationally. It does not prove a sole cause or durable fix without the exact change and controlled post-change evidence.
- `光幕` can mean a process-presence detector or a safety-rated protective device. Identify the model and intended function before applying safety semantics.

## Fault Tree

1. **Design requirement and identity**
   - Verify project/revision drawing, BOM, IO table, work instruction, detector function, model, topology, and required coverage.
   - Do not label an empty-looking location defective without the approved design reference.
2. **Physical presence and coverage**
   - Inspect both sides, brackets, emitter/receiver/reflector arrangement, beam/field path, dead zones, parcel trajectory/height, transfer gap, and obstruction.
   - Distinguish absent hardware from obscured, incomplete, displaced, or wrong-location coverage.
3. **Power, wiring, and alignment**
   - Verify supply, ground, polarity, connector, cable, indicator, alignment, output type, and a raw local transition.
   - A device body in a photo does not prove it is powered, aligned, wired, or producing the expected output.
4. **IO mapping and transport**
   - Trace the output through its exact controller/CANIO channel, active level, debounce, timestamp, device-location definition, and effective deployed config.
   - Inspect raw CAN only when physical identity and mapping are established and transport remains suspect.
5. **Package-tracing sequence**
   - Align parcel position and motion with detector edges, lift/feeder states, `拉锯段`, `包裹丢失`, command ownership, and recovery.
   - Use the event dictionary/code to separate missing detection from an actual slipped, jammed, or lost parcel.
6. **Adjacent branches**
   - Existing but mispositioned sensors: measure order/coordinates and compare effective `sensor.json`.
   - Physical transfer loss: inspect belt motion, gap, guides, parcel dimensions/orientation, slip, jam, and containment.
   - Stale package state or task ownership: inspect only after the detector chain is proven.
7. **Closure**
   - Preserve the approved as-built detector and IO/config identity.
   - Repeatedly test representative parcel sizes, positions, speeds, starts/restarts, and recovery paths with correct input/state sequence and no false parcel-loss alarm.

## Diagnostic Rules

- Confirm required physical detector presence and coverage before changing `sensor.json`, software, scheduler, or robot behavior.
- Separate physically absent, present-but-unpowered, misaligned, unwired, wrong-polarity, wrongly mapped, electrically stale, and software-ignored states.
- Treat annotated photos as location evidence, not design, identity, electrical, or causal proof.
- Correlate raw detector edges with package-tracing transitions; `包裹丢失` alone cannot name the missing edge or predicate.
- Keep missing physical coverage distinct from existing-sensor position/order configuration mismatch.
- Identify process-versus-safety function before bypass, reset, coverage, or acceptance decisions.
- Treat restoration after installation as operational evidence, not complete root-cause proof, until the exact change and controlled before/after tests are preserved.
- Close only with approved hardware/mapping, input traces, end-to-end parcel tests, restart/recovery checks, cycle count, and recurrence window.

## Evidence Needed

- Project/revision drawing, BOM, IO table, work instruction, commissioning checklist, detector model/manual, and process-versus-safety classification.
- Full transfer-interface photos before and after installation with readable device, bracket, connector, wiring, node/channel, and coverage identity.
- Named supply/ground/polarity measurements, indicator/alignment state, raw local output, controller/CANIO input, active level, debounce, and timestamps.
- Effective IO/config files and hashes, including detector location/order and `sensor.json` only when that branch applies.
- Synchronized parcel video, feeder/lift logs, detector edges, package-tracing state, alarm code/dictionary, and recovery sequence.
- Exact installation/change record plus repeated post-change parcel matrix, cycle count, restart/recovery result, and recurrence duration.

## Logs And Files To Inspect

- Feeder/package tracing around `包裹丢失`, `拉锯段`, `package lost`, parcel arrival/departure, detector edge, state transition, and recovery.
- Raw controller or CANIO input state with physical channel identity, active level, debounce, and timestamp.
- Project IO definition, device-location mapping, deployed configuration/hash, and relevant `sensor.json` diff when sensors already exist.
- Electrical drawing, BOM, detector manual, wiring/pinout, supply measurements, alignment/indicator capture, and commissioning record.
- Synchronized before/after parcel-transfer video and repeated acceptance record.

## Likely Causes

- A required transfer-presence detector was omitted from installation or retrofit.
- Detector hardware exists but is unpowered, unwired, wrong-polarity, misaligned, obstructed, or outside the parcel path.
- Physical input is mapped to the wrong controller/CANIO channel, active level, debounce, or effective device-location/config entry.
- Existing sensor coordinates/order do not match physical transfer geometry.
- An actual parcel slip, gap entry, jam, belt-motion problem, or stale package state produces the same alarm while the detector chain is healthy.

## Exclusion Checks

- Do not call the detector missing from one annotated or incomplete photo without design and full-interface evidence.
- Do not claim the exact package-tracing mechanism without synchronized input/state logs or code/event semantics.
- Do not start with `sensor.json` position tuning while required physical presence and input coverage remain unproved.
- Do not route to feeder-panel J5/J6 power without named connector voltage/wiring evidence.
- Do not prioritize robot, scheduler, CAN, or communication branches without their own command, task, channel, or transport evidence.
- Do not treat the term `光幕` as proof of a safety-rated device.
- Do not call one reported normal supply result durable closure.

## Confirmed Examples

- A source packet may report a required lift-to-feeder detector absent, parcel loss at a named transfer segment, and normal supply after detector installation. Together these facts support the missing/uncommissioned detection-boundary route operationally, while the exact design, input sequence, and durability remain to be proved.

## Unresolved Examples

- An annotated transfer photo without readable detector identity, wiring, design reference, package motion, alarm, or post-install state cannot distinguish omission from incomplete coverage, power/alignment/mapping failure, or an unrelated package-loss branch.

## Search Terms

`Mini M111`, `新增供包机`, `提升模组`, `供包机`, `转接边界`, `光幕未安装`, `光幕缺装`, `传感器缺装`, `基恩士光幕`, `检测覆盖`, `拉锯段`, `包裹丢失`, `投不了包`, `package lost`, `transfer detector`, `parcel presence`, `CANIO input`, `sensor mapping`, `sensor.json`.

## Specialist Routing

- Start with `hardware` for detector identity, function, supply, wiring, polarity, alignment, output type, and controller input chain.
- Use `vision-media` for physical presence/coverage, parcel path, annotation limits, and synchronized transfer sequence.
- Use `embedded-software` for IO mapping, effective config, package-tracing state, event semantics, and recovery ordering.
- Add `can-bus` only after physical node/channel identity when a CANIO input or transport fault remains.
