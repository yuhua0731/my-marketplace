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

Knowledge file: `knowledge/mantis-foot-z-homing-right-motor-overtorque-tilt.md`

### First Checks

1. Stop repeated automatic homing and secure/support a tilted platform before controlled checks.
2. Align source local time with NXP/CAN UTC and confirm `HOME_MANTIS_FIRST_CODE -> HomeFirstMove -> FootHomeZ`.
3. Map physical side, node id, polarity, home method, and home input from the same runtime.
4. Compare side completion first. Left completion followed by right timeout is an asymmetric foot-Z homing failure.
5. Check the unresolved side in order: home input/direction, mechanical skew or binding, brake release, transmission, motor/drive wiring, supply/DC bus, then software timer/parameter behavior.
6. Decode pcapng linktype 227 as SocketCAN and compare pre-timeout heartbeat/PDO/SDO/EMCY/error chronology.
7. Do not raise the protective torque limit or replace a motor from post-timeout overtorque/EMCY alone.
8. Release only after repeated same-condition cycles keep the platform level and both sides complete without timeout, overtorque/EMCY, current/voltage fault, or pre-completion CAN error.

### Evidence

- Case body and exact command/timestamp.
- Motor mapping for the robot (`FOOT_MOTOR_LEFT` / `FOOT_MOTOR_RIGHT` ids and homing methods).
- NXP log around `HOME_MANTIS_FIRST_CODE` through timeout/fault.
- Home-input, position, velocity, current/torque, statusword, and brake state for both sides in the same time window.
- SocketCAN heartbeat/PDO/SDO/EMCY/error chronology before and after timeout.
- Physical inspection of right-side guide/rail, brake release, chain/belt/lead-screw, home sensor/input, wiring, and power under homing.
- Same-condition retest after correction.

### Exclusions

- Do not classify as scheduler/traffic if the homing command reaches NXP and homing state transitions start.
- Do not classify as C134 tote/fork handling unless tote/fork evidence is present.
- Do not infer first cause from a later overtorque, EMCY, current/voltage fault, or CAN error.
- Do not treat continuous heartbeat/PDO as proof that home input, drive, brake, or mechanics are healthy.
- Do not use a later torque plot as incident telemetry without timestamp alignment.
- Do not rely on source wording such as "axis 2" without mapping it to local motor ids.

### Examples

- `c800-pt-0002`: left/id3 completes at `07:10:43Z`; right/id4 times out at `07:12:42.857Z`. Overtorque starts after timeout, node-4 EMCY follows at `07:12:46.344Z`, and the sole can1 error follows at `07:12:53.047Z`. Continuous node3/4 heartbeat/PDO excludes total CAN loss. Later ID4/ID3 plots show repeated torque asymmetry but are not incident-synchronized.

- `c800-pt-0002`: the exact first cause remains unresolved because no physical inspection, synchronized pre-timeout drive/home-input telemetry, repair record, or same-condition acceptance result is present.
