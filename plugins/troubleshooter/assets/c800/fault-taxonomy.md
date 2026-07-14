# C800 Fault Taxonomy

## Mantis Foot-Z Homing

- `omniflow.c800.mantis_foot_z_homing_right_motor_overtorque_tilt`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: C800 Mantis receives bottom-origin or `对原点` command, then spider/platform tilts after asymmetric climbing/foot-Z homing behavior.
  - Primary evidence: `HOME_MANTIS_FIRST_CODE`, `HomeFirstMove`, `FootHomeZ`, motor mapping (`FOOT_MOTOR_LEFT id:3`, `FOOT_MOTOR_RIGHT id:4`), right-side homing timeout, ID:4 high torque, repeated `NODE402 OVERTORQUE`, and tilted-platform image.
  - Primary specialists: `mantis-handling`, `embedded-software`.
  - Secondary specialists: `can-bus`, `robot-motion`, `vision-media`.
  - Knowledge: `knowledge/mantis-foot-z-homing-right-motor-overtorque-tilt.md`.

## Evidence Status

- Treat `NODE402 OVERTORQUE` as a drive symptom until mechanical binding, brake release, home input, wiring, voltage/power, and decoded drive/CAN evidence are checked.
- A tilt image confirms physical outcome but does not identify root cause without log and motor-side evidence.
- If pcap files exist but cannot be decoded, keep CAN evidence as a named gap.
