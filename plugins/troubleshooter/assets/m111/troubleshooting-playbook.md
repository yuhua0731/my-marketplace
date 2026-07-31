# M111 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Baffle Added Drag Chain Bracket Interference

Knowledge file: `docs/m111/knowledge/baffle-added-drag-chain-bracket-interference.md`

### First Checks

1. Establish a change-linked mechanical interface failure.
   - In `m111-pt-0058`, installability fails after adding the baffle: the drag-chain mounting/fastener area is directly beneath the new plate.
   - Start with the changed physical interface, not software, CAN, scheduler, or actuator-state branches.
2. Classify the conflict precisely.
   - Separate direct part collision, covered hole, blocked fastener head, missing tool path, impossible assembly sequence, cable pinch, and lost maintenance access.
   - The recovered initial image and full video show severe access restriction around the old black bracket; they do not provide calibrated dimensions.
3. Reconstruct the retrofit delta from controlled geometry.
   - Compare old/new baffle and bracket revisions, mounting datums, hole coordinates, tolerance stack, fastener/tool envelope, cable path, and moving envelope.
   - Do not infer dimensions, material grade, or universal compatibility from photographs.
4. Verify that the redesign controls the failed interface.
   - The source-labeled comparison image shows a larger unpainted formed-metal bracket with a different cutout/hole pattern versus the compact original black bracket.
   - Require drawing/part identity and show how the new offset, cutout, or mounting pattern restores access and load path.
5. Validate static assembly.
   - Confirm all fasteners can be inserted, tooled, torqued, inspected, and later serviced; verify chain attachment, cable routing, strain relief, bend radius, and no pinch.
   - The final image proves the new bracket and drag chain are installed, but not torque, dimensional clearance, or motion durability.
6. Validate dynamic and variant coverage.
   - Run the complete robot/baffle travel envelope under representative cable/load conditions; inspect minimum clearance, fold point, scraping/witness marks, fastener loosening, and repeated cycles.
   - Repeat for every robot side, baffle revision, drag-chain route, and production variant covered by the change.
7. Close the change-control loop.
   - Record bracket part/revision, CAD/BOM/ECO, affected serial range, installation instructions, acceptance measurements, and before/after evidence.
   - Source follow-up says replacement solved this instance; static media does not prove fleet-wide or endurance closure.

### Evidence

- Before image/video showing the blocked mounting hole and the interfering baffle component.
- After image/video showing the new bracket installed and the drag chain fixed.
- CAD or drawing overlay for old bracket, new bracket, baffle component, mounting hole, cable route, and fastener access.
- Bracket part number, revision, and BOM/change notice.
- Measured static clearance, fastener/tool path, tightening torque, and service-removal access.
- Full robot/baffle travel video and minimum dynamic-clearance measurement after replacement.
- Cable bend-radius and pinch/scrape inspection after repeated movement.
- Variant/side applicability matrix and repeated-cycle acceptance record.

### Exclusions

- Do not diagnose CAN, firmware, scheduler, or workstation logic from a blocked mounting hole.
- Do not classify this as baffle actuator behavior unless logs or motion evidence show actuator state failure after mechanical installation succeeds.
- Do not equate a source `已解决` statement or static installed image with torque, full-travel, endurance, or fleet-wide validation.
- Do not infer exact material, dimensions, tolerance, or load capacity from photographs.
- Do not generalize the new bracket to all M111 variants without checking baffle revision, robot side, hole pattern, and drag-chain route.

### Examples

- `m111-pt-0058`: current-source image/video show the old bracket's mounting/fastener area directly under the added plate with restricted access. The comparison image shows materially different old/new geometry, and the final image shows static installation. Source says the redesigned replacement solved this instance.

- `m111-pt-0058`: the initial image is now recovered, but CAD/dimensions, part/BOM/ECO identity, torque/tool clearance, full-motion clearance, endurance, and variant coverage remain absent.

## M111 Gate Alarm Mapping And Offset-Homing Completion

Knowledge file: `docs/m111/knowledge/baffle-motor-error-mapping-home-target-reached.md`

### First Checks

1. Contain motion and make fault injection safe: clear the travel corridor and
   retain E-stop access before removing motor power or blocking an actuator.
2. Determine the active gate phase: homing, up, down, recovery, or a downstream
   command that is merely reporting a timeout.
3. Recover the low-level gate-node event and trace its identity through event
   generation, transport, backend mapping, and RCS rendering.
4. Establish the node map from the same boot. In the reviewed run,
   `GATE=node 3` and `MOVE=node 1`; node-1 `0x6064` failures therefore do not
   establish a gate fault.
5. For offset homing, verify origin input, offset command, target position
   within tolerance, and a fault-free hold. Origin input is only a phase
   boundary.
6. Keep startup and MOVE inhibited if the gate has not reached the offset
   target or faults before downstream release.

### Evidence

- Error enum, event payload, backend/RCS mapping table, source diff, deployed
  build identity, and exact code observed at each transport boundary.
- Same-run node map, gate-node state/fault records, heartbeat, raw CAN capture,
  and object dictionary or vendor fault interpretation.
- Homing configuration and trace containing origin edge, offset, target,
  tolerance, target-reached state, node fault state, and downstream release.
- Clock-aligned fault-injection results for home, up, and down, plus repeated
  normal homing and recovery cycles.

### Exclusions

- Do not use `未知错误` as the root cause or
  `END_CMD_TIMEOUT_ERROR` as an automatic substitute for an up/down leaf code.
- Do not attribute node-1 `0x6064` failures to GATE when the current node map
  identifies node 1 as MOVE.
- Do not treat a recovery-time initialization popup as proof of the mapping fix
  unless its timestamp, build, and test run are demonstrably post-fix.
- Do not accept origin-sensor-only completion when a gate offset is configured.
- Do not claim a hardware root cause from short homing duration alone; require
  gate identity, target-state, fault, and release evidence.
- Do not claim post-fix closure from a source statement without code/build and
  attached retest evidence.

### Examples

- In `m111-pt-0101`, two directional fault injections displayed `未知错误`;
  generic command timeout and urgent-stop retries followed instead of the
  expected `0x0A02`/`0x0A01` leaf alarms.
- In the same reviewed run, GATE mapped to node 3 and MOVE to node 1. The
  gate-down popup aligned with node-3 heartbeat loss. Two late homing cycles
  completed in `0.368 s` and `0.228 s`, node 3 faulted shortly afterward, and
  downstream MOVE followed the final cycle.
- The attached recovery initialization popup belongs to that pre-fix recovery
  sequence. It does not prove the source-reported mapping update.

- The source reports that adding mappings and changing the homing-arrival guard
  fixed all three tests, but no mapping diff, commit/build linkage, exact
  post-fix event trace, or repeated post-fix evidence is attached.
- The reviewed log lacks target position/tolerance/reached fields and raw CAN,
  so it does not identify the node-3 physical fault or expose the exact bad
  homing predicate.
- Camera and controller clocks differ; visible movement supports sequence-level
  correlation only.

## M111 Baffle Robot Emergency-Transition CAN Loss After Firmware Update

Knowledge file: `docs/m111/knowledge/baffle-robot-boot-can-sync-loss.md`

### First Checks

1. Emergency-stop motor-power or recovery path.
   - In seven complete failures, the controller enters and acknowledges `Emergency`; within about 0.3-0.5 seconds nodes 1/2/3 report CAN errors and all three CiA-402 state machines change `operation enabled -> fault`.
   - Node-1 `0x6064:00` polling then times out at roughly 100-ms intervals; nodes 1/2/3 heartbeat timeouts follow about 9-10 seconds later.
   - Measure contactor, servo/motor-node supply, enable, and controller supply on both emergency entry and release. The log alone cannot distinguish intended power removal from failed restoration or an unintended drop.
2. Firmware emergency-state timing/recovery regression.
   - The case is reported after update, the failure chain repeats around Emergency, and reset reports include software-reset and CPU-lockup flags.
   - Test the observed build against a known-good build on identical hardware/configuration; preserve reset registers before issuing another software reset.
3. Shared CAN/SYNC/controller path.
   - Nodes 1/2/3 fail together and orange indicates SYNC loss. Capture raw SYNC, heartbeat, SDO, NMT, and CAN error frames before deciding whether missing SYNC is the initiating event or a consequence of node power/state loss.
4. Shared wiring, termination, or node-group supply.
   - Inspect the physical segment and supply common to nodes 1/2/3 and compare nodes that remain present. A single high-rate node-1 poll does not prove node 1 is the origin.
5. Upper-layer ACK timeout.
   - The UI ACK timeout is visually confirmed, while the NXP emergency-entry ACK succeeds. Correlate protocol layer, sequence number, and timestamp before treating them as one failed acknowledgment.

### Evidence

- Raw CAN/candump/pcap from before emergency entry/release through node error, SDO timeout, heartbeat loss, and recovery.
- Synchronized contactor, motor-node/servo supply, controller supply, enable, CANH, and CANL measurements.
- Node-ID/topology/power-domain map, bitrate, SYNC producer/settings, heartbeat configuration, and EDS/object dictionary.
- Known-good and failing firmware runs on the same robot with identical configuration and repeated emergency/cold-start cycles.
- Runtime image hash and build manifest; reconcile logged app version with the image build string.
- UI request/ACK trace aligned with NXP log and video.

### Exclusions

- Exclude a pure position-sensor value fault when SDO transport times out and three nodes lose heartbeat.
- Exclude an isolated node-1 fault only after raw frames and shared power prove nodes 2/3 are independently healthy.
- Exclude firmware regression only with an A/B test on the same hardware/configuration and synchronized evidence.
- Exclude electrical/power loss only with dynamic rail/contactor/CAN measurements through both emergency edges.
- Do not equate the UI `ACK TIMEOUT ERROR` with NXP emergency ACK without sequence/protocol correlation.
- Do not treat the attached HEX as byte-for-byte flashed solely because commit/build time match; require runtime image hash.

### Examples

- `m111-pt-0116`: eight node-1 `0x6064:00` SDO-timeout episodes contain 15,097 failures with abort `0x05040000`; seven complete episodes begin around Emergency and later include node 1/2/3 heartbeat timeouts.
- `m111-pt-0116`: nine boot sequences show nodes 1/2/3 reaching operational state before later failure, so available evidence does not show simple CANopen initialization failure at every boot.
- `m111-pt-0116`: video confirms alternating green/orange indication and D002 `ACK TIMEOUT ERROR`; the status table maps orange flashing to CAN SYNC loss.
- `m111-pt-0116`: attached HEX and runtime log share commit/build time while exposing a version-label mismatch.

- `m111-pt-0116`: no raw CAN or dynamic power evidence identifies missing SYNC, node power, wiring, controller state, or firmware timing as root cause.
- `m111-pt-0116`: no runtime image hash, known-good A/B run, final fix, or recurrence test is available.
- `m111-pt-0116`: the video does not show the complete power-on/emergency sequence and UI/NXP clocks are not directly aligned.

## Conveyor Recovery Race Across Robot Handoff

Knowledge file: `docs/m111/knowledge/conveyor-recovery-race.md`

### First Checks

- Pending-handoff gate is missing, stale, or evaluated too early.
  - A recovery request can arrive before the robot load-failure event is
    received and committed, so absence of a visible error is incorrectly
    treated as a terminal handoff.
- Recovery events race across feeder, lift, and robot state machines.
  - Event generation, transport, state commit, guard evaluation, command
    emission, and physical motion must be ordered on one transaction timeline.
- Parcel ownership or lift destination is released non-atomically.
  - Floor transition or forced discharge must not start while any paired
    robot-station exchange is active, pending, or unknown.
- UI, backend, and physical state diverge.
  - Popup occurrence time is evidence about the alarm record, not proof of
    when the operator opened the popup or when the controller changed state.
- Sensor or mechanical behavior produces the triggering errors.
  - It does not explain unsafe recovery progression unless correlated logs
    show that the state machine was correctly gated and physical feedback was
    wrong.

### Evidence

- Parcel, task, station, robot, and handoff IDs for each reproduction.
- UI operation/audit records for every recovery request and result.
- Feeder/lift/robot service logs showing event generation, receipt, state
  commit, guard evaluation, command, acknowledgement, floor, and force-discharge
  transitions.
- Controller and sensor telemetry for parcel presence and lift position.
- The exact code diff or commit and the changed guard/state invariant.
- Repeated post-fix tests over relevant event-order permutations and retries.

### Exclusions

- Do not merge the `14:57-14:58`, `14:34-14:35`, and `18:52-18:54` records;
  available evidence shows they are separate runs.
- Do not blame the operator for using exposed recovery actions; backend guards
  must preserve parcel and device invariants under permitted action order.
- Do not diagnose a sensor or mechanical root cause merely because errors were
  induced by removing parcels or triggering overheight.
- Do not infer an exact floor transition or force discharge from handheld video
  without a fixed reference or controller telemetry.
- Do not treat popup dismissal, a green toast, or `已修复` as proof of the exact
  code cause or production-wide closure.
- Do not infer that a load error was generated late merely because its popup was
  opened after another popup; compare the occurrence timestamps first.

### Examples

- `m111-pt-0037`: the current source claims that feeder overheight recovery was
  initiated while the lift was still at floor 1 and that the lift rose before
  D001 reported load failure. It labels the issue as code logic and says a code
  change fixed it. The problem-section video independently shows a throw error
  at `14:34:18`, overheight at `14:34:26`, load error at `14:34:53`, and feeder
  recovery failure at `14:35:04`. The solution-section video shows the same
  dependency messages at `18:52-18:54` and eventual popup clearance. No code
  diff, correlated service trace, or repeated regression proves the exact
  implementation cause.

- Exact function, state variable, event-delivery boundary, and permanent fix in
  `m111-pt-0037` remain unverified.

## M111 Feeder Panel J5 No Voltage From Missing J6 Power Wiring

Knowledge file: `docs/m111/knowledge/feeder-panel-j5-no-voltage-j6-power-missing.md`

### First Checks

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

### Evidence

- Project/revision-specific IO definition before and after correction, including CAN node, panel connector, and device-location description.
- Electrical drawing showing panel input, J6/J5 relation, polarity, fuse/protection, and harness part/revision.
- Meter record for named input and output endpoints, including mode/range, reference, power state, load, and exact values.
- Photos that identify physical node, panel revision, J5/J6 mating, and as-found harness routing before changes.
- CANIO input-state capture proving the intended sensor toggles after correction.
- Approved wiring/IO revision and repeated post-fix operation under the original condition.

### Exclusions

- Do not call the sensor faulty solely because it is dead on an unpowered connector.
- Do not exclude a local feed fault because board or `CAN-STATE` LEDs are active.
- Do not call CAN transport or firmware the primary cause without physical node identity and raw node/input evidence.
- Exclude package-slide, multi-package, conveyor-recovery, load, and throw branches unless their own movement or log symptoms appear.
- Do not close on the node-10 workaround alone; preserve the corrected mapping/wiring revision and post-fix sensor-state test.

### Examples

- None. `m111-pt-0034` supplies an operationally useful field conclusion and workaround, but the underlying drawing, endpoint measurements, and post-fix evidence are absent.

- `m111-pt-0034`: field staff report that node 11 panel J5 had no voltage, drawing review found J6 unwired, and node 10 was used temporarily. The exact build/document mismatch and permanent correction remain unverified.

## M111 Feeder Package-Tracking Alarms And Recovery Timeout

Knowledge file: `docs/m111/knowledge/feeder-sensor-position-package-slide-multi-package.md`

### First Checks

- Initial feeder classification branch.
  - Source-reported: changing light-curtain positions in `/etc/station_config/sensor.json` resolved the alarms.
  - Observed: package tracing reports both length and position checks false, unknown package detection, `length_sensor_state 0`, `LENGTH_SENSOR_ERROR`, and distinct `LOADING_ERROR` types `1` and `9`.
  - Open alternatives: physical sensor mounting/order, controller input state, or error-code/state-machine mapping.
- Recovery-wait branch.
  - Central control can report `RECOVER_CONVEYOR_ERROR_WAITING_SHUTTLE_AT_SITE` until a shuttle reaches the feeder error site.
  - Once present, robot 013 changes to force unload and normally exits the physical action in about 4-5 seconds.
- Stop-command timeout branch.
  - After `stop force unload action`, central starts a timer for `funcId: 14, funcValue: 1`.
  - `SEND_UDP_COMMAND_TIMEOUT` exactly 60 seconds later explains the one-minute state boundary; it does not prove one minute of physical unloading.
  - In the reviewed incident, robot 013 entered Emergency during recovery, emitted persistent CANopen index-`0x6064` read errors, then reconnected MQTT and reset CAN nodes. This is a time-aligned secondary branch, not a confirmed cause of the feeder alarms.

### Evidence

- Before/after `/etc/station_config/sensor.json`, deployed hash, and exact changed coordinates.
- Physical light-curtain order/position measurements and controller input transitions.
- Authoritative mapping from feeder error types and `0X01/0X09` to Chinese UI alarms.
- Post-fix feeder/central logs from controlled first- and second-section tests.
- Synchronized robot/recovery video plus raw UDP/CAN evidence for the `funcId 14` response.

### Exclusions

- Exclude a physically continuous one-minute force unload when the action ends after 4-5 seconds and only the acknowledgement timer continues.
- Exclude robot 013 as sufficient cause of the initial slide/multi-package alarm when feeder package-tracing errors occur first.
- Exclude sensor replacement until config-to-physical alignment and input transitions are checked.
- Exclude confirmed configuration root cause without a before/after diff, measured alignment, and post-fix repeat.
- Exclude workstation/WLED routing.

### Examples

- `m111-pt-0035`: video shows `供包机多包` at `17:13:57`, recovery waiting for a robot, and `供包机包裹滑动` at `17:14:57`. Feeder logs show error types `1` and `9` with invalid package-tracing state. Central logs show short force-unload windows followed by 60-second `funcId 14` timeouts. The source reports a `sensor.json` light-curtain-position fix, but the exact config change and post-fix proof are absent.

- `m111-pt-0035`: exact sensor coordinate error, error-code dictionary, post-fix recurrence result, and robot-013 stop-command failure cause remain unknown.

## M111 Lift Belt Motor Noise After Belt Removal

Knowledge file: `docs/m111/knowledge/lift-belt-motor-noise-red-blink-no-load.md`

### First Checks

1. Preserve the isolation boundary.
   - Removing the synchronous belt excludes the downstream belt, driven pulley, idlers, and conveyed load as the sole source of the remaining sound.
   - It does not isolate the motor from its output pulley, set screw, spacer, mount, drive electronics, phase wiring, encoder, or command profile.
2. Check the motor-side mechanical path first.
   - Power off and hand-turn the motor/output pulley.
   - Inspect output-pulley runout, set screw, shaft fit, spacer contact, motor bearing, mounting preload, and frame resonance.
   - Remove or substitute the output pulley when safe so that pulley contact is separated from an internal motor-bearing sound.
3. Check the loaded belt path independently.
   - Inspect belt tension and tracking, pulley alignment/runout, driven bearings, idlers, guard clearance, and load drag.
   - A downstream defect may amplify the loaded symptom even when it is not the source of the no-belt tone.
4. Check drive, feedback, and command behavior.
   - Capture exact command speed, direction, acceleration, reversal cadence, current/torque, encoder state, phase wiring, drive state, and error code on one timeline.
   - Decode a red blink only with the exact motor/drive model and vendor code table.
5. Close by controlled comparison.
   - Compare motor-side no-belt, belt-installed no-load, and representative loaded runs at the same commanded speed.
   - Swap one item at a time: output pulley, motor, cable/encoder, then drive.

### Evidence

- Exact motor and drive/controller model, firmware, and vendor blink-code table.
- Full red-blink sequence and same-window command, speed, current, torque, encoder, phase, and drive error data.
- Power-off hand-turn result and output-pulley/set-screw/runout/mount inspection.
- Belt tension/tracking, driven-pulley bearing, idler, guard-clearance, and load-drag measurements.
- Matched-speed known-good audio comparison with fixed microphone distance.
- One-variable-at-a-time motor, output-pulley, cable/encoder, and drive swap.
- Post-fix no-belt, belt-installed no-load, loaded, and continuous-script repeats.

### Exclusions

- Do not close on a pure downstream belt/load cause when a rotation-correlated tone remains after belt removal.
- Do not close on an internal motor defect merely because the belt was removed.
- Do not map a nearby green safety light to the source-described motor red blink.
- Do not infer overcurrent, encoder fault, phase loss, CANopen fault, or driver protection without the model-specific code or telemetry.
- Do not route this OmniSort lift module to Mantis solely because it is a handling mechanism.
- Do not route to workstation, scheduler, or conveyor-recovery logic without their own symptoms.

### Examples

- None. The reviewed evidence localizes the remaining tone to the motor-side test boundary, but no component root cause or fix is confirmed.

- `m111-pt-0032`: loaded operation has two visually/audio-aligned high-energy windows; after belt removal the exposed output pulley rotates with a repeatable tone. The downstream belt path is not the sole source of that remaining tone, while motor body, output pulley/mount, drive/feedback, and command profile remain unresolved.

## Lift-To-Feeder Transfer Detector Missing Or Uncommissioned

Knowledge file: `docs/m111/knowledge/lift-feeder-transfer-light-curtain-missing.md`

### First Checks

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

### Evidence

- Project/revision drawing, BOM, IO table, work instruction, commissioning checklist, detector model/manual, and process-versus-safety classification.
- Full transfer-interface photos before and after installation with readable device, bracket, connector, wiring, node/channel, and coverage identity.
- Named supply/ground/polarity measurements, indicator/alignment state, raw local output, controller/CANIO input, active level, debounce, and timestamps.
- Effective IO/config files and hashes, including detector location/order and `sensor.json` only when that branch applies.
- Synchronized parcel video, feeder/lift logs, detector edges, package-tracing state, alarm code/dictionary, and recovery sequence.
- Exact installation/change record plus repeated post-change parcel matrix, cycle count, restart/recovery result, and recurrence duration.

### Exclusions

- Do not call the detector missing from one annotated or incomplete photo without design and full-interface evidence.
- Do not claim the exact package-tracing mechanism without synchronized input/state logs or code/event semantics.
- Do not start with `sensor.json` position tuning while required physical presence and input coverage remain unproved.
- Do not route to feeder-panel J5/J6 power without named connector voltage/wiring evidence.
- Do not prioritize robot, scheduler, CAN, or communication branches without their own command, task, channel, or transport evidence.
- Do not treat the term `光幕` as proof of a safety-rated device.
- Do not call one reported normal supply result durable closure.

### Examples

- A source packet may report a required lift-to-feeder detector absent, parcel loss at a named transfer segment, and normal supply after detector installation. Together these facts support the missing/uncommissioned detection-boundary route operationally, while the exact design, input sequence, and durability remain to be proved.

- An annotated transfer photo without readable detector identity, wiring, design reference, package motion, alarm, or post-install state cannot distinguish omission from incomplete coverage, power/alignment/mapping failure, or an unrelated package-loss branch.

## RCS Dispatcher TCP Newline Framing Version Skew

Knowledge file: `docs/m111/knowledge/rcs-dispatcher-tcp-newline-framing-version-skew.md`

### First Checks

1. Reachability or connection lifecycle failure.
2. Sender omits, varies, or duplicates the agreed delimiter.
3. Receiver assumes one TCP chunk equals one message.
4. Receiver buffers but never sees the configured delimiter.
5. Receiver loses a partial remainder or fails to extract multiple messages
   from one chunk.
6. Sender and receiver builds implement different framing contracts after a
   partial branch update.
7. Frame is complete but JSON or action correlation is invalid.
8. Command succeeds internally but response/state transition is lost.
9. Build-environment or library behavior changed serialization; unconfirmed
   until binaries and bytes are compared.

### Evidence

- Exact RCS/Sort and dispatcher build IDs, configuration hashes, deployment
  times, and branch-to-artifact mapping.
- Logs for the first failed and first successful dispatcher command.
- Event packet capture showing direction, complete JSON, delimiter byte,
  action, and correlation fields.
- Post-alignment startup, restart, reconnect, retry, split-message, and
  back-to-back-message results.

### Exclusions

- Do not prioritize robot hardware, CAN, motor, or motion when dispatcher
  command retry is the first stable failure.
- Do not call a socket connection application-level success.
- Do not call Jenkins faulty without comparing the deployed artifacts.
- Do not infer M111 event bytes from the historical S287 capture.
- Do not call Ubuntu, Boost, missing LF, or the reported fix confirmed beyond
  the evidence boundary above.
- Do not fix framing mismatch with arbitrary retry counts or delays.

### Examples

- Historical S287 captures directly contain LF-ending exact JSON in one set
  and 1,097 no-LF exact JSON responses in another, including two successful
  `unRegisterRobots` response payloads. This confirms the reusable framing
  mechanism and the affected action family.

- `m111-pt-0165` is source-supported as a protocol/version compatibility
  incident. Missing LF in the M111 event and durable recovery after the
  reported dispatcher update remain unresolved because event traffic,
  complete build mapping, and post-fix logs are absent.
- Ubuntu and Boost changes remain an unconfirmed historical hypothesis.

## M111 Reported Position And Receive-slot Mismatch

Knowledge file: `docs/m111/knowledge/reported-position-receive-slot-mismatch.md`

### First Checks

1. Reproduce the candidate-selection result.
   - Record the recovery request, station, receive slot, robot candidates, and
     one rejection reason per candidate.
   - `没有空闲机器人` means no candidate passed the current eligibility
     filters; it does not prove that no robot is physically idle.
2. Reconcile position sources at one timestamp.
   - Keep physical pose, robot-reported pose, scheduler-normalized pose,
     overview rendering, and station receive-slot mapping as separate records.
   - Preserve coordinate frame, layer, map/config revision, producer timestamp,
     receive timestamp, and freshness for each record.
3. Check non-position eligibility gates.
   - Inspect online/heartbeat, emergency/fault, homed state, payload, current
     task, lock, reservation, station occupancy, capability, direction, layer,
     reachability, and battery constraints.
   - A robot can look idle in an overview while being correctly excluded by
     another gate.
4. Check station and handoff ownership.
   - Identify the expected receive-slot ID and its occupancy, reservation,
     parcel/task owner, and pending handoff state.
   - Do not infer the expected slot from a screenshot or robot proximity.
5. Audit forced-discharge cleanup.
   - Compare task, robot, slot, station, and parcel ownership immediately before
     forced discharge, at its terminal event, and at the recovery query.
   - Treat stale cleanup as a hypothesis until a retained state and its
     rejection effect are logged.
6. Separate UI projection and physical localization.
   - An overview screenshot proves only what that UI rendered at its displayed
     time. It does not prove physical pose, localization correctness, scheduler
     authority, or refresh freshness.
7. Keep feeder alarms on a separate branch.
   - Light-curtain and overlength alarms may trigger recovery, but they do not
     explain the no-candidate result unless the eligibility trace links them.

### Evidence

- Recovery operation/audit record with station, receive slot, request ID, and
  exact `没有空闲机器人` result.
- Full candidate list and reason-coded rejection for every robot.
- Robot telemetry and localization reports with coordinate frame and producer
  timestamps.
- Scheduler robot state, task/lock/reservation records, station occupancy, and
  receive-slot assignment using stable IDs.
- Overview payload/refresh metadata and the map or station-topology revision.
- Physical video or fixed reference confirming robot pose at the same event.
- Forced-discharge start/terminal records and ownership-release transitions.
- Feeder/light-curtain logs only to establish the upstream trigger and its
  lifecycle.

### Exclusions

- Do not treat `没有空闲机器人` as proof that all robots are physically busy;
  require the candidate list and rejection reasons.
- Do not call a receive-slot mismatch from overview geometry alone; require an
  expected slot ID and authoritative position records.
- Do not assign meaning to an orange band, color, or icon without the UI
  legend/state mapping for that revision.
- Do not use generated image alt text as pixel evidence; inspect the original.
- Do not call forced-discharge cleanup the cause merely because it preceded the
  symptom.
- Do not call localization, scheduler, station configuration, or robot hardware
  the root cause without the corresponding state or telemetry.
- Do not tune light-curtain or parcel-length thresholds to solve a no-candidate
  result unless logs show the same state drives eligibility.

### Examples

- `m111-pt-0036`: the current source revision states that M111 started at
  `15:16:53`, D002 joined startup forced discharge at `15:24:09`, and later
  feeder recovery reported `没有空闲机器人`; it also claims the overview showed
  a robot not at the station.
  - The original `M111-SITE-1` screenshot at
    `2026-04-09 16:33:54` visibly draws D002 with an orange top strip in the
    far-right horizontal lane between the A2-11 and B2-15 rows. D001 and D004
    appear in other lanes.
  - The screenshot does not label D002's expected receive slot, show physical
    pose, or expose scheduler eligibility. It contains D001, D002, and D004,
    not the D005 claimed by generated alt text.

- `m111-pt-0036` has no scheduler candidate trace, expected-slot mapping,
  robot telemetry, operation log, feeder log, stable task/parcel IDs, physical
  confirmation, analysis, root cause, fix, or retest.
- Use this case as a source-of-truth reconciliation and candidate-rejection
  diagnostic pattern. Do not present position mismatch, stale reservation,
  forced-discharge cleanup, localization, or feeder state as its confirmed
  root cause.

## Robot Direction Configuration Migration And Collision

Knowledge file: `docs/m111/knowledge/robot-direction-config-migration-collision.md`

### First Checks

1. **Incident identity and timeline**
   - Correlate robot IDs, source/target environment, add/import/replacement,
     restart, traffic release, command, localization, physical motion,
     collision, emergency stop, and damage.
2. **Direction semantics/reference frame**
   - Normalize every direction field, coordinate frame, station side, robot
     heading, command sign, and physical output before comparing values.
3. **Configuration provenance and persistence**
   - Record source value, destination expectation, current robot value,
     authoritative owner, write/readback path, persistence, revision, and any
     migration transformation.
4. **Version/schema/feature skew**
   - Compare central-control builds and all add/import/replace paths.
   - Determine how missing fields, defaults, unsupported schemas, stale values,
     and downgrade/upgrade are handled.
5. **Fail-closed release barrier**
   - Central control must expose/set/read back the required fields.
   - The robot or authoritative runtime must independently compare current and
     expected direction before motion and stop with an explicit error on
     mismatch or unknown state.
6. **Alternative collision branches**
   - Keep map/heading transform, localization pose, scheduler path/reservation,
     obstacle handling, command interpretation, embedded output, motor/wiring
     polarity, and mechanical interference open until one timeline
     discriminates them.
7. **Durable closure**
   - Verify both barriers separately with valid match, each mismatch,
     missing/stale/unreadable value, restart, add/import/replace, and
     downgrade/upgrade tests.
   - Then run approved isolated motion, staged shared traffic, repeated
     collision-free cycles, stop-behavior checks, and recurrence monitoring.

### Evidence

- Robot IDs, source/target project/layer/station, map/config revisions,
  physical pose/heading, and timestamped collision geometry.
- Before/after authoritative exports for walking direction,
  receiving/throwing orientation, expected value, current value, owner,
  persistence, and readback.
- M123/Mini Pro and M111/Mini Plus central-control build identifiers,
  schema/default rules, UI/API captures, and add/import/replace transaction
  records.
- Scheduler/RCS reservations/path, robot command, localization/pose,
  robot-motion, obstacle, emergency-stop, and collision-window logs.
- Original collision/damage media and approved isolated direction-test media.
- UI/API barrier and robot-side mismatch-stop implementation, negative tests,
  staged traffic test, repeated cycles, and recurrence window.

### Exclusions

- Do not call direction mismatch the confirmed root cause from a source
  narrative alone.
- Do not blame field operation alone when the system can silently accept
  hidden, missing, incompatible, or unreadable direction state.
- Do not call embedded motion control defective until expected, configured,
  commanded, and actual directions are compared in one frame.
- Do not exclude map/heading, localization, scheduler, command, motor/wiring,
  obstacle, or mechanical branches merely because direction is named.
- Do not infer storage ownership from an add-robot UI.
- Do not treat reboot, re-add, or a default display as proof of state change.
- Do not call UI parity or a proposed mismatch check a fix without independent
  readback, fault injection, safe stop, staged traffic, and recurrence proof.

### Examples

- `m111-pt-0057`: revision `365` confirms that the source reports an M111
  startup collision after M123Pro robot migration, damage to two
  anti-collision posts, reversed walking/receiving-throwing direction, a
  source-side add-robot/persistence analysis, and two proposed barriers:
  Mini Plus add-robot direction configuration and robot-side
  current-versus-expected mismatch stop.

- `m111-pt-0057`: no robot IDs, event geometry, direction exports, authoritative
  owner, control builds, incident logs/media, implementation, fault injection,
  staged retest, or recurrence evidence confirms the mismatch, collision
  mechanism, or either proposal as a deployed fix.

## M111 WRS Lift No Action After Rapid Second Scan

Knowledge file: `docs/m111/knowledge/wrs-lift-module-no-action-after-second-scan.md`

### First Checks

1. Keep the two parcel transactions separate.
   - Correlate the first unscanned/fallback parcel and the rapid second scan by barcode, container, parcel, task, destination, exception-slot, robot, and lift-command IDs.
   - A two-second interval makes busy/queueing contract, ownership release, and cross-transaction race plausible, not confirmed.
2. Locate the first missing gate.
   - Gate 1: did WRS/RCS emit the second D002 action after destination and resource selection?
   - Gate 2: did D002 acknowledge and enter the expected controller state?
   - Gate 3: did motor/IO/sensor and the physical parcel execute the acknowledged action?
   - If Gate 1 is absent, stay in task/reservation/exception-slot logic. If Gate 2 is absent, inspect controller/RF/CAN. If Gate 3 is absent, inspect interlock, motor, IO, sensor, and parcel seating.
3. Audit fallback resource state.
   - Verify target exception-slot occupancy/capacity, eligible robot set, reservations, and release of the previous parcel's ownership.
   - Determine whether a second scan is allowed, queued, rejected, or raced while the first fallback/throw remains active.
4. Interpret UI state narrowly.
   - `完成抛送货品`, a green status icon, normal-looking voltage, and not-restarting/not-locked prove only the displayed row at an unknown refresh time.
   - Without timestamp and transaction identity, the row cannot prove module health, module failure, the no-action moment, or stale backend state.
5. Localize the one-minute timeout.
   - Preserve popup text and request ID, then map the deadline and retry to frontend, WRS, RCS, gateway, module command, or another service.
   - One minute is not automatically a module or CAN timeout.

### Evidence

- WRS/RCS/SAS/frontend/gateway timeline from first scan through popup, with stable parcel/task/request IDs.
- Both parcel barcodes/containers, destinations, exception slots, robot candidates/reservations, and ownership transitions.
- D002 command send, ack, state transition, retry, timeout, controller, motor, IO, and sensor records.
- RF/CAN heartbeat, command/response, state and error evidence only after command issuance is proved.
- Screenshot or exact log text of the timeout popup and its request/service identity.
- Timestamped physical video or sensor trace showing lift receipt, parcel seating, motor action, release, and final disposition.
- Documented back-to-back scan/busy contract, implemented fix, and repeated controlled two-parcel retest.

### Exclusions

- Do not diagnose CAN from `system_area: CAN`, an RF address, or module name alone.
- Do not call the module healthy because voltage, restart, lock, or green status looks normal.
- Do not call the module faulty because the row says `完成抛送货品`.
- Do not claim stale ownership, reservation, or busy state without correlated WRS/RCS evidence.
- Do not blame operator timing before the documented busy/queueing contract is known.
- Do not treat the popup as visually confirmed when only source prose reports it.
- Do not claim jam, sensor failure, or mis-seated parcel without physical/controller evidence.
- Do not claim closure without an implemented fix and repeated two-parcel retest.

### Examples

- `m111-pt-0039`: source reports an unscanned parcel at 15:13:47 rerouted from a layer-3 unread exception slot to layer 2 because layer 3 had no robot; at 15:13:49 another parcel was scanned/delivered, the lift received it but did not act, and a popup appeared about one minute later. A separate untimestamped screenshot shows D002 on layer 2 at 56.1V with `完成抛送货品`, restart `否`, and lock `否`; it cannot be assigned to either parcel.

- `m111-pt-0039`: command issuance, acknowledgement, physical action, timeout owner, parcel/task identities, resource state, recovery, root cause, fix, and controlled retest are all missing.

## WRS Return-plan Cross-system Identity Mismatch

Knowledge file: `docs/m111/knowledge/wrs-return-plan-fixed-system-id-mismatch.md`

### First Checks

1. Correlate one business object.
   - Bind create response ID, list/query row ID, activation path ID, database
     key, service correlation ID, and timestamps.
2. Compare every creation ingress.
   - Capture Excel-derived and direct API payloads separately with caller,
     authenticated tenant/site/project context, response, and object ID.
3. Reconstruct identity/configuration precedence.
   - Check request field -> authenticated context -> site mapping ->
     environment/config -> database setting -> code default/fallback.
   - Read back the winning value from the running service.
4. Trace persistence and projection.
   - Compare service assignment, stored row, cache/event, query API, and UI
     execution-system value for the same object version.
5. Trace activation independently.
   - Capture object owner/state, guard, authorization/validation, mutation,
     emitted event, HTTP result, retry, and rendered message.
   - Keep owner mismatch, independent business rejection, backend exception,
     and transport/request cancellation as separate branches.
6. Bind source to runtime.
   - Record repository/commit, changed key, artifact, deployment target,
     process revision/start, loaded environment, and config/cache generation.
7. Retest and remediate.
   - Create fresh objects through every supported ingress, verify identity and
     transition, then define migration/quarantine/recreation for stale rows.
   - Run a different-site negative test to detect cross-deployment leakage.

### Evidence

- Creation payload, response, object ID, API schema, and authenticated context.
- Query response plus database/cache value for the same object/version.
- Activation method, status, response body, backend guard/log, and correlation.
- Config-precedence trace and effective runtime value.
- Old/new code or config, commit, build, deployment target, process revision,
  and loaded environment/cache generation.
- Fresh Excel/API positive tests, other-site negative test, and stale-row
  handling result.

### Exclusions

- Do not start from robot, feeder, or physical WRS branches when the first
  observed divergence is an application object's execution-system identity.
- Do not classify the activation failure as browser/network or backend business
  rejection without status, response, and correlated logs.
- Do not call the identity mismatch causal without joining the same object and
  activation guard/reason.
- Do not ask an operator to change a field that the supported schema does not
  expose; first identify the authoritative derivation layer.
- Do not treat a source fix note as deployed proof without running identity and
  a marked post-change test.

### Examples

- `m111-pt-0038`: an M111-source screenshot shows one `未激活` row whose
  `执行系统` projection is `M115`; another screenshot shows `激活失败` and
  URL `/api/return-plans/1/activate`. These are confirmed observations only.

- `m111-pt-0038`: the source attributes the incident to a fixed code/config
  value and says rebuild resolved it. Missing object correlation, request and
  response evidence, persistence, activation reason, code/config diff, running
  identity, and retest prevent confirmation of the causal chain or fix.

## M111 WRS Timeout Rollback Versus Physical Parcel Delivery Divergence

Knowledge file: `docs/m111/knowledge/wrs-timeout-rollback-physical-parcel-divergence.md`

### First Checks

1. **WRS rollback is real and locally expected**
   - Confirm the timeout and rollback transaction in service/API/database state.
2. **Deadline is not propagated**
   - RCS receives parcel identity but no authoritative absolute expiry/deadline.
3. **Deadline is propagated but not enforced at the decisive point**
   - RCS may check too early and still throw normally after expiry.
4. **Late terminal event is not idempotent or compensated**
   - Normal completion arrives after rollback and is silently accepted.
5. **Cross-service identity or ownership diverges**
   - WRS, feeder, robot, and RCS terminalize different parcel/task identities.
6. **Stored state is correct but UI is stale**
   - Keep open until API/database values are aligned to the visible UI transition.
7. **Physical feedback or destination is wrong**
   - Requires barcode/task/port evidence; an unlabeled handheld frame is insufficient.

### Evidence

- One stable return-box, barcode, parcel, task, station, robot, destination, and
  transaction/version tuple across WRS and RCS.
- WRS timeout and rollback transaction plus before/after API/database counters.
- RCS deadline receipt, final throw-time expiry decision, destination, and terminal
  acknowledgement for the same tuple.
- Labeled physical destination and a transcript if spoken details affect diagnosis.
- Exact payload/code/version and repeated pre/post-deadline recovery/retry evidence.

### Exclusions

- Exclude pure UI display defect only after backend values remain correct through
  the same transition.
- Exclude operator error when the permitted recovery path exposes a missing
  deadline, ownership, idempotency, or compensation invariant.
- Exclude sensor/mechanical root cause without correlated feedback and stable IDs.
- Exclude a claimed normal or exception destination when the media has no port label.
- Exclude the exact four-minute timing when only the shorter video clock is available.
- Exclude untranscribed speech as evidence; obtain a transcript when spoken details
  would change parcel identity, timing, destination, or fix confidence.
- Exclude permanent fix closure from a source solution statement alone.

### Examples

- `m111-pt-0104`: reviewed video directly changes `sku002/upc002` from
  `50/42/2/6/0` to `50/44/0/6/0` while showing WCS timeout processing and later
  physical movement. Both states sum to `50`, proving that aggregate arithmetic
  can remain balanced while physical/logical consistency is still unresolved.

- `m111-pt-0104`: no stable parcel/task identity, labeled destination, WRS/RCS
  transaction logs, backend snapshot, payload/code/version, post-fix repeated test,
  reconciled four-minute timing, or audio transcript is available. Root cause and
  fix therefore remain unconfirmed.
