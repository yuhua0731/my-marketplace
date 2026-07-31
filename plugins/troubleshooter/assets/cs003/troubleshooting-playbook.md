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

Knowledge file: `knowledge/lift-entry-mileage-track-switch-deviation.md`

### First Checks

1. Confirm CEnd status `12`, exact robot, exact error text, and component timestamps.
2. Split first fault, recovery, reset/homing, reproduction, and UI capture into separate epochs.
3. For each epoch retain route target, last HT0 endpoint, first HT1 samples, settled offset, marker state, timeout, and alarm transition.
4. Compare the sequence with the active map and running boundary-conversion/arrival-validation logic.
5. Correlate physical marker and PLC/CAN IO over the same window before opening a lift-hardware branch.
6. Decode raw transport only with device/frame semantics and a known-good traversal.
7. Verify a named fix with repeated same-path runs through the previous timeout window.

### Evidence

- Active position-map export and coordinate contract for HT0/HT1 lift entry.
- Dispatcher/state-machine source diff, build ID, and deployment receipt.
- Same-path before/after traces retaining the whole alarm-timeout window.
- Lift marker, alignment, limit, light-curtain, and actuator PLC/CAN IO timeline.
- Known-good decoded transport trace if communication remains a candidate.

### Exclusions

- Do not replace lift hardware from status `12` alone; confirm the robot track/offset first.
- Do not route to generic sensor/light-curtain faults unless same-window IO evidence precedes the coordinate mismatch.
- Do not route to CAN or embedded power faults unless there are same-window motor, CANopen, reboot, or voltage alarms.
- Do not merge the `17:14` transition with the `17:25` post-homing reproduction.
- Do not treat mixed raw response percentages as packet-loss proof; similar values occur in long pre-incident baselines.
- Do not universalize the source's `HT1@0` expectation without the project coordinate specification.
- Do not accept `更新调度stable尝试解决问题` as closure without diff, deployment, and retest.

### Examples

- `cs003-pt-0094`: first epoch shows `HT0@488.4 -> HT1@-6.19 -> HT1@30.63`, with delayed CEnd status `12`; a second post-homing epoch reproduces the same error at the endpoint. This confirms the boundary-state symptom, not the exact defect or fix.
