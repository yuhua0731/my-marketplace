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

1. Treat physical spark/smoke as a hardware safety branch first.
   - `ant-3-test-pt-0125`: power cabin smoked and ALLCAN-4 was confirmed burned.
   - A replacement ALLCAN-4 sparked again when lift motor rotation began during `init+move`.
2. Inspect board mounting and insulation before software or CAN protocol.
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

### Evidence

- Close-up photo of ALLCAN-4 mounting hole, copper standoff, insulation damage, exposed trace, and burn point.
- Continuity/insulation-resistance measurement from standoff/frame to the exposed ALLCAN-4 trace or board ground.
- Oscilloscope or power-rail capture during `init+move` and lift motor start.
- CAN pcap/candump around the spark, including heartbeat/NMT/state before and after the event.
- NXP/system logs around lift homing, move command, reset markers, and ALLCAN communication state.
- Post-fix evidence: nylon standoff installed, repeated `init+move`/lift-motion retest, and same-batch fleet inspection result.

### Exclusions

- Do not start with firmware, CANopen state, or ALLCAN protocol when there is visible spark/smoke and a recorded mounting-insulation cause.
- Do not classify shared ALLCAN-4/camera reset as camera decode failure when a 24V dip and mounting short evidence exist.
- Do not clear the issue only because ALLCAN-4 static input voltage is `25.0V`.
- Do not treat normal robot operation after sparking as proof of safety.
- Do not use a missing board photo as confirmed visual evidence; record it as a gap until downloaded.
- Do not merge this with ALLCAN-DM decode-speed/no-read cases unless evidence shows the same power or mounting short branch.
- Do not treat `tcpdump: UNSUPPORTED` as an evidence gap for SocketCAN
  linktype `227`; structurally decode CAN ID, DLC, payload, heartbeat, NMT,
  error flags, and timing.
- Do not infer a whole-bus outage from one node boot-up when the rest of the
  bus remains continuous and error-free.
- Do not close fleet risk until the suspected same-batch Ant robots are inspected or retested.

### Examples

- `ant-3-test-pt-0125`: Ant 3.0 `K7A30AN` smoked in the power cabin after `init+move`; ALLCAN-4 was confirmed burned. After board replacement, ALLCAN-4 sparked again when the lift motor started rotating. Visible follow-up records the cause as a copper standoff pressing through the ALLCAN-4 insulation layer and exposing internal routing. The fix was replacing the copper standoff with nylon material.
- `ant-3-test-pt-0127`: Ant 3.0 `K7A24AN` showed ALLCAN-4 and Huaray camera communication errors during initialization. The ALLCAN-4 power indicator dropped/restarted and the camera bottom fill light turned off. Source oscilloscope evidence recorded CAN1 24V dropping from `24.4V` to `8.8V` for `10 ms`; final cause was exposed copper near the ALLCAN-4 mounting fixed-hole area shorting through a copper standoff. The recorded action was replacing ALLCAN-4 and replacing the copper standoff with nylon material.

- `ant-3-test-pt-0125`: missing original board image, raw CAN/NXP logs, oscilloscope/power-rail capture, before/after standoff photos, and same-batch fleet retest result.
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

1. Confirm the actual failed object.
   - Screw shank fractured.
   - Threaded insert or standoff pulled out.
   - Bracket boss or aluminum plate cracked.
   - Fastener loosened or missing and was reported as broken.
2. Inspect impact and load path.
   - Look for bumper contact marks, bracket bending, surrounding deformation, task collision history, transport/drop history, and bumper-trigger records.
   - A single oblique photo does not prove collision or fatigue.
3. Inspect assembly process.
   - Check screw size, grade, thread engagement, washer stack, threadlocker, torque standard, torque record, and witness-paint movement.
   - Check whether the screw bottoms out before clamping the bracket.
4. Inspect design and batch risk.
   - Compare bracket edge distance, boss wall thickness, screw preload, expected bumper impact load, and vibration environment.
   - If the same fastening location fails on multiple Ant 3.0 units, treat it as design/process fleet risk.
5. Use logs as supporting context only.
   - Motion/task logs can support collision/impact timing.
   - Embedded/CAN/power logs are not primary evidence unless they show aligned bumper, emergency-stop, reset, or motion-event timing.

### Evidence

- Close-up of failed screw, fracture surface, threaded insert, bracket boss, and removed failed part.
- Screw specification: size, grade, engagement length, washer, threadlocker, and torque standard.
- Assembly torque record and witness-paint before/after comparison.
- Collision, bumper-hit, emergency-stop, transport, or vibration history around the failure.
- CAD/drawing or bracket load path for the bumper bracket.
- Same-batch Ant 3.0 inspection result.
- Repair action and post-repair impact/vibration/operation retest.

### Exclusions

- Do not route to CAN, ALLCAN, boost, DM camera, or embedded reset unless logs show aligned electrical or software symptoms.
- Do not confirm collision from the bracket photo alone.
- Do not confirm over-torque from red paint or screw-head appearance alone.
- Do not treat a replacement screw as sufficient closure without checking adjacent screws, bracket deformation, and repeat operation.
- Do not close fleet risk until same-batch Ant 3.0 units or the same bracket location are inspected.

### Examples

- None yet. `ant-3-test-pt-0126` is useful for the physical-structure triage path, but root cause remains unresolved because fracture close-up, torque/process evidence, collision history, repair action, and retest are missing.

- `ant-3-test-pt-0126`: visible text names `K17A14AN` and `保险杠支架固定螺丝断裂`; local images confirm robot identity and bracket fastening area. Missing fracture close-up, torque/process evidence, collision history, repair action, and retest prevent confirmed root cause.

## Drive Wheel Slip During Rotation From Floor Depression And Control Tuning

Knowledge file: `docs/ant-3-test/knowledge/drive-wheel-slip-rotation-floor-depression-control-tuning.md`

### First Checks

1. Separate rotation lag from rotation overshoot.
   - `ant-3-test-pt-0122` 109 runway is a rotation-not-in-place case.
   - `ant-3-test-pt-0122` 110 runway is a rotation-overshoot case.
2. For rotation lag, inspect mild slip and control compensation.
   - The case source says slight rotation slip can be mitigated by tuning rotation-control parameters.
   - The tradeoff is that actual rotation duration can become longer than the planned duration.
   - The local log screenshot shows `diff_drive` warnings and negative `heading` error, supporting a lag-behind-target branch.
3. For overshoot, inspect traction/contact first.
   - The case source says the 110 runway center floor is depressed and feels slippery.
   - It records severe drive-wheel slip during startup, then severe deceleration slip from inertia, causing overshoot.
   - The local floor image shows anti-slip tape and visible floor condition change near the marked test point.
4. Inspect drive-wheel contact geometry.
   - The recorded follow-up says to raise drive-wheel height to avoid drive-wheel suspension and prevent slip.
   - A partly unloaded drive wheel can slip even if motor command, localization, and CAN state are otherwise normal.
5. Treat firmware update as retest evidence, not root cause by itself.
   - The case records an NXP firmware update and retest videos.
   - Without firmware version, parameter diff, and before/after heading/cross-track metrics, do not promote firmware to confirmed root cause.

### Evidence

- Raw motion/control logs around the rotation windows, including `heading`, `cross_track`, `along_track`, target yaw, actual yaw, speed, angular velocity, and controller state.
- Before/after 109 and 110 runway test metrics after NXP update, control tuning, anti-slip tape, and drive-wheel height adjustment.
- Floor flatness/depression measurement at the rotation point.
- Tire/drive-wheel condition, wheel height, load distribution, and contact-force measurement.
- Video or frame sequence showing wheel slip at startup, steady rotation, and deceleration.
- Final acceptance result: repeated rotation tests reach target without overshoot and without excessive actual rotation time.

### Exclusions

- Do not route to QR/DM localization loss first when the case evidence points to wheel slip, floor depression, and drive-wheel contact.
- Do not route to CAN/ALLCAN power reset unless logs show reset, heartbeat loss, power drop, or communication fault aligned with the rotation window.
- Do not treat an NXP firmware update as confirmed root cause without before/after metrics.
- Do not tune controller parameters as the only fix when floor depression or drive-wheel suspension is visible or reported.
- Do not close without repeated 109/110 runway retest and numeric motion-error comparison.

### Examples

- `ant-3-test-pt-0122`: Ant 3.0 `K17A28AN` slipped during rotation. For 109 runway, source records slight slip and rotation not reaching target; the log screenshot shows negative `heading` error. For 110 runway, source records depressed/slippery floor, severe startup slip, deceleration slip from inertia, and overshoot. Follow-up actions were NXP firmware update, anti-slip tape at the floor depression, and raising drive-wheel height to avoid drive-wheel suspension.

- `ant-3-test-pt-0122`: final resolution is not explicitly recorded. Local review lacks raw motion logs, complete frame-by-frame slip analysis, wheel-height/floor-flatness measurements, firmware version delta, controller parameter diff, and numeric after-fix retest metrics.

## Lift Home Sensor Sheetmetal Gap Misalignment

Knowledge file: `docs/ant-3-test/knowledge/lift-home-sensor-sheetmetal-gap-misalignment.md`

### First Checks

1. Confirm the sensor state mismatch against physical indicators.
   - `ant-3-test-pt-0124` MQTT/state screenshot shows `inductiveSensorFront: true` and `inductiveSensorRear: false`.
   - Source says front origin sensor is triggered and rear origin sensor is not triggered.
2. Inspect sensor-target gap before software/CAN diagnosis.
   - Source says front origin sensor to slider gap is small enough to trigger.
   - Source says rear origin sensor to slider gap is too large and cannot trigger.
3. Check design margin against stable sensor range.
   - Follow-up report says design gap is `2.5mm`.
   - The selected GX-H8A-P sensor maximum working distance is `2.5mm`, but stable detection range is only `0~2.1mm`.
   - This makes the design effectively zero-margin.
4. Check sheet-metal and assembly tolerance stack.
   - Report/table says sheet-metal bending and angle errors can make real gaps vary from about `0.4~2.1mm`.
   - Too-small gap around `0.3mm` can collide with and damage the sensor probe.
   - Too-large gap greater than `2.1mm` can cause missed or intermittent trigger.
5. Check dual-side height datum and coupling slip.
   - Embedded sheet records front/rear sensor measured heights `23.77mm` and `27mm`.
   - Report says assembly datum is not unified and dual-side height calibration is missing.
   - Report also records insufficient coupling clamping redundancy as a contributing factor.

### Evidence

- Raw robot/NXP log for lift homing and sensor sampling.
- Measurement record for front/rear sensor height, sensor-target gap, bend angle, and sheet-metal critical dimensions.
- Sensor model/spec sheet for stable detection range, not only maximum working distance.
- Before/after photos of sensor-target gap after rework.
- Repeated initialization/homing retest proving both sensors trigger consistently.
- Drawing revision, tolerance control plan, and assembly fixture/calibration work instruction.

### Exclusions

- Do not diagnose MQTT reporting or firmware state-machine error if physical front/rear gap explains the state mismatch.
- Do not route to ALLCAN power, DM camera, or boost-module branches unless logs show aligned power/CAN/camera symptoms.
- Do not accept max sensing distance as normal design margin; use stable detection range.
- Do not rework only one side without measuring both front/rear heights and gaps.
- Do not close without post-rework measurement and repeated homing validation.

### Examples

- `ant-3-test-pt-0124`: after initialization and upward `10mm` movement, front origin sensor triggered while rear origin sensor did not. MQTT showed `inductiveSensorFront: true`, `inductiveSensorRear: false`. Source inspection found the rear sensor gap too large. Follow-up report identified design gap `2.5mm` versus stable range `0~2.1mm`, sheet-metal/assembly tolerance stack, and front/rear height mismatch (`23.77mm` vs `27mm`) as combined causes. Recommendation was to redesign gap to `1.5~2.0mm`, increase machining control, and add unified assembly datum/calibration tooling.

- `ant-3-test-pt-0124`: no raw robot log, no final drawing revision, no after-rework measurement, and no repeated homing retest record are local.

## Ant 3.0 Lift Motor Direction And NXP Firmware Mapping

Knowledge file: `docs/ant-3-test/knowledge/lift-motor-direction-nxp-firmware.md`

### First Checks

1. Confirm the physical direction mismatch.
   - Compare commanded action, expected lift movement, actual lift movement, and motor shaft direction.
   - Do not diagnose only from clockwise/counterclockwise without mapping it to lift-up/lift-down.
2. Verify servo/motor parameters.
   - Check `polarity(0x607E)`, saved-to-servo state, Node ID, software version, homing method, and direction-related profile/homing parameters.
   - If polarity is not set as expected, correct parameter configuration first.
3. If polarity is already reversed, inspect NXP firmware direction mapping.
   - Compare previous/Bate and Ant 3.0.0 firmware direction conventions for the same initialization or lift command.
   - Inspect whether firmware applies servo polarity before/after its own sign inversion, homing direction, or axis mapping.
4. Avoid premature hardware rewiring.
   - Do not swap motor phases, connectors, or mechanical orientation until parameter and NXP mapping are verified.
   - Firmware fix evidence should be paired with motion retest.
5. Verify after update.
   - Run initialization and explicit lift-up/lift-down commands.
   - Record expected direction, actual direction, motor shaft direction, firmware version/commit, and parameter file.

### Evidence

- Before/after NXP firmware version, branch, or commit.
- Servo parameter screenshots or exports showing `polarity`, Node ID, software version, homing method, and save state.
- Video or frame-by-frame observation proving before/after shaft and lift directions.
- NXP/CAN/motor logs around initialization and lift move command.
- Wiring or connector evidence only if firmware/parameter mapping does not explain the issue.

### Exclusions

- Exclude lift origin sensor gap when there is no front/rear sensor-state mismatch or physical sensor clearance evidence.
- Exclude drive-wheel slip/rotation tuning; this branch is lift motor direction, not chassis movement.
- Exclude ALLCAN/power short unless there is spark, smoke, reset, board damage, or voltage-drop evidence.
- Exclude pure parameter misconfiguration when screenshots show the relevant reverse/polarity setting already enabled.
- Exclude wiring swap only after firmware direction mapping and saved servo parameter state are confirmed.

### Examples

- `ant-3-test-pt-0123`: after Ant 3.0 configuration and initialization, the lift mechanism motor ran in the opposite direction.
  - Source says motor reverse setting had already been enabled and NXP firmware version was correct.
  - Two local servo config screenshots show `softwareVersion(0x100A) 26031501`, `Nodeid(0x2001:01) 3`, and `polarity(0x607E) reversed`.
  - Source analysis says Bate-version lift-up motor rotation was clockwise, while 3.0.0-version lift-up motor rotation was counterclockwise.
  - Source resolution says modifying/updating NXP firmware solved the issue.
  - Local videos are present and representative frames show the lift mechanism/motor environment, but frame-by-frame direction proof and after-fix retest video are not local.

- `ant-3-test-pt-0123` lacks firmware diff, raw NXP/CAN logs, frame-by-frame direction analysis, wiring/pinout proof, and after-fix retest logs.
