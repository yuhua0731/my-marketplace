# Component Test Troubleshooting Playbook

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

## Component Test ALLCAN-DM Route-Segment Barcode Read Loss

Knowledge file: `docs/component-test/knowledge/allcan-dm-dirty-floor-code-loss.md`

### First Checks

1. Confirm whether the failure is a localization/no-read event before analyzing motor or CAN causes.
   - In `component-test-pt-0084`, the NXP failure reason is `DIFF_DRIVE_ERROR#MOVER_MOTOR#DM code lost`.
   - The failure occurs after 3018.990582 mm without barcode update, while the robot was moving about `2001.108643 mm/s`.
2. Compare scan-rate statistics by route direction.
   - Route columns alternate direction. Do not treat every zero as abnormal before checking the active direction.
   - `(100010, 114000)` had only 3 hits across 24 values, with 21 zeros. Nearby rows such as `(100010, 111000)` and `(100010, 110000)` had 19 and 18 total hits.
   - For `component-test-pt-0085`, the failing command column `SMOOTH-2026-04-17T17:44:39.255647-3` covers `(99000,104000)->(99000,138000)` and shows reads through `(99000,112000)`, then 26 zeros from `(99000,113000)` onward.
   - Do not treat that entire zero tail as 26 defective floor codes: the command failed and stopped near y=117000, so later coordinates were not traversed. NXP narrows the actual no-read interval from the last valid read at y=112013.8 to the DM-lost/braking point near y=115040, with reads resuming at y=115977.4.
3. Inspect the exact floor-code surface.
   - `100010GG114000` photo shows dirt/smear at the lower QR area and a worn label surface.
   - This supports a local readability branch; it does not by itself prove camera hardware failure.
   - In `component-test-pt-0085`, stop photos show the robot roughly centered over/near a floor code, so visible pose does not explain the loss; inspect the upstream route segment instead of only the final stop photo.
4. Check whether reads resume after the DM-lost threshold.
   - In `component-test-pt-0084`, reads resume around `100014.100,112948.200` and then down toward `100010,111xxx`.
   - In `component-test-pt-0085`, reads resume during braking at `(98995.2,115977.4)` and continue near y=116947 through y=117051.
   - Treat these as intermittent route-segment readability loss, not complete persistent camera outage.
5. Verify repair by repeat scan statistics and NXP log.
   - After reprinting/replacing low-success floor codes including `(100010, 114000)`, the follow-up screenshot shows the row mostly restored to `1` or `2` hits.
   - Follow-up NXP log from 2026-04-17 09:04-09:34 contains successful commands and no local `DM LOST` / `DM code lost` match in the checked window.
6. Keep recurrence separate.
   - The source links a later 2026-04-17T17:44 DM-lost stop as a separate case. Do not claim the whole route is fixed from the 30-minute follow-up alone.
7. Decode SocketCAN captures before using CAN as a competing branch.
   - The `component-test-pt-0084` pcapng is link type `227` on `can1`, not an
     unusable capture. Full decode covers `8,178,061` frames from
     `12:00:04.121902Z` to `12:58:59.874430Z`.
   - Across the `12:21:46Z` DM-lost event, cyclic traffic remains continuous,
     the largest full-capture inter-frame gap is only `7.571 ms`, no CAN error
     frame is present, and node heartbeats remain operational state `05`.
     This excludes broad CAN outage and node reboot in that window; it does
     not define every PDO/status field or prove the physical no-read cause.

### Evidence

- NXP log around the stop timestamp with `DM LOST`, barcode updates, command label, and failure reason.
- Scan-rate CSV or screenshot with route columns and per-code hit counts.
- Clear photo of the exact suspected floor code, not only the displayed stop code.
- Stop-position photos to check whether the robot body is visibly skewed, but do not use them alone to exclude floor-code/read-gap causes.
- Follow-up scan-rate screenshot or CSV after cleaning/reprint/replacement.
- Follow-up NXP log covering repeated passes through the same segment.
- CAN pcap/candump only when motor/CAN branch remains plausible after localization evidence.
- For an aborted command, proof that each zero-count coordinate was actually traversed before using the CSV tail as per-code failure evidence.

### Exclusions

- If the failing code row has normal hit counts in the active direction, do not blame the floor code only from a dirty-looking photo.
- If multiple adjacent codes drop together after reprint, inspect camera exposure, mounting angle, lens cleanliness, lighting, or route geometry.
- If the final stop photo shows a centered robot, do not exclude DM code loss; compare the last valid barcode update with the failed command path.
- If a scan-statistics column ends in zeros after the command aborts, distinguish unread coordinates from untraversed coordinates before blaming individual floor codes.
- If NXP shows no `DM LOST` / `DM code lost`, route to the actual failure reason instead.
- Do not treat `tcpdump: UNSUPPORTED` as proof that a pcapng is unusable.
  Check link type and decode SocketCAN link type `227` structurally before
  marking CAN evidence blocked.
- Continuous CAN traffic and operational heartbeats exclude broad outage or
  reboot only. Do not assign meaning to an isolated PDO/status-byte change
  without a producer dictionary.
- If repair is validated only by a short follow-up window, keep long-run recurrence open.

### Examples

- `component-test-pt-0084`: Ant 3.0 stopped at 2026-04-14T20:21. NXP shows `DM LOST, distance without barcode update: 3018.990582 mm`; command `SMOOTH-2026-04-14T20:20:58.072193-7` failed with `DM code lost`. CSV shows `(100010, 114000)` had only 3 hits across 24 values. Photo of `100010GG114000` shows dirt on the QR area. After reprinting low-success codes, follow-up screenshot shows improved `(100010, 114000)` reads and checked follow-up NXP log shows no DM-lost failure in the sampled 30-minute window.
- `component-test-pt-0085`: Ant 3.0 stopped at 2026-04-17T17:44. NXP log creates command set `A4882-SMOOTH-2026-04-17T17:44:39.255647`; command `-3` moves toward `(99000,138000)`. At `2026-04-17T09:44:52Z` the log reports `DM LOST, distance without barcode update: 3019.943833 mm`; at `2026-04-17T09:44:54Z` command `-3` fails with `[WARNING]1202#DIFF_DRIVE_ERROR#MOVER_MOTOR#DM code lost`, and commands `-4` through `-15` are cancelled. The last pre-fault read is near y=112013.8, reads resume during braking near y=115977.4, and six pre-fault path-error samples stay within 4.651823 mm cross-track. This confirms an intermittent no-read stop and excludes gross runout/complete camera outage, but does not prove dirty floor code or camera hardware as the physical root cause.

- `component-test-pt-0084`: full SocketCAN decode of
  `007-source-NRTebBrJioNMvsxFAGgcvMQqnZe.pcap` finds continuous traffic and
  operational heartbeats across the DM-lost window, with no CAN error frame or
  boot/pre-operational heartbeat. Broad CAN outage/reboot is excluded, while
  local signal semantics and the physical no-read cause remain unresolved.
- `component-test-pt-0084`: later 2026-04-17T17:44 DM-lost stop is linked as a separate case, so the 2026-04-17 09:30 follow-up does not prove full-route permanent recovery.
- `component-test-pt-0085`: no close inspection exists for the actual upstream no-read interval around y=113000 through y=115000; there is no camera/CAN telemetry, controlled fix, or repeated-route retest. A Zephyr reboot appears at 09:49:59Z, about five minutes after the stop, but its cause is unknown and it is not evidence for the initiating 09:44 fault.

## ALLCAN-DM SD-Card Update Interrupted By Power-Baseboard Secondary Power-On

Knowledge file: `docs/component-test/knowledge/allcan-dm-flash-power-cycle-reset.md`

### First Checks

1. **DM rail or reset instability during the update window**
   - Measure rail dropout/dip, current transient, reset assertion, and boot reason.
2. **Baseboard power-command/state sequencing overlaps the update**
   - Align whole-machine power-on, autonomous secondary event, explicit commands, settle time, and update stages.
3. **Watchdog, bootloader, or application restart without rail loss**
   - A source-reported restart does not identify the electrical or software reset path.
4. **Firmware package, SD card, or stage-specific update failure**
   - Compare package/card hashes and stage markers only after power/reset is proven stable.
5. **Interrupted-update recovery**
   - Use supported recovery, clean rewrite, verify/readback, cold boot, and runtime acceptance.

### Evidence

- DM rail/current/reset waveform and reset/boot reason across the secondary power event.
- DM bootloader/update log with exact stage, progress, failure code, and readback result.
- Power-baseboard command/state trace and guaranteed update settle window.
- Board revision, firmware package/image hash, SD-card identity, and procedure revision.
- External-supply wiring record proving baseboard-feed isolation, polarity, current limit, reference, and no backfeed.
- Same-unit A/B test, interrupted-update recovery, cold-boot/runtime acceptance, and repeated-update result.

### Exclusions

- Do not route to ALLCAN-DM floor-code/no-read diagnostics without navigation evidence.
- Do not route to ALLCAN-LED J-Link/DLL/verify diagnostics; this is DM SD-card update and power/reset sequencing.
- Do not diagnose CAN from the intake label alone; require bus-specific command or communication evidence.
- Do not call external 24V safe without feed isolation and backfeed checks.
- Do not call either workaround effective, the image corrupted, or the case fixed without direct evidence.

### Examples

- `component-test-pt-0056`: current Feishu revision `146` names G楼 and C144 Mantis 3.0, ALLCAN-DM SD-card update, a source-reported baseboard secondary power-on/DM restart, two cumbersome workaround descriptions, and `暂时无法完全解决`. These are source claims, not measured electrical findings.

- `component-test-pt-0056`: no source-visible assets; missing electrical capture, update/reset logs, package/card identity, safe external-supply wiring proof, workaround A/B result, recovery acceptance, and permanent fix.

## ALLCAN-LED ESP Flash Tool Native Crash

Knowledge file: `docs/component-test/knowledge/allcan-led-esp-flash-tool-crash.md`

### First Checks

1. Preserve the process boundary before interpreting the last esptool line.
   - Windows NTSTATUS `0xC0000374` is `STATUS_HEAP_CORRUPTION`, so the wrapper or a loaded native component has failed; it is not a normal esptool connection result.
   - The last visible child-tool line identifies the trigger window, not the corrupting module or root cause.
2. Separate wrapper integrity from ESP serial communication.
   - If a same-context direct esptool run reaches write, hash verification, and reset, deprioritize a blanket dead-port, dead-image, dead-device, or cable failure.
   - Preserve exact unit/session equivalence; a successful run on another board or boot state is not a complete exclusion.
3. Control GUI/CLI differences one variable at a time.
   - Compare esptool version, baud, host, board, port, image hash, address, reset mode, process architecture, working directory, and packaged versus unpackaged execution.
   - Version or baud differences are test variables, not causes until an A/B result reproduces and removes the crash.
4. Localize native heap corruption.
   - Capture Windows Application/WER evidence and a full LocalDumps or ProcDump dump.
   - Inspect the dump with WinDbg `!analyze -v`, faulting module/thread/stack and heap state; reproduce with Application Verifier/PageHeap when appropriate.
   - Do not name PyInstaller, a serial driver, GUI framework, CRT, `JLink_x64.dll`, or another DLL without module/stack evidence.
5. Close all stages independently.
   - Make the wrapper retain the exact child command/environment, stdout/stderr, child exit and failure UI.
   - After the native crash is fixed, require repeat GUI write/verify/reset plus firmware identity and target behavior.

### Evidence

- Exact signed/unsigned/hex process status and the last completed flash stage.
- Windows Application Error/WER event, full crash dump, WinDbg analysis, faulting module, stack, exception context, and heap-instrumentation result.
- GUI source/build ID, executable and DLL hashes, package manifest, Python/PyInstaller/pyserial/esptool versions, process architecture, Windows build, and antivirus record.
- Exact GUI-spawned command, environment, current directory, reset/control-line behavior, stdout/stderr, and child/parent process model.
- Same-board one-variable matrix: packaged GUI versus unpackaged source, esptool versions, and GUI/CLI baud values.
- Firmware hash/version, board identity, boot state, adapter/cable/power evidence, and post-reset behavior.
- Implemented repair and repeated controlled post-fix test.

### Exclusions

- Do not classify `0xC0000374` as an ordinary esptool connection failure; it is native heap-corruption status.
- Do not blame firmware, COM port, cable, or every ESP target when a controlled direct write/hash/reset succeeds.
- Do not call a different baud or esptool version the root cause without a one-variable A/B test.
- Do not blame `JLink_x64.dll` or another visible file without a faulting-module stack.
- Do not classify the serial flash path as CAN failure because the product name contains ALLCAN.
- Do not claim the GUI is fixed because CLI flashing works.
- Do not claim firmware success without identity/build and post-reset functional checks.

### Examples

- `component-test-pt-0011`: the GUI uses `Wled-esp8266`, `COM13`, `921600`, `wled.bin`, and esptool.py v4.8.1; it exits during a chip-detection retry. The PyInstaller parent records `-1073740940` / `0xC0000374`. Visible direct esptool v5.1.0 runs at 460800 write 871,744 bytes, verify the hash, and reset, so process integrity and serial flashing must be diagnosed separately.

- `component-test-pt-0011`: no dump, faulting module/stack, package/version hashes, exact GUI command, controlled same-board matrix, firmware identity, implemented fix, or post-fix GUI retest exists. Root cause and closure remain unknown.

## ALLCAN-LED Flash Tool J-Link And Verify Failures

Knowledge file: `docs/component-test/knowledge/allcan-led-flash-tool-jlink-verify-failures.md`

### First Checks

- Host/package DLL branch: resolve the actual J-Link DLL path, architecture, API/runtime version, package extraction directory, permissions, and target discovery before board diagnosis.
- External-memory layout/loader branch: map the verify address to the exact image and memory region; check image length/hash, erase range, loader algorithm, and expected/actual readback.
- Signal/power/fixture branch: compare SWD speed, cable, contact, ground, reset, power rails, QSPI signals, temperature, and board revision.
- Image/package skew branch: compare tool/package version, addresses, and image hashes; `zephyr.signed.bin` versus `app.bin` naming may indicate different packages and is not causal by itself.
- Functional-boot boundary: an internal application can run while external QSPI contents still fail verification.
- CAN runtime branch: out of scope unless post-flash CAN frames, node state, heartbeat, or communication failure is supplied.

### Evidence

- Full flash-tool/PyInstaller/J-Link logs from DLL load through connect, erase, program, verify, reset, and boot.
- Resolved DLL path/version/architecture, J-Link serial/firmware, flash-tool/package version, command line, and image hashes.
- Verify address/range, expected and actual bytes, full readback hash, image size, erase range, and external-memory loader configuration.
- Same-board controlled matrix across host, J-Link, package, cable, fixture, power, and SWD speed, changing one variable at a time.
- Passing/failing board serial, revision, lot, power, temperature, ground, fixture/contact, SWD/reset/QSPI waveform, and rail captures.
- Post-flash firmware version/build ID, application self-test, and QSPI/config readback; LED color alone is insufficient.
- Implemented fix, deployment proof, and controlled post-fix retest.

### Exclusions

- Do not merge a pre-connect DLL failure with a post-program verify failure.
- Do not route to CAN merely because the module is named `ALLCAN-LED`.
- Do not classify ALLCAN-LED as workstation WLED/HLED without explicit workstation evidence.
- Do not call verify failure complete programming failure when the application demonstrably runs.
- Do not call LED color change bit-exact programming success or proof of correct QSPI contents.
- Do not confirm board interference without controlled board/host/fixture comparison and electrical evidence.
- Do not isolate the PC from success on a different unit.
- Do not blame firmware/package content without hashes, versions, and pass/fail comparison.
- Do not claim closure without a fix and controlled post-fix retest.

### Examples

- `component-test-pt-0078` contains two distinct branches. A P2575-A3/ALLCAN-LED attempt reports `Expected to be given a valid DLL` in a packaged PyInstaller tool. J02A20MN reports `Error while verifying programmed data`; the recovered screenshot repeats `Failed to verify @ address 0x90020000`, while the UI maps `config.bin` to external QSPI at `0x90000000`. A 31.74-second video shows the verify-error UI and later off/on plus multiple LED colors; operator audio says color changed after restart and the same result occurred twice. Source suspects board interference, but raw logs, readback, electrical evidence, and a fix are absent.

- `component-test-pt-0078`: the DLL root cause is not isolated; the QSPI verify mismatch bytes/range and loader configuration are unknown; board interference is unconfirmed; firmware identity, QSPI correctness, implemented fix, and post-fix retest remain open.

## ALLCAN-S CAN Transceiver Failure

Knowledge file: `docs/component-test/knowledge/allcan-s-can-transceiver-failure.md`

### First Checks

1. Confirm basic board power first.
   - Measure MCU 3.3V rail.
   - Measure CAN transceiver 5V rail.
   - If either rail is missing or unstable, resolve power before replacing the CAN transceiver.
   - Meter photos may confirm displayed voltage without proving the exact probe pin; preserve the source-table/probe-point distinction.
2. Confirm CAN scan setup.
   - Use CANAble or equivalent adapter, correct bitrate, wiring, and terminal resistor.
   - If the scan tool finds no node while power rails are normal, prioritize the CAN physical-layer branch.
3. Replace or isolate the CAN transceiver.
   - If replacing the transceiver restores expected node discovery under the same fixture, treat the transceiver as the operationally confirmed failed functional element.
   - Do not treat component replacement as proof of why it failed; ESD, surge, wiring, ground offset, polarity, termination, thermal stress, and design margin need separate evidence.
   - If replacement does not restore the node, continue with MCU firmware, CAN termination, wiring, soldering, ESD/overstress, and clock/reset checks.
4. Check version/known-issue context.
   - If the case matches a known ALLCAN-S issue and the source says `V07` fixes it, record hardware/software version and apply the known repair path.
   - Determine whether `V07` is hardware, firmware, BOM, or protection-design revision before naming the fix mechanism.
   - Do not assume all ALLCAN-S bus errors are the same V07-fixed issue without revision, power, scan, and symptom evidence.
5. Verify beyond discovery.
   - A post-repair node scan proves discovery. Add sustained traffic and application-level communication before claiming long-run field reliability.

### Evidence

- Photos or meter readings for MCU 3.3V and CAN transceiver 5V rails.
- CAN node scan before repair showing no nodes found.
- CAN node scan after repair showing the expected node IDs.
- Board labels, node IDs, hardware version, and firmware/version context.
- Repair record identifying the replaced chip, for example CAN transceiver `U4`.
- Video or screenshot of indicator behavior and scan procedure when available.
- Failed transceiver part number/lot, board revision, U4 replacement record, and electrical characterization.
- CANH/CANL waveform, bus resistance, error counters, wiring/ground history, and protection-circuit evidence when the upstream damage mechanism matters.
- The exact `V07` artifact and change set.

### Exclusions

- If MCU 3.3V is absent, do not replace the CAN transceiver before diagnosing power/regulator/MCU power.
- If CAN transceiver 5V is absent, check supply path and connector before declaring chip damage.
- If CANAble bitrate, termination, or wiring is unverified, do not treat "未找到节点" as board failure.
- If only one board fails and replacement does not restore scanning, inspect soldering, connector, MCU firmware, boot state, and oscillator/reset.
- If all nodes are found after repair, do not continue into firmware/CANopen state branches unless application-level communication still fails.
- Do not infer ESD, overvoltage, or a specific V07 design fix solely from four failed transceivers.
- Do not claim long-run field recovery from one successful discovery scan.

### Examples

- `component-test-pt-0114`: Amazon returned four ALLCAN-S boards with node labels `7`, `8`, `11`, and `12`; after power-on the CAN communication indicator alternated green/orange quickly, described as CAN bus error.
  - Source table: MCU voltage measured at component `U4` pin 5 was `3.29V`, marked pass.
  - Source table and photo: CAN transceiver voltage measured at `U4` pin 3 was `5.32V`, marked pass.
  - Source table: using CANAble with terminal resistor and node scan tool found no node before repair, marked fail.
  - The 16.741-second pre-repair video shows the CANAble/test wiring, powered boards with green/orange indicators, and repeated scan start/end cycles without visible node discovery; representative frames were reviewed at 0.000, 4.167, 8.367, 12.533, 14.500, 15.500, 15.900, and 16.500 seconds.
  - Source resolution: replacing CAN transceiver chip `U4` restored normal behavior.
  - Repair verification screenshot at `1000000 bps` shows nodes found: `8`, `7`, `12`, and `11`, then scan complete.
  - Source states this matched a known issue and `V07` version has fixed it.

- `component-test-pt-0114`: raw CAN scan logs and oscilloscope/CAN waveform captures are not local; pre-repair "no node found" is from source table and video/visual evidence.
- `component-test-pt-0114`: the exact electrical overstress path that damaged the transceivers is not identified locally.
- `component-test-pt-0114`: exact U4 part/lot, replacement record, unchanged-fixture proof, sustained traffic test, and the artifact/change scope of `V07` are missing.

## Baffle Drop, Wheel Jam, Encoder Abnormal, And Motor Alarms

Knowledge file: `docs/component-test/knowledge/baffle-drop-wheel-jam-encoder-short.md`

### First Checks

1. Start with physical obstruction and encoder-position integrity.
   - A fallen/loose baffle, bracket interference, debris, or a jammed driving wheel can disturb motion and encoder position before drive alarms.
   - Inspect the baffle, wheel, encoder wheel/sensor, bracket, harness, and clearance before replacing CAN or motor parts.
2. Reconstruct the alarm order per robot.
   - In the confirmed example, raw encoder-position errors begin at `01:51:30.964`; the UI assigns encoder-abnormal alarms to `I39B45S` at `01:51:31`, `01:51:32`, and `01:51:36`.
   - Raw statusword/disable evidence starts around `01:51:39.7`; both `I39B45S` and `I39B67S` then show CAN-emergency/short alarms from `01:51:40`.
   - Encoder-before-drive ordering favors a mechanical/encoder initiating branch. It does not prove the exact obstruction.
3. Keep collision/avoidance separate from encoder causality.
   - One anonymous log shows C-side avoidance stop and halt at `01:51:35.542` to `01:51:35.561`.
   - Avoidance activation proves a protective stop, not collision identity or that the sensor caused the encoder error.
4. Treat drive and CAN-worded alarms as possible consequences.
   - Statuswords, motor disable, drive EMCY presentation, and UI short alarms can follow jam, overload, collision, or drive-state changes.
   - A CAN physical-layer initiating fault needs raw frames, node identity, termination/voltage evidence, or a bus fault that precedes the encoder/mechanical event.
5. Verify recovery beyond reboot.
   - `ESP32 startup -> STM32 startup -> CAN_MOTOR_STATE_WAIT_INIT_ON -> CAN_MOTOR_STATE_NORMAL` proves reinitialization after restart.
   - Require documented obstruction removal/repair, encoder check, and repeated representative-load motion before declaring durable recovery.

### Evidence

- Photo/video of the obstruction, collision ordering, and post-repair motion.
- Per-file mapping to `I39B45S`/`I39B67S`, motor node IDs, and synchronized clocks.
- Encoder wheel/sensor, driving wheel, baffle bracket, clearance, and harness inspection.
- Raw CAN capture with EMCY/status frames, exact drive dictionary, firmware version, bus voltage, termination, and error counters.
- Repair record and repeated representative-load cycle test.

### Exclusions

- Do not call UI `主电机CAN总线紧急事件` proof of a primary CAN wiring, transceiver, or bus-off fault.
- Do not call an avoidance-sensor stop proof of collision or the initiating cause.
- Do not map anonymous logs to named robots by timing alone.
- Do not claim direct visual proof of a jam when available images show only telemetry and alarm screens.
- Do not decode unknown statuswords or telemetry fields without the matching vendor/schema definition.
- Do not call source `已恢复` or post-startup `CAN_MOTOR_STATE_NORMAL` a durable fix without repair and retest evidence.

### Examples

- `component-test-pt-0135`: CS002 source says `67S` collided with `45S`; its analysis identifies `I39B45S` encoder inaccuracy and later possible collision with `I39B67S`. One raw log shows encoder errors and halt before statusword/disable; a second shows C-side avoidance/halt before repeated statusword/disable. The alarm image maps encoder abnormality to `I39B45S` before both robots' CAN-emergency/short alarms. The source follow-up attributes the issue to a fallen baffle jamming the wheel, but no physical media, per-log robot mapping, repair action, raw CAN, or loaded retest is available. Diagnose mechanical/encoder first while preserving those gaps.

- `component-test-pt-0135`: physical obstruction and collision order are not independently visible; the two logs are not mapped to named robots; statusword/EMCY semantics, repair action, and representative-load retest remain unknown. The source-supported mechanical-jam branch is operationally useful but not a fully proven root cause or durable fix.

## Baffle And Light-Curtain Bracket Clearance Wear

Knowledge file: `docs/component-test/knowledge/baffle-light-curtain-bracket-clearance-wear.md`

### First Checks

1. **Wrong contact pair or debris source**
   - Compare debris color/material with each candidate surface.
   - Map complementary witness marks on both sides and check whether marks align in the same motion phase.
   - Check nearby guides, covers, cable paths, fasteners, and contamination before assigning bracket-to-baffle contact.
2. **Insufficient dynamic clearance**
   - Measure minimum separation through the complete lift/lower path, not one static stop.
   - Include normal and worst permitted load, speed, acceleration, baffle wobble, bracket deflection, tolerance stack, thermal state, and vibration.
3. **Mounting or retention error**
   - Check bracket datum, orientation, slots/spacers, fastener torque/retention, deformation, impact marks, and comparison-unit geometry.
   - Separate initial misinstallation from later loosening, displacement, deformation, or design/tolerance insufficiency.
4. **Light-curtain functional impact**
   - After any bracket movement, verify optical alignment, protected-field coverage, obstruction response, electrical input state, and reset behavior under the approved safety procedure.
   - Open hardware or embedded-software branches only when signal, supply, alignment, input, or state evidence is abnormal.
5. **Durable closure**
   - Meet the approved measured clearance criterion over the worst-case dynamic envelope.
   - Run documented repeated cycles and require no new debris, witness marks, heat, noise, deflection, loosening, or alignment drift.
   - Record the light-curtain safety-function result separately from the no-contact mechanical result.

### Evidence

- Original-resolution as-found photos/video with motion direction and a scale or known reference dimension.
- Complementary wear marks, debris location/material, and the exact suspected contact surfaces.
- Minimum gap measurements by position over full travel, including worst permitted load and speed.
- Bracket drawing/revision, sensor model and installation requirement, tolerance analysis, datum/orientation, slots/spacers, fastener specification, torque, and witness marks.
- Baffle runout/wobble, bracket deflection, vibration, thermal state, and comparison-unit measurements.
- Before/after bracket position and clearance, repeated-cycle count, no-new-debris inspection, and recurrence duration.
- Light-curtain optical alignment, protected coverage, obstruction response, electrical input trace, and approved safety acceptance.

### Exclusions

- Do not diagnose light-curtain electronics from powder alone; require signal, alignment, supply, wiring, or input-state evidence.
- Do not diagnose motor, drive, CAN, or state-machine faults without command, current, encoder, alarm, communication, timing, or state evidence.
- Do not claim the exact contact line or gap from an occluded or unscaled view.
- Do not call initial misinstallation the sole cause until looseness, deformation, tolerance, deflection, impact, and vibration are checked.
- Do not treat bracket repositioning or one clean cycle as durable closure.

### Examples

- A field packet can directly show pale debris at a baffle/bracket interface and a moving baffle passing very close to the region. That evidence confirms a mechanical-wear triage pattern, while the source separately reports bracket repositioning and a `>1mm` field action.

- An oblique close-up with occlusion and no scale does not resolve the exact contact line, debris material, true dynamic gap, approved clearance, cause of lost clearance, light-curtain alignment, or post-adjustment durability.

## Baffle Motor CAN Communication Loss And Recovery Failure

Knowledge file: `docs/component-test/knowledge/baffle-motor-can-communication-loss.md`

### First Checks

1. Separate main walking motor CAN loss from baffle actuator CAN loss.
   - CS002 branch: source says walking motor temperature and voltage data stopped reporting and communication disconnected.
   - S209 branch: baffle motor communication abnormal caused baffle-up command failure.
2. Anchor on the last valid telemetry before the fault.
   - pt-0086 screenshots show telemetry changing from `76101/26733` to `75930/26932`, then freezing at `75764/27088` from `2026-04-12T22:19:35.637Z` through at least `22:19:39.640Z`; `CAN_MOTOR_ERROR` occurs at `22:19:38.355Z`.
   - Other state lines and ESP heartbeats continue. Treat this as stale motor telemetry, not a complete logger, MQTT, or Wi-Fi stop in the visible window.
   - The pt-0086 local-time screenshot (`2026-04-13T06:19:xx+0800`) and UTC screenshot (`2026-04-12T22:19:xx+0000`) are the same event; normalize timezones before counting events.
   - Raw-log evidence in `component-test-pt-0087` shows changing telemetry through `2026-04-14T21:06:08.356+0800`, then `main motor temp: 76732, voltage: 26689` from `21:06:09.359` onward. That pair appears `10,375` times through `23:59:59.737`, while `20,053` ESP heartbeats and other host lines continue.
   - `CAN_MOTOR_ERROR` follows the first stale sample by about `2.254s`. Anchor onset on the last changing and first stale samples; the later application error is a detector outcome, not necessarily the physical-fault start.
   - Treat repeated identical telemetry before the error as possible stale data; require raw logs to prove whether the motor was still reporting live values.
3. Inspect command/state transition around the actuator failure.
   - S209 screenshot shows `BAFFLE_RUN_UP_START` at `13:40:34.340+0800`, then `set_flow_motor_baffle_turn error` at `13:40:34.567+0800`, followed by target setup and `BAFFLE_RUN_WAIT_OK`.
   - Recovery screenshot shows `BAFFLE_RUN_RECOVERY`, `retry_baffle_send`, and repeated `lifter sensor block: 181551` around `13:40:36.439..36.783+0800`.
   - These prove send-error and recovery-state entry, not physical CAN disconnection, the sensor value's meaning, or terminal recovery failure.
4. Check wiring and connector branches before firmware changes.
   - Source conclusion explicitly says both issues are motor communication abnormal and motor wiring should be checked.
   - Treat wiring as a high-value branch, not the diagnosed root cause. Inspect motor power/CAN connector seating, cable strain, shielding, termination, node connector, and intermittent harness movement with measurements and before/after evidence.
   - If a meter displays `112.4Ω`, do not label it normal or abnormal until the measured endpoints, bus power state, expected topology, and termination design are known. A conventional two-terminator CAN segment often measures near `60Ω`, but the actual design governs; either result still requires intermittent connector, node-power, and raw-CAN checks.
5. Use raw logs/CAN frames to decide cause direction.
   - If CAN heartbeat/SDO/PDO stops before command failure, prioritize physical bus or node power.
   - If CAN remains healthy but command returns actuator error, inspect baffle state machine, sensor block, and actuator calibration.
   - If only screenshots exist, keep cause as likely communication/wiring, not confirmed CAN physical-layer failure.

### Evidence

- Raw robot/NXP/shuttle MQTT logs around the fault, not only screenshot snippets.
- CAN candump/pcap around the stop, with heartbeat, PDO/SDO, node ID, and error frames.
- Exact robot IDs, library/project, firmware version, motor node ID, and actuator node ID.
- Photos or inspection notes for motor CAN cable, power cable, connector, terminal resistor, and harness strain points.
- Recovery logs showing whether `BAFFLE_RUN_RECOVERY` succeeds, retries, or fails permanently.
- Producer/source dictionary for `lifter sensor block: 181551` and the shown motor/state values.
- Retest evidence after cable reseating/replacement or controller/motor swap.
- Bus resistance measurement point and power-off state when measuring resistance.

### Exclusions

- Do not treat screenshots alone as proof of physical CAN-layer failure; require raw CAN/log evidence for confirmation.
- Do not describe pt-0086 as a complete logger/MQTT/Wi-Fi stall: ESP heartbeats and unrelated log lines continue while motor values are stale.
- Do not count the pt-0086 UTC and `+0800` screenshots as separate events.
- Do not merge CS002 walking-motor communication loss and S209 baffle-up failure into one identical root cause unless wiring or node evidence links them.
- Do not interpret `set_flow_motor_baffle_turn error` alone as proof of physical CAN disconnection, or recovery-state entry as proof of terminal recovery failure.
- Do not diagnose scheduler/traffic unless commands are valid and motor/CAN telemetry remains healthy.
- Do not replace the baffle motor before checking cable, connector, termination, node power, and recovery logs.
- If telemetry values continue changing normally after the reported failure, inspect state-machine or actuator command errors before CAN wiring.
- If CAN-bus resistance is near the expected value, do not exclude intermittent connector, node power, or single-node communication loss.
- Do not decode statuswords `5688` or `4664` without the exact vendor and firmware dictionary.
- Application logs are not raw CAN traces; retain node-level evidence gaps even when the application chronology is complete.

### Examples

- `component-test-pt-0086`: current revision 158 and all four images were reviewed. CS002 telemetry values freeze at `75764/27088` before and after `CAN_MOTOR_ERROR`, while ESP heartbeat and host logging continue. S209 records `BAFFLE_RUN_UP_START`, `set_flow_motor_baffle_turn error`, target/wait state, then `BAFFLE_RUN_RECOVERY`, retry, and repeated sensor-block lines. The source recommends checking wiring; no raw CAN, wiring result, repair, or retest confirms it.
- `component-test-pt-0087`: current revision 63 and all three images plus the complete `17,830,898`-byte text log were reviewed. Telemetry changes normally through `21:06:08.356+0800`, freezes at `76732/26689` from `21:06:09.359`, and remains identical `10,375` times through `23:59:59.737`. `CAN_MOTOR_ERROR` occurs at `21:06:11.613`, followed by statuswords `5688`/`4664`, `belt_servo_reset_error`, and repeated `servo_reset_error`; ESP heartbeats and halt/state logging continue. The resistance image proves a `112.4Ω` display but not its normality because measurement context is absent.

- `component-test-pt-0086`: raw text logs, CAN frames, node maps, sensor-value semantics, wiring/power measurements, final recovery result, repair, and retest evidence are missing. The case supports a motor telemetry/CAN/node branch plus a separate baffle command/recovery branch, but not a common electrical root cause.
- `component-test-pt-0087`: raw CAN frames, node map, statusword dictionary, measurement topology/endpoints/power state, wiring and node-power measurements, repair, and retest evidence are missing. The available application log proves stale telemetry and failed automatic reset activity, not a physical root cause.

## Baffle Raise Pause Completion Ownership And Recovery

Knowledge file: `docs/component-test/knowledge/baffle-raise-pause-completion-flag-recovery.md`

### First Checks

1. Reconcile identity, clocks, and build.
   - Capture robot, wall/grid, error code, local/source time, controller time, seq, App version/commit/build, firmware hash and configuration.
   - Do not merge D002 failure evidence with D004 follow-up evidence without proving binary/config and fixture equivalence.
2. Reconstruct the operational chain.
   - `unload -> unload fault -> pause/recover -> next Move -> gate-up -> receive/load result`.
   - Preserve upstream command ownership and retry/duplicate behavior, not only embedded state transitions.
3. Split actuator state from parent workflow state.
   - Record gate command start, drive/physical completion, `BeltGateFSM::Up` completion, gate event 20, durable completion-flag write, parent state at delivery, and next command decision.
   - `Gate status set to: UP` proves the gate FSM's reported state; it does not prove a separate parent flag was persisted or consumed.
4. Test pause and late-event handling.
   - Pause before, during, and immediately after gate-up completion.
   - Record event enqueue and execution timestamps, state at delivery, old/new flag values, and reconciliation on resume/recover.
   - Late completion must be consumed idempotently or reconciled from durable actuator state before another gate-up is issued.
5. Check stale-state retry.
   - If the next Move raises an already-raised gate, determine whether the gate's physical state, gate FSM state and workflow flag disagree.
   - Verify whether recovery clears, preserves, or recomputes each state and whether duplicate retries are safe.
6. Preserve communication and physical branches.
   - Check gate node 3 command, feedback, heartbeat, position/current, timeout, sensors A/B, product obstruction, belt/gate geometry and mechanical interference.
   - Correlate `0x6064` errors with the event window before making them causal.
7. Reconcile firmware and deployment.
   - A HEX hash or embedded string is build identity evidence, not proof that a robot ran it or that it contains the claimed fix.
   - Require exact diff/commit, build artifact hash, deployment target/time and runtime readback.

### Evidence

- Complete pre-fault through next-load controller logs with decoded command payloads and authoritative clock mapping.
- Flag symbol/owner, gate event enqueue/execute trace, old/new values, parent state, physical/drive completion and next-command decision.
- Exact source diff/commit, build log, artifact hash, deployment target/time, runtime version/commit readback and rollback artifact.
- Gate node 3 command/feedback/heartbeat, position/current, sensor A/B and product/geometry evidence.
- Same-device repeated tests at pause offsets before/during/after gate-up plus normal load/unload, duplicate recovery, restart and communication-delay cases.

### Exclusions

- Do not call pause/completion ownership a log-proven root cause when pause and flag values are absent.
- Do not equate event 20 with a parent completion flag write.
- Do not infer source logic from printable HEX strings or call the attached HEX fixed firmware without deployment evidence.
- Do not treat `已验证修复` or one D004 clip as repeated same-D002 validation.
- Do not infer internal flag state, command ordering or calibrated gate completion from video alone.
- Do not diagnose CAN loss solely from repeated `0x6064` upload errors.
- Do not exclude sensor, product, mechanical, recovery-command or feedback branches without aligned evidence.
- Do not assign this source to OmniFlow/C134 without product evidence.

### Examples

- `component-test-pt-0117`: D002 `ROBOT_UNLOAD_ERROR` is followed by recovery and a new Move that starts and completes gate-up. The source attributes this to pause/late completion ownership and provides a separate D004 follow-up clip.

- `component-test-pt-0117`: pause and completion-flag values are absent from readable logs; attached HEX role/version and D002/D004 deployment equivalence are unresolved; repeated same-device regression and rollback are missing.

## Baffle Robot Lift Anti-Pinch And Correlated Motor Alarm

Knowledge file: `docs/component-test/knowledge/baffle-robot-lift-anti-pinch-low-voltage.md`

### First Checks

1. Establish the physical sequence first.
   - Align CCTV/video, lift UI, robot alarm, robot motion, and lift position records; measure clock offsets before ordering events from different systems.
   - In this case anti-pinch is recorded at `11:35:06`, CCTV shows rapid convergence and perspective overlap at `11:35:07-08`, and the robot alarm row is at `11:35:08`.
2. Correlate robot hardware alarm with lift protection.
   - If a robot alarm occurs within seconds of lift protection, retain drive/power, interlock/motion, and mechanical/sensor branches until synchronized evidence orders them.
   - A later alarm row does not prove that a drive fault initiated the physical interference; it may be cause, consequence, or collateral behavior.
3. Decode the hardware alarm but keep raw evidence limits explicit.
   - Source analysis states `SHUTTLE CAN ERROR 12577` maps to `0x3121` and calls it main-motor low voltage.
   - Without the exact drive/firmware alarm table, do not assign low-voltage, overvoltage, or another vendor meaning to `0x3121`.
   - Without raw CAN/NXP/controller and voltage evidence, the alarm does not prove whether a drive/power event preceded or followed physical interference.
4. Test the source's power hypotheses rather than accepting them.
   - Inspect main-motor power cable seating and cable movement while measuring voltage and drive state.
   - Measure motherboard output under the event load and preserve before/after evidence.
   - A loose cable or abnormal motherboard output remains a hypothesis until manipulation, measurement, repair, and repeatable retest agree.
5. Separate lift anti-pinch from robot motion root cause.
   - The lift anti-pinch event may be a protection response to physical interference, not the initiating failure.
   - If motion logs show the robot was commanded into the lift envelope, route to scheduler/traffic or motion planning.
   - If vendor-decoded drive/power logs show a fault before interference, route to CAN/embedded/power.

### Evidence

- UI event screenshot with exact anti-pinch event text and timestamp.
- Robot hardware alarm screenshot or log with robot ID, timestamp, alarm name, and alarm code.
- CCTV/video around at least 30 seconds before and after the anti-pinch event.
- Raw robot/NXP/CAN and lift PLC/interlock logs around the event, including motor voltage, controller voltage, CAN state, robot position, lift height, and sensor state.
- Exact vendor alarm table for the installed drive and firmware.
- Physical inspection photos of motor power cable, connector, motherboard output, lift channel clearance, and anti-pinch sensor.
- Repair or retest evidence after tightening cable, replacing cable/connector, or checking motherboard output.

### Exclusions

- Do not treat `D端提升机移动时防夹车触发` as the root cause by itself; it may be a protection result after physical interference.
- Do not conclude motor low voltage caused the collision unless voltage/CAN evidence precedes the physical interference.
- Do not assign any named vendor fault to `0x3121` without the exact alarm table for the installed drive/firmware.
- Do not classify as Ant localization only because the source mentions a collision; require DM/pose/path evidence before using DM-code or localization branches.
- Do not replace the lift anti-pinch sensor before checking robot power alarm timing and physical interference.
- If raw CAN/NXP logs are missing, keep CAN state-transition analysis open.

### Examples

- `component-test-pt-0080`: source text says that after CS002 ran for a period, baffle robot `I39B71S` hit the rising-end lift at `11:35`, triggering anti-pinch protection and stopping equipment. UI screenshot shows the protection at `11:35:06`; hardware screenshot shows `SHUTTLE CAN ERROR 12577` at `11:35:08`. CCTV shows rapid convergence and perspective overlap at monitor time `11:35:07-08`, but the exact contact point is occluded.

- `component-test-pt-0080`: the source's `12577 -> 0x3121 -> low voltage` mapping and cable/motherboard hypotheses are unverified. Raw CAN/NXP/lift interlock logs, official alarm semantics, voltage traces, clearance/sensor measurements, wiring inspection, repair evidence, and repeated post-action retest are absent.

## Baffle And Throw Motor Shared 7.5A Fuse Overload

Knowledge file: `docs/component-test/knowledge/baffle-throw-motor-shared-fuse-overload.md`

### First Checks

1. Confirm the event boundary before replacing anything.
   - Preserve the exact fuse marking, holder, continuity, branch position, wiring, discoloration, connector state, unit identity, and event time.
   - A fuse opening localizes an interrupted current path; it does not distinguish sustained load, transient/stall current, a downstream fault, or wrong protection selection.
2. Map the complete energy path.
   - Draw source, upstream protection, common feed/return, split point, each fuse, conductor/connector/PCB path, driver, and motor.
   - Verify the source-claimed shared topology instead of accepting the narrative as a wiring diagram.
3. Compare current and duration with the exact protection characteristic.
   - Measure each motor branch and the common path during individual motion, simultaneous startup, reversal, repeated cycles, and safe controlled jam/stall.
   - Use fuse part, time-current curve, `I^2t`, ambient/holder derating, and temperature; `7.5A` is not an instantaneous trip threshold.
4. Isolate alternate overcurrent branches.
   - Check mechanical drag/jam, harness abrasion/intermittent short, connector, motor winding, driver stage, fuse type, holder, age, and installation one controlled variable at a time.
5. Validate rather than assume the split-fuse remedy.
   - Each branch fuse must protect its downstream path and tolerate valid transients.
   - Common upstream feed, return, connector, supply, and upstream protection still carry the sum current and do not gain capacity from a branch split.
6. Keep software/CAN evidence conditional.
   - Use logs to establish motor-command concurrency, retries, and shutdown consequences, not as a substitute for electrical protection proof.

### Evidence

- Original fuse/holder/wiring photos, continuity result, exact part and ratings, time-current curve, `I^2t`, and derating conditions.
- Before/after schematic with source, common path, split point, branch protection, returns, connectors, PCB paths, drivers, motors, and upstream protection.
- Per-branch/common-path current and voltage for steady duty, simultaneous start, reversal, repeated cycles, jam/stall, and fault isolation.
- Mechanical and electrical isolation results for drag/jam, harness/connector, motor, and driver.
- Synchronized controller/driver/CAN commands and alarms around the event.
- Installed-change record and repeated worst-case normal/fault/endurance retest across representative temperature.
- Variant/BOM/topology proof before transferring the conclusion between `71S` and `45S`.

### Exclusions

- Do not call aggregate overload confirmed from the source narrative, a reported blown fuse, or a current peak above nominal rating.
- Do not increase fuse rating until downstream and upstream protection coordination is proven.
- Do not call two independent `7.5A` fuses a safe fix without topology, part selection, installation, and retest evidence.
- Do not diagnose CAN as root cause from abnormal stop alone.
- Do not merge with a motor-parameter batch issue without unit-level motor alarm, parameter, and isolation evidence.
- Do not assume all CS002, `71S`, or `45S` vehicles share this topology or cause.

### Examples

- `component-test-pt-0042`: current source revision 113 reports a CS002 `71S/45S` abnormal stop and a blown `7.5A` fuse. It attributes the event to a throwing motor and later-added baffle motor sharing the fuse and proposes separate `7.5A` fuses. The physical topology, current-time mechanism, implementation, and remedy result remain unverified.

## Lift Motor Enable Failure With Encoder Er.C90

Knowledge file: `docs/component-test/knowledge/lift-motor-enable-fail-encoder-c90.md`

### First Checks

1. Encoder connector and moving harness.
   - Preserve the as-found connector, latch, pin, contamination, strain-relief, bend, pull and routing state before reseating.
   - Test every conductor, shield, encoder supply and ground statically and through the full lift motion/flex range.
2. Signal integrity, shielding and grounding.
   - Correlate the alarm with motor-power switching, motion phase and cable position.
   - Inspect shield termination, ground offset, cable separation and parallel routing.
   - Capture differential/common-mode behavior or use controlled rerouting/grounding A/B tests before naming EMI.
3. Cable identity and installation.
   - Verify cable model, pinout, length, bend radius and suitability for the drive/motor/encoder pair.
4. Parameters and endpoint compatibility.
   - Verify motor-group parameters and the actual motor/encoder/drive pairing.
5. Encoder or drive hardware.
   - After the preceding branches, swap cable, motor/encoder and drive one at a time under unchanged conditions.
6. Upstream control or fieldbus.
   - Inspect enable logic and communication only after preserving the drive-local alarm and checking whether encoder loss caused enable rejection.

### Evidence

- UI alarm screenshot with the occurrence timestamp and affected motor/side.
- Drive alarm history and a drive-panel photo showing `Er.C90`.
- Exact drive model, manual revision, motor/encoder model and motor-group parameters.
- As-found connector close-ups, latch/pin condition, cable part number, pinout, length, bend radius, routing and strain relief.
- Static and moving-harness continuity, encoder supply/ground, shield termination and ground-potential measurements.
- Drive/controller/fieldbus logs around the same event window and motion phase.
- Differential/common-mode capture or controlled routing, grounding and ferrite A/B evidence when testing EMI.
- One-variable cable, motor/encoder and drive swap matrix.
- Repeated loaded lift-cycle results after the selected correction.

### Exclusions

- Do not classify `使能失败` as a pure software enable or fieldbus fault while drive `Er.C90` is present.
- Do not exclude encoder-line break or intermittent contact because a power cycle restored operation.
- Do not call connector looseness confirmed because reseating was performed.
- Do not call EMI confirmed from one event or from a ferrite recommendation.
- Do not replace the drive before checking connector, moving harness, cable identity/length, supply/ground, shielding and parameters.
- Do not close from one restart or an unspecified no-recurrence period.

### Examples

- `component-test-pt-0132`: CS002 D-end lift motor 2 recorded enable failure at `2026-05-14 04:48:28`; the UI page clock was `08:48:28`. The drive photo shows `Er.C90`, and the supplied manual maps it to encoder communication/disconnected-line checks. The source reports one occurrence, power-cycle recovery, suspicion of connector looseness or interference, connector reseating, and a conditional motor-power-cable ferrite proposal. No as-found connector evidence, dynamic continuity, electrical capture, substitution matrix or repeated post-action lift test is available, so root cause and closure remain unconfirmed.

- `component-test-pt-0132`: root cause remains open because there is no
  as-found connector evidence, dynamic continuity, electrical capture,
  one-variable substitution matrix or repeated post-action lift test.

## Component Test Motor Drive Emergency Stop Knowledge

Knowledge file: `docs/component-test/knowledge/motor-drive-emergency-stop.md`

### First Checks

1. Preserve physical safety evidence first.
   - Record load, direction, speed, acceleration, trigger point, fall distance, lower-limit clearance, and brake/holding state.
   - An E-stop input or quick-stop state is not proof that a loaded vertical axis stopped safely.
2. Separate drive brake-command parameter behavior from CAN/application behavior.
   - For WECON 34.57, capture `605A:00`, `Pn00A`, `Pn00B`, and `PnA87.13` from the tested drive.
   - In `component-test-pt-0079`, baseline `Pn00A=2000`, `Pn00B=120`, `PnA87.13=enabled`; chat says `605A:00=0` and recommends mode `2` plus `Pn00B=10ms`.
   - `Pn00B=10` alone still had delayed empty-load stopping and a visible minimum near `-4247rpm`.
   - `Pn00A=3000`, `Pn00B=10` had the best visible empty-load result: E-stop near `-2447rpm`, minimum near `-2580rpm`, source-reported immediate stop.
   - Returning to `Pn00A=2000` with later firmware again showed delayed stop and minimum near `-4091rpm`. This makes `Pn00A` a high-value controlled variable, not a loaded safety conclusion or a confirmed direct root cause.
   - Preserve the exact WECON UI labels: `Pn00A` is `旋转时，电磁制动器抱闸解除时速度设定`; `Pn00B` is `伺服ON时制动器指令松开延迟时间`. They are electromagnetic-brake release parameters, not braking-resistor power/resistance.
3. Decode CAN before accepting an application timeout string.
   - The four pt-0079 pcapng files are SocketCAN link type `227`, not unusable payloads.
   - During all four event windows, SYNC continues at about 10ms and nodes 1-6 retain heartbeat state `0x05`; complete bus loss is excluded.
   - The same NXP boot log maps nodes 1-4 to `FOOT_MOTOR_BOTTOM/TOP/LEFT/RIGHT` and nodes 5/6 to `ARM_MOTOR_RIGHT/LEFT`.
   - Shutdown SDO `0x6040=0x0006` is sent sequentially to FOOT nodes 1-4. Nodes 1-3 return matching SDO download responses within 0.34ms; FOOT_RIGHT node 4 returns no matching SDO download response in the next second in any capture, although its heartbeat remains operational.
   - NXP still logs `failed to set control word timeout` for nodes 1-3 despite their SDO download responses. Inspect SDO transaction matching, callback/event delivery, expected post-write state, and timeout ownership separately from CAN physical-layer ACK and protocol response.
4. Keep ARM quick-stop faults separate from FOOT vertical evidence.
   - ARM nodes 5/6 transition from a statusword-like `0x0037` to `0x0017`, then emit CANopen EMCY error code `0x3121` (decimal `12577`) and reach `0x0538` roughly 3.1s later.
   - This is a concurrent ARM branch. Do not label it as the FOOT_RIGHT node-4 root cause without a causal link.
   - The vendor meaning of `0x3121` is not proven by the available assets. Do not label it low-voltage, overvoltage, or another named drive fault without the exact WECON alarm table.
5. Time-align reset and power evidence.
   - pt-0079 log `023` contains `Reset cause: External pin reset`, but it follows an earlier INIT failure and occurs about 134s before the later E-stop event in that file.
   - Treat it as a separate power/reset branch, not proof that the later E-stop immediately rebooted the controller.
6. Check regenerative energy independently.
   - pt-0077 source attributes its alarm to descending-load back EMF/DC-bus voltage above threshold and records `90V` without versus `82V` with a protection module.
   - Treat both voltages as source-reported values until probe location, instrument bandwidth, grounding, scaling, waveform, peak duration, and repeated identical-condition runs are available.
   - An 8V reduction is about 8.9%, but it does not establish safe margin: the source says the overvoltage warning remained and gives no drive limit, alarm threshold, insulation limit, clamp behavior, or module rating.
   - Identify the protection device before naming it a brake resistor, chopper, clamp, capacitor, or suppressor. Verify connection node, polarity/isolation, pulse-energy and peak-power rating, clamp voltage, duty cycle, thermal rise, fuse/protection coordination, mounting/retention, creepage, failure mode, and effect on the safety chain.
   - Separate energy absorption from stop/hold sequencing. Align E-stop input, STO/enable, quick-stop/controlword, commanded/actual speed, DC-link voltage/current, brake command, coil current and mechanical engagement.
   - Do not raise an overvoltage threshold merely to remove the warning; prove the physical peak, component margin and stopping behavior remain acceptable under vendor-approved settings.
   - The reported 4cm travel is a safety metric. Compare calibrated travel and stop time against a risk-assessed clearance envelope; a supplier statement that some slide is normal is not acceptance evidence.
   - pt-0079 does not prove a calibrated WECON overvoltage alarm or DC-bus peak. Do not import the pt-0077 cause solely because both cases involve descending E-stop.

### Evidence

- Synchronized video showing physical trigger and vertical-axis motion in one view.
- Repeated loaded post-change tests at the original speed/acceleration, with fall distance and lower-limit clearance.
- Raw drive export with signal definitions, parameter export, firmware version, statusword, torque/current, speed, and DC-link voltage.
- CAN pcap/candump around the trigger, including `0x6040` request/response, heartbeat, EMCY, and PDO/status transitions.
- NXP event window plus SDO client transaction/callback traces and expected statusword condition.
- Node-4 wiring/connector/termination checks under motion and a controlled node/drive swap if permitted.
- For regenerative cases, protection-module rating, wiring, clamp/dissipation data, alarm threshold, and repeated waveform captures.
- For regenerative cases, preserve identical load, start height, direction, speed, acceleration/deceleration, supply voltage, trigger point, ambient/temperature, instrument/probe setup, and firmware/parameter export for each A/B run.
- Calibrated stop time/distance, minimum clearance, risk-assessed acceptance limit, brake command/coil/engagement timing, and repeated worst-case loaded results.

### Exclusions

- If SYNC and all node heartbeats remain operational, do not diagnose total CAN loss.
- If a node returns an immediate SDO response but the application reports timeout, do not describe it as wire-level no-response; inspect client/state handling.
- If node 4 lacks the matching SDO download response but heartbeat remains `0x05`, do not call it fully offline; isolate SDO server/config/state and physical-path causes.
- Do not map node 5/6 ARM EMCY `0x3121` onto the FOOT vertical mechanism without the boot-time device map and a causal trace.
- Do not assign vendor semantics such as low-voltage or overvoltage to `0x3121` without the exact drive alarm table.
- Do not use `tcpdump: UNSUPPORTED` as proof that SocketCAN pcapng cannot be decoded.
- Do not call `Pn00B=10` a fix when the empty-load plot still overspeeds.
- Do not call `Pn00A=3000` safe from one empty-load run; repeat the original 30KG condition.
- Do not call `Pn00A` mismatch the direct root cause while loaded proof is absent and the node-4/application branches remain unresolved.
- Do not reinterpret `Pn00A/Pn00B` as regenerative-braking resistor power/resistance. Use the original UI labels and keep the pt-0077 overvoltage branch separate.
- Do not associate a reset with an event unless timestamps place it in that event sequence.
- Firmware/config files prove contents, not installation; require runtime version evidence.
- Do not import the pt-0077 overvoltage cause into pt-0079 without calibrated WECON alarm/voltage evidence.
- Do not call `82V` controlled or safe from the source statement alone; the source also says the warning remains and provides no rating or repeated waveform.
- Do not treat `90V -> 82V` as a fix. It is a source-reported reduction without same-condition proof, waveform duration, or final loaded closure.
- Do not infer the protection-module topology from its name, and do not reinterpret it as a braking resistor without exact part/wiring data.
- Do not raise alarm thresholds to hide the symptom without proving drive/component margin and the physical safe-stop envelope.
- Do not accept the reported 4cm travel as normal solely from a supplier statement; compare it with a documented hazard-clearance and stopping-distance limit.

### Examples

- `component-test-pt-0077`: revision 303 source reports 30KG descending E-stop overvoltage, about 4cm slide, and `90V` versus `82V` with a protection module. The source contains no media/log assets, asks for comparison evidence, says the warning remains, and gives no module/drive/measurement specification; only the bounded investigation pattern is confirmed.
- `component-test-pt-0079`: current Feishu revision 673 and all 27 visible evidence items were reviewed. Baseline drive settings and speed plot confirm unsafe behavior; four NXP/CAN pairs reproduce the same node-specific shutdown sequence.
- `component-test-pt-0079`: all four CAN captures show continuous bus operation, immediate SDO download responses from FOOT nodes 1-3, no matching shutdown response from FOOT_RIGHT node 4, and ARM-node 5/6 EMCY `0x3121`.

- `component-test-pt-0077`: exact drive/motor/brake/module identity and ratings, measurement method, A/B condition equivalence, E-stop/STO/brake timing, waveform, parameter change, calibrated stop-distance acceptance, final mounting, and repeated loaded post-change result remain missing.
- `component-test-pt-0079`: cause of node-4 SDO no-response and the application timeouts despite node 1-3 SDO responses remains unresolved.
- `component-test-pt-0079`: no synchronized trigger/motion video, official parameter semantics for the exact firmware, or repeated 30KG post-change safety result exists.

## Throw Motor Multi-Context Fault Isolation

Knowledge file: `docs/component-test/knowledge/throw-motor-batch-parameter-abnormal.md`

### First Checks

1. Build a per-unit identity ledger.
   - Record serial, model, supplier lot, project/device, driver, firmware, wiring, pulley, parameter profile, exact alarm, timestamp, load, and handling history.
   - Do not merge units identified only by a workbench label.
2. Apply a commonality gate.
   - Compare model, lot, supplier, parameter template, driver, harness, commissioning, and pulley-removal process.
   - Elevate a common cause only when a shared attribute and matching failure signature are demonstrated.
3. Decode each alarm independently.
   - `短路`: separate motor winding, cable/connector, driver power-stage protection, current/threshold configuration, and external short branches.
   - `堵转`: separate mechanism resistance, shaft/bearing/pulley damage, phase loss, insufficient drive current, motion profile, and stall-detection threshold branches.
   - No-load abnormal noise: separate bearing/rotor rub, pulley imbalance/fit, drive excitation/profile, wiring, and internal motor branches.
4. Preserve and compare configuration.
   - Export the as-found profile before editing or return.
   - Compare against the exact motor, driver, firmware, and application profile; preserve parameter names, old/new values, units, and vendor semantics.
5. Inspect electrical boundaries.
   - Measure phase-to-phase resistance, phase-to-frame insulation, cable/connector continuity, driver output/current waveform, temperature, and controlled substitutions.
6. Inspect mechanical and application boundaries.
   - Measure shaft extension, axial/radial play, runout, bearing/rotor drag, pulley fit/alignment, removal method/force, and mechanism resistance.
   - Compare no-load and representative loaded behavior under unchanged settings.
7. Close per unit, then decide containment scope.
   - Require exact cause/correction and repeated no-load plus loaded retest for each unit.
   - Apply fleet, batch, profile, or process containment only after the common attribute is proven.

### Evidence

- Per-unit serial/model/lot, project/device, driver/firmware, harness, pulley, profile, alarm, timestamp, load, and handling ledger.
- Raw alarm definition and surrounding drive/controller logs for each `短路`, `堵转`, and noise report.
- Pre-change and corrected parameter exports with exact names, values, units, profile mapping, and vendor rationale.
- Phase resistance, insulation, continuity, current waveform, driver output, temperature, and known-good substitution results.
- Shaft extension, axial/radial play, runout, bearing/rotor drag, pulley fit/alignment, removal method/force, drawing tolerance, and known-good comparison.
- Manufacturer intake and teardown report with chain of custody, unit-specific finding, correction, and returned parts.
- Repeated no-load current/noise and representative loaded-cycle evidence after correction.

### Exclusions

- Do not infer a batch or shared cause from multiple motors appearing in one report or photograph.
- Do not promote a supplier parameter comment without exact exports, mapping, correction, and A/B result.
- Do not infer abnormal shaft length, internal damage, common model, or causality from a post-removal workbench photo.
- Do not equate a short-circuit alarm with confirmed winding short before motor, cable, connector, driver, and configuration branches are separated.
- Do not equate a stall alarm with confirmed mechanical jam; electrical, profile, threshold, and load branches remain open.
- Do not prioritize CAN without mapped drive/CAN evidence.
- Do not treat manufacturer return, replacement recovery, or vendor opinion alone as root-cause or recurrence-prevention proof.

### Examples

- `component-test-pt-0041`: original pixels confirm three differently labeled motors and pulley states. This supports a per-unit inventory and fault-isolation workflow, not a shared-cause conclusion.

- `component-test-pt-0041`: unit identity/model/lot, alarm semantics, parameter exports, electrical/mechanical measurements, commonality, manufacturer findings, and retest results are absent.

## VH Flowser Motor CAN Heartbeat Loss And Bus Drag-Down

Knowledge file: `docs/component-test/knowledge/vh-flowser-motor-can-heartbeat-loss.md`

### First Checks

1. Separate bus-level unavailability from normal heartbeat timeout.
   - If FlowCAN direct connection cannot communicate with the isolated motor and cannot send messages, prioritize motor-node electrical/CAN-transceiver/protection branches.
   - If the isolated motor communicates but fails only inside the robot harness, prioritize cable, connector, termination, grounding, shielding, and power branches.
2. Treat normal-looking static resistance as insufficient.
   - Source says CAN bus and resistance were measured without abnormality.
   - The source says the left photo is the damaged motor. The meter shows `3.51kΩ` on that unit and `3.52kΩ` on the comparison unit across a visible connector-pin pair. The exact pin names and circuit path are not documented, so the photos support only a close static reading at unnamed points.
   - Static resistance does not prove the CAN transceiver, TVS/protection path, node power, oscillator, firmware boot state, or intermittent short is healthy.
3. Inspect whether one failed node drags down the whole bus.
   - If plugging the failed motor makes the entire CAN bus unavailable, isolate that node before replacing other bus components.
   - Compare bus behavior with the suspect motor disconnected, with a known-good motor connected, and with FlowCAN directly attached.
4. Inspect the motor controller PCB and CAN front end.
   - Local photos show both populated sides of a `SERVO57 V006_B 20251203` board with no obvious burn, crack, or missing component in the visible areas. The exact CAN transceiver and TVS part numbers are not reliably identifiable from the images.
   - No visible burn does not exclude ESD, TVS leakage/short, transceiver damage, solder defect, or firmware/boot failure.
5. Use runtime evidence to decide whether this is environmental overstress or batch/board design.
   - Same-batch recurrence supports a batch/design/protection branch.
   - The previous-batch motor reportedly ran 300 hours before replacement but failed about two minutes after installation. This makes a batch-only theory insufficient and prioritizes common robot-side power, ground, harness, termination, surge/ESD, or thermal stress alongside any shared component/design weakness.
   - The `03-17` replacement with the same CAN chip and TVS protection running normally is retest evidence, but the run duration and final result are not recorded locally.

### Evidence

- Raw NXP/robot/motor logs around `2026-03-12 16:50:22`, `2026-03-13 10:00`, and `2026-03-13 14:00`.
- CAN candump/pcap or FlowCAN logs for direct connection before and after failure.
- Bus voltage/waveform capture for CANH/CANL with suspect motor connected and disconnected.
- Exact CAN bitrate, node ID, firmware version, motor/throw-motor identity and serial/BOM, CAN chip part number, and TVS/protection part number.
- Harness/connector photos and notes from S209 `401` vehicle, including power supply, ground, termination, shield, and strain points.
- Repair or teardown result identifying whether the failed part was CAN transceiver, TVS/protection, MCU/boot, connector/solder, power, or mechanical/electrical overstress.
- Retest duration and pass/fail result after the `03-17` replacement.

### Exclusions

- Do not conclude ordinary heartbeat timeout if FlowCAN direct connection to the isolated motor also cannot communicate.
- Do not exclude CAN front-end damage from normal motor winding/terminal resistance or a PCB photo without visible burn.
- Do not blame the whole bus harness until the suspect motor is tested disconnected, directly connected, and compared with a known-good motor.
- Do not treat same-batch recurrence as the only cause; the previous-batch 300-hour motor also failed after installation, so environmental overstress remains open.
- Do not replace multiple robot-side CAN devices before isolating whether one failed motor node drags the bus down.
- Do not claim final root cause without raw CAN/FlowCAN logs, chip-level repair evidence, or retest duration.

### Examples

- `component-test-pt-0088`: current revision `324` says S209 `401` vehicle reported a VH baffle-motor disconnection and command-send failure after about 30 minutes. Source claims FlowCAN direct connection also could not communicate or send messages and the entire CAN bus became unavailable. Same-batch and previous-batch replacements reportedly reproduced after about 10 and 2 minutes; the previous-batch unit had run 300 hours before installation. Four original photos show `3.51kΩ` on the source-identified damaged unit and `3.52kΩ` on the comparison unit at unnamed connector pins, plus both populated sides of `SERVO57 V006_B 20251203` without an obvious visible burn. The solution and follow-up sections are empty.

- `component-test-pt-0088`: no raw NXP/robot/motor log, FlowCAN export, candump/pcap, oscilloscope waveform, exact node ID, direct-test setup, motor-versus-throw-motor identity map, motor firmware, harness inspection, component-level failure analysis, or final retest duration is local. The case supports a strong failed-node/common-environment branch but does not prove the failed component or damage mechanism.
