# Problem Tracking Unknown Troubleshooting Playbook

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

## Actuator Manual Scan: History Visible, Result Surface Empty

Knowledge file: `docs/problem-tracking-unknown/knowledge/actuator-lock-scan-success-result-hidden.md`

### First Checks

1. **Wrong missing surface**
   - Distinguish `扫码成功`, `扫描完成`, `扫码记录`, `上包结果`, lock quantity,
     and any detail panel.
   - Record which surface was expected and whether A01 is before or after fix.
2. **Physical scan/source acceptance**
   - Correlate scanner identity, station, raw barcode, operation ID, and
     timestamp.
   - Visible history lowers total scanner/format failure for these records but
     does not prove every backend or result-surface data path.
3. **Transport or client store divergence**
   - Trace one operation through backend response/socket event, normalization,
     store mutation, selector, and each surface's data source.
4. **Conditional-render predicate**
   - Capture event-time values and types for `autoScan`, `isPackage`,
     `currentModeInfo.type`, `modeType`, `locked`, and result data.
   - Build the old/new truth table before assigning a missing branch.
5. **Mode-semantic cross-leakage**
   - Share the generic scan result deliberately.
   - Keep order-group-only lock quantity out of actuator mode unless the
     product contract says otherwise.
6. **Frontend artifact mismatch**
   - Verify source commit, build/chunk hash, service worker/cache state, and
     loaded runtime revision.
7. **Fix and regression**
   - Test actuator/order-group, manual/auto, package/non-package,
     locked/unlocked, two stations, refresh/reconnect, and reset/cleanup.

### Evidence

- Marked pre-fix and post-fix captures naming the expected surface.
- Scanner/station/operation/barcode correlation and backend/socket payload.
- Client store, selector, component props, DOM, and all predicate values.
- Full file path, surrounding JSX, base/head commits, build/chunk identity, and
  service-worker/cache state.
- Mode-matrix and reset/cleanup regression results.

### Exclusions

- Do not call the barcode globally invisible: A01 visibly contains eight
  concrete scan-history records.
- Do not call total scanner failure for the visible accepted records; success
  notifications and history lower that branch.
- Do not call backend persistence proven; the result surface may use a separate
  response or state path.
- Do not claim `actuatorType` was the missing enabling branch from A02; its new
  conjunct narrows the shown predicate.
- Do not claim A03 fixed barcode rendering; it scopes lock quantity to
  `orderGroupType`.
- Do not merge with the non-lock stale-barcode-after-delivery route; this case
  concerns an expected result surface around scan time.
- Do not claim root cause, deployed fix, or sustained recovery without runtime
  state, artifact identity, and before/after regression evidence.

### Examples

- `problem-tracking-unknown-pt-0111`: current pixels show scan success,
  completion, and eight concrete scan-history values while both `上包结果`
  surfaces are empty. Two static diffs narrow mode-specific rendering. This
  confirms a useful client-projection diagnostic pattern, not the exact root
  cause or fix.

- `problem-tracking-unknown-pt-0111`: screenshot phase, expected surface,
  operation correlation, backend persistence, client state/predicate values,
  full source diff, deployed bundle, exact cause, and post-change mode-matrix
  result remain unresolved.

## M123 Actuator Non-lock Barcode Lifecycle

Knowledge file: `docs/problem-tracking-unknown/knowledge/actuator-non-lock-barcode-pool-stale-display.md`

### First Checks

1. **Case identity and mode contract**
   - Confirm project, operation-desk ID, actuator mode, configured lock mode, and current mode revision.
   - Keep non-lock one-scan/one-consume behavior separate from lock or order-group barcode retention.
2. **Scan ingestion**
   - Correlate scanner input, accepted-scan event, displayed barcode, and scan record by station and correlation ID.
   - If `123455` appears immediately after scanning, scanner hardware is not the first branch.
3. **Delivery completion**
   - Prove the workflow emitted the successful delivery/consume event for the same station, parcel, and barcode.
   - Physical conveyor movement or a source statement alone does not prove the exact application completion callback ran.
4. **Barcode-pool provenance and mutation**
   - Capture pool length, first entry barcode, `qty`, `isFromLock`, configured mode, and actuator flag immediately before and after completion.
   - Inspect every early return before decrement/removal. A condition is causal only when the failing runtime values prove it was taken.
5. **UI state and rendering**
   - If the pool entry is consumed but the UI remains `123455`, trace store/socket updates, station keying, memoization, and render selectors.
   - If the pool still contains `123455`, remain in workflow/pool lifecycle rather than calling it a rendering-only defect.
6. **Mode transition, station isolation, and deployment**
   - Check whether a previous lock session left `isFromLock`, `qty`, or a station-scoped cache behind.
   - Verify the source commit, build, configuration, and deployed instance before interpreting a screenshot diff as the active fix.

### Evidence

unknown

### Exclusions

- Do not diagnose scanner read failure when the barcode is accepted and displayed.
- Do not declare parcel-delivery failure solely because the barcode is stale; correlate the actual completion event first.
- Do not declare the early return, `isFromLock`, or `qty` the root cause without failing-run state evidence.
- Do not treat the source code screenshot as proof of patch direction, deployment, or post-fix success.
- Do not route this M123 / OmniSort case into C134 / OmniFlow merely because its source corpus was initially unknown.
- Do not claim closure without the deployed diff/build identity and a post-fix mode matrix.

### Examples

- `problem-tracking-unknown-pt-0112`: M123 operation desk 2 changes from `未扫条码` to `123455`; after the parcel workflow proceeds, `123455` remains visible. This proves stale post-scan state and a strong barcode-lifecycle branch, not the exact executed code cause.

- `problem-tracking-unknown-pt-0112`: the exact delivery callback, failing pool values, executed branch, deployed diff, and post-fix mode matrix remain unavailable. Keep root-cause and repair status open.

## Ant Wormhole Reset-Epoch And Recovery Boundaries

Knowledge file: `docs/problem-tracking-unknown/knowledge/ant-wormhole-runtime-reboot-uptime-drop.md`

### First Checks

1. **Prove a new reset epoch.**
   - Prefer two independent monotonic signals or one rollback plus a complete
     startup sequence.
   - For A2036, wall-clock records jump from `07:53:45Z` to
     `07:55:43Z`; `UPTIME` rolls `7295 -> 43`; the internal timer rolls
     `02:01:13.653 -> 00:00:26.585`; CANopen and network startup follow.
   - This proves a new logging-runtime epoch, not by itself a whole-host,
     whole-robot, controller-only, or process-only reset.
2. **Inspect the last complete operation.**
   - A2036's final visible spin command reports `COMPLETE_SUCCESS` and
     returns `MainTop::Idle`.
   - That excludes a visible command timeout/failure. It does not exclude
     motion/load, delayed power, watchdog, or hardware triggering.
3. **Separate service recovery from operational recovery.**
   - CANopen startup, DHCP `192.168.40.10`, gateway `192.168.40.1`, MQTT
     resolution/connection, config receipt, and barcode startup prove
     transport/service initialization.
   - For A2036, the remaining capture has no later command status; MainTop
     enters `Unknown`; position and motor state remain zero. Pose,
     readiness, homing, task availability, command acceptance, and return to
     service are therefore not proved.
4. **Assess evidence completeness before using negative searches.**
   - Zero hits for watchdog, panic, HardFault, brownout, reset reason, and
     kernel errors are weak when early boot/event blocks are missing.
   - `Missing block(s): previous block_id 0, current block_id 376` immediately
     after startup means a reset reason could be outside the capture.
5. **Test shared-host scope.**
   - Simultaneous robot stops, normalized host boot time near the event, lost
     `screen` sessions, and no host terminal/display favor a shared edge-host
     branch.
   - First record each clock's timezone, offset magnitude, offset direction,
     and measurement time. In pt-0115, the source says the Pi clock differed by
     about 15 minutes but does not give the direction, so `11:15` cannot be
     placed reliably against the `11:26` event.
   - A missing interactive `screen` session is process-continuity evidence, not
     standalone proof of a host reboot. Check boot ID/uptime and the supervisor
     or service restart record independently.
   - They still do not distinguish board, storage, power, watchdog, kernel, or
     manual reset without host evidence.
6. **Inspect process supervision and recovery.**
   - Identify every robot-facing process previously launched under `screen`,
     its service owner, restart policy, readiness probe, dependency ordering,
     and post-boot session/task restoration.
   - A host reboot is not operationally sufficient as the stop cause unless
     the missing process or session is tied to both robots' command path.
7. **Keep neighboring branches distinct.**
   - Low-temperature repeated power-cycle failure to detect
     `192.168.40.1` is a network-boot branch, not this normal-operation
     reset-epoch branch.
   - A manual robot reboot while a system is paused followed by heartbeat-gate
     failure is an upper-session/readiness branch.
8. **Close with cause-specific proof.**
   - A replacement observation is useful mitigation evidence, not exact
     component causality.
   - Require the suspected cause, deployed change, and repeated same-condition
     tests that prove both connectivity and operational recovery.

### Evidence

- Edge-host/OpenWrt `last reboot`, boot log, dmesg, kernel panic, watchdog,
  supervisor, filesystem/storage, thermal, and reset reason.
- Controller reset-cause register, boot banner, reset input, brownout, rail
  voltage/current, and battery voltage waveform.
- Complete logger sequence covering early startup without missing blocks.
- Scheduler/broker heartbeat, offline/online, session, task, and command
  availability around the same UTC window.
- AP/switch, ping/ARP, packet capture, and broker-side ingress if network cause
  is suspected.
- Post-reset pose, homing/readiness, task receipt, command result, and physical
  transition.
- Deployed hardware/software identity plus repeated idle, motion/load,
  reconnect, and restart acceptance tests.

### Exclusions

- Do not turn a runtime counter rollback into a whole-device or Wormhole-host
  reboot claim without cross-layer evidence.
- Do not infer watchdog, brownout, kernel, manual reset, or hardware cause from
  uptime and startup markers alone.
- Do not infer AP/MQTT root cause from successful reconnect; require pre-event
  path failure.
- Do not infer barcode NoRead cause when warnings repeatedly recover and no
  causal transition aligns with the reset.
- Do not infer full recovery from CAN/DHCP/MQTT startup alone.
- Do not infer low-temperature LAN failure without cold-cycle recurrence and
  repeated gateway-detection failure.
- Do not transfer pt-0115's shared OrangePi/replacement evidence to a
  single-robot case without matching host evidence.
- Do not treat one surveillance video as proof that two robots stopped, that
  robot logs ended `IDLE`, or that a shared host rebooted.
- Do not align pt-0115's Pi `11:15` boot time to the `11:26` stop until the
  approximately 15-minute offset direction is known.
- Do not treat a missing `screen` session as host-reboot proof without an
  independent boot-epoch marker.
- Do not call replacement success an exact board, storage, or power root cause.

### Examples

- **pt-0081:** source reports A2036 Wormhole reboot around local `15:53`.
  Dual monotonic rollback and startup markers prove a new logging-runtime
  epoch. Final pre-gap command succeeds and transport initializes afterward.
- **pt-0115:** two Ant robots stop together; robot-side records remain normal
  or `IDLE` according to the source. A reviewed 22.684-second clip directly
  shows one robot move into view and then remain stationary with green
  illumination during the `11:26` window. The source excludes an MQTT-server
  restart and correlates OrangePi boot time plus lost `screen` sessions; later
  no-terminal/no-display symptoms and industrial-PC replacement support a
  shared-host reliability branch and mitigation, not exact mechanism.

- **pt-0081:** the captured interval does not prove operational re-entry.
  Reset layer, initiator, cause, fix, and retest remain unknown.
- **pt-0115:** raw host cause, exact failed component/mechanism, and formal
  post-replacement recurrence closure remain unavailable.

## Charging Pile Green Fast Blink During Ant Auto-Charge

Knowledge file: `docs/problem-tracking-unknown/knowledge/charging-pile-green-fast-blink.md`

### First Checks

- Likely branch: charging session handshake or pile-side charge state is not sustained.
  - `problem-tracking-unknown-pt-0060` reports repeated green fast blink across `J33A49CS`, `J33A50CS`, `J33A51CS`, and `J33A52CS`.
  - In `0060`, the same symptom is also reported across multiple Ant robots: `A3778`, `A2055`, `A2046`, `A3772`, and `A3763`; `A3763` reportedly changed five piles before scheduling started and still reproduced.
  - `problem-tracking-unknown-pt-0061` reports `J33A52CS` green fast blink after about 15 minutes. The April 27 note claims recurrence about 1 minute after restarting the Ant, while the general description separately says restarting the pile temporarily helps.
  - Restart recovery is a reset symptom, not proof of root cause.
- Likely branch: real charge current is intermittent or absent in part of the session.
  - `0060` robot logs show mixed SOC trends: examples include `49 -> 48`, `48 -> 45`, `38 -> 40`, `38 -> 45`, `40 -> 49`, and `29 -> 47`.
  - `0060` local robot logs do not contain charger output current/voltage, relay/contact state, pile controller errors, decoded BMS/charger CAN handshake, or the exact LED fast-blink state.
  - `0061` normal position logs show nearly flat SOC: `005-source-LrEQb00YLoVYUwxENDCcZNjhnef.log` stays `74 -> 74`; `009-source-B6cWbocjno7mHJxI2oQcMUTGnkf.log` stays about `82 -> 83`.
  - `0061` Wormhole CAN battery extraction also conflicts by session: `006-source-O3nZbwZd3oghtfxje1fcgvVbnZc.log` rises `73.5% -> 90.6%`, while `010-source-RtaKbVyYGoYrucxhxcxcFNlHnzf.log` falls `86.9% -> 82.6%`.
- Possible branch: robot-side BMS/CAN reporting or charge protocol compatibility contributes.
  - The symptom is not isolated to one pile or one robot: `0060` names `A3778`, `A2055`, `A2046`, `A3772`, and `A3763`.
  - `A3763` reportedly changed five charging piles before scheduling started and still saw abnormal green blink.
- Possible branch: pile-side hardware, contact, power output, or controller state issue.
  - `0060` sampled video frames show charging pile tower light context, an Ant near/docked at the pile, robot green LED ring, and monitoring playback context for the 2F Ant test area.
  - Pile-side voltage/current/controller logs are not present, so this branch remains unconfirmed.
- Confirmed diagnostic branch: battery PDO and restart continuity can be decoded, but pile-side charge control remains blocked.
  - `0061` pcapng files are SocketCAN (`linktype=227`). On `can2`, CAN ID `0x2fb` bytes `6..7` interpreted little-endian and divided by 10 strongly match Wormhole `can_battery_status`: 75/117 and 69/76 nearest-time samples are exact, while 101/117 and 74/76 are within 0.1 percentage point. All nearest frame times are within 0.100 seconds. This validates the SOC field without claiming every asynchronous sample is identical.
  - The confirmed A3771 capture has a 164.112-second battery-PDO gap aligned with the robot uptime reset; after restart, decoded SOC falls `86.9% -> 82.3%` while Wormhole reports `86.9% -> 82.6%`.
  - The battery PDO remains present after restart, so broad battery-CAN disappearance is excluded. Pile controller state, charge enable/request, relay, output current/voltage, and the remaining `0x2fb` word meanings are still unavailable.

### Evidence

- Exact timestamp window, pile ID, robot ID, and whether the robot was docked or already leaving.
- Charging pile controller logs, charger output voltage/current, relay/contact state, and internal error code around green fast blink.
- Robot BMS/CAN battery status aligned with the same window as the visible LED state.
- Decoded CAN frames or a protocol dictionary for charge enable, BMS/charger request/response, current limit, and the remaining `0x2fb` words.
- Timestamp-aligned video showing LED state before normal charge, at fast blink, after reboot, and after recurrence; `0061` confirms periodic green blinking visually but does not tie video time to the log/pcap clock.
- Explicit record of which device was rebooted in each attempt; use pile-controller boot logs for pile reset and robot uptime/Wormhole startup for Ant reset.
- Mechanical/contact evidence: robot dock alignment, charging brush/contact condition, pile connector, and cable/grounding state.

### Exclusions

- Do not diagnose a single bad pile if the same robot reproduces across several piles.
- Do not diagnose a single bad robot if multiple robots reproduce on multiple piles.
- Do not use green LED state alone as proof of charge current; compare with SOC/current/voltage trends.
- Do not treat charge recovery after reboot as root cause; it only proves state reset changes behavior.
- Do not collapse contradictory pile-restart and Ant-restart source statements. Confirm the reset target with device-local boot/uptime evidence; `0061` proves A3771 restarted but not that the pile did.
- Do not call restart a successful charging recovery when synchronized battery PDO SOC continues to fall after restart.
- Do not trust a pcap filename or CAN-ID list as decoded evidence. Preserve interface/timestamp/payload; for `0061`, only `0x2fb` SOC bytes `6..7 / 10` are validated against Wormhole output.
- Do not label the other `0x2fb` words as current, voltage, or charge state without a protocol dictionary, even when their sign correlates with SOC direction.
- Do not merge flat position-log SOC and Wormhole CAN SOC without checking robot ID and timestamp alignment.
- Do not count byte-identical log exports as independent reproductions.
- Do not infer a pile fault from fleet battery-summary screenshots without pile and docking association.

### Examples

- None. These cases confirm a repeated symptom pattern and useful diagnostic branches, but not a final root cause.

- `problem-tracking-unknown-pt-0060`: repeated green fast blink after 1 to 15 minutes across several piles and robots. Robot-side SOC trends include slow charge, flat charge, and drops; charger-side logs/current/voltage are missing.
- `problem-tracking-unknown-pt-0061`: `J33A52CS` repeats green blinking after 15 minutes and after Ant restart. Original-video quarter-second samples confirm periodic green on/off. Battery PDO SOC is decoded; confirmed A3771 SOC falls after restart, but pile controller state, output current/voltage, contact/relay state, charge-enable handshake, and final fix remain unresolved.

## Door Lock E-stop Power-cut State Divergence

Knowledge file: `docs/problem-tracking-unknown/knowledge/door-lock-estop-power-cut-state-divergence.md`

### First Checks

1. Establish one synchronized timeline.
   - Capture E-stop transition,动力电源 transition, command ID, command
     admission, result code, lock output, physical latch, feedback with
     quality/freshness, local indicator, and UI toast.
   - A command-to-toast interval is only a timeout clue until matched to an
     explicit timer or trace.
2. Validate the safety-state contract.
   - If C-door close is prohibited under E-stop, reject or disable it with the
     interlock reason before reporting hardware failure.
   - If it is permitted, prove the required output and feedback paths remain
     powered and sampled.
3. Split the five state layers.
   - User command admitted or rejected.
   - Lock output energized, blocked, or unavailable.
   - Physical latch open or closed.
   - Controller feedback value plus validity, freshness, timestamp, and epoch.
   - Backend/frontend alarm classification and wording.
4. Map the local indicator.
   - Green can represent local power, output, sensor feedback, or latch state.
   - Do not use color as backend or mechanical truth without a signal map.
5. Inspect feedback acquisition.
   - Check PLC/safety-controller/EasyBox/CAN input, power domain, subscription
     readiness, boot epoch, sequence, and stale-value handling.
   - Power loss should produce `unknown/unavailable` when validity is lost,
     rather than a trustworthy-looking retained value.
6. Inspect timeout, retry, and alarm mapping.
   - Distinguish `interlock_blocked`, `output_unavailable`,
     `feedback_unavailable`, `feedback_timeout`, `feedback_mismatch`, and
     `lock_hardware_failed`.
   - Bind each toast to the command ID and result code that created it.
7. Load the adjacent M141 EasyBox branch only when supported.
   - `m141/knowledge/easybox-power-cycle-safety-state-stale.md` applies when a
     gateway power transition or stale imported-node startup snapshot is
     evidenced.
   - Station similarity alone does not transfer that case's cause or
     `V3.1.4` fix.
8. Close with a safety-state matrix.
   - Test E-stop restored/not restored x动力电源 on/off x door open/closed.
   - For each row, align command, output, physical latch, feedback validity,
     result code, and user-facing wording.

### Evidence

- Frontend event log with exact button, command ID, local gate, and toast
  creation.
- Backend request/result trace with admission, timeout, retry, idempotency, and
  result code.
- PLC/safety-controller/EasyBox/CAN timeline for E-stop, safety relay, lock
  output, lock feedback, door sensor, validity, sequence, and source epoch.
- Wiring and power-domain map for lock actuator, feedback, indicator, and
  safety controller while动力电源 is cut.
- Mechanical latch verification independent of the local light.
- Deployed frontend/backend/PLC/EasyBox versions and alarm-code mapping.
- Written requirement for C-door behavior under active class-1 E-stop.
- Same-condition post-fix matrix and regression result.

### Exclusions

- Do not replace the lock from the toast alone.
- Do not call the lock healthy from a green light alone.
- Do not promote narration to raw feedback evidence.
- Do not infer the exact second command from a cropped control.
- Do not call a visible delay a confirmed timeout.
- Do not diagnose network/API without request or transport evidence.
- Do not classify a sorting station as an operator workstation from the word
  `station`.
- Do not apply M141 EasyBox `V3.1.4` as this pattern's fix without matching
  causal evidence.
- Do not claim closure without synchronized same-condition retest evidence.

### Examples

- `problem-tracking-unknown-pt-0175`: current source and a fully reviewed
  `18.600s` video show OmniSort/M141 context,动力电源 red, class-1 E-stop
  pink/red, and two `电磁锁上锁失败` notifications at `14:16:37` and
  `14:16:44`. A bright green local indicator and operator/source statements
  say the door is already closed. This confirms the divergence pattern only.

- `problem-tracking-unknown-pt-0175`: command/output/feedback logs, signal map,
  requirements, versions, root cause, fix, and same-condition acceptance are
  absent. The ten-second interval to the first toast remains a timeout
  hypothesis, and the M141 EasyBox branch remains evidence-conditional.

## Empty Move Gate Up Missed Loading Edge

Knowledge file: `docs/problem-tracking-unknown/knowledge/empty-move-gate-up-missed-loading-edge.md`

### First Checks

- Empty-move policy branch:
  - previous unload completes;
  - movement raises the gate although the source says the robot is empty;
  - stale UP state forces the next load through GateDown.
- Gate/load barrier branch:
  - feeder release occurs while GateDown delays Loading;
  - the required UID-1 edge occurs before load detection is armed.
- Sensor-state branch:
  - edge-only logic discards pre-entry occupancy;
  - UID-to-curtain/A-B mapping or expected direction/order is misunderstood;
  - initial high is accepted without transaction or stuck-high protection.
- Hardware branch:
  - gate mechanism, alignment, blockage, curtain alignment/contamination,
    wiring, filtering or intermittence.
  - Complete UP/DOWN events and dynamic UID edges lower, but do not eliminate,
    these branches.
- Task/fallback branch:
  - barcode/order identity, no-item publication and abnormal-outlet command
    are not joined to one raw-log operation.
- Build/release branch:
  - captured app is `2.1.0`, build `May 29 2026 09:49:48`, with blank App
    commit; fixed code/build and post-fix logs are absent.

### Evidence

- Stable join across robot, barcode/order, station, load sequence, UI event,
  camera and abnormal-outlet command.
- Complete robot log around previous unload, occupancy, movement, gate UP,
  GateDown, Loading, every UID edge, terminal A/B and error.
- Authoritative UID 0/1 to physical curtain and sensor A/B mapping.
- Source code for empty-move gate policy, feeder/load-arm barrier, entry-state
  snapshot, edge latch, debounce, direction/order predicate and timeout.
- Effective build/config for the incident and fixed version, including commit
  or package identity.
- Post-fix normal, pre-trigger, stuck-high/foreign-object, no-parcel,
  reversed/incomplete, repeated-load and recovery results.

### Exclusions

- Do not start with scanner/SKU or wave allocation when scan/task are accepted
  and the robot timeline exposes the load-state discriminator.
- Do not replace the light curtain from the no-item popup or final A/B zeros;
  both UIDs change dynamically in every captured failure.
- Do not call this a gate motor/CAN failure when UP/DOWN completions are present
  and no aligned motor/CAN error exists.
- Do not claim no post-start sensor rise; UID 0 rises in all three faults.
- Do not assign board-replacement causality without old/new evidence.
- Do not infer robot, barcode, exact attempt or abnormal outlet from video
  alone when the endpoint, identity and clock are absent.
- Do not claim the source fix was merged, deployed, sufficient or release-ready
  from `已验证通过` without a fixed build and raw adversarial retest.

### Examples

- `problem-tracking-unknown-pt-0160`: K16A40MN has three captured reason-3
  faults with UID-1 rises 104-177 ms before Loading during GateDown, versus
  nine successful controls with UID-1 rises 553-632 ms after Loading. The
  source attributes the setup to gate-up during empty movement.

- `problem-tracking-unknown-pt-0160`: project/site, operation-level UI/video/
  log join, physical UID/A-B mapping, direct empty-occupancy proof, code diff,
  fixed build and post-fix raw regression are missing.
- The video proves feeder transfer but not the final abnormal outlet.
- Previous-day mainboard replacement is not established as causal.

## Lift Wheel And Guide Containment Failure With Secondary Collision Risk

Knowledge file: `docs/problem-tracking-unknown/knowledge/lift-descend-auxiliary-wheel-derail-guide-rail-break-collision.md`

### First Checks

1. Preserve and identify the failed object.
   - Isolate lift, robot, stored energy, and falling/collision zones before handling or cycling.
   - Preserve wheel, guide, separate pieces, orientation, fasteners, debris, witness marks, fracture surfaces, and robot marks.
   - Identify the exact wheel, guide/lip, support, bracket, axle, bearing, fastener, or layer-board feature before assigning cause.
2. Test wheel-escape-first.
   - Measure engagement depth, flange/lip overlap, side/vertical clearance, bearing and axle play, bracket compliance, rail gap, and full-stroke minimum capture.
   - Check misalignment, obstruction, asymmetric load, lateral force, and worn/damaged contact surfaces.
3. Test guide-failure-first.
   - Inspect guide/support/fastener loosening, deformation, fracture, hole elongation, preload, assembly stack, material/process condition, and prior repair.
   - Map fresh versus old surface condition, material transfer, scrape direction, bent geometry, and wheel damage.
4. Test dual-motor skew and load path.
   - Correlate left/right motor command, position/encoder, following error, current/torque, speed, alarm, limit, CAN state, layer-board skew, load, and stroke position.
   - Measure frame squareness, rail parallelism, layer-board flatness, and dual-side height throughout travel.
5. Resolve collision order and escalation.
   - The source places robot impact after mechanical failure, but synchronized marks/logs are required to exclude collision-first or collision-amplified damage.
   - Independently verify how a lift structural fault inhibits robot-zone occupancy, reservation, commands, and motion.
6. Keep fracture mode open.
   - Overload, fatigue, installation stress, corrosion, material defect, and secondary impact remain unresolved without preserved macro/micro evidence and load history.

### Evidence

- As-found close-ups of both wheel/guide interfaces, bearings, axles, brackets, rail lips/ends/supports, fasteners, separate pieces, fracture surfaces, debris, material transfer, scrape direction, and robot marks before cleanup.
- Drawing/BOM/revision, dimensions, tolerances, rail straightness/parallelism, wheel engagement, side/vertical clearance, bearing play, bracket deformation, frame squareness, layer-board flatness, dual-side height/skew, and fastener torque.
- Load and context: payload distribution, obstruction/debris, direction, speed, acceleration, stroke position, temperature, endurance cycles, assembly/maintenance history, supplier/lot, prior adjustment, and known-good comparison.
- Synchronized lift traces around `2026-05-29 22:02:05`: both motor commands, position/encoder, speed, current/torque, following error, alarms, limits, interlocks, safety stop, and CAN state.
- Robot/RMS/scheduler traces: robot ID, pose/path, command, occupancy/reservation, lift-safe state, collision/bumper event, stop reason, and inhibit timing.
- Repair record and controlled full-stroke/load/endurance plus robot-zone interlock retest.

### Exclusions

- Do not call the held strip the broken guide rail or classify fracture/corrosion/fatigue from the JPEG alone.
- Do not claim the MOV shows derailment, rail break, powered lift motion, a robot, collision, or shutdown.
- Do not infer dimensional engagement, alignment, or clearance from oblique media without a fixed datum and measurements.
- Do not route first to scheduler, localization, robot path, motor, encoder, CAN, or firmware without evidence that precedes mechanical containment loss.
- Do not accept the source's event order as independently confirmed.
- Do not merge with `problem-tracking-unknown-pt-0091`, which concerns cover displacement/noise after endurance.
- Do not call the case repaired or resolved without a documented correction and controlled retest.

### Examples

- `problem-tracking-unknown-pt-0093`: current media confirms a post-incident wheel/guide/carriage-like inspection context and a separate held metal strip; it does not confirm the initiating sequence or root cause.

- `problem-tracking-unknown-pt-0093`: source reports auxiliary-wheel derailment, guide/structure damage, robot collision, and shutdown in CS002. Missing as-found identity/fracture mapping, measurements, synchronized lift/robot traces, repair, and retest keep all causal branches unresolved.

## Lift Module Cover-Shift Claim And Noise After Endurance

Knowledge file: `docs/problem-tracking-unknown/knowledge/lift-module-dust-cover-drop-noise-after-endurance.md`

### First Checks

1. Preserve the reported pair without assuming causation.
   - Cover shift and sound change are co-reported after endurance.
   - They may share one mechanical cause, or be independent/secondary symptoms.
2. Inspect retention first.
   - Loose or under-torqued fastener, slotted-mount slip, insufficient clamp, missing retention, or adjacent-joint movement.
   - Preserve fasteners, slots, witness marks, debris, and as-found geometry before adjustment.
3. Measure structural geometry.
   - Bracket/sheet deformation, tolerance stack, thermal growth, or load-induced deflection may change position or dynamic clearance.
   - Compare fixed-datum left/middle/right values across unloaded/`8KG`, cold/warm, and static/moving states.
4. Test cover contact.
   - Inspect carriage, belt, roller, guide, frame, cable, and cover edges through the complete travel envelope.
   - Require repeatable position-aligned contact, polishing, debris, vibration, or sound evidence.
5. Keep an independent-noise branch open.
   - Bearing, roller, belt tracking/tension, guide, carriage, or another moving interface can create the changed sound without cover contact.
6. Open drive/control branches only from aligned evidence.
   - Motor, drive, encoder, command, or CAN branches require synchronized current, torque, speed, alarm, state, or trace evidence.

### Evidence

- Full-travel audio/video before and after the sound change, with position, direction, speed, load, temperature, and repeatability.
- Fixed-datum left/middle/right cover position and minimum-clearance measurements under unloaded/`8KG`, cold/warm, static/moving states.
- As-found close-ups of fasteners, slots, brackets, witness marks, lower edge, guides, belt/roller/carriage path, polishing, debris, and deformation.
- Assembly drawing, nominal datum/tolerance, BOM/revision, torque standard, calibrated tool record, maintenance history, and same-revision known-good comparison.
- Synchronized current, torque, speed, vibration, driver alarm, controller, encoder, and CAN evidence if a drive/control branch is suspected.
- Teardown result, corrective action, controlled A/B, loaded endurance rerun, and measurable post-repair acceptance evidence.
- Product line and project identity.

### Exclusions

- A red line, arrows, alt text, or unscaled oblique photo is not an independent displacement measurement.
- Co-occurrence does not prove the cover caused the noise.
- Improvement after retightening/repositioning does not distinguish vibration loosening, torque-process failure, deformation, or design weakness.
- Do not diagnose motor, driver, encoder, CAN, or software first without synchronized evidence.
- Do not merge with M111 lift-belt motor/no-load red-blink, M145 throwing-baffle scrape, Mantis gear/rack wear, or lift auxiliary-wheel derail/guide-rail break branches without their discriminating anchors.
- Do not assign an official product line from `大版`.

### Examples

- None. The current image confirms only an annotated inspection region and visible scene geometry, not a measured cover shift or sound source.

- `problem-tracking-unknown-pt-0091`: source reports `8KG/163h`, changed/louder sound, and `2-3mm` stainless-cover drop. One fully reviewed annotated JPEG lacks scale, baseline, joint/contact detail, and motion/audio. No diagnosis, fix, or retest exists.

## Rail Power Alarm Lifecycle After Power Cut Or Startup

Knowledge file: `docs/problem-tracking-unknown/knowledge/rail-power-alarm-flood-after-power-cut.md`

### First Checks

1. **Identity and run correlation**
   - Confirm site, device, controller instance, software revision, clock, and run before merging screenshots, statements, and logs.
2. **Expected-state gate**
   - Determine charge-complete, system-started, startup-ready, commanded rail state, operating mode, and intentional-maintenance state.
3. **Physical rail and IO**
   - Verify separate voltage/current telemetry and power controls for rail 1/2; localize real low voltage, delayed restoration, wiring, mapping, or hardware faults.
4. **Trigger persistence**
   - Check continuous threshold duration, timer reset, startup initialization, hysteresis, and monotonic time.
5. **Active alarm lifecycle**
   - Trace one stable alarm key through pending-on, active, acknowledged/dismissed, pending-off, and cleared.
6. **Duplicate ownership**
   - Find the first duplicate create across evaluator, concurrent workers, retries, event bus, database, API, and UI rendering.
7. **Requirement/deployment skew**
   - Compare field software and configured threshold/clear semantics with the approved requirement revision.

### Evidence

- One correlated site/device/run and authoritative source clock.
- Rail 1/2 raw voltage/current with exact timestamps and threshold comparisons.
- Charge-complete, system-started, ready, expected-on, commanded power, and maintenance/mode transitions.
- Alarm evaluator logs containing timer start/reset, stable alarm key, event ID, and create/update/acknowledge/clear decisions.
- Database/API rows, message IDs and retry headers, and frontend request/render evidence for the same key and window.
- Deployed software/configuration and requirement revisions.
- Before/after acceptance results for startup, real low rail, intentional off, threshold chatter, popup close, recovery, process restart, reconnect, and retry.

### Exclusions

- Repeated UI rows do not prove repeated physical faults or identify the producing layer.
- An auto-cleared alarm does not prove a false alarm; the condition may have recovered.
- Popup close is not alarm clear.
- A large event-table total is not the count of one alarm type.
- Do not interpret a persistence threshold as an emission cadence.
- Do not merge evidence from different sites or runs without correlation.
- Do not suppress a fault when the system authoritatively declares the rail expected-on.
- Do not assign scheduler, network, embedded, hardware, database, or frontend ownership from alarm text alone.

### Examples

- A reviewed OmniSort requirement defines separate rail 1/2 telemetry, alarm trigger only after rail voltage remains `<=25V` for more than 30 seconds after charging completes and the system starts, popup close without direct alarm clear, continued operation after alarm, and automatic clear only after voltage remains normal for 30 seconds.

- Field evidence can show simultaneous rail 1/2 rows and a later burst of multiple rows per second while the source describes a fixed interval. Without one correlated site/run, raw telemetry, alarm IDs, evaluator decisions, and deployed revision, this supports lifecycle and duplicate-ownership checks but not a hardware or software root cause.

## RMS Status Visibility, Carrier Flap, And Ant Collision

Knowledge file: `docs/problem-tracking-unknown/knowledge/rms-robot-message-delay-network-carrier-collision.md`

### First Checks

1. Clock and identity branch.
   - Normalize UTC payload, local UI, carrier, and video clocks.
   - Require event-valid mapping between dynamic A-labels and physical J-labels.
2. Physical collision branch.
   - Establish initiator, orientation, contact side, final geometry, and whether contact is visible or only source-reported.
   - Bumper/E-stop proves a safety reaction, not the initiating mechanism.
3. Command/status lifecycle branch.
   - Compare scheduler send, robot receive, physical movement, status publish, and consumer receive separately.
   - Near-simultaneous `PROCESSING -> COMPLETE_FAILURE` may indicate late/coalesced visibility or immediate safety stop; it does not prove a complete move in that interval.
4. Fleet scheduler/work-queue branch.
   - For `leave time is too long`, inspect the preceding command, planned leave, actual leave, queue ownership, and reservation state.
   - Multiple warned robots widen the scope but do not identify wire transit.
5. Network path branch.
   - Map the carrier-flapping interface to AP/switch/broker/RMS/robot paths.
   - Correlate link state with ping, pcap, MQTT, broker, and consumer timestamps before assigning ownership.
6. Traffic-safety branch.
   - During stale or missing state, reservations should remain occupied and conflicting followers should be held.
   - A network or status delay does not by itself explain why a physical conflict was admitted.
7. Robot-local branch.
   - Inspect command receive, motion/localization, bumper/E-stop, controller state, and status publish.

### Evidence

Closure requires the event-time logs, topology, packet/consumer timestamps,
identity mapping, synchronized media, and bounded post-remediation replay listed
above. Until those artifacts are available, retain the causal and release gaps.

### Exclusions

- Do not call `leave time` a wire-latency metric without field semantics and packet/consumer timestamps.
- Do not call C111 NIC, switch, AP, broker, or robot network the root cause from carrier overlap alone.
- Do not present A3772 as J37A78 without mapping evidence.
- Do not use a theoretical move duration as the measured normal duration of the full command/status lifecycle.
- Do not infer collision order from unreadable or occluded monitoring frames.
- Do not stop at a network explanation; verify scheduler reservation and follower-admission safety.
- Do not claim remediation or release readiness when the source solution section and post-fix replay are absent.

### Examples

In `problem-tracking-unknown-pt-0105`:

- C111 `enp2s0` is source-recorded down at local `14:27:28`, loses its DHCPv6 lease at `14:27:29`, and regains carrier at `14:27:38`.
- RMS sends A3772 command-label-1 at local `14:27:34.767`, during that carrier-down interval.
- A3772 status payload is `PROCESSING` at `06:27:43.949Z` and `COMPLETE_FAILURE` at `06:27:43.980Z`, a 31ms status interval, with rear-bumper safety stop and E-stop.
- Derived boundaries are exact: command send to `PROCESSING` visibility is `9.182s`; carrier regain to `PROCESSING` visibility is `5.949s`; `PROCESSING` to failure visibility is `0.031s` / `31ms`. The first two remain aggregate visibility/lifecycle intervals, not measured wire transit.
- The reviewed video shows an unlabeled Ant starting toward the left foreground around local `14:27:42.8`; contact and identity are occluded.
- Twelve event-window `leave time is too long` rows span A2055, A2046, A2044, and A3769, with about `2.286-11.856s` values.
- A source-authored whiteboard labels the next-day photographed lineup left-to-right as J37A72, J37A75, and J37A78.

This proves temporal correlation and delayed/stale visibility risk. It does not distinguish command delivery, scheduler queueing, robot execution, or status-return delay, and it does not prove that C111 `enp2s0` is on the robot path.

- The pt-0105 collision chain remains source-reported because contact and robot identities are occluded in the reviewed video.
- The exact owner of the 9.182s send-to-`PROCESSING` visibility interval remains unresolved without robot, broker, and consumer timestamps.
- The relevance of C111 `enp2s0` remains unresolved without event-time topology or packet-path evidence.
- Root cause, remediation, replay behavior, and recurrence status remain unknown because the source solution section is empty.

## OmniSort Startup Power Precondition And Delayed Feedback

Knowledge file: `docs/problem-tracking-unknown/knowledge/startup-power-absent-delayed-prompt.md`

### First Checks

1. **Define the startup contract.**
   - Name every required predicate, authoritative producer, acceptable age,
     unknown-state policy, blocker priority, response code/message, and timing
     SLO.
   - “Immediate” is a requirement intent until the product SLO is explicit.
2. **Capture one state vector.**
   - Record raw动力电源, rail voltage/current, controller, feeder, E-stop,
     robot readiness, mode, sample timestamps/versions, quality, and expected
     state on one clock.
   - A red UI indicator is display evidence, not raw IO proof.
3. **Trace the transaction.**
   - Correlate UI intent, request ID, API receipt, authoritative snapshot,
     guard evaluation, acceptance/rejection, state transition, side effects,
     timeout/cancellation, terminal response, and rendered state.
   - A screenshot of `开机中` does not prove clickability or backend
     acceptance.
4. **Separate UI and backend gates.**
   - UI disabled state reduces operator error.
   - The backend is authoritative and must reject direct, replayed, or stale
     requests before entering STARTING or issuing effects when a required
     predicate is absent/unknown.
5. **Test freshness and TOCTOU.**
   - Validate from one fresh/versioned snapshot rather than a previously
     rendered value.
   - Distinguish power absent before request from power lost after acceptance.
     The latter requires a safe abort and a different terminal reason.
6. **Test reason selection.**
   - When power, E-stop, controller, feeder, or robot readiness are invalid
     together, return a deterministic primary reason or complete blocker set.
   - Do not allow a downstream generic timeout to mask an already-known
     precondition.
7. **Localize state incoherence.**
   - Red动力电源 together with nonzero rail V/I or green controller/feeder may
     represent different power domains, stale samples, mapping defects, or
     valid independent signals.
   - Prove topology, source, sample time, and consumer before assigning
     frontend, backend, cache, gateway, PLC/EasyBox, wiring, or hardware cause.
8. **Close with a matrix, not one happy path.**
   - Prove fail-fast rejection, safe mid-start abort, restored-power startup,
     repeatability, idempotency, and rendered/backend convergence.

### Evidence

- UI event/disabled-state trace with click time, request ID, rendered state, and
  source build.
- Startup API request/response and backend guard/state-machine logs.
- Raw动力电源 and related PLC/EasyBox/IO/CAN/gateway samples with timestamp,
  version, quality, cache age, and topology.
- Orchestrator timer, cancellation, side-effect, terminal-reason, and
  idempotency records.
- Event/popup record for the reported generic message.
- Product requirement for predicates, reason priority, exact response, and
  latency SLO.
- Code diff, deployed identity, configuration, and repeated acceptance results.

### Exclusions

- Do not claim the control was clicked/clickable or the API accepted from a
  screenshot alone.
- Do not claim a 606-second click or error delay from page time and
  `开始时间` alone.
- Do not treat a red indicator as raw IO or identify implementation ownership
  from color.
- Do not treat nonzero rail V/I as proof that the required动力电源 predicate
  was valid; first map the domains.
- Do not diagnose intentional power absence as a spontaneous hardware failure.
- Do not exclude signal-acquisition hardware, wiring, PLC/EasyBox, or gateway
  until raw samples and topology are available.
- Keep repeated rail-power alarm lifecycle, pause/reboot readiness, door-lock
  E-stop divergence, and shutdown completion gates on separate routes.
- Do not claim a fix without deployed identity and the full acceptance matrix.

### Examples

- **pt-0172:** current source says startup remained clickable after an
  intentional动力电源 cut and later produced a generic power-state message.
  The M137 Sort Control System frame at `15:15:53` shows red动力电源,
  green `启动`, `开机中`, displayed `开始时间 15:05:47`,
  `57.71V/4.9A`, and four gray/`初始化` robots.

- **pt-0172:** the click/API path, exact timing, `开始时间` semantics, raw
  power signal, state freshness, power-domain mapping, side effects, blocker
  priority, implementation, repair, and retest are unavailable.

## Pause/Power-Cycle/Resume Robot Readiness Gate

Knowledge file: `docs/problem-tracking-unknown/knowledge/system-pause-manual-robot-reboot-heartbeat-gate.md`

### First Checks

1. Establish the intentional operation timeline.
   - Record pause, robot power-off/on, green indication, resume, package arrival, command creation, and first alarm.
   - Do not relabel an intentional power cycle as an unexplained reboot.
2. Prove robot runtime readiness beyond LED color.
   - Require boot completion, acceptable voltage, fresh heartbeat, `IDLE`, session/command-channel readiness, and scheduler-online state.
3. Trace heartbeat end to end.
   - Align robot-emitted `HEALTH_EVENT`, network/session transport, scheduler last-seen state, offline transition, and UI alert.
   - Verify configured cadence and loss threshold instead of inferring them from documentation.
4. Inspect pause/resume gating.
   - Determine whether power cycling invalidates stale online/readiness state.
   - Block queued and new package commands until fresh post-reboot readiness checks pass.
5. Trace the command lifecycle.
   - Preserve command ID, type, target layer, create/dispatch/ack/end times, timeout configuration, and final error.
   - Resolve narrative elapsed time separately from displayed timeout configuration.
6. Verify alert and recovery behavior.
   - Check detection time, operator notification, acknowledgement, task suppression, recovery action, and state after recovery.
7. Separate transport/process alternatives.
   - Robot boot/process, power, AP/network/MQTT, scheduler session, stale cache/state, and command-channel loss can all suppress heartbeat or readiness.
8. Verify policy and regression closure.
   - Exercise normal, pause-only, power-cycle-only, combined pause/power-cycle/resume, restart, and repeated-cycle paths under the supported reconnect policy.

### Evidence

- Exact pause, power-off/on, green-indicator, resume, package-arrival, command-create, and first-alarm timestamps.
- Raw `HEALTH_EVENT` send/receive history, scheduler last-seen state, offline transition, configured cadence, and threshold implementation.
- Robot boot/NXP logs, voltage, `IDLE`, session/reconnect, MQTT/network, and command-channel state.
- Scheduler records for the affected command: type, target, create/dispatch/ack/end times and timeout calculation.
- UI event history before and after the change, including alert details, acknowledgement, task suppression, and recovery.
- Post-change reproduction across normal, pause-only, power-cycle-only, combined, restart, and repeated-cycle paths.

### Exclusions

- Do not treat intentional power cycling as spontaneous reboot or power instability.
- Do not equate green indication with heartbeat, scheduler-online, `IDLE`, or command readiness.
- Do not diagnose physical receiving mechanics before proving online/readiness and command dispatch.
- Do not call heartbeat loss the confirmed command-timeout root cause without aligned robot, transport, scheduler, and command logs.
- Do not route to network/AP/MQTT first without transport or multi-robot evidence.
- Do not infer actual elapsed time from `timeout: 600s`; correlate command creation and timeout semantics.
- Do not claim the 3s/9s gate, task block, acknowledgement, or post-change success from a heartbeat-loss summary row alone.
- Do not assume automatic reconnect is required when the recorded product decision excludes it.
- Read timestamps from original pixels; generated descriptions may confuse popup occurrence and screenshot-header times.

### Examples

- A later popup records `END CMD TIMEOUT ERROR` for `K16A36MN`, `seq: 148033`, `timeout: 600s`, occurrence `11:37:09`. A separate later UI row records robot offline due to heartbeat loss. Together they justify readiness/heartbeat gating as the first diagnostic path, but do not establish causal linkage or post-change success.

- Exact operation and command timestamps, heartbeat samples, threshold enforcement, robot/session state, command lifecycle, product identity, reconnect requirement, and post-change reproduction remain unknown.

## System Reset Queue Lock Race Produces QUEUE RESET

Knowledge file: `docs/problem-tracking-unknown/knowledge/system-reset-queue-lock-race.md`

### First Checks

1. Intentional reset overlaps a test-order enqueue/lock.
   - Source claims queue clear interrupts the in-flight lock.
   - UI shows a queue-reset alarm and test-order retry action.
2. Recovery succeeds but alarm policy is not test-aware.
   - A deliberate test may require cancellation/retry rather than a production
     exception popup.
3. Recovery is incomplete.
   - Orphan locks, duplicate tasks, stale rows, missing work, or non-idempotent
     retry can remain after restart.
4. Production queue failure.
   - Without intentional reset evidence, inspect persistence, scheduler restart,
     lifecycle races, duplicate locks, and cross-service state.
5. Unrelated domains.
   - CAN and network faults need aligned protocol or connectivity evidence.

### Evidence

- Same-window reset, queue, task, lock, scheduler, and persistence logs.
- Stable task/order ID plus authoritative test/production classification.
- Before/after queue and lock snapshots and retry result.
- Alarm-policy implementation diff and retained audit event.
- Controlled validation for intentional test reset and production failure paths.

### Exclusions

- Do not use the screenshot alone to prove queue clear, lock overlap, or root cause.
- Do not globally suppress `QUEUE RESET` by message string.
- Do not use `RETRY CREATE TEST ORDER` as proof of backend task classification.
- Do not call recovery complete without queue/lock/task reconciliation.
- Do not treat the 31m58s event-to-header difference as reset duration.
- Do not diagnose CAN without heartbeat, SDO, NMT, or bus-error evidence.
- Do not diagnose network/AP without disconnect, MQTT, ping, roaming, or
  service-communication evidence.
- Do not assign a product line or project from the visible `M141` marker alone.

### Examples

- `problem-tracking-unknown-pt-0176`: revision 91 and its original screenshot
  confirm a `QUEUE RESET` event at `15:54:06` with a test-order retry action after
  the source-described deliberate mains cut. They do not confirm backend queue
  clear, lock overlap, or recovery consistency.

- `problem-tracking-unknown-pt-0176`: reset/queue/lock logs, task identity/type,
  recovery reconciliation, implementation diff, production-path validation,
  product line, and project remain unavailable.

## OmniSort WCS Offline Update Artifact Identity And Version Metadata

Knowledge file: `docs/problem-tracking-unknown/knowledge/wcs-offline-update-wrong-frontend-git-info-missing.md`

### First Checks

1. **Requested identity is ambiguous or lost.**
   - Capture product, project, component, layer, repository, branch/tag, commit,
     package type, target host, and deployment directory as one intended tuple.
   - In the reviewed case, the CI context is OmniSort WCS frontend:
     `Azure_OmniSortWCSFrontend`, repository
     `OmniSortApplication/_git/wcs-frontend`, `APP_NAME=hc_sort_wcs`, branch
     `release-v2`, commit `d2eb5fd5`, and `OFFLINE=yes`.
2. **Build output belongs to the wrong component.**
   - The same WCS frontend workspace emits
     `release-v2-d2eb5fd5-rcs-frontend.update.run` and the corresponding tarball.
   - This is a confirmed identity mismatch before transfer or activation.
3. **Deployment succeeds for the wrong artifact.**
   - The reviewed target receives and executes the RCS frontend package, then
     prints `前端更新完成: rcs-frontend d2eb5fd5`.
   - The success line proves that script path completed; it does not prove the
     requested WCS frontend was updated.
4. **Version comparison mixes component ownership.**
   - Sort-WCS `/server-status` displays
     `refs/tags/v12.0.0-31-ga37dcc4d` after the wrong frontend deployment.
   - Establish whether a displayed value belongs to frontend, backend, API, or
     package metadata before comparing it with a build commit. A frontend commit
     and a backend-owned version field are not a valid like-for-like check.
5. **Service-status metadata pipeline fails.**
   - A second recording proves `/pda` loads and `/server-status` remains blank.
   - The source says the WCS backend package omitted `git_info.json`, making the
     service-status API fail. That causal explanation is a source claim because
     no package listing, deployed file check, API response, browser console, or
     backend log is available.
6. **Verification reports closure without proving both failures are fixed.**
   - Validate intended artifact identity and service-status behavior separately.
   - A healthy route, green CI job, or source statement that verification passed
     cannot substitute for component-specific package and endpoint checks.

### Evidence

- Intended deployment tuple and owner for every field.
- Jenkins job configuration, build parameters, and raw console output.
- Offline-update script source plus the exact WCS/RCS selection fix.
- Generated package manifest, hashes, and unpacked before/after contents.
- Target-side received hash, extracted payload, running identity, and rollback
  state.
- Version-field ownership contract and component-specific provenance.
- Browser network/console output and backend service-status API logs.
- Independent post-fix package, route, API, and version verification.

### Exclusions

- Do not start with browser cache while the build/deploy chain contains a
  confirmed WCS-to-RCS artifact mismatch.
- Do not infer a whole-site or network outage when `/pda` loads in the same
  application session.
- Do not compare a frontend commit with a backend-owned version field unless the
  ownership contract proves they should match.
- Do not use `git_info.json` visible in a frontend CI workspace as proof that a
  backend package or deployed backend contains it.
- Do not treat Jenkins green, `scp` success, executable permission, or a generic
  update-success line as proof of the requested component.
- Do not call the repair verified without the script diff, package/deployment
  evidence, endpoint result, and component-specific version check.

### Examples

- `problem-tracking-unknown-pt-0054`: an OmniSort WCS frontend job with
  `APP_NAME=hc_sort_wcs`, `release-v2`, and `d2eb5fd5` generated, transferred,
  executed, and reported success for `rcs-frontend`; a later recording shows
  `/pda` working and `/server-status` blank.

- `problem-tracking-unknown-pt-0054`: the exact project-selection code defect,
  version-field ownership, backend `git_info.json` omission, API failure, final
  fixes, and post-fix verification remain unavailable.

## WMS mult-led Color Accepted But Not Applied

Knowledge file: `docs/problem-tracking-unknown/knowledge/wms-mult-led-color-override-ignored.md`

### First Checks

1. Resolve request identity and target semantics.
   - Record actual `systemId`, `wallId`, `index`, color enum, `isTwinkle`, and target physical segment.
   - Do not use unresolved client templates as final request evidence.
2. Separate API acceptance from output correctness.
   - HTTP 200 and `success: true` show handler acceptance only.
   - Continue through runtime resolution, command generation, controller acknowledgement, and physical output.
3. Compare input and parallel color-state fields.
   - Capture request `color`, `isColorByWms`, resolved `color`, and `_color_`, including type and value.
   - Identify which field the downstream WLED/HLED command actually consumes.
4. Traverse every actuator override branch.
   - Inspect `businessInstance.isActuator`, `throwFail`, `colorInfo.DOWN`, `isFull`, `isCoverFullBoxColorWhenActuatorMode`, and `colorInfo.FULL`.
   - Confirm `color` and `_color_` remain equal after each applicable branch.
5. Verify emitted command and target mapping.
   - Capture the exact WLED/HLED payload, controller acknowledgement, index-to-segment mapping, and observed target color in one window.
6. Bound version and configuration differences.
   - Compare exact M123/M131 build identity, color constants, feature flags, wall layout, and actuator/full-box settings.
7. Close with a regression matrix.
   - Exercise colors `1` and `4`, multiple indices, default/down/full-box conditions, normal operation, and restart/reload boundaries.

### Evidence

- Backend logs covering request resolution, color-state assignments, branch conditions, and command generation.
- Runtime values and types for `isColorByWms`, `color`, `_color_`, `colorInfo.DOWN`, `colorInfo.FULL`, `isFull`, `isCoverFullBoxColorWhenActuatorMode`, `businessInstance.isActuator`, and `throwFail`.
- Actual `systemId`, `wallId`, `index`, color-enum mapping, and target-segment mapping.
- Exact emitted WLED/HLED payload, controller acknowledgement, and device-side log.
- Repository/commit/full diff, deployed build identity, and automated tests for all assignment branches.
- Post-fix physical retest for colors `1` and `4`, multiple indices, full-box/default paths, normal path, and restart/reload.

### Exclusions

- Do not route wall/workstation light strips to robot-body `ALLCAN-LED` state-color diagnosis.
- Do not diagnose total WLED/HLED power loss while the strips remain illuminated.
- Do not call default/full-box overwrite confirmed from the presence of those expressions alone.
- Do not assume `_color_` is the downstream command field without runtime or source context.
- Do not treat a persistent red segment as proof that either requested color worked until target mapping is known.
- Do not replace hardware until a correct payload is proven to reach the intended controller/segment without expected output.
- Do not close on the supplied code image or source `修改代码` statement without deployed-code and post-fix evidence.

### Examples

- An accepted batch-light request used `index: 4` with `color: 4`, then `color: 1`; both physical checks remained predominantly green. The supplied code image synchronized `_color_` with `color` in two actuator branches, making parallel state divergence the first code-level check while leaving root cause and repair unconfirmed.

- The actual target IDs, enum mapping, target segment, runtime values, downstream consumer, emitted payload, exact build/commit, and post-fix result remain unknown.

## Wormhole Low-temperature Reboot LAN Unreachable

Knowledge file: `docs/problem-tracking-unknown/knowledge/wormhole-low-temp-reboot-lan-unreachable.md`

### First Checks

1. Separate CAN fixture success from LAN boot failure.
   - If CAN command send succeeds before the wait period, do not diagnose CAN first.
   - Focus on the post-reboot LAN bring-up window.
2. Confirm expected network target.
   - The reviewed candidate image's S21 `hc_firstint` explicitly sets `network.lan.ipaddr=192.168.40.1`, `/24`, and DSA ports `lan1` through `lan5` on first boot.
   - This proves image intent, not failed-device runtime state. Check active UCI, bridge, interface, DSA port, and management route before accepting or rejecting the target.
3. Inspect firmware/config migration risk.
   - For OpenWrt images, inspect metadata before testing.
   - If the image reports `image 1.1, device 1.0` or `Config cannot be migrated from swconfig to DSA`, wipe/rebuild config or explicitly verify the migrated network config.
   - Check `/etc/config/first_boot_flag`: in the reviewed image an existing flag makes `hc_firstint` skip `set_network`, so a retained stale overlay can prevent the intended DSA/IP setup from being regenerated. Treat this as a branch until the failed device proves it.
4. Compare successful and failed cold boots.
   - Capture serial console, kernel `dmesg`, `logread`, netifd, PHY/link, and DSA switch logs from a successful cycle and a failed cycle.
   - Find the first divergence before deciding hardware or software root cause.
5. Only then inspect low-temperature hardware branches.
   - Check PHY/switch cold start, MT7621 reset/clock, power rails, flash/config read, connector/interface board, and cable/link LEDs.
   - Low temperature is a stress condition, not a root cause by itself.

### Evidence

- Temperature chamber setpoint and actual board temperature for successful and failed cycles.
- Reboot cycle number, command sent, wait time, and exact connectivity-check timestamps.
- Serial console logs from successful and failed cycles.
- OpenWrt `dmesg`, `logread`, netifd, `/etc/config/network`, `ip addr`, `bridge link`, `ethtool` or equivalent PHY/link status.
- Installed-image identity, `/etc/config/first_boot_flag`, `ubus call system board`, active UCI, `hc_firstint` output, overlay-preservation decision, and whether the DSA network initializer completed.
- ARP/ping/packet capture from the test PC side.
- Firmware image metadata and whether config was wiped or migrated.
- Power rail, reset, and clock measurements under low temperature if logs point to hardware boot instability.

### Exclusions

- Do not classify as CAN bus failure when the visible test shows CAN command success and the failure is in LAN connectivity.
- Do not claim hardware low-temperature defect without failed-cycle boot/link/power evidence.
- Do not claim OpenWrt firmware defect from image metadata alone; treat it as a high-priority branch requiring config and boot-log verification.
- Do not equate package intent with runtime fact: `192.168.40.1`, DSA ports, and `hc_firstint` in the image do not prove the failed board applied them.
- Do not promote a retained `first_boot_flag` to root cause without the failed device's overlay, active UCI, and boot evidence.
- Do not accept a single successful ping before the next reboot as proof that failed cycles have no issue.
- Do not keep using `192.168.40.1` as target without confirming expected IP after firmware/config changes.

### Examples

- `problem-tracking-unknown-pt-0090`: Wormhole baseboard `P2672-A2-WORMHOLE1-1` with interface board `P2674-A1-MANTIS-LINK`.
  - Source reports `-15°` repeated power-cycle testing: the 42nd reboot failed, then the 24th reboot after another power-on failed again.
  - Source reports `-5°` cold reboot testing: the 20th reboot also failed.
  - Screenshot at `2026-05-19 20:51:20` starts checking `192.168.40.1`; three failures occur by `20:51:35`, then the script terminates.
  - Screenshot at `2026-05-20 16:48:13` starts checking `192.168.40.1`; three failures occur by `16:48:28`, then the script terminates.
  - Screenshot at `2026-05-21 15:29:03` starts checking `192.168.40.1`; three failures occur by `15:29:18`, then the script terminates.
  - Attached firmware is `u-boot legacy uImage, MIPS OpenWrt Linux-6.12.74`, OpenWrt `25.12.2`, target `ramips/mt7621`, board `wormhole_mt7621`.
  - Header and kernel-payload CRCs are valid; the image contains SquashFS 4.0 with 2,853 inodes and Wormhole version `v2.0.0-rc1-1-g68f2658-local`.
  - Firmware metadata warns `image 1.1, device 1.0`, force/wipe required, and config cannot migrate from `swconfig` to `DSA`.
  - S21 `hc_firstint` sets `192.168.40.1/24` and DSA ports `lan1` through `lan5` only when `/etc/config/first_boot_flag` is absent; current evidence does not show the failed board's marker or applied config.

- `problem-tracking-unknown-pt-0090` lacks failed-cycle serial logs, installed-image proof, active UCI/first-boot marker, netifd/DSA/PHY status, PC-side packet capture, chamber telemetry, and hardware measurements. Use it as a diagnostic pattern, not a confirmed root cause.
