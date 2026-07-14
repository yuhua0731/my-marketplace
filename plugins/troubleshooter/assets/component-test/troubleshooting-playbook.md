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

1. Start with power/reset stability during the update window.
   - `component-test-pt-0056`: source says whole-Mantis power-on triggers secondary power-on from the power baseboard.
   - DM restarts during that event.
   - If the SD-card update has already started, the restart can interrupt the update state.
2. Verify whether the update was done under isolated DM power.
   - Workaround A: use an external 24V power supply to power DM independently.
   - Workaround B: send power-on / power-off commands to the power baseboard to control DM power timing.
3. Treat as field-update process risk.
   - Source says both solutions are cumbersome and temporarily cannot completely solve the problem.
   - A release-ready fix should reduce the field sequence to a reliable, documented, low-step procedure.
4. Keep runtime ALLCAN-DM branches separate.
   - This case is about update-time reset/power sequencing.
   - It does not contain `DM code lost`, scan-rate, floor-code, or navigation failure evidence.

### Evidence

- DM power rail and reset timing during whole-Mantis power-on and the baseboard secondary power-on.
- DM boot/update log or SD-card update progress/failure code.
- Power-baseboard command log showing power-on/power-off timing.
- Exact firmware/update package version and SD-card update steps.
- Confirmation that external 24V or controlled baseboard command sequence lets the same update complete.
- Final validated field procedure or design change; current source says it is not fully solved.

### Exclusions

- Do not blame firmware image, SD-card contents, or update tool first until DM power/reset stability is proven.
- Do not route to ALLCAN-DM dirty floor-code/no-read diagnostics without runtime navigation evidence.
- Do not route to ALLCAN-LED/J-Link flashing diagnostics; this is an ALLCAN-DM SD-card update and power sequencing issue.
- Do not diagnose CAN bus communication failure without CAN logs, heartbeat/SDO errors, or bus captures around the update.
- Do not claim full resolution while the only known methods remain external 24V supply or manual baseboard power commands.

### Examples

- `component-test-pt-0056`: G楼螳螂3.0 and C144 螳螂3.0 need SD-card insertion when updating ALLCAN-DM. After whole-Mantis power-on, the power baseboard performs secondary power-on, DM restarts, and update/flashing becomes abnormal. Current workarounds are external 24V independent DM power or explicit power-baseboard up/down commands to control DM power timing.

- `component-test-pt-0056`: missing power/reset waveform, DM update log, power-baseboard command log, firmware package version, post-workaround success evidence, and final simplified field procedure.

## ALLCAN-LED ESP Flash Tool Crash

Knowledge file: `docs/component-test/knowledge/allcan-led-esp-flash-tool-crash.md`

### First Checks

1. First split: GUI/tool crash versus actual ESP flashing failure.
   - `component-test-pt-0011`: source says the flash tool directly exits and cannot flash ALLCAN-LED `esp` firmware.
   - Video frames show `嵌入式烧录助手` with `Wled-esp8266`, `COM13`, `921600`, address `0x00000000`, device name `ESP8266`, and selected `wled.bin`.
   - Later representative frame no longer shows the GUI and shows the app folder containing `flash_tool.exe`.
2. If direct `esptool.exe` succeeds, prioritize wrapper/runtime.
   - Video background PowerShell shows `esptool.exe --chip esp8266 --port COM13 --baud 460800 write_flash -z 0x0 .\wled.bin`.
   - Visible output includes `Connected to ESP8266 on COM13`, `Hash of data verified`, and `Hard resetting via RTS pin...`.
   - This points away from target hardware as the first branch and toward GUI subprocess handling, argument construction, packaged runtime, or exception handling.
3. Check parameter mismatch.
   - GUI shows baud `921600`, while the visible CLI command uses `--baud 460800`.
   - Confirm which baud the GUI actually passes to `esptool.exe`.
4. Keep J-Link/STM failures separate.
   - ESP8266/WLED flashing uses serial bootloader + `esptool.exe`.
   - J-Link/STM ALLCAN-LED flashing uses SWD/J-Link and has different DLL/verify failure branches.

### Evidence

- Flash-tool stdout/stderr, crash traceback, Windows Event Viewer entry, or dump file.
- Exact GUI action sequence and click-to-crash timestamp.
- Flash tool version, package contents, Python/PyInstaller or GUI framework runtime details.
- Actual command line launched by the GUI, including port, baud, address, and firmware path.
- Direct `esptool.exe` run result from the same machine/board/COM port.
- Target board photo, boot-mode wiring, USB-UART adapter, power source, and post-flash firmware behavior.

### Exclusions

- Do not classify as board/ESP failure if direct `esptool.exe` writes and verifies data on the same port.
- Do not classify as CAN failure; ESP flashing is serial bootloader work.
- Do not reuse J-Link DLL/verify rules unless the failing path is STM/J-Link/SWD.
- Do not accept GUI disappearance alone as root cause; require crash logs for final fix.
- Do not declare success without post-flash firmware behavior, even if esptool reports verified data.

### Examples

- `component-test-pt-0011`: source reports ALLCAN-LED ESP firmware flash tool exits directly. Video frames show the GUI configured for `Wled-esp8266`, `COM13`, `921600`, address `0x00000000`, `ESP8266`, and `wled.bin`; background PowerShell shows direct `esptool.exe` flashing on `COM13` with `--baud 460800`, `Hash of data verified`, and `Hard resetting via RTS pin...`.

- `component-test-pt-0011`: missing crash log, exact GUI-launched command, post-flash target verification, board/adapter photo, and tool version/source.

## ALLCAN-LED Flash Tool J-Link And Verify Failures

Knowledge file: `docs/component-test/knowledge/allcan-led-flash-tool-jlink-verify-failures.md`

### First Checks

- Branch A: host/J-Link runtime environment failure before programming.
  - Source says flashing P2575-A3 LED STM firmware through J-Link reported `Failed to connect to JLink: Expected to be given a valid DLL`.
  - Local screenshot shows flash tool device type `ALLCAN-led`, device names `STM32L431RC` and `M32L4xx_QSPI`, and file/address rows `bootloader.bin` at `0x08000000`, `zephyr.signed.bin` at `0x0800A000`, and `config.bin` at `0x90000000`.
  - The same screenshot background shows PyInstaller loader debug lines and `JLink_x64.dll already exists`, so inspect packaged DLL loading/path first.
- Branch B: programmed data verify failure after write.
  - Source says J02A20MN repeatedly reported `Error while verifying programmed data`.
  - Source says after power-cycling the robot, LED color changes indicated the STM program had actually been burned successfully.
  - Source later says repeated flashing of J02A20MN still reported verify failure.
- Likely hardware/noise branch for verify failure.
  - Source analysis says multiple ALLCAN-LED boards were tested: some flashed successfully, some always reported failure.
  - Source conclusion: actually burned successfully, but content verification failed; current judgment is board-level interference.
- Blocked branch: exact electrical interference and verify-read path.
  - No raw J-Link log, SWD waveform, power rail capture, board revision, or full verify dump is present.

### Evidence

- Raw flash-tool log including J-Link DLL path, J-Link serial, J-Link software version, flash package path, and command line.
- Raw J-Link/JLinkExe log for connect, erase, program, reset, and verify phases.
- Board ID, hardware revision, power source, cable length, connector orientation, and grounding setup for both passing and failing boards.
- Verify-read address range and first mismatch address/data.
- Power rail and reset/SWD signal capture during verify phase.
- Post-flash functional proof: LED behavior, reported firmware version, or successful application boot after power cycle.
- Missing original screenshot for the first DLL error branch if deeper UI details are needed.

### Exclusions

- Do not treat `Expected to be given a valid DLL` as board hardware failure; it occurs before a valid J-Link connection/program sequence.
- Do not treat verify failure as total programming failure if post-power-cycle LED behavior or version check proves the firmware booted.
- Do not declare success only from LED color; require firmware version or application behavior when available.
- Do not blame only the PC/J-Link if some boards consistently fail verify while others succeed under the same host and tool.
- Do not replace boards without checking SWD connection, power stability, ground, fixture contact, cable length, board revision, and verify mismatch address range.

### Examples

- `component-test-pt-0078`: P2575-A3/ALLCAN-LED flashing reported `Failed to connect to JLink: Expected to be given a valid DLL`; changing computer, running flash tool as administrator, changing J-Link hardware, uninstalling J-Link software, restarting software, and repeated flashing did not resolve initially. Later another computer successfully flashed J02A11MN LED. J02A20MN repeatedly reported `Error while verifying programmed data`; after robot power cycle, LED color change suggested STM firmware had actually been flashed. Source analysis says some ALLCAN-LED boards flash successfully while others keep reporting failure, likely because board interference causes verify failure.

- `component-test-pt-0078`: raw J-Link logs, verify mismatch address/data, board revision comparison, power/SWD captures, missing first screenshot asset, and final hardware fix are not present.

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

## Baffle Light-Curtain Bracket Clearance Wear

Knowledge file: `docs/component-test/knowledge/baffle-light-curtain-bracket-clearance-wear.md`

### First Checks

1. Confirm physical wear.
   - Inspect video or photos for powder/debris, rub marks, and bracket/baffle contact path.
   - Treat powder along the bracket edge as mechanical contact evidence until excluded.
2. Identify the interfering pair.
   - Moving part: lifting baffle / baffle edge.
   - Static part: Keyence light-curtain bracket or nearby sensor mounting structure.
3. Measure clearance across full travel.
   - Required source fix: leave `>1mm` between light-curtain bracket and lifting baffle.
   - Check not only the stop position, but the whole lift/lower path, including flex and tolerance stack-up.
4. Reposition and verify.
   - Move the bracket to restore clearance.
   - Run repeated cycles and inspect for new powder or fresh scratches.
   - Recheck light-curtain alignment/safety function after bracket movement.
5. Preserve installation standard.
   - Record before/after clearance, bracket position, fastener condition, and sensor alignment so the same installation error is not repeated.

### Evidence

- Before/after clearance photos or feeler-gauge measurement showing `>1mm`.
- Bracket drawing or installation standard for the Keyence light curtain.
- Video covering a full lift/lower cycle after bracket adjustment.
- Photos of rub marks, powder location, bracket edge, baffle edge, and fasteners.
- Confirmation that light-curtain signal/alignment still works after relocation.
- Cycle count after repair with no new powder.

### Exclusions

- Do not diagnose Keyence light-curtain electronics without signal faults or alignment errors.
- Do not diagnose baffle motor/drive fault without current, encoder, command, or drive alarm evidence.
- Do not diagnose CAN communication loss without logs showing CAN/heartbeat/telemetry errors.
- Do not claim closure without post-adjustment motion test and no-new-powder inspection.

### Examples

- `component-test-pt-0089`: `92S` large baffle robot showed wear/powder around the baffle and Keyence light-curtain bracket. Source conclusion was insufficient bracket clearance; the fix was to reposition the bracket and leave more than `1mm` gap from the lifting baffle.

- `component-test-pt-0089`: no before/after clearance measurement, installation drawing, post-adjustment video, or long-cycle recurrence proof is local.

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

## Baffle Raise Pause Completion Flag Recovery Failure

Knowledge file: `docs/component-test/knowledge/baffle-raise-pause-completion-flag-recovery.md`

### First Checks

1. Reconstruct the handling sequence before blaming hardware.
   - Look for loading/throw failure, force-unload/recovery, move, baffle-up, pause, resume, and next loading attempt.
   - In `component-test-pt-0117`, the case body reports throw failure followed by recovery, then loading failure because the baffle was raised.
2. Check whether baffle-up is coupled to movement-state completion.
   - If `BeltGateFSM::Up` or equivalent baffle-up transition completes after movement has already been interrupted or paused, verify where the completion flag is set.
   - Completion must be set when the baffle-up state completes, not only while the parent movement state is active.
3. Treat pause/resume as an interleaving branch.
   - Pause during actuator motion can suppress state-specific completion handling if the event is only consumed in the original movement state.
   - Recovery code must either consume late actuator-complete events in pause/recovery states or persist actuator completion independently of the movement state.
4. Separate state-machine defect from communication or mechanical faults.
   - If the baffle motor reports completed `UP`, CAN/motor command path is not the primary suspect.
   - If the next loading fails only because the baffle is raised, inspect state flags and recovery sequencing before motor replacement.
5. Validate with both failure and post-fix evidence.
   - The source resolution is to set completion status when baffle raise state completes.
   - Follow-up says the fix was verified.

### Evidence

- Case body analysis and exact reported timestamp.
- NXP or controller log covering loading fault, recovery/force-unload, next move, baffle-up, and next loading attempt.
- Failure video and post-fix video or representative frames showing baffle position and status light.
- Source diff or firmware trace proving where the baffle-up completion flag is written.
- Pause/resume reproduction where pause is pressed while baffle-up is still moving.
- Raw CAN/candump only if actuator command or feedback timing remains suspect after state-machine review.

### Exclusions

- Do not diagnose baffle motor CAN communication loss solely from repeated `0x6064` SDO errors unless CAN heartbeat/SDO/PDO timing proves the motor failed to execute or report baffle-up.
- Do not diagnose mechanical jam if logs show baffle-up completion and the failure is an incorrect next-state/retry decision.
- Do not blame scheduler/task assignment until embedded handling state and baffle completion flags are proven correct.
- Do not claim fix validation from a single still frame; require source follow-up, log sequence, or repeat test.

### Examples

- `component-test-pt-0117`: source text says throw failure recovery left the baffle raised and caused loading failure. Source analysis identifies pause before baffle-up completion and completion flag being set only in movement state. Source resolution is to set completion when baffle-up state completes. Local NXP log shows loading fault, recovery/force-unload, next loading/move, `BeltGateFSM::Up`, and `Gate status set to: UP` in the inspected window. Follow-up says the fix was verified.

- `component-test-pt-0117`: source diff/commit is absent; pause command is not decoded as readable log text; video was inspected through representative QuickLook frames because local `ffmpeg`/`ffprobe` are unavailable; repeated `0x6064` SDO upload errors remain uncorrelated background evidence.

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

1. Treat shared fuse overload as the first branch.
   - Earlier fuse-modification test installed a `7.5A` fuse on the throwing-motor supply.
   - Later addition of the baffle motor reused that same fused branch.
   - Simultaneous motor operation can exceed the fuse rating and blow the fuse.
2. Check design/change-control.
   - Adding a second motor to a fused branch requires recalculating total steady current, inrush current, stall current, and safety margin.
   - If the branch was not recalculated, the fuse blow is a power-distribution design defect.
3. Check real overcurrent contributors.
   - Confirm whether either motor stalls, starts at the same time, has high inrush, or has wiring/harness short risk.
   - Source favors load overload, but lack of measurements keeps short/stall as secondary branches.
4. Keep software/CAN downstream.
   - CAN/controller logs may record the stop after power loss.
   - Do not route abnormal stop to CAN first when teardown found a blown fuse and wiring topology explains it.

### Evidence

- Photo of blown fuse, fuse holder, wiring harness, and before/after branch split.
- Wiring schematic showing throwing motor and baffle motor supply path before and after modification.
- Current measurements for each motor: idle, motion, simultaneous operation, startup/inrush, and blocked/stall conditions.
- Fuse type/time-current curve, derating environment, wire gauge, connector rating, PCB trace capacity, and driver current limit.
- Shutdown timestamp, voltage-drop/current logs, driver alarms, and CAN/controller logs around the stop.
- Post-modification endurance test proving independent `7.5A` fuses do not blow during simultaneous operation or fault isolation tests.

### Exclusions

- Do not diagnose CAN communication fault from abnormal stop alone when the physical evidence is a blown fuse.
- Do not diagnose motor-parameter/batch failure unless motor short, stall, no-load abnormal noise, parameter mismatch, or vendor teardown evidence appears.
- Do not fix by increasing fuse rating until wire, connector, PCB trace, motor driver, and safety margin are verified.
- Do not treat a single replaced fuse as repair; verify branch split, load margin, and recurrence testing.
- Do not assume all CS002 baffle robots have the same issue unless wiring topology matches this test configuration.

### Examples

- `component-test-pt-0042`: CS002 `71S/45S` medium baffle robot stopped abnormally; teardown found a blown `7.5A` fuse. Source analysis says throwing motor and newly added baffle motor shared the same fuse, and simultaneous operation exceeded fuse capacity. Source resolution split power branches and added independent `7.5A` fuses for the two motors.

- `component-test-pt-0042`: missing fuse/wiring photos, current measurements, fuse derating calculation, wiring schematic, logs around shutdown, and post-change endurance retest.

## Lift Motor Enable Failure With Encoder Er.C90

Knowledge file: `docs/component-test/knowledge/lift-motor-enable-fail-encoder-c90.md`

### First Checks

1. Confirm the drive-local alarm.
   - UI `使能失败` is a symptom at the control layer.
   - `Er.C90` on the servo drive maps the failure to encoder communication/disconnected-line branch.
2. Check encoder wiring and connector first.
   - Reseat the encoder cable connector.
   - Measure each encoder signal wire with a multimeter.
   - Move the lift/cable harness while measuring to catch intermittent contact.
3. Check cable model, length, and routing.
   - Confirm the encoder cable model is correct and not too long for the drive/motor pair.
   - Inspect bend radius, strain relief, connector latch, and whether lift motion pulls the cable.
4. Check EMI and grounding.
   - Verify drive grounding and shield termination.
   - Separate encoder cable from motor power cable where possible.
   - Add ferrite ring or grounding mitigation only after preserving the original wiring evidence.
5. Check motor/drive parameters and hardware last.
   - Confirm motor group parameters match the actual motor/encoder.
   - If wiring, cable, grounding, and parameters are excluded, suspect servo drive or encoder hardware.

### Evidence

- UI alarm screenshot with exact time and motor/side label.
- Drive-panel photo showing `Er.C90`.
- Servo manual or vendor fault table mapping `Er.C90`.
- Encoder cable continuity test, including dynamic movement during lift operation.
- Connector close-up before and after reseating.
- Cable model, cable length, routing, shield/grounding, and ferrite-ring state.
- Servo/drive logs or CAN/fieldbus trace around the failure time.
- Retest after reseating or EMI mitigation.

### Exclusions

- Do not route to generic C134/Mantis reboot/power just because reboot recovery appears in the source text.
- Do not diagnose a software enable-state fault before checking `Er.C90` encoder communication evidence.
- Do not call physical wire break confirmed without continuity or inspection proof.
- Do not replace the servo drive until connector, cable, grounding/shielding, cable length/model, and motor parameters are checked.
- Do not close a one-time recovered fault without repeated lift-motion retest.

### Examples

- `component-test-pt-0132`: CS002 dual-motor lift test library reported `D端提升机电机2使能失败` at `2026-05-14 04:48:28`. The drive panel displayed `Er.C90`; the manual image maps `Er.C90` to encoder communication fault/disconnected line. Source says the fault occurred once and recovered after power cycle, preliminarily excluding a permanent encoder signal-line break. The suspected branches were encoder cable connector looseness during lift operation or encoder cable interference; action was to reseat the encoder cable connector, and if it recurs, add a ferrite ring to the motor power line.

- `component-test-pt-0132`: no raw drive/CAN logs, no continuity test, no connector close-up, no cable model/length, no grounding/shielding measurement, and no repeated retest record are local.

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
   - pt-0079 does not prove a calibrated WECON overvoltage alarm or DC-bus peak. Do not import the pt-0077 cause solely because both cases involve descending E-stop.

### Evidence

- Synchronized video showing physical trigger and vertical-axis motion in one view.
- Repeated loaded post-change tests at the original speed/acceleration, with fall distance and lower-limit clearance.
- Raw drive export with signal definitions, parameter export, firmware version, statusword, torque/current, speed, and DC-link voltage.
- CAN pcap/candump around the trigger, including `0x6040` request/response, heartbeat, EMCY, and PDO/status transitions.
- NXP event window plus SDO client transaction/callback traces and expected statusword condition.
- Node-4 wiring/connector/termination checks under motion and a controlled node/drive swap if permitted.
- For regenerative cases, protection-module rating, wiring, clamp/dissipation data, alarm threshold, and repeated waveform captures.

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

### Examples

- `component-test-pt-0077`: source-reported regenerative overvoltage during 30KG descending E-stop, about 4cm slide, and `90V` versus `82V` comparison with a protection module. Final loaded closure remains absent.
- `component-test-pt-0079`: current Feishu revision 673 and all 27 visible evidence items were reviewed. Baseline drive settings and speed plot confirm unsafe behavior; four NXP/CAN pairs reproduce the same node-specific shutdown sequence.
- `component-test-pt-0079`: all four CAN captures show continuous bus operation, immediate SDO download responses from FOOT nodes 1-3, no matching shutdown response from FOOT_RIGHT node 4, and ARM-node 5/6 EMCY `0x3121`.

- `component-test-pt-0077`: exact drive thresholds, protection-module sizing, raw waveforms, and repeated loaded post-fix result remain missing.
- `component-test-pt-0079`: cause of node-4 SDO no-response and the application timeouts despite node 1-3 SDO responses remains unresolved.
- `component-test-pt-0079`: no synchronized trigger/motion video, official parameter semantics for the exact firmware, or repeated 30KG post-change safety result exists.

## Throw Motor Batch Parameter Abnormality And Damage

Knowledge file: `docs/component-test/knowledge/throw-motor-batch-parameter-abnormal.md`

### First Checks

1. Treat as a batch/configuration/mechanical-handling investigation first.
   - Multiple motors across lift, Mini, and baffle contexts point beyond a single robot runtime state.
   - Preserve motor labels, serial/batch IDs, driver versions, and parameter exports before replacement.
2. Split the symptom branches.
   - `短路`: phase short, insulation failure, driver overcurrent, wiring/connector fault, or wrong current/drive parameters.
   - `堵转`: mechanical jam, pulley/bearing/shaft damage, wrong acceleration/current limit, or load path resistance.
   - `无负载异响`: bearing/rotor rub, shaft/pulley damage, bad commutation/drive parameter, or internal mechanical defect.
3. Inspect the mechanical evidence.
   - Photo labels identify one `sort挡板机器人抛物电机，堵转`, one `迷你机器人抛物电机，堵转`, and one `提升模组抛物电机运行异常（短路）`.
   - Left motor has a long exposed shaft and no pulley installed; center/right motors have synchronous pulleys installed.
   - The source note about abnormal rotor shaft protrusion makes pulley removal/press-fit/bearing damage a required branch.
4. Inspect the parameter branch.
   - Supplier comment about abnormal configuration parameters is high-value but not final proof.
   - Require exact parameter names, old/new values, target motor model, driver firmware, and controller profile mapping.
5. Inspect the electrical branch.
   - For short-circuit alarms, measure phase resistance, insulation, cable/connector continuity, and current waveform.
   - Correlate with drive statusword/error code and alarm timestamp if logs are available.
6. Verify after correction.
   - After parameter correction or replacement, run no-load sound/current, loaded throw, repeated cycle, and stall/short alarm checks.

### Evidence

- Vendor teardown/return report for all three motors.
- Motor serial number, batch/lot, model, firmware/driver version, and controller parameter export.
- Exact abnormal parameters and corrected values.
- Drive/controller logs around short-circuit, stall, and no-load noise.
- Phase resistance, insulation, winding/connector continuity, current waveform, and no-load current.
- Pulley removal/installation history, shaft protrusion measurement, bearing/preload inspection, and photos before/after pulley removal.
- Post-correction or post-replacement retest evidence.

### Exclusions

- Do not route to emergency-stop overvoltage without E-stop, descending load, DC-bus voltage, or regenerative braking evidence.
- Do not route to CAN heartbeat loss without heartbeat timeout, stale telemetry, or failed direct CAN communication.
- Do not route to baffle drop / wheel jam without physical jam, encoder abnormality, collision, or dropped baffle evidence.
- Do not close from vendor return request alone; final closure needs vendor report, corrected parameters, or retest evidence.

### Examples

- `component-test-pt-0041`: three suspect throw motors are photographed and labeled: baffle robot throw motor stall, Mini robot throw motor stall, and lift-module throw motor short-circuit. Source text also reports no-load abnormal noise and supplier-identified abnormal configuration parameters.

- `component-test-pt-0041`: exact parameter names/values, drive logs, measurements, vendor teardown, and retest evidence are missing.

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
