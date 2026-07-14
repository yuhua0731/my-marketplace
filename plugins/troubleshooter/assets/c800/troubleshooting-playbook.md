# C800 Troubleshooting Playbook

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

## C800 Mantis Foot-Z Homing Right Motor Overtorque Tilt

Knowledge file: `docs/c800/knowledge/mantis-foot-z-homing-right-motor-overtorque-tilt.md`

### First Checks

1. Confirm this is a foot-Z homing asymmetry, not a generic scheduler stop.
   - Check that the command reaches NXP as `HOME_MANTIS_FIRST_CODE`.
   - Check `HomeFirstMove` and `FootHomeZ` transitions.
2. Map the motors from the same log.
   - In `c800-pt-0002`, `FOOT_MOTOR_LEFT` is id 3 with homing method 18.
   - `FOOT_MOTOR_RIGHT` is id 4 with homing method 17.
3. Compare completion and torque by side.
   - If motor 3 completes and restores torque while motor 4 later times out, treat the tilt as asymmetric homing failure.
   - If ID:4 torque is near 200% while ID:3 is around -40% to -60%, prioritize right-side load, binding, brake, home input, drive wiring, and power checks.
4. Separate symptom from cause.
   - `NODE402 OVERTORQUE` confirms drive stress; it does not alone prove the motor is bad.
   - `current abnormal` and `voltage abnormal` keep power/wiring/drive branches open.
5. Verify after intervention.
   - Repeat the same `HOME_MANTIS_FIRST_CODE` flow.
   - Both sides must complete homing without tilt, timeout, overtorque, or fault reaction.

### Evidence

- Case body and exact command/timestamp.
- Motor mapping for the robot (`FOOT_MOTOR_LEFT` / `FOOT_MOTOR_RIGHT` ids and homing methods).
- NXP log around `HOME_MANTIS_FIRST_CODE` through timeout/fault.
- Motor torque plots or decoded drive telemetry for both sides in the same time window.
- CAN/drive pcap decode when available.
- Physical inspection of right-side guide/rail, brake release, chain/belt/lead-screw, home sensor/input, wiring, and power under homing.
- Same-condition retest after correction.

### Exclusions

- Do not classify as scheduler/traffic if the homing command reaches NXP and homing state transitions start.
- Do not classify as C134 tote/fork handling unless tote/fork evidence is present.
- Do not replace the motor from `OVERTORQUE` alone; inspect mechanical binding, brake, home input, wiring, and voltage first.
- Do not rely on source wording such as "axis 2" without mapping it to local motor ids.

### Examples

- `c800-pt-0002`: source reports C800 Mantis bottom-origin command followed by spider tilt. Local image confirms tilted platform near bottom/origin. ID:4 motor screenshot shows torque near `204.7%`; ID:3 screenshot shows around `-62.9%`. NXP log maps left motor to id 3 and right motor to id 4; during `HOME_MANTIS_FIRST_CODE`, both sides enter `FootHomeZ` with torque limit `3.80`, motor 3 terminates at `07:10:43Z`, while `07:12:42Z` reports `Homing Timeout on motor: FOOT_MOTOR_RIGHT`, repeated `NODE402 OVERTORQUE`, and transition to `Fault`.

- `c800-pt-0002`: the exact first cause of the right-side homing timeout is unresolved because no final repair record, same-condition retest, decoded CAN frame review, or physical inspection notes are available.
