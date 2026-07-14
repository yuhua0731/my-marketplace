# Cs003 Troubleshooting Playbook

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

## CS003 Lift-entry Mileage Track-switch Deviation

Knowledge file: `docs/cs003/knowledge/lift-entry-mileage-track-switch-deviation.md`

### First Checks

1. Confirm this is CEnd lift status `12` with destination-mileage deviation.
   - UI screenshot and all-log both report `I39B67S 到达目的时里程异常偏差，停止运行!`.
2. Inspect the robot trace around the lift-entry timestamp.
   - `17:14:11.116`: `HT0@488.4`.
   - `17:14:11.166`: `HT1@-6.19`.
   - `17:14:12.072`: `HT1@30.63`.
   - `17:15:03`: `HT1@30.52` with CEnd status `12`.
3. Correlate with dispatch target and site.
   - The target was `HT0@147.1`, grid `CS003-WALL-A-1-3-2`, after leaving `CS003-SITE-1`.
   - The position map has `horizontalTrackLength: 488.4`, site `HT0@339.8`, and vertical track length `418.8`.
4. Prioritize map/boundary conversion and scheduler path interpretation.
   - A track switch at the horizontal endpoint with negative/non-zero lift offset is stronger evidence than a generic lift hardware fault.
5. Verify fix by retesting the same path and proving the lift-entry coordinate stays near `HT1@0` and CEnd status remains normal.

### Evidence

- Raw position-map export or diff for CS003 before/after the stable dispatcher update.
- Dispatcher source diff or release note proving the lift-entry coordinate conversion change.
- Post-fix retest trace for `I39B67S` or the same path showing `HT0@488.4 -> HT1@0` and no CEnd status 12.
- Lift PLC/CAN IO timeline at `17:14:11` to `17:15:04` to exclude secondary sensor or actuator effects.
- Any calibration record for lift marker, track boundary, and site `CS003-SITE-1`.

### Exclusions

- Do not replace lift hardware from status `12` alone; confirm the robot track/offset first.
- Do not route to generic sensor/light-curtain faults unless same-window IO evidence precedes the coordinate mismatch.
- Do not route to CAN or embedded power faults unless there are same-window motor, CANopen, reboot, or voltage alarms.
- Do not treat the later `17:25:31` `HT0` display as the root timestamp without checking the `17:14:11` trace.
- Do not rely on the UI screenshot alone; pair it with raw shuttle/debug log lines.

### Examples

- `cs003-pt-0094`: CS003 self-test mode, robot `I39B67S`, CEnd lift status `12`. The raw trace shows `HT0@488.4` at `17:14:11.116`, then `HT1@-6.19` at `17:14:11.166`, then `HT1@30.63` at `17:14:12.072`; UI/debug state later shows `HT1@30.518750000000011` with `CEnd.status:"12"` and the destination-mileage deviation error.

- `cs003-pt-0094`: missing stable dispatcher diff, position-map diff, post-fix retest, and lift PLC/CAN IO timeline.
