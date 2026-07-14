# C800 Mantis Foot-Z Homing Right Motor Overtorque Tilt

## Symptoms

- C800 Mantis receives a bottom-origin or `对原点` command, reaches or appears to reach the bottom origin, then stops.
- A climbing/foot motor later moves or remains unresolved asymmetrically, causing the spider/platform to tilt.
- Source or motor analysis shows right climbing motor torque far higher than left climbing motor torque.
- NXP log may show `HOME_MANTIS_FIRST_CODE`, `FootHomeZ`, `Homing Timeout on motor: FOOT_MOTOR_RIGHT`, repeated `NODE402 OVERTORQUE`, and `FaultReaction -> Fault`.

## Fault Tree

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

## Diagnostic Rules

- Search NXP logs with: `HOME_MANTIS_FIRST_CODE`, `HomeFirstMove`, `FootHomeZ`, `FOOT_MOTOR_RIGHT`, `FOOT_MOTOR_LEFT`, `Homing Timeout`, `NODE402 OVERTORQUE`, `FaultReaction`, `current abnormal`, `voltage abnormal`.
- A tilt photo is outcome evidence; pair it with NXP homing state and motor torque evidence before deciding cause.
- If only one side exits homing and restores torque while the other side times out, check side-specific mechanical/electrical conditions before changing global homing parameters.
- If pcap files are available but local tools cannot decode the bus protocol, record CAN decode as a gap instead of claiming CAN root cause.

## Evidence Needed

- Case body and exact command/timestamp.
- Motor mapping for the robot (`FOOT_MOTOR_LEFT` / `FOOT_MOTOR_RIGHT` ids and homing methods).
- NXP log around `HOME_MANTIS_FIRST_CODE` through timeout/fault.
- Motor torque plots or decoded drive telemetry for both sides in the same time window.
- CAN/drive pcap decode when available.
- Physical inspection of right-side guide/rail, brake release, chain/belt/lead-screw, home sensor/input, wiring, and power under homing.
- Same-condition retest after correction.

## Logs And Files To Inspect

- `cases/accepted/c800/0002-XY1pwXN30iRwqxkyN6zcSTYnnAb-2026-05-28-C800库-螳螂对原点出现蜘蛛倾斜的情况.md`
- `assets/c800-pt-0002/001-image-837d4197875b.jpg`
- `assets/c800-pt-0002/002-image-9f68eb7e0255.jpg`
- `assets/c800-pt-0002/003-image-6af7129f5602.jpg`
- `assets/c800-pt-0002/004-source-ZqDfb9q87o0cZjxZHYUcwqqSnbd.pcap`
- `assets/c800-pt-0002/005-source-HEAAbeFXfoIxzBx5XIucXf8Ynth.log`
- `assets/c800-pt-0002/006-source-XAUbbwdTIofr0qxy8hhc1NZ1nre.log`
- `assets/c800-pt-0002/007-source-VscPbHTleowYPFxCUJFcL4cinQe.pcap`
- Search terms: `HOME_MANTIS_FIRST_CODE`, `HomeFirstMove`, `FootHomeZ`, `FOOT_MOTOR_RIGHT`, `FOOT_MOTOR_LEFT`, `Homing Timeout on motor: FOOT_MOTOR_RIGHT`, `NODE402 OVERTORQUE`, `current abnormal`, `voltage abnormal`, `set_torque_limit 3.80`, `set_homing_method 17`, `set_homing_method 18`.

## Likely Causes

- Right-side climbing/foot-Z mechanical load is abnormally high during homing: rail/guide binding, skew, chain/belt/lead-screw resistance, or brake not fully released.
- Right-side home input or homing method behavior prevents the motor from completing while the left side has already completed.
- Right-side drive, motor wiring, or power condition produces `current abnormal` / `voltage abnormal` and overtorque during the protected homing window.
- Global homing parameters are less likely as first cause when left and right sides diverge; side-specific inspection has higher value.

## Exclusion Checks

- Do not classify as scheduler/traffic if the homing command reaches NXP and homing state transitions start.
- Do not classify as C134 tote/fork handling unless tote/fork evidence is present.
- Do not replace the motor from `OVERTORQUE` alone; inspect mechanical binding, brake, home input, wiring, and voltage first.
- Do not rely on source wording such as "axis 2" without mapping it to local motor ids.

## Confirmed Examples

- `c800-pt-0002`: source reports C800 Mantis bottom-origin command followed by spider tilt. Local image confirms tilted platform near bottom/origin. ID:4 motor screenshot shows torque near `204.7%`; ID:3 screenshot shows around `-62.9%`. NXP log maps left motor to id 3 and right motor to id 4; during `HOME_MANTIS_FIRST_CODE`, both sides enter `FootHomeZ` with torque limit `3.80`, motor 3 terminates at `07:10:43Z`, while `07:12:42Z` reports `Homing Timeout on motor: FOOT_MOTOR_RIGHT`, repeated `NODE402 OVERTORQUE`, and transition to `Fault`.

## Unresolved Examples

- `c800-pt-0002`: the exact first cause of the right-side homing timeout is unresolved because no final repair record, same-condition retest, decoded CAN frame review, or physical inspection notes are available.

## Evidence Gaps

- `c800-pt-0002`: local `tcpdump` opens the pcapng files but prints frames as `UNSUPPORTED`; no decoded CANopen/drive frames were reviewed.
- `c800-pt-0002`: source says "axis 2" moved upward, while local log names `FOOT_MOTOR_RIGHT id:4`; axis naming needs project mapping confirmation.
- `c800-pt-0002`: no final repair action or same-condition retest is present.

## Specialist Routing

- `mantis-handling`: right-side climbing/foot-Z mechanism, brake, guide/rail, home input, physical skew.
- `embedded-software`: NXP homing state machine, torque-limit window, timeout and fault reaction.
- `can-bus`: CANopen/drive frames and fault history when pcap can be decoded.
- `robot-motion`: origin/homing motion semantics and asymmetric Z movement.
- `vision-media`: tilted-platform photo and motor-analysis screenshots.
