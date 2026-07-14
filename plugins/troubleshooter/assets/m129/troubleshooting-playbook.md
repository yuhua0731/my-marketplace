# M129 Troubleshooting Playbook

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

## Leisai Lift Homing Controlword Parse Loss

Knowledge file: `docs/m129/knowledge/leisai-lift-homing-controlword-parse-loss.md`

### First Checks

1. Separate command generation from command application.
   - Verify the host emits the complete controlword sequence and that CANopen SDO/PDO traffic is present.
   - Successful SDO write responses prove wire-level acceptance into the object dictionary, not that the drive's internal state machine consumed every transition.
2. Decode drive state only with an explicit mapping.
   - Preserve CAN IDs, bytes, timestamps, and source labels.
   - If the source identifies a standard CiA402 statusword, inspect `operation enabled`, `fault`, `target reached`, `homing attained`, and `homing error`; keep the decode provisional until EDS/DBC/PDO mapping confirms it.
3. Use a cross-swap matrix to localize the fault.
   - Record project, drive/motor serial, firmware checksum/build, retained parameter set, cables, and mechanical load for every swap.
   - If the symptom follows the moved unit to a known-good project, prioritize drive firmware, retained parameters, and unit hardware over host scheduling or project wiring.
4. Compare firmware and parameters independently.
   - A displayed version difference is a clue, not enough to separate firmware from parameter drift.
   - Compare full parameter exports, homing method, speeds, acceleration, torque threshold, retry limit, origin/limit polarity, firmware build, and checksum.
5. Correlate the physical sequence with state transitions.
   - Capture downward travel, hard-stop contact, torque threshold crossing, reverse, origin input transition, retry counter, statusword, and final stop.
   - Repeated torque snapshots without the transition window do not establish what triggered reverse or stall.
6. Verify closure.
   - After firmware correction or unit replacement, run repeated cold- and warm-start homing with synchronized CAN, embedded log, sensor, position, speed, and torque evidence.
   - Require no physical-limit impact, no mid-travel stall, homing-attained state, stable origin, and no hidden alarm.

### Evidence

- Raw candump/pcap with EDS/DBC/PDO map and bus error counters.
- Exact host controlword writes, SDO responses, drive statusword, and homing bits in one synchronized timeline.
- Drive/motor serials, exact swapped-component inventory, firmware checksum/build, and complete parameter exports.
- Origin/limit inputs, position demand/actual, speed, current/torque, retry state, and physical video.
- Vendor defect report or firmware diff plus repeated post-fix homing results.

### Exclusions

- Do not classify successful SDO acknowledgements as successful command application or successful homing.
- Do not blame the host for a missing command when the exact command and write response are visible in the relevant cycle.
- Do not classify all `回原点失败` cases as this fault; require the hard-stop/reverse/stall pattern plus command, version, vendor, or swap evidence.
- Do not interpret `Err000 / 没有报警` as a healthy homing state machine.
- Do not decode `0x18F/0x28F/0x48F` into engineering signals without EDS/DBC/PDO mapping.
- Do not conclude firmware alone from a swap test unless retained parameters and swapped hardware are controlled.
- Do not claim closure without exact fixed build identity and repeated post-fix homing evidence.

### Examples

- `m129-pt-0055`: M129 No.1 lift intermittently hit the physical limit, reversed, and stopped mid-travel.
  - The source reports about one reproduction in ten M129 homing attempts.
  - The visible host sequence sends `0B -> 00 -> 80 -> 00 -> 06 -> 07 -> 0F -> 1F`; SDO writes receive successful responses.
  - The source labels `28F` bytes `37 07` as statusword `0x0737`; provisional CiA402 interpretation has no fault and no homing-attained bit.
  - Motion Studio shows `iSV2-CAN8075` firmware `1.06`; M123 is source-reported as `1.04` and did not reproduce in 50 attempts.
  - Installing the M129 unit on M123 reportedly reproduced the same issue, strongly localizing the problem to the moved unit/firmware/parameters.
  - Leisai personnel reported controlword parsing loss; the source proposes a vendor firmware fix or an M123-equivalent software version.

- `m129-pt-0055`: no raw capture, PDO map, full parameter comparison, exact swapped-component inventory, vendor defect artifact, fixed firmware build, or post-fix retest is available.
- `m129-pt-0055`: two visible cycles write homing method `0x17` and `0x1B`; the reason and expected behavior are undocumented.
