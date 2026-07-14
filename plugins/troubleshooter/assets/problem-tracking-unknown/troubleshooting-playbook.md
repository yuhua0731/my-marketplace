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

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Actuator Lock Scan Success Result Hidden

Knowledge file: `docs/problem-tracking-unknown/knowledge/actuator-lock-scan-success-result-hidden.md`

### First Checks

1. Confirm scanner input is successful.
   - The visible UI shows a `扫码成功` toast.
   - Scan record lists barcodes on both operation stations.
   - This is not scanner hardware, serial, or barcode-format failure.
2. Confirm the missing surface.
   - The defect is the upload/result panel not rendering the scanned barcode.
   - The scan record itself may still contain barcode text.
3. Inspect render gating by mode.
   - Code diff shows the old condition:
     `!autoScan && !isPackage ? renderScanResultFromSocket : null`.
   - Fix adds:
     `!autoScan && !isPackage && (currentModeInfo.type === 'orderGroupType' || currentModeInfo.type === 'actuatorType')`.
   - The missing branch was `actuatorType`, so actuator manual scan succeeded but the result renderer was not selected.
4. Inspect lock display semantics.
   - Second code diff restricts the lock quantity display to `modeType === 'orderGroupType'`.
   - This avoids showing order-group lock quantity semantics in actuator mode.
5. Verify after repair.
   - In actuator manual scan / lock-sowing mode, scan a barcode and confirm both scan record and upload/result panel display the expected barcode.
   - Confirm order-group lock display still works and actuator mode does not incorrectly show order-group lock quantity.

### Evidence

- UI screenshot or video showing actuator/manual scan mode, `扫码成功`, scan record barcode, and missing upload/result display.
- Code diff or commit showing render condition includes `actuatorType`.
- Code diff or commit showing lock display remains limited to order-group semantics.
- Post-fix retest in actuator mode and order-group mode.
- Runtime values for `autoScan`, `isPackage`, `currentModeInfo.type`, and `modeType`.

### Exclusions

- Do not diagnose scanner hardware, focus, serial framing, or barcode content when the UI already shows `扫码成功` and scan records contain barcodes.
- Do not merge with the non-lock stale-display branch unless the symptom is post-delivery barcode not clearing.
- Do not treat missing upload/result display as backend ingestion failure until scan record and frontend render conditions are checked.
- Do not show order-group lock quantity in actuator mode as a shortcut fix.

### Examples

- `problem-tracking-unknown-pt-0111`: actuator manual-scan lock-sowing mode shows `扫码成功` and scan records, but the upload/result panel is blank. Code diff adds `currentModeInfo.type === 'actuatorType'` to `renderScanResultFromSocket` eligibility and scopes lock quantity display to `orderGroupType`.

- `problem-tracking-unknown-pt-0111`: raw frontend state dumps, source commit, and post-fix retest are not local. Root cause confidence is high for frontend display gating because the visible code diff directly matches the symptom and resolution.

## Actuator Non-lock Barcode Pool Stale Display

Knowledge file: `docs/problem-tracking-unknown/knowledge/actuator-non-lock-barcode-pool-stale-display.md`

### First Checks

1. Confirm this is not scanner read failure.
   - The case says scan succeeds and parcel delivery succeeds.
   - The defect is stale UI/state after delivery, not missing scanner input.
2. Confirm actuator + non-lock mode.
   - Screenshot evidence shows the UI toggle/state marked `非锁定`.
   - This mode should not keep the consumed barcode as a locked seed after delivery.
3. Inspect barcode-pool consumption.
   - Code screenshot shows `tryToPullProductBarcodeFromPool`.
   - When `this.productBarcodePool.length` is non-zero, added logic checks `businessInstance.isActuator && this.productBarcodePool[0].isFromLock`.
   - If true, it logs `not order group mode, skip pull product barcode from pool` and returns before `this.productBarcodePool[0].qty--`.
4. Separate lock-mode retention from non-lock cleanup.
   - Lock-mode or order-group behavior may intentionally preserve a barcode.
   - Non-lock actuator delivery should consume/decrement or clear the delivered barcode so the next UI state is `未扫到条码`.
5. Verify after repair.
   - Reproduce with actuator non-lock scan, successful delivery, then check the upload/result panel, scan record, pool length, first pool entry `qty`, and `isFromLock`.

### Evidence

- UI screenshot or video showing actuator mode, `非锁定`, delivered barcode, and expected no-barcode state after delivery.
- Frontend/backend logs or debug output around scan success, delivery success, and barcode-pool update.
- Source diff or code review for `tryToPullProductBarcodeFromPool`.
- Runtime values for `businessInstance.isActuator`, `productBarcodePool[0].isFromLock`, `productBarcodePool[0].qty`, and pool length.
- Post-fix retest showing barcode clears after delivery in non-lock mode and still behaves correctly in lock/order-group modes.

### Exclusions

- Do not diagnose scanner hardware, focus, serial framing, or barcode format when the same evidence says scan succeeded and delivery succeeded.
- Do not merge with actuator lock-mode "scan succeeds but barcode not displayed" defects unless the failure is the same post-delivery stale barcode state.
- Do not treat `未扫到条码` text alone as scan failure; in this case it is the expected cleared state after delivery.
- Do not claim the fix is verified without a post-fix non-lock delivery retest.
- Do not assume OmniSort project/corpus from UI alone; source metadata keeps product line and project unknown.

### Examples

- `problem-tracking-unknown-pt-0112`: actuator non-lock mode, barcode `123455` remains visible after successful parcel delivery. Code screenshot shows `tryToPullProductBarcodeFromPool` returns before `qty--` when actuator mode and `isFromLock` are true.

- `problem-tracking-unknown-pt-0112`: missing raw app logs, full source diff, runtime variable dump, and post-fix retest. Root cause confidence is medium because the visible code path matches the symptom, but final verification is absent.

## Ant Wormhole Runtime Reboot Uptime Drop

Knowledge file: `docs/problem-tracking-unknown/knowledge/ant-wormhole-runtime-reboot-uptime-drop.md`

### First Checks

1. Prove reboot from robot-side uptime discontinuity.
   - In `problem-tracking-unknown-pt-0081`, source says G building robot
     `A2036` wormhole rebooted around `15:53`.
   - Local log drops from `2026-04-03T07:53:45Z` `UPTIME:7295` to
     `2026-04-03T07:55:43Z` `UPTIME:43`.
   - The gap is about 118 seconds, consistent with reboot/reconnect time.
   - In `problem-tracking-unknown-pt-0115`, the direct proof is not an app
     uptime counter; it is OrangePi boot time `2026-05-07 11:15`, about
     15 minutes clock offset, and lost `screen` processes near the `11:26`
     stop window.
2. Inspect last visible activity before the gap.
   - The last command before reboot is
     `A2036-SET-2026-04-03T15:53:42.043568-0`.
   - It completes with `status:COMPLETE_SUCCESS`, and the main state returns
     to idle.
   - For `problem-tracking-unknown-pt-0115`, source says robot logs showed no
     abnormal error and final state was `IDLE`; that shifts attention from
     robot motion to the shared edge host.
3. Inspect post-reboot recovery.
   - CANopen stack starts, wireless interface initializes, DHCP gives
     `192.168.40.10`, gateway is `192.168.40.1`, MQTT resolves
     `192.168.2.40`, and MQTT connects.
   - This proves post-reboot recovery, not the reboot root cause.
   - If OrangePi cannot be reached later, external display has no signal, and
     terminal access is impossible, treat it as a hardware/board/storage/power
     reliability branch until host logs prove otherwise.
4. Check whether the log contains reset-cause evidence.
   - No local `<err>`, `FATAL`, `watchdog`, `panic`, `HardFault`, or explicit
     reset reason appears around the uptime drop.
   - Application logs alone are insufficient to decide power, watchdog,
     kernel, OpenWrt, or hardware cause.
   - Host boot time and lost sessions prove reboot continuity but do not by
     themselves distinguish brownout, watchdog, kernel panic, SD-card/storage,
     or board failure.
5. Separate from low-temperature LAN detection failures.
   - This branch is runtime reboot with DHCP/MQTT recovery.
   - It is not the low-temperature repeated power-cycle case where
     `192.168.40.1` detection fails.
6. Verify mitigation.
   - Replace the suspect OrangePi with an industrial PC or known-good
     OrangePi.
   - Monitor whether simultaneous Ant stop and host reboot recur.

### Evidence

- Wormhole/OpenWrt system log, kernel log, dmesg, and reset reason.
- Watchdog, brownout, power rail, or battery voltage evidence around `15:53`.
- Scheduler/heartbeat/offline event log around the same window.
- AP/Wi-Fi/packet-capture evidence if network root cause is suspected.
- Post-fix or repeated-run evidence showing whether reboot recurs.
- OrangePi `last reboot`, boot log, `dmesg`, watchdog, brownout, filesystem,
  SD-card/storage, power-rail, and thermal evidence.
- Process list or session inventory proving which `screen` processes were lost.
- Replacement observation record after industrial-PC or known-good OrangePi
  swap.

### Exclusions

- Exclude low-temperature LAN-detection branch unless cold-cycle conditions and
  repeated `192.168.40.1` detection failure are present.
- Exclude barcode NoRead as root cause unless it aligns directly with reset and
  stops recovering before the gap.
- Exclude command execution failure when the last visible command completed
  successfully before the uptime drop.
- Exclude AP/network outage without pre-reset disconnect evidence; post-reset
  DHCP/MQTT recovery is expected.
- Do not infer watchdog/power/kernel cause from uptime drop alone.
- Exclude workstation/WLED/light-strip root cause when green light is only the
  observed robot state and host reboot evidence exists.
- Exclude per-robot mechanical failure when two robots stop together and both
  lack robot-side alarms.
- Do not infer a confirmed OrangePi hardware root cause from replacement
  success alone; keep board/storage/power as candidates unless host diagnostics
  prove one.

### Examples

- `problem-tracking-unknown-pt-0081`: G building robot `A2036` was reported to
  have a wormhole reboot around `15:53`. Local robot log proves uptime drop
  `7295 -> 43` between `15:53:45` and `15:55:43` local time. The last visible
  command completed successfully before the gap; after reboot, DHCP and MQTT
  recovered.
- `problem-tracking-unknown-pt-0115`: G building Ant 3.0 and Ant 2.5 stopped
  together around local `2026-05-07 11:26`; robot logs had no abnormal error
  and final state was `IDLE`. Source excluded MQTT-server restart and confirmed
  OrangePi reboot from Pi boot time `11:15` with about 15 minutes clock offset
  plus lost `screen` processes. Follow-up no-connect/no-display/no-terminal
  symptoms led to replacing OrangePi with an industrial PC; no abnormal reboot
  was observed after replacement at the time of the record.

- `problem-tracking-unknown-pt-0081`: reset cause is unknown because no
  OpenWrt/dmesg/watchdog/power/scheduler heartbeat evidence is local.
- `problem-tracking-unknown-pt-0115`: raw OrangePi logs, reset reason, power
  rail, storage, thermal, process inventory, robot logs, MQTT logs, and a
  formal post-replacement recurrence window are not local.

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

1. Confirm safety-state context first.
   - Class-1 emergency stop is active.
   -动力电源 is cut or red.
   - Controller may still be online enough to display UI state and accept some page operations.
2. Split command result from physical lock state.
   - UI failure can mean command rejected by safety precondition, output unavailable, feedback timeout, or true lock failure.
   - Physical green steady can mean latch state is closed, but it does not prove the controller accepted or sampled the feedback bit.
3. Check whether C-door close is allowed under E-stop.
   - If the operation is not allowed, the alarm should identify the E-stop/power precondition instead of reporting lock hardware failure.
   - If the operation is allowed, the lock output and feedback input must remain valid in the E-stop power domain.
4. Verify feedback mapping.
   - Compare popup timestamp, command timestamp, door-lock output, feedback input, safety relay state, and indicator-light state.
   - Do not use the UI message alone to decide whether the electromagnetic lock failed.
5. Fix wording or state reconciliation.
   - The UI should distinguish command rejected, command timeout, output failure, feedback mismatch, and physical lock failure.

### Evidence

- UI screenshot/video showing E-stop,动力电源, C-door command, and popup.
- Backend/frontend event log for the close-door command and the failure code.
- PLC/safety-controller IO record: emergency stop,动力电源, lock output, lock feedback, and door sensor state.
- Door-lock wiring/power-domain description for E-stop state.
- Post-fix validation showing correct UI wording and state reconciliation.

### Exclusions

- Do not diagnose lock hardware first when the physical indicator is steady green and the dominant context is active E-stop/power cut.
- Do not diagnose network/API failure without request timeout, disconnected service, or transport evidence.
- Do not use the physical green light alone as backend proof; require IO feedback or controller logs.
- Do not merge with generic startup-power precondition failures unless the symptom is system startup, not C-door lock command/readback divergence.

### Examples

- `problem-tracking-unknown-pt-0175`: after class-1 E-stop and动力电源 cut, a C-door close operation was issued before E-stop recovery. Video frames show Sort Control System with动力电源 red and class-1 E-stop pink/red; later frames show popup `电磁锁上锁失败`, timestamp `2026-06-16 14:16:44`. Source says the physical lock had succeeded and green light was steady.

- `problem-tracking-unknown-pt-0175`: missing backend command log, PLC/safety IO record, lock wiring/power-domain description, raw feedback bit, and post-fix retest.

## Empty Move Gate Up Missed Loading Edge

Knowledge file: `docs/problem-tracking-unknown/knowledge/empty-move-gate-up-missed-loading-edge.md`

### First Checks

1. Treat as gate/loading timing first.
   - Previous throw/unload completes.
   - Robot movement while empty raises the baffle: `BeltGateFSM::Up`, `Gate status set to: UP`.
   - Next load first lowers the baffle: `Handle::GateDown`, `BeltGateFSM::Down`.
   - Feeder supplies the parcel during `GateDown`, before `SortHandlingFSM::Loading` is armed.
2. Compare normal and failed loading order.
   - Normal: `SortHandlingFSM::Loading` starts before sensor `raw 1, filtered 1`, then transitions through `head -> center -> check`.
   - Failure: sensor `raw 1, filtered 1` appears before `Loading`, then `Loading -> fault`.
3. Treat final no-product as a missed-edge symptom.
   - `handling error, reason 3, sensor a 0, sensor b 0` is the final Loading-state snapshot.
   - It does not prove the sensor never saw the parcel.
4. Keep feeder sequencing as a secondary mitigation branch.
   - If the feeder can send the parcel before Loading is armed, either gate feeder supply or latch pre-Loading occupancy.
5. Keep hardware branches secondary.
   - Sensor hardware is not primary when `raw 1, filtered 1` is visible in the failure window.

### Evidence

- UI exception screenshot with robot ID, barcode, task type, and occurrence time.
- Raw robot/NXP log covering the preceding unload/throw, movement, gate up/down, loading start, sensor transitions, and final error.
- Video or physical observation showing package arrival or abnormal throw direction when available.
- Firmware/source diff or release note for the baffle logic change.
- Post-fix retest log proving no empty-move `BeltGateFSM::Up` before the next load, or proving `Loading` captures the sensor edge correctly.

### Exclusions

- Do not diagnose scanner/SKU failure when scan and order task are already accepted.
- Do not diagnose wave/order allocation first when the case explicitly says the package is in-wave.
- Do not replace the light curtain only because final `sensor a 0, sensor b 0` is logged; first check whether a valid `raw 1, filtered 1` occurred before `Loading`.
- Do not split abnormal-outlet throw and load failure into unrelated defects until the baffle/gate timeline is checked.
- Do not rely on a generic `装货失败` route hit; require the gate-up / gate-down / missed-edge sequence.

### Examples

- `problem-tracking-unknown-pt-0160`: OmniSort baffle robot `K16A40MN` intermittently threw an in-wave parcel to the abnormal outlet and then UI reported `装货时没有检测到商品`. Local log shows `BeltGateFSM::Up`, later `Handle::GateDown`, sensor trigger before `SortHandlingFSM::Loading`, and final `handling error, reason 3, sensor a 0, sensor b 0`. Source resolution prevents movement from raising the baffle when no parcel is on the robot; follow-up says verification passed.

- `problem-tracking-unknown-pt-0160`: full decoded video sequence, raw scheduler/order logs, source diff, and post-fix raw log are not local. Treat field verification as source follow-up evidence, not local replay proof.

## Lift Descend Auxiliary Wheel Derail With Guide Rail Break And Collision

Knowledge file: `docs/problem-tracking-unknown/knowledge/lift-descend-auxiliary-wheel-derail-guide-rail-break-collision.md`

### First Checks

1. Treat the auxiliary-wheel/guide-rail constraint as the first branch.
   - The source explicitly names `层板辅助轮脱轨` and `导向轨道断裂`; start from physical containment before scheduler or robot-motion branches.
   - Inspect whether the auxiliary wheel is captured in the guide channel across the full descending-end travel.
   - Check wheel bearing free play, axle retention, bracket deformation, rail lip damage, rail gap, and bolt-row looseness.
2. Separate primary derailment from secondary collision damage.
   - The guide rail may have fractured because the wheel escaped first, or it may have loosened/fractured first and then allowed derailment.
   - Compare fracture surfaces, fresh scrape marks, bent brackets, wheel-edge gouges, and robot impact marks.
   - Do not treat every damaged part as root cause; mark likely primary/secondary order.
3. Check alignment and load path.
   - Inspect layer-board straightness, lift frame squareness, rail parallelism, chain/toothed-belt synchronization, shelf support clearance, and loaded/no-load travel.
   - Reproduce only after mechanical isolation and guarding; a failed guide path can create repeat collision risk.
4. Add robot/scheduler branch only after the mechanical failure path is bounded.
   - The robot collision is operationally important, but current evidence says the layer board had already failed.
   - Review robot command, occupancy, interlock, E-stop, and position logs to determine whether the robot should have been prevented from entering the failed area.
5. Keep root cause open without aligned logs and measurements.
   - Current local media is post-incident and does not show the derailment moment.
   - Do not conclude wheel wear, rail loose fasteners, assembly misalignment, overload, or control timing without measurements/logs.

### Evidence

- Close-up photos of both auxiliary wheels, wheel bearings, axles, brackets, rail lips, rail ends, bolt rows, fracture surfaces, and impact/scrape marks.
- Measurement of guide rail straightness, rail gap, wheel-to-rail engagement, bracket deformation, fastener torque, frame squareness, and layer-board flatness.
- Lift controller/driver logs around `2026-05-29 22:02:05`: position, speed, encoder, current/torque, alarms, E-stop, and any limit/interlock state.
- Robot/RMS/scheduler logs for the collision window: robot ID, command, path, occupancy/interlock state, collision/safety-stop event, and stop reason.
- Maintenance and assembly history: prior adjustments, rail replacement, fastener witness marks, endurance/load test context, and known tolerance changes.
- Controlled post-repair retest showing the auxiliary wheel stays captured under loaded and unloaded descending-end travel.

### Exclusions

- Do not route first to scheduler traffic only because a robot collided; source names a mechanical derailment and guide-rail break before the robot impact.
- Do not diagnose robot localization/path planning as root cause without robot/RMS logs proving the robot entered a healthy lift area incorrectly.
- Do not diagnose motor, encoder, CAN, or lift software first unless current/torque/position/alarm logs align with the mechanical event.
- Do not merge with the dust-cover-drop/noise branch; this case involves auxiliary-wheel derailment and guide-rail break, not only cover displacement/noise.
- Do not call root cause confirmed from post-incident images/video alone; they prove damage context and inspection targets, not the initiating failure.

### Examples

- None. `problem-tracking-unknown-pt-0093` confirms a reusable fault-localization pattern and inspection order, but not a final initiating root cause.

- `problem-tracking-unknown-pt-0093`: `CS002` dual-motor test library reported descending-end lift shelf auxiliary-wheel derailment, guide-rail break, surrounding mechanical damage, and robot collision/stop. Local image and video support the post-incident mechanical area and guide/wheel inspection targets. Missing derailment-moment video, lift/robot logs, measurements, teardown findings, repair action, and retest keep root cause unresolved.

## Lift Module Dust Cover Drop With Noise After Endurance

Knowledge file: `docs/problem-tracking-unknown/knowledge/lift-module-dust-cover-drop-noise-after-endurance.md`

### First Checks

1. Treat visible cover displacement as the first branch.
   - A dropped cover can reduce clearance to the moving carriage, belt, roller, side guide, or adjacent frame.
   - Look for rub marks, polished edges, metallic dust, and sound that appears at the same travel position.
2. Inspect cover retention and mounting.
   - Check fastener torque, slotted-hole movement, bracket deformation, side-guide alignment, and whether the cover can be restored to nominal height.
   - Mark screw/witness positions before and after another endurance run.
3. Separate endurance/load deformation from assembly looseness.
   - Compare no-load and `8KG` loaded motion.
   - Compare cold startup and warmed-up operation after continuous running.
   - Check whether the cover drops gradually, suddenly, or only under vibration.
4. Keep motor/electrical diagnosis secondary.
   - Without driver alarms, current/torque data, audio, or motor-only isolation, visual mechanical displacement is stronger evidence than an electrical fault.
5. Keep product identity open.
   - Source product line and project are unknown.
   - Do not route to Mini/M111 or M145 unless later evidence names that product or shows those case-specific mechanisms.

### Evidence

- Audio or running video before and after the sound change, ideally with load/no-load comparison.
- Ruler/feeler-gauge measurement of the cover drop at left, middle, and right positions.
- Close-up photos of cover screws, slots, brackets, side guides, lower cover edge, belt/roller path, and possible rub marks.
- Lift-module current/torque/speed, driver alarms, CAN/controller logs, and vibration trend around the noisy state.
- Teardown or A/B test result: reposition/retighten cover, then rerun under `8KG` load and compare noise.
- Product/project confirmation for the large-version lift module.

### Exclusions

- Do not confirm root cause from the annotated image alone; it proves visual displacement, not the sound source.
- Do not diagnose lift motor, driver, CAN, or encoder first without aligned current, alarm, log, or motor-only isolation evidence.
- Do not merge with `omnisort.m111.lift_belt_motor_noise_red_blink_no_load` unless `M111`, Xinliu motor red blinking, belt removal, or motor-only squeak evidence appears.
- Do not merge with `omnisort.m145.throwing_baffle_drive_shaft_scrape` unless throwing mechanism, baffle, drive shaft/roller, or visible scrape marks are present.
- Do not ignore missing audio/video/logs; keep them as evidence gaps when answering.

### Examples

- None. `problem-tracking-unknown-pt-0091` confirms a reusable symptom pattern and first-pass mechanical inspection order, but not final root cause.

- `problem-tracking-unknown-pt-0091`: large-version lift module ran `163h` under `8KG`; sound became louder/changed and stainless dust cover dropped `2-3mm`. Local image supports the displacement annotation. Missing audio/running video, baseline measurement, close-up inspection, logs/current/torque, teardown, final fix, and retest.

## Rail Power Alarm Flood After Power Cut

Knowledge file: `docs/problem-tracking-unknown/knowledge/rail-power-alarm-flood-after-power-cut.md`

### First Checks

1. Confirm expected power state.
   - If动力电源 is intentionally off for maintenance/test, raw rail-power status may be expected but should be gated or deduplicated.
   - If rail power should be energized, treat as possible real rail power fault.
2. Separate true rail fault from transient startup alarm.
   - True fault: rail supply voltage/current/status remains abnormal after startup stabilization.
   - Transient: startup sampling occurs before rail power/status debounce is stable, then self-clears.
   - Alarm-policy defect: repeated polling creates a new event every `30S` during intentional power-off.
3. Inspect alarm lifecycle.
   - Check whether backend creates a new alarm row for every poll instead of updating an active alarm.
   - Check clear/close timing, suppression windows, maintenance mode, and startup grace period.
4. Verify product/site identity.
   - Source says `M141-2`; screenshot shows `M123-SITE-2`. Resolve this before assigning project-specific root cause.
5. Preserve safety behavior.
   - Suppression/deduplication must not hide real rail power failures after power should be restored.

### Evidence

- Backend alarm/event create/update/clear logs around `2026-06-08 13:44:41` and `2026-06-16 15:39:00`.
- Rail power supply 1/2 voltage/current/status telemetry around power cut, startup, and self-clear.
- Startup sequence timing and status debounce rules.
- Requirement document `SORT设备操作界面新增需求` (`Dga2doPApopCULxHOeaczJpqn8g`).
- Proof of the stated `30S` reporting interval in backend logs.
- Product/site confirmation for `M141-2` versus `M123-SITE-2`.
- Before/after verification showing intentional power-off alarms are deduplicated or gated while real faults still alarm.

### Exclusions

- Do not suppress alarms when rail power is expected to be energized and remains abnormal after a grace period.
- Do not classify as confirmed hardware failure from the screenshot alone.
- Do not diagnose scheduler queue, CAN, or network from the UI event text alone.
- Do not treat `174085` as the count caused by this issue; it only proves the event table is large.
- Do not assign to M141 or M123 project until source/screenshot identity conflict is resolved.

### Examples

- None yet. `problem-tracking-unknown-pt-0163` establishes the alarm lifecycle triage path, but root cause remains unresolved without backend alarm logs and rail telemetry.

- `problem-tracking-unknown-pt-0163`: source reports M141-2 probabilistically raises `导轨供电电源1、2异常` after动力电切断 and startup, then self-closes; screenshots show rail power 1/2 alarms and dense event rows. Missing backend logs, rail telemetry, requirement doc, and site identity resolution keep cause unconfirmed.

## RMS Robot Message Delay And Carrier-Loss Collision

Knowledge file: `docs/problem-tracking-unknown/knowledge/rms-robot-message-delay-network-carrier-collision.md`

### First Checks

1. Physical collision branch.
   - Confirm collision from source report, video, position map, bumper, or E-stop evidence.
   - In `pt-0105`, source reports `J37A78` collision followed by `J37A75` hitting `J37A72`.
2. Robot safety-reaction branch.
   - `MOVE_SAFETY_STOP#REAR_BUMPER` and `ESTOP_TRIGGERED` confirm a safety stop, but do not explain why the robot reached the conflict state.
3. Scheduler/command-latency branch.
   - Compare RMS command send time with robot `PROCESSING` and failure time.
   - If the send-to-processing gap exceeds the expected move duration, treat stale/delayed command execution or delayed feedback as a primary branch.
4. Shared communication branch.
   - If several robots show `command leave time is too long`, widen from one robot to RMS processing, broker/transport, host NIC, switch/AP, and robot gateway.
5. Network carrier branch.
   - If `Lost carrier` / `Gained carrier` brackets the command-delay window, keep network-infra high priority until logs prove that link is unrelated.
6. Path planning branch.
   - Investigate reservations, locks, and geometry after latency evidence is accounted for; do not start with path tuning when the main anomaly is delayed command processing.

### Evidence

- Full RMS/task logs for all involved robots from at least 30 s before to 60 s after collision.
- Robot-side logs for command receive time, motion start, bumper, E-stop, localization, and cancellation state.
- Network path logs for RMS host, robot AP/switch, broker, and robot gateway.
- Position/traffic reservations around the named collision points.
- Video or whiteboard export with readable robot IDs/positions.
- Post-fix retest or network remediation record.

### Exclusions

- Do not diagnose bumper hardware first when command delay and multi-robot leave-time warnings are visible.
- Do not diagnose one robot controller first when several robots show command leave-time warnings in the same interval.
- Do not diagnose path geometry first when the command is short and the main anomaly is delayed execution/feedback.
- Do not infer robot IDs from unlabeled video frames.
- Do not ignore `Lost carrier` as unrelated until network path evidence proves it is outside the command route or outside the delay window.

### Examples

- `problem-tracking-unknown-pt-0105`: RMS sends `A3772` from `(7000,12000)` to `(8000,12000)` at `14:27:34.767`; source says the 1000 mm move should take about `3.162s`. Robot status appears as `PROCESSING` around `14:27:43` and `COMPLETE_FAILURE` around `14:27:44` with rear-bumper safety stop and E-stop. Same-window screenshot shows multiple robots with `command leave time is too long`; host `C111` logs `enp2s0` carrier loss at `14:27:28`, DHCPv6 lease loss at `14:27:29`, and carrier recovery at `14:27:38`.

- `problem-tracking-unknown-pt-0105`: no raw RMS bundle, robot-side A3772 motion/bumper logs, AP/switch/broker logs, whiteboard export, decoded position map, or post-fix retest is local. The exact component causing the delay remains unproven.

## Startup Power Absent Delayed Prompt

Knowledge file: `docs/problem-tracking-unknown/knowledge/startup-power-absent-delayed-prompt.md`

### First Checks

1. Confirm power state before startup.
   - In `problem-tracking-unknown-pt-0172`, screenshot time is `2026-06-12 15:15:53`.
   - Sort Control System overview shows station `M137-SITE-1`, `动力电源` red, `启动` green, and command state `开机中`.
2. Check whether invalid startup was accepted.
   - If动力电源 is red, the startup button/API should block immediately or return a specific no-power response.
   - Entering `开机中` means the command likely passed the first gate.
3. Separate precondition failure from downstream timeout.
   - A delayed `请检查机器人电源状态` message is late failure feedback.
   - It does not prove the startup path handled the missing-power precondition correctly.
4. Verify both UI and backend gates.
   - Frontend button disabled state prevents accidental clicks, but backend startup API still needs the same power-state validation.
5. Keep the source of power state explicit.
   - Determine whether `动力电源` comes from IO, CAN/EasyBox/gateway, cached state, or frontend display state before assigning implementation root cause.

### Evidence

- Frontend event trace around button click and disabled-state calculation.
- Backend startup API request/response and state-machine logs.
- Power-status source trace: IO/CAN/EasyBox/gateway/raw telemetry and cache age.
- Alarm/event table row for the delayed final error.
- Post-fix retest showing immediate failure when动力电源 is absent and normal startup when power is restored.

### Exclusions

- Exclude repeated rail-power alarm lifecycle unless `导轨供电电源1/2异常` event floods are present.
- Exclude robot discovery/MQTT root cause unless startup failure is dominated by missing robot discovery or heartbeat logs.
- Exclude hardware fault as the main issue when the test deliberately cut power and the product expectation is immediate no-power feedback.
- Do not finalize product/project assignment from Sort Control System screenshot alone.

### Examples

- `problem-tracking-unknown-pt-0172`: source says startup can be clicked while动力电源 is cut off and only tens of seconds later reports `请检查机器人电源状态`. Screenshot shows `动力电源` red and `开机中` on Sort Control System at `2026-06-12 15:15:53`, station `M137-SITE-1`.

- `problem-tracking-unknown-pt-0172`: exact implementation root cause is unknown because no frontend/backend logs, startup API trace, power-source telemetry, delayed error screenshot, code diff, or post-fix retest is local.

## System Pause Manual Robot Reboot Heartbeat Gate

Knowledge file: `docs/problem-tracking-unknown/knowledge/system-pause-manual-robot-reboot-heartbeat-gate.md`

### First Checks

1. Confirm the pause/manual-reboot precondition.
   - Manual robot power cycle occurs while the system is paused.
   - Resume happens after the robot indicator light turns green.
   - Do not treat this as an unexplained reboot until logs contradict the operator step.
2. Confirm late command timeout.
   - Screenshot shows robot `K16A36MN`.
   - Error is `END CMD TIMEOUT ERROR`.
   - Message includes `seq: 148033` and `timeout: 600s`.
   - Occurrence time is `2026-06-11 11:37:09`, about five minutes after the reported event window.
3. Inspect heartbeat/offline detection.
   - Source solution uses robot `HEALTH_EVENT` as heartbeat.
   - Expected heartbeat cadence: every 3 seconds.
   - Loss threshold: no heartbeat within 9 seconds means heartbeat lost.
   - Operator should receive a popup and acknowledge it.
4. Inspect startup/resume gates.
   - Final startup procedure: check heartbeat, check voltage, remove robot reboot step, release emergency stop, check state `IDLE`.
   - Green light alone is not sufficient readiness proof.
5. Decide reconnect policy.
   - Source follow-up says robot reconnection is intentionally not developed for this scenario.
   - Operational recovery is reboot or contact development if this unsupported operation causes failure.

### Evidence

- Robot heartbeat history before pause, during manual power cycle, after reboot, and after resume.
- Scheduler command logs for `seq: 148033`, including creation time, command type, target layer, and timeout path.
- Robot NXP/system logs proving reboot/reconnect lifecycle.
- UI event logs showing whether pre-fix heartbeat/offline warning was absent.
- Post-fix retest showing the heartbeat-lost popup appears within the 9-second threshold.

### Exclusions

- Do not diagnose physical receiving failure before proving the robot is online, heartbeating, powered, and `IDLE` after resume.
- Do not treat green indicator light as equivalent to scheduler command readiness.
- Do not diagnose unexplained robot reboot/power instability when the operator intentionally power-cycled the robot.
- Do not route to `QUEUE RESET` unless logs show queue reset or task lock failure; this case's visible symptom is robot heartbeat/offline and command timeout.
- Do not assume automatic reconnect is expected; this case's final decision explicitly does not develop robot reconnect for this unsupported operation.

### Examples

- `problem-tracking-unknown-pt-0153`: during system pause, an operator manually powered a robot off for about 3 seconds and powered it on again. After the robot indicator became green and the system was resumed, the UI initially had no error. When a parcel reached the affected layer, the robot did not receive it; screenshot later shows `END CMD TIMEOUT ERROR` for `K16A36MN`, `seq: 148033`, `timeout: 600s`. Final solution adds `HEALTH_EVENT` heartbeat detection with a 3-second cadence and 9-second missing-heartbeat threshold.

- `problem-tracking-unknown-pt-0153`: no raw heartbeat logs, scheduler command logs, robot reboot logs, exact target layer, or post-fix retest logs are local.

## System Reset Queue Lock Race Produces QUEUE RESET

Knowledge file: `docs/problem-tracking-unknown/knowledge/system-reset-queue-lock-race.md`

### First Checks

1. Treat as reset-vs-queue-lock timing first.
   - `problem-tracking-unknown-pt-0176`: mains power was manually disconnected at about `15:54`, then reconnected.
   - Source analysis says system reset clears queue data.
   - If a task is being pushed into the queue for lock operation during reset, lock failure can report `QUEUE RESET`.
2. Separate test-task alarm policy from production behavior.
   - Source resolution: suppress alarm information for test tasks to avoid misunderstanding.
   - This is valid only when the task is confirmed as a test task and the reset/power-cut action is intentional.
3. Production branch remains actionable.
   - If `QUEUE RESET` appears without a deliberate reset/power-cut window, investigate queue persistence, task lifecycle, scheduler restart, duplicate lock attempts, and order-state recovery.
4. Exclude unrelated domains.
   - This evidence is not a CAN failure by itself.
   - Do not route to network/AP merely because generic text contains `impact` or UI context.

### Evidence

- Reset/power-cut timestamp and system startup/reset log.
- Queue clear event and task enqueue/lock attempt log around the same window.
- Task/order ID and whether it is a test task or production task.
- UI alarm screenshot or frontend log with exact `QUEUE RESET` timestamp.
- Post-change verification showing only confirmed test-task reset alarms are suppressed/downgraded.

### Exclusions

- Do not diagnose CAN fault without heartbeat, SDO, NMT, or bus-error evidence in the same timestamp window.
- Do not diagnose network/AP fault without real disconnect, MQTT, ping, AP roaming, or service-communication evidence.
- Do not suppress production `QUEUE RESET` without proving intentional reset and test-task context.
- Do not use the screenshot alone to prove backend queue clear or lock timing; require logs for confirmation.
- Do not treat every reset-recovered queue alarm as harmless; repeated production alarms need scheduler/queue recovery analysis.

### Examples

- `problem-tracking-unknown-pt-0176`: during shuttle-mode self-run, incoming mains power was manually disconnected at about `15:54` and later reconnected. UI showed `异常：QUEUE RESET`, timestamp `2026-06-17 15:54:06`. Source analysis says reset clears queue data; when task queue locking is in progress, reset-caused lock failure reports this error. Resolution is to suppress alarm information for test tasks.

- `problem-tracking-unknown-pt-0176`: missing backend queue logs, reset logs, exact task/order ID, product/project confirmation, and post-change validation.

## WCS Offline Update Wrong Frontend And Missing Git Info

Knowledge file: `docs/problem-tracking-unknown/knowledge/wcs-offline-update-wrong-frontend-git-info-missing.md`

### First Checks

1. Validate artifact/project identity before trusting update success.
   - In `problem-tracking-unknown-pt-0054`, source analysis says the update
     script judged the project incorrectly and updated RCS frontend instead of
     WCS frontend.
   - Video evidence shows Jenkins `Azure_OmniSortWCSFrontend`, but the terminal
     copies `release-v2-d2eb5fd5-rcs-frontend.update.run` to
     `deployer@10.0.64.108`.
2. Compare visible version with deployment provenance.
   - Jenkins console shows `release-v2` and commit/package `d2eb5fd5`.
   - Sort-WCS service-status frame shows version
     `refs/tags/v12.0.0-31-ga37dcc4d`.
   - A mismatch should route to artifact selection, package metadata, and
     deployment target checks before UI-only debugging.
3. Diagnose service-status blank page separately.
   - Source resolution says WCS backend update lacked `git_info.json`, causing
     the `服务状态` API to error and the page to fail.
   - Video shows `/pda` can load while `/server-status` becomes blank, so this
     is not necessarily a whole frontend unreachable problem.
4. Preserve product ownership uncertainty.
   - Source metadata says OmniFlow, while inspected artifacts say Sort-WCS /
     Azure_OmniSort WCS.
   - Keep this branch in `problem-tracking-unknown` until product/project
     ownership is confirmed.

### Evidence

- Jenkins job configuration and full console log for the failed update.
- Offline update script source or patch showing the project-selection bug.
- Package directory listing before deployment proving which artifact was copied.
- Browser console/network trace and backend API log for `/server-status`.
- Deployed filesystem evidence showing `git_info.json` missing before the fix
  and present after the fix.
- Post-fix verification log/video showing the intended WCS package and healthy
  service-status page.

### Exclusions

- Exclude generic browser cache as primary cause while package/project mismatch
  evidence exists.
- Exclude whole-site frontend failure when pages such as `/pda` load and only
  `/server-status` is blank.
- Exclude robot/device/network root causes unless service reachability, ping,
  backend availability, or device logs independently point there.
- Exclude product-line reassignment from metadata alone; preserve
  problem-tracking-unknown when source metadata and inspected Sort-WCS evidence
  disagree.

### Examples

- `problem-tracking-unknown-pt-0054`: CS003/WCS offline update showed page
  version mismatch. Source analysis says the script updated RCS frontend
  instead of WCS frontend; video shows Jenkins WCS frontend context but terminal
  copy of `rcs-frontend.update.run`. After a later update, `/server-status`
  became blank; source resolution says WCS backend package lacked
  `git_info.json`, causing service-status API failure.

- `problem-tracking-unknown-pt-0054`: no Jenkins configuration, script diff,
  backend API error log, deployed package listing, or post-fix verification
  artifact is local.

## WMS mult-led Color Override Ignored

Knowledge file: `docs/problem-tracking-unknown/knowledge/wms-mult-led-color-override-ignored.md`

### First Checks

1. Confirm request success is not command correctness.
   - Video frame shows a successful response for `/wms/common/mult-led`.
   - HTTP 200 only proves request handling, not the final light command color.
2. Confirm physical symptom.
   - Video frames show multiple wall light strips lit green after the request; only a small segment appears red/non-green.
   - This is wrong-color behavior, not total light-strip outage.
3. Inspect version/config context.
   - Source says M123 installed M131 version.
   - Check whether the version changes WMS color constants, wall layout, actuator mode, or full-box override behavior.
4. Inspect actuator color resolution code.
   - Screenshot shows the relevant branch under `businessInstance.isActuator && !throwFail`.
   - It sets `twinkle = isTwinkleByWms`.
   - The visible color path includes `isColorByWms || colorInfo.DOWN`.
   - Full-box override can set color to `colorInfo.FULL`.
5. Confirm generated device command.
   - Compare request `color`, resolved runtime `color` / `_color_`, and actual payload sent to WLED/HLED controller.

### Evidence

- WMS/WCS logs around request parsing and light command generation.
- Runtime variable dump or debug logs for the color resolution block.
- Device-side WLED/HLED command payload and acknowledgement.
- Full source diff and test case for `/wms/common/mult-led` color override.
- Post-fix video showing requested color changes all intended wall cells.

### Exclusions

- Do not diagnose robot `ALLCAN-LED` firmware/state mapping unless the evidence is robot body lights and robot runtime states.
- Do not diagnose workstation WLED reboot/power loss when the lights stay illuminated and only color selection is wrong.
- Do not diagnose network/API transport when `/wms/common/mult-led` returns success; continue into command payload/color mapping.
- Do not close on UI/API success without comparing requested color, generated command color, and physical light output.

### Examples

- `problem-tracking-unknown-pt-0026`: M123 installed M131 version. `/wms/common/mult-led` `color` does not take effect; after changing to another color, wall grid lights remain green. Source analysis says code bug, action/resolution says modify code, and the screenshot points to actuator color assignment around `isColorByWms || colorInfo.DOWN`.

- `problem-tracking-unknown-pt-0026`: no raw logs, runtime variable dump, device command payload, full source diff, or post-fix retest is local.

## Wormhole Low-temperature Reboot LAN Unreachable

Knowledge file: `docs/problem-tracking-unknown/knowledge/wormhole-low-temp-reboot-lan-unreachable.md`

### First Checks

1. Separate CAN fixture success from LAN boot failure.
   - If CAN command send succeeds before the wait period, do not diagnose CAN first.
   - Focus on the post-reboot LAN bring-up window.
2. Confirm expected network target.
   - Verify whether `192.168.40.1` is still the expected LAN bridge or management IP after the tested firmware/config.
   - Check static IP, bridge name, interface names, DSA port names, and management network route.
3. Inspect firmware/config migration risk.
   - For OpenWrt images, inspect metadata before testing.
   - If the image reports `image 1.1, device 1.0` or `Config cannot be migrated from swconfig to DSA`, wipe/rebuild config or explicitly verify the migrated network config.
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
- ARP/ping/packet capture from the test PC side.
- Firmware image metadata and whether config was wiped or migrated.
- Power rail, reset, and clock measurements under low temperature if logs point to hardware boot instability.

### Exclusions

- Do not classify as CAN bus failure when the visible test shows CAN command success and the failure is in LAN connectivity.
- Do not claim hardware low-temperature defect without failed-cycle boot/link/power evidence.
- Do not claim OpenWrt firmware defect from image metadata alone; treat it as a high-priority branch requiring config and boot-log verification.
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
  - Firmware metadata warns `image 1.1, device 1.0`, force/wipe required, and config cannot migrate from `swconfig` to `DSA`.

- `problem-tracking-unknown-pt-0090` lacks failed-cycle serial logs, OpenWrt logs, netifd/DSA/PHY status, device config, PC-side packet capture, chamber telemetry, and hardware measurements. Use it as a diagnostic pattern, not a confirmed root cause.
