# Mantis Test Troubleshooting Playbook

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

## CAN2 Fork-Arm Belt Harness Intermittent CANL Fault

Knowledge file: `docs/mantis-test/knowledge/can2-fork-arm-belt-harness-intermittent-canl.md`

### First Checks

1. Confirm measurement conditions: bus power off, probes across CANH-CANL, expected terminators installed, and meter/leads known good.
2. Move the fork arm through the complete working travel while measuring; record positions and exact resistance transitions.
3. Watch the ALLCAN-8_580 termination switch during movement to exclude accidental actuation.
4. Disconnect both ends of the fork-arm communication belt harness.
5. Measure the ALLCAN-8_580 and ALLCAN-4_590 board-side sockets while reproducing movement.
6. If both board-side readings remain stable, test harness CANH and CANL separately under bend, pull, and translation.
7. Use pin back-probing and segment-by-segment flexing to distinguish connector/crimp trouble from an internal conductor break.
8. Replace or repair the isolated harness, then repeat dynamic electrical and live communication checks before closure.

### Evidence

- Powered-off CANH-CANL resistance over complete fork travel, with trigger positions recorded.
- Authoritative connector pinout and separate CANH/CANL continuity results under movement.
- Board-side socket readings after both moving-harness ends are disconnected.
- Post-repair dynamic resistance/continuity plus live CAN traffic or error-counter results.
- Failed-harness teardown or segment flex test if the exact crimp/strand location matters.

### Exclusions

- The evidence supports an intermittent CANL path because the source identifies CANL; the media alone cannot prove the pin identity.
- The source phrase `CANL线路短路` should not be reused as an electrical conclusion. The observed topology supports intermittent open/high resistance unless separate short measurements exist.
- Do not replace ALLCAN boards before comparing isolated board-side socket resistance with harness-side continuity.
- Do not accept a static `~60Ω` reading or an intact-looking cable as proof that a motion-coupled path is healthy.
- No raw CAN frames or controller error counters tie each resistance transition to a protocol event.
- No failed-part teardown identifies the exact strand, crimp, pin, or belt-path location.
- No post-replacement video proves approximately `60Ω` throughout full travel. No-recurrence follow-up is useful operational evidence, not a substitute for a dynamic electrical retest.

### Examples

- `mantis-test-pt-0119`: left fork-arm movement changed CAN2 resistance from `118.5Ω` to `64.9Ω`; isolated harness testing changed from `OL` to `0.604Ω` with intermittent continuity tones. The source reports stable board sockets, stable CANH, intermittent CANL, and no termination-switch movement. Harness replacement was followed by three no-recurrence checks and closure.

- `mantis-test-pt-0119`: the exact failed strand/crimp/pin, connector pinout, live CAN protocol impact, and post-repair full-travel electrical values remain unknown.

## Mantis Climb Motor Brake Holding Margin

Knowledge file: `docs/mantis-test/knowledge/climb-motor-brake-holding-margin.md`

### First Checks

1. **Brake specification or margin**
   - Wrong brake model, insufficient holding torque, production tolerance, or
     an upgrade that raises motor power without raising brake torque.
2. **Brake hardware condition**
   - Air gap, spring force, friction wear/contamination, installation,
     release clearance, temperature, or side-to-side unit variation.
3. **Brake electrical application**
   - Low/wrong coil voltage, voltage not removed cleanly, contactor/relay or
     wiring issue, residual current, polarity, or delayed engagement.
4. **Reducer and output mechanism**
   - Backdrivability, reverse efficiency, backlash, coupling/key/shaft,
     pitch radius, guide alignment, or load geometry.
5. **Dual-side load sharing**
   - Physical-side/motor mapping error, unequal preload, platform skew, or one
     brake/reducer carrying more load.
6. **Emergency-stop sequence**
   - Servo torque disappears before brake engagement, stop ramp is inadequate,
     or brake control differs from the power-off state.
7. **Test-record inconsistency**
   - Load, side, height, direction, force, dwell, and pass threshold differ
     between prose, table, video, or retest.

### Evidence

- Per-side calibrated force and displacement-over-time at fixed load, height,
  direction, dwell, power state, and emergency-stop state.
- Installed motor, brake, reducer, and wiring part numbers plus authoritative
  BOM mapping.
- Brake coil voltage/current, contactor state, command timing, actual velocity,
  air gap, friction condition, and engagement/release measurements.
- Reducer reverse efficiency, load geometry, side sharing, tolerance, and
  safety-factor calculation.
- Controlled one-variable swaps and same-condition 1000W/1200W retests.

### Exclusions

- Do not diagnose software/CAN first when power-off manual pressure reproduces
  movement, but keep emergency-stop sequencing open until logs and electrical
  timing are checked.
- Do not call a brake defective from nominal load comparison alone; verify the
  installed unit, coil application, reducer, geometry, and load share.
- Do not map motor number to left/right from prose without wiring/mechanical
  mapping.
- Do not treat an unscaled handheld video as dimensional evidence.
- Do not accept a source load-rate percentage without calculation inputs.
- Do not accept a motor-power upgrade as closure unless its brake specification
  and same-condition retests meet the documented safety factor.

### Examples

- `mantis-test-pt-0120`: manual-pressure video shows relative downward movement;
  Weichuang documentation distinguishes `3.18N.m` rated torque from `3.8N.m`
  brake torque; the FlowServo document's `3.2Nm` is rated torque, while a
  separate WB80ST drawing specifies `3.2Nm` brake torque. Current source
  revision 435 says the 1200W motor's brake force remained insufficient.

- `mantis-test-pt-0120`: prose/table load results conflict; motor 2 is not mapped
  to physical side; the WB80ST/FlowServo relationship, installed measurements,
  margin calculation, and 1200W model/test details remain unknown.

## Climbing Gear-Rack Periodic Wear Noise

Knowledge file: `docs/mantis-test/knowledge/climbing-gear-rack-periodic-wear-noise.md`

### First Checks

1. **Rack/gear engagement wear**
   - Map impact positions by rack height and direction.
   - Repeated separated heights suggest sectional rack wear.
   - A once-per-gear-revolution pattern suggests one damaged gear sector.
2. **Repeated stop/restart or reversal at PD/PT positions**
   - A stall/dwell followed by repeated acceleration/deceleration can concentrate
     tooth load and initiate gear-profile damage.
   - Confirm with command, reservation, position, velocity, acceleration, and
     retry traces; a source conclusion without those traces remains a hypothesis.
3. **Wear propagation**
   - Damaged gear teeth can accelerate rack damage at recurring engagement
     positions; increasing backlash/profile deformation then creates impacts.
4. **Support/alignment contributors**
   - Bearing-seat fit, guide-wheel play, shaft/keyway cracks, rack straightness,
     gear installation, and left/right alignment can change mesh and load sharing.
5. **Duty/material/design margin**
   - Record load, speed, acceleration, cycle count, duration, gear/rack material,
     and design margin. An all-plastic PA66/MC901 pair can be a wear contributor,
     but material names alone do not prove the complete cause.
6. **Motor, thermal, and control branches**
   - Use cold-start and motor A/B tests to limit scope precisely.
   - Use decoded motor/CAN/current evidence only when aligned to the noise position.

### Evidence

- Position-indexed impact map by height, direction, load, cycle, and gear revolution.
- Original-resolution gear/rack, bearing-seat, guide-wheel, shaft, and alignment inspection.
- Backlash, tooth-profile loss, rack straightness, bearing fit, guide-wheel play,
  shaft crack, and left/right mesh measurements.
- PD/PT command, reservation, dwell, retry, position, velocity, acceleration,
  and current traces aligned to the physical event.
- Comparable full-duration audio/video before and after repair.
- Full-height same-duty endurance and post-test wear measurements.

### Exclusions

- Do not close after a short quiet retest when the original symptom required
  hours to emerge; match or exceed the original endurance latency.
- Do not call bearing, guide-wheel, or shaft replacement a root-cause fix if the
  noise recurs afterward.
- Do not call temperature the cause when the first cold movement reproduces it;
  temperature may still change severity.
- Do not blame a motor model when a controlled motor substitution preserves the
  symptom; control/torque transients remain separate branches.
- Do not call PA66/MC901 the sole root cause without part identity, measurements,
  controlled material comparison, and same-duty endurance.
- Do not infer a CAN fault from raw traffic alone.
- Do not treat a local rack-section recovery as full-height closure.

### Examples

- `mantis-test-pt-0118`, CS006 No.3: empty-load 24h at 1.5m/s and 1m/s²
  developed regular climb clunks. Rack/gear wear was visible. Replacing bearings,
  guide wheels, and a visibly cracked left spline shaft produced only temporary
  silence; noise recurred the next day and on the first cold climb. WECON motor
  substitution did not remove it. Replacing the ground-to-3m rack section
  restored normal sound in that section. The source concludes PD-position
  stalling/repeated acceleration initiated gear wear, which propagated to
  periodic rack wear; load, acceleration, and insufficient design margin were
  underlying contributors. The initiation chain still needs aligned PD/motion
  traces and measured wear, and long-duration full-height closure remains open.

- `mantis-test-pt-0118`: no aligned PD/motion trace proves the initiating
  stop/restart chain; no measured wear/backlash trend or controlled material
  comparison exists; the URL-preview target is opaque; no same-duty full-height
  24h or seven-day post-rack-replacement result closes endurance.

## Node402 CANopen Tx Overrun With Shared CAN-Path Evidence

Knowledge file: `docs/mantis-test/knowledge/node402-canopen-tx-overrun-syncdrive-fault.md`

### First Checks

- Confirm the incident identity and clock alignment before joining the source,
  screenshot, application log, raw CAN, and maintenance record.
- Find the earliest nonzero Node402 history.
  - Decode decimal and hexadecimal explicitly.
  - In `mantis-test-pt-0178`, `33041` is `0x8111`, named
    `FLOW_MOTOR_CANOPEN_TX_OVERRUN` in current tests.
- If the same error appears on multiple axes within tens of milliseconds,
  prioritize shared paths.
  - Inspect connector retention, pin contact, harness motion, termination,
    supply/ground, shared CAN segment, bus load, arbitration, heartbeat/TPDO
    timing, and transmit-queue pressure.
  - Do not replace one named motor before exact node/axis/connector mapping is
    reconciled for the deployed hardware and firmware.
- Keep source repair claims separate from direct evidence.
  - Reseating a loose CAN cable followed by non-recurrence supports an
    intermittent connection branch.
  - It does not identify the exact connector, conductor, electrical failure,
    affected segment, or long-term closure without as-found and retest data.
- Order downstream events.
  - PowerFsm/HSM fault reaction, SyncDrive fault events, held trajectory, and
    overtorque warnings are consequences unless they begin before the Node402
    history.
- Compare warning prevalence across the whole log.
  - A warning that is pervasive before and after the incident is baseline
    context, not an incident-specific precursor without a rate or timing
    change.

### Evidence

- A centered application-log window around the first nonzero Node402 history,
  plus whole-log counts and comparison with earlier identical commands.
- Raw CAN capture or controller counters: load, arbitration loss,
  retransmission, bus-off/error states, heartbeat/TPDO timing, and queue depth.
- Exact deployed hardware/firmware identity and node/axis/connector map.
- As-found and post-repair photos, connector and pin identity, retention or
  torque record, powered-off termination, supply/ground, and CANH/CANL
  measurements while moving the harness.
- Original indicator photo/video and the exact drive vendor fault table before
  decoding a blink count.
- Exact runtime decoder for companion raw codes such as `0x00003001`.
- Same-duty post-repair test with cycles, duration, load, motion range,
  environment, logs, and before/after CAN counters.

### Exclusions

- Do not treat a pervasive sensor-data-delay warning as a proven trigger.
- Do not equate raw hexadecimal `0x00003001` with decimal enum `3001`.
- Do not treat post-fault SyncDrive or overtorque events as primary.
- Do not translate a blink count without original media and the exact manual.
- Do not use stale or mismatched hardware configuration to assign a physical
  side.
- Do not classify as the fork-arm CAN2 harness case without
  movement-correlated resistance or continuity evidence.
- Do not call reseating plus unspecified non-recurrence a confirmed physical
  root cause or completed endurance validation.

### Examples

- `mantis-test-pt-0178`: a Mantis 3.1.0 MOVE began at `00:30:19.099`.
  Node402 errors `33041` / `0x8111` appeared on two logical axes `48 ms`
  apart, followed by PowerFsm/HSM fault reaction, three SyncDrive fault events,
  and seven overtorque warnings. The source says a motor CAN cable was not
  firmly fixed, was reassembled, and the issue did not recur. This supports a
  shared intermittent connection branch but does not independently prove the
  exact physical failure.

- `mantis-test-pt-0178`: no raw CAN, exact 3.1.0 mapping, as-found repair
  evidence, quantified retest, original indicator media/manual, or exact
  decoder for `0x00003001` is available. Pervasive sensor-delay warnings are
  non-discriminating, and physical location and long-term closure remain open.
