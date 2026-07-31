# Ant 3 Test Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Ant 3.0 ALLCAN Power And DM Camera Knowledge

Knowledge file: `docs/ant-3-test/knowledge/allcan-power-and-dm-camera.md`

### First Checks

1. Separate DM decode performance from ALLCAN power reset.
   - `ant-3-test-pt-0082` / `0083` contain DM camera stop/decode investigation. Case `0083` supplies the screenshot statistics near `25 ms` for ALLCAN-DM and `22 ms` for Huaray. Case `0082` supplies a separate raw 3 m no-read event and only a qualitative Huaray comparison; do not transfer `0083` timing statistics into `0082`.
   - `ant-3-test-pt-0127` is a power/reset case, not a decode-speed case.
2. For ALLCAN/camera simultaneous communication errors, inspect 24V rail first.
   - `ant-3-test-pt-0127`: oscilloscope captured CAN1 24V output dropping from `24.4V` to `8.8V` for `10ms` during initialization.
   - Power board reboot was mostly excluded by comparison. Full SocketCAN
     decode proves ALLCAN node `0x10` emitted boot-up heartbeat `00`, then
     returned to operational `05`, while the wider bus remained continuous.
3. Inspect mechanical mounting and exposed copper before replacing software.
   - `ant-3-test-pt-0127` final cause: ALLCAN-4 mounting-area trace/exposed copper shorted to vehicle body through a copper standoff.
   - Fix: replace ALLCAN-4.
4. For DM camera stop, inspect both decode timing and robot-motion command context.
   - If DM no-read occurs at high speed, compare scan result count, `decode_time`, speed, command path, and braking route.
   - Do not blame ALLCAN-DM solely from one no-read unless Huaray/other camera comparison and CAN timing support it.
5. Decode CAN before separating no-read from power/reset.
   - `ant-3-test-pt-0083` pcapng is SocketCAN link type `227`, not unusable
     data. Full decode covers `1,389,854` `can1` frames.
   - In the DM-lost +/-5 s window, `23,133` frames remain continuous with a
     maximum `6.305 ms` gap, no CAN error frame, and only operational `05`
     heartbeats. This excludes broad CAN outage and node reboot in that
     window, but does not define every PDO/status signal.
   - In the separate `pt-0127` power case, node `0x10` boot-up during a
     pending firmware SDO, followed by timeout/NMT/recovery, is positive local
     reset evidence rather than broad-bus outage evidence.

### Evidence

- Oscilloscope capture of CAN/ALLCAN 24V rail during initialization and movement.
- ALLCAN board mounting photos, screw/standoff contact points, and exposed copper inspection.
- NXP log around ALLCAN/camera communication errors and reset markers.
- CAN pcap showing heartbeat/state before and after ALLCAN reboot.
- Camera decode-time statistics, scan-result counts per DM code, robot speed, and route context.

### Exclusions

- If 24V stays stable during initialization, do not use the ALLCAN mounting-short branch.
- If ALLCAN-4 and camera both reset together, inspect shared power/board first before decode algorithm.
- If only scan count drops while power and heartbeat are stable, route to vision/media + robot-motion decode branch.
- If Huaray camera works at the same DM code and speed, treat ALLCAN-DM performance or integration as higher probability.
- Do not treat `tcpdump: UNSUPPORTED` as evidence that pcapng is unusable;
  decode SocketCAN link type `227` structurally.
- In a scan table for an aborted command, distinguish missed, traversed codes
  from later untraversed zero rows before blaming every zero-count floor code.
- Continuous traffic and operational heartbeats exclude broad outage/reboot
  only. Keep `0x190` 06/07/06 and other undefined fields unnamed without a
  producer dictionary.
- Conversely, a node-specific heartbeat `00` boot-up amid continuous wider
  traffic positively supports that node's local reset. Do not generalize it
  into a whole-bus failure.

### Examples

- `ant-3-test-pt-0127`: ALLCAN-4 and Huaray camera communication errors during
  initialization; CAN1 24V dropped from `24.4V` to `8.8V` for `10ms`;
  SocketCAN proves node `0x10` boot-up and recovery without a broad bus outage;
  video proves camera fill-light state loss. The source final cause was exposed
  copper near the ALLCAN-4 mounting area shorting through a copper standoff.
  ALLCAN-4 and nylon-standoff replacement are recorded actions, but post-fix
  acceptance evidence is missing.
- `ant-3-test-pt-0083`: high-speed ALLCAN-DM investigation records decode-time statistics and missing scan results in MOVE windows; source does not reduce it to board power failure.

- `ant-3-test-pt-0082`: the abnormal stop is directly proven by NXP. What
  remains unresolved is the initiating physical/integration cause and durable
  closure; scan-rate optimization and controlled comparison are still open.

## Ant 3.0 ALLCAN-4 Copper Standoff Insulation Short

Knowledge file: `docs/ant-3-test/knowledge/allcan4-copper-standoff-insulation-short.md`

### First Checks

1. Treat physical spark/smoke as a hardware safety branch first and quarantine
   the affected robot and board.
   - `ant-3-test-pt-0125`: power cabin smoked and ALLCAN-4 was confirmed burned.
   - A replacement ALLCAN-4 sparked again when lift motor rotation began during `init+move`.
2. Inspect both PCB faces, board mounting, insulation, chassis clearance, and
   carbonized damage before software or CAN protocol.
   - The recorded cause says the ALLCAN-4 fixed-hole position used a copper standoff.
   - The copper standoff pressed through the ALLCAN-4 insulation layer and exposed internal routing.
   - The recorded fix was replacing the copper standoff with nylon material.
3. If ALLCAN-4 and camera reset together, check shared power before camera decode.
   - `ant-3-test-pt-0127`: ALLCAN-4 power indicator dropped/restarted and the camera bottom fill light turned off during initialization.
   - Oscilloscope evidence recorded CAN1 24V dropping from `24.4V` to `8.8V` for `10 ms`, while a normal Ant comparison stayed stable.
   - NXP showed camera `gvsp/gvcp poll timeout`, `failed to get heartbeat status`, and `ALLCAN firmware version read fail for node 10`; these are symptom alignment, not a replacement for the physical short evidence.
   - Full SocketCAN decode shows node `0x10` changing from pre-operational
     `0x7f` to boot-up `0x00`, then operational `0x05`, while wider CAN
     traffic remains continuous and no CAN error frame occurs.
   - Full video decode shows repeated camera fill-light bright/dark
     transitions. It supports device power-state loss but is not synchronized
     to CAN or the scope and cannot prove exact causality.
4. Separate static supply voltage from motion-coupled short.
   - Static input was recorded as `25.0V` and other electrical parts were reported normal.
   - A local short can still appear only during lift motor start, vibration, board flex, or harness movement.
   - Before powered reproduction, measure named board-to-standoff/chassis
     continuity and insulation resistance; then capture rail voltage and
     current at the triggering motion transition.
5. Treat "can run normally" as risk masking.
   - `ant-3-test-pt-0125` says another Ant sparked during initialization but could run.
   - The source suspected 10 recently debugged Ant robots might all have the same spark symptom.
6. Keep CAN evidence as confirmation/follow-up.
   - A node-local heartbeat `00` boot-up amid continuous traffic is reset
     evidence, not a generic CAN protocol failure.
   - In `pt-0127`, the node `0x10` firmware request is followed by boot-up,
     SDO timeout abort, NMT start, and operational recovery.
   - Do not route this primarily as a CAN protocol fault when the source rail
     dip and mounting-short evidence explain the local reset.
7. Separate corrective action from closure.
   - Replacing only ALLCAN-4 can reproduce the fault when the metal mounting
     mechanism remains.
   - Remove charred boards from service; carbonized material may remain
     conductive.
   - Nylon hardware must be followed by repeated loaded `init+move`, insulation
     and chassis-continuity, rail/current, board-temperature, and no-arc checks.

### Evidence

- As-found mounting-face and board-underside photos showing copper standoff,
  screw/washer stack, insulation damage, exposed trace, and chassis clearance.
- Continuity/insulation-resistance measurement from standoff/frame to the exposed ALLCAN-4 trace or board ground.
- Oscilloscope or power-rail capture during `init+move` and lift motor start.
- CAN pcap/candump around the spark, including heartbeat/NMT/state before and after the event.
- NXP/system logs around lift homing, move command, reset markers, and ALLCAN communication state.
- Post-fix evidence: nylon standoff installed, repeated `init+move`/lift-motion retest, and same-batch fleet inspection result.
- Schematic, PCB layout, BOM, and readable component marking for the damaged
  part and exact short-current path.

### Exclusions

- Do not start with firmware, CANopen state, or ALLCAN protocol when there is visible spark/smoke and a recorded mounting-insulation cause.
- Do not classify shared ALLCAN-4/camera reset as camera decode failure when a 24V dip and mounting short evidence exist.
- Do not clear the issue only because ALLCAN-4 static input voltage is `25.0V`.
- Do not treat normal robot operation after sparking as proof of safety.
- Do not claim that the current video visibly proves the arc or smoke.
- Do not use the recovered component-side board image as proof of the
  standoff-to-trace path or exact component identity.
- Do not reuse a visibly charred board merely because it still functions.
- Do not treat nylon replacement as verified closure without post-fix
  insulation, chassis-continuity, loaded-motion, current, and thermal checks.
- Do not merge this with ALLCAN-DM decode-speed/no-read cases unless evidence shows the same power or mounting short branch.
- Do not treat `tcpdump: UNSUPPORTED` as an evidence gap for SocketCAN
  linktype `227`; structurally decode CAN ID, DLC, payload, heartbeat, NMT,
  error flags, and timing.
- Do not infer a whole-bus outage from one node boot-up when the rest of the
  bus remains continuous and error-free.
- Do not close fleet risk until the suspected same-batch Ant robots are inspected or retested.

### Examples

- `ant-3-test-pt-0125`: Ant 3.0 `K7A30AN` smoked in the power cabin after `init+move`; ALLCAN-4 was found burned. After board replacement, the source reports another spark at lift-motor start. The original image independently confirms localized board damage, while the fully reviewed video does not visibly resolve the reported arc. Follow-up records the copper-standoff insulation-puncture mechanism and nylon replacement as the source conclusion and action, not independently measured electrical closure.
- `ant-3-test-pt-0127`: Ant 3.0 `K7A24AN` showed ALLCAN-4 and Huaray camera communication errors during initialization. The ALLCAN-4 power indicator dropped/restarted and the camera bottom fill light turned off. Source oscilloscope evidence recorded CAN1 24V dropping from `24.4V` to `8.8V` for `10 ms`; final cause was exposed copper near the ALLCAN-4 mounting fixed-hole area shorting through a copper standoff. The recorded action was replacing ALLCAN-4 and replacing the copper standoff with nylon material.

- `ant-3-test-pt-0125`: both current-source assets are recovered and reviewed.
  Remaining gaps are as-found mounting-face/underside evidence, schematic/BOM,
  continuity or insulation measurement proving the contact path, rail/current
  capture, raw CAN/NXP logs, nylon-installation evidence, repeated post-fix
  loaded-motion and thermal checks, and same-batch fleet inspection results.
- `ant-3-test-pt-0127`: pcap and both videos are fully decoded. Remaining
  gaps are raw oscilloscope export/synchronization, continuity or insulation
  measurement proving the contact path, before/after nylon-installation
  evidence, post-fix repeated `init+move` evidence, and same-batch fleet
  inspection results.

## Ant 3.0 Boost Output Overcurrent Under Slope Load And Low SOC

Knowledge file: `docs/ant-3-test/knowledge/boost-output-overcurrent-low-soc-slope.md`

### First Checks

1. Battery sag/internal resistance branch.
   - Compare terminal voltage under the same current pulse, SOC, battery age,
     temperature, and battery identity.
2. Boost limit/threshold/calibration branch.
   - Retrieve output-current threshold, blanking time, firmware, ADC/current
     calibration, and protection-state transition.
3. Downstream drive-demand branch.
   - Align motor torque with boost current and output-voltage sag. Reviewed
     cycles approach or exceed 100% motor torque.
4. Mechanical margin branch.
   - Check actual load, slope, tires/contact, rolling resistance, axle/bearing
     drag, and unit-to-unit assembly variance.
5. Restart/power-consequence branch.
   - CAN sync loss plus node boot-up proves a restart sequence after the load
     event. Without a protection-state log it does not prove boost protection,
     power loss, manual cycling, or which upstream branch initiated it.

### Evidence

- Official beep-code table, current threshold, blanking time, firmware, and
  protection-state log.
- Calibrated board-input and board-output voltage/current waveform at shutdown.
- Battery identity, age, internal resistance, cell consistency, temperature,
  and controlled battery/board/robot swap matrix.
- Mechanical resistance and exact load/slope verification.
- Corrective action and repeated post-fix acceptance test above and below 70%.

### Exclusions

- Do not route to ALLCAN-DM/camera diagnosis without camera or decode evidence.
- Do not declare measured 15-23.391 A samples to be above threshold without
  the specification; higher samples occurred without immediate restart.
- Do not infer a board defect from low SOC correlation alone.
- Do not call K17A30 a clean normal control after its documented 62% event.
- Do not treat pre-event heartbeat/state `05` as exclusion of transient
  overcurrent protection.
- Do not say the beeps came from the boost board based on audio alone.
- Do not say a protection action caused the restart based only on CAN sync loss
  and boot-up; those frames prove sequence, not initiating mechanism.
- Do not name `0x2FB[4:6]` or transfer this mapping across firmware without
  validation.

### Examples

- No component-level root cause is confirmed. The reviewed evidence does
  confirm the event pattern: high motor demand and boost load transient at low
  SOC, followed by CAN restart sequences in the long sessions.

- `ant-3-test-pt-0128`: the source calls the five-beep event boost output
  overcurrent and records increased risk below 70% SOC, but battery, boost
  threshold/calibration, downstream demand, and mechanical margin remain
  unresolved without controlled swaps and calibrated waveforms.

## Ant 3.0 Bumper Bracket Fastener Fracture

Knowledge file: `docs/ant-3-test/knowledge/bumper-bracket-fastener-fracture.md`

### First Checks

1. Identify the failed object.
   - Screw head or shank fracture, removed/loose fastener, pulled or rotating
     insert/standoff, damaged thread, cracked boss/bracket, or design feature.
   - Record the exact location and preserve the joint before disassembly.
2. Separate fracture mechanisms.
   - Single impact overload: fresh bumper/contact marks, local deformation, and
     a matching event history.
   - Fatigue/vibration: progressive macro features, repeated load history,
     clamp loss, fretting, or repeat failure at the same location.
   - Installation torsion or preload error: fracture location near the head or
     first engaged thread, excessive/low torque, cross-threading, bottoming,
     inadequate engagement, wrong stack, or tightening-sequence error.
   - Material/environment: wrong property class, coating/heat-treatment issue,
     corrosion, or hydrogen embrittlement; require part/lot and fracture or
     laboratory evidence.
3. Inspect the joint and load path.
   - Check screw specification, washer/spacer stack, threadlocker, engagement,
     counterbore, insert, bracket flatness, alignment, clearance, adjacent
     fasteners, contact marks, prying, shear, and over-constraint.
   - Red witness paint proves only a visible mark unless an as-built or
     before/after reference demonstrates movement. It does not prove torque.
4. Correlate operational context.
   - Review collision, bumper trigger, emergency stop, transport/drop,
     vibration, load, and task history around the earliest confirmed failure.
   - Logs can prioritize a load branch but cannot determine fracture mode.
5. Evaluate fleet risk and closure.
   - Inspect the same location across the same BOM, supplier, assembly lot, and
     serial range; repeated same-location failure raises design/process risk.
   - A replacement screw is not closure. Verify the corrected joint under the
     original impact/vibration/load path and reinspect movement, cracks,
     loosening, alignment, and torque evidence.

### Evidence

- In-situ location map and scaled macro photos of the failed joint, then both
  fracture halves or recessed remnant without cleaning or grinding.
- Exact screw/bolt part number, dimensions, property class, coating, thread
  engagement, washer/spacer stack, threadlocker, and bracket/insert drawing.
- Approved torque and tightening sequence, calibrated-tool record, assembly
  traceability, and genuine before/after witness-mark comparison.
- Collision/bumper/transport/drop/vibration/task history and physical contact
  or deformation evidence in the same window.
- Same-position known-good and same-lot inspection results.
- Repair details and repeated controlled load/impact/vibration/motion retest
  with measurable acceptance criteria.

### Exclusions

- Do not route primarily to CAN, ALLCAN, boost, camera, power, or firmware
  without aligned electrical/software symptoms.
- Do not infer collision or fatigue from a single overview photo.
- Do not infer applied torque or fastener movement from red paint alone.
- Do not classify fracture mode from a blurred or unscaled recessed surface.
- Do not turn manufacture date, document date, or photo EXIF time into failure
  time without a source statement or aligned event record.
- Do not clear fleet risk from one repaired unit without same-position sampling.

### Examples

- None. The current reviewed evidence does not confirm the failed object,
  fracture mode, root cause, corrective attribution, or fleet extent.

- An Ant 3.0 bumper-bracket record reports a fixed-screw fracture. Identity and
  bracket overview images localize one abnormal recessed fastening point, but
  absent remnants, fracture close-ups, joint/process specifications, aligned
  event history, comparison units, and retest keep every causal branch open.

## Drive-Wheel Slip During In-Place Rotation

Knowledge file: `docs/ant-3-test/knowledge/drive-wheel-slip-rotation-floor-depression-control-tuning.md`

### First Checks

1. Surface or tire friction is low.
   - Dust, oil, coating, wear, tire contamination/hardening, tape material, or a
     transition edge reduces transferable torque.
2. Drive-wheel normal load/contact is insufficient.
   - Floor profile, wheel height/travel, suspension/preload, chassis attitude,
     or load distribution partly unloads a drive wheel.
3. Command or control exceeds the available friction envelope.
   - Startup/deceleration acceleration, jerk, torque, or yaw gains provoke slip
     or fail to settle after it.
4. Left/right drive behavior is asymmetric.
   - Tire diameter/condition, wheel height, motor/gear/bearing drag, encoder
     feedback, or mechanical looseness differs by side.
5. Pose/reference behavior contributes to apparent error.
   - Barcode/pose timing, heading estimation, or reference transitions diverge
     from physical yaw.
6. Intervention attribution is confounded.
   - Firmware, parameters, surface strips, tire/contact, and wheel-height changes
     cannot be credited without matched one-variable A/B data.

### Evidence

- Synchronized target/actual pose, yaw, wheel speed, encoder, current/torque,
  controller-phase, and event-marker data.
- Exact floor profile/flatness and surface-condition measurements at suspect
  and known-good points.
- Tire state plus drive-wheel height, travel, preload/contact force, chassis
  attitude, and load distribution.
- Exact firmware/parameter identities and a one-variable matched A/B record.
- Repeated numeric acceptance results across direction, load, tire, floor, and
  battery boundaries.

### Exclusions

- Negative `heading` does not by itself prove wheel slip or low friction.
- Visible wheel spin proves traction-transfer failure, not whether friction,
  normal load, command torque, or drive mechanics caused it.
- An unscaled floor photo does not prove a depression, friction coefficient,
  wheel suspension, or treatment effectiveness.
- Do not prioritize CAN/power/reset without aligned heartbeat, voltage, reset,
  or communication evidence.
- Do not prioritize localization alone when direct wheel/body mismatch exists,
  but retain pose/reference checks until synchronized data excludes them.
- Do not treat firmware update, tape, wheel-height adjustment, or control tuning
  as successful remediation without controlled implementation and acceptance
  evidence.

### Examples

`ant-3-test-pt-0122`, Ant 3.0 `K17A28AN`: direct media confirms one
wheel-spin/body-response mismatch, which establishes failed traction transfer
during that interval.

For the same case, the 109 lag, 110 overshoot, floor-depression mechanism, and
all remedy attribution remain unconfirmed beyond source claims and a short
error screenshot. Diagnose traction, normal load, control demand, drive
asymmetry, and pose reference with synchronized and controlled evidence.

## Lift Home Sensor Gap And Tolerance Misalignment

Knowledge file: `docs/ant-3-test/knowledge/lift-home-sensor-sheetmetal-gap-misalignment.md`

### First Checks

1. Correlate both sides at the same motion phase.
   - Record physical sensor indicators, raw controller inputs, MQTT fields, command state, and timestamps together.
   - A single screenshot proves displayed values, not device identity, sampling alignment, or causal order.
2. Check geometry and design margin before protocol diagnosis.
   - Measure both sensor-target gaps, sensor and target heights, bend dimensions/angles, fastener adjustment, and installation datum.
   - Design to the documented stable detection range with full tolerance and environmental margin; do not use maximum working distance as the nominal target.
3. Check both gap extremes.
   - Too large: no trigger or intermittent trigger.
   - Too small: mechanical contact, probe damage, stuck behavior, or reduced tolerance to runout.
4. Check dual-side motion and coupling.
   - Mark and measure coupling/clamp position, lift skew, and side-to-side transition timing.
   - Coupling slip remains only a hypothesis until position, torque, or witness-mark evidence supports it.
5. Check the electrical input path if geometry is within specification.
   - Compare sensor power, indicator, connector, wiring continuity, input channel, raw IO, and MQTT mapping.
6. Check homing sequence and sample phase last.
   - Confirm the expected retreat distance and when each sensor should transition; inspect firmware/CAN only when physical and electrical checks do not explain the mismatch.

### Evidence

- Approved sensor specification and drawing revision, including stable range, tolerance stack, and environmental margin.
- Calibrated as-found measurements for both gaps, sensor/target heights, bend geometry, and coupling position.
- Timestamp-aligned physical indicators, raw input values, MQTT values, command state, and motion position.
- Controlled gauge/fixture or target-movement test for transition point and hysteresis on each sensor.
- Before/after measurements and repeated homing under representative load and temperature.

### Exclusions

- Do not call different MQTT booleans a reporting or firmware fault until physical indicators and raw inputs are aligned by timestamp.
- Do not infer exact millimeters or side identity from unscaled or inconsistently captioned photos.
- Do not treat maximum working distance as a stable nominal design point.
- Do not claim coupling slip without position, torque, witness-mark, or synchronization evidence.
- Do not treat a proposed gap range as closure until it is approved by specification/drawing and validated across tolerances.
- Do not close after a one-side adjustment; verify both sides, no contact, synchronous transitions, and repeated homing.

### Examples

- `ant-3-test-pt-0124`: the current source records a front-true/rear-false lift-origin mismatch after homing and a `10 mm` retreat. Original photos support asymmetric geometry. A cited report records a nominal `2.5 mm` gap, a quoted stable range of `0~2.1 mm`, side-height values `23.77 mm` and `27 mm`, and recommends `1.5~2.0 mm`; these numbers and the coupling contribution remain report claims because no calibrated as-found record or post-fix validation was supplied.

- `ant-3-test-pt-0124`: exact device/time correlation, calibrated side measurements, sensor damage, coupling contribution, approved drawing/specification, and repeated post-fix homing remain unknown. The report also has conflicting side labels and internally inconsistent gap ranges, so fresh measurement is required.

## Ant 3.0 Lift Direction-Sign Chain And NXP Mapping

Knowledge file: `docs/ant-3-test/knowledge/lift-motor-direction-nxp-firmware.md`

### First Checks

- `semantic/reference`: expected operation, homing phase, or shaft viewing end is wrong or ambiguous.
- `NXP axis sign`: command sign, axis map, version migration, homing/move convention, or duplicate inversion differs.
- `CANopen effective state`: target sign/scaling, `0x607E`, save/persistence, wrong node, or runtime override differs from displayed UI.
- `identity/topology`: command, node, drive serial, visible motor label, harness, or mechanism is misidentified.
- `electromechanical parity`: phase/wiring, mounting, gearbox, belt, screw, coupling, or assembly reverses the sign.
- `visual ambiguity`: camera motion/viewpoint or missing shaft marker/output datum prevents a valid direction comparison.
- `intervention attribution`: firmware, parameters, wiring, and mechanism changed together or lack deployed-identity and post-fix proof.

### Evidence

- Exact command, expected/actual output, time, motion phase, load, and limit state.
- NXP log and CAN trace with target position/velocity sign, units/scaling, node, and response.
- Event-time SDO upload/download and reset-persistent readback for `0x607E` and related objects.
- NXP branch/commit/binary hash, deployed identity, and direction-related diff.
- Authoritative axis/node/drive/motor/mechanism map and drive serials.
- Fixed-viewpoint shaft-marker and lift-output video synchronized to the command.
- Wiring/pinout and transmission-parity record.
- One-variable before/after comparison and repeated acceptance under bounded conditions.

### Exclusions

- Do not treat a displayed `polarity=reversed` value as proof of effective incident state or correct end-to-end sign.
- Do not treat drive `softwareVersion(0x100A)` as NXP firmware identity.
- Do not call upward or downward motion wrong without the command expectation and clip phase.
- Do not compare clockwise/counterclockwise across different shaft ends or moving camera viewpoints.
- Do not map a visible component label to a CAN node without topology.
- Do not confirm an NXP root cause or fix from a source resolution statement without diff, deployment identity, controlled retest, and acceptance evidence.
- Do not repeatedly toggle polarity, swap phases/connectors, or add firmware inversions before tracing the chain; masked double inversion can make homing unsafe.
- Keep lift-origin sensor geometry, chassis traction, and ALLCAN power faults separate unless their own evidence is present.

### Examples

`ant-3-test-pt-0123` contributes the method, not a confirmed root cause:

- Current source says direction was opposite after initialization, compares lift-up shaft direction between `Bate` and `3.0.0`, and says an NXP update solved it.
- Two original configuration screenshots visibly show different drive serials but matching `Nodeid 3`, `polarity reversed`, `softwareVersion 26031501`, and `homingMethod 35`.
- One fully decoded clip directly shows upward lift output around `13-15s`, but no command or expected sign.
- Another fully decoded clip shows `Drive Motor / 0X02`; it does not prove `Nodeid 3`, lift-axis identity, or version-dependent shaft direction.

- `ant-3-test-pt-0123` lacks command/CAN/NXP traces, event-time readback, topology, fixed shaft reference, firmware diff/deployment, and controlled post-fix results; firmware causality and closure remain unknown.
