# C800 Fault Taxonomy

## Mantis Foot-Z Homing

- `omniflow.c800.mantis_foot_z_homing_right_motor_overtorque_tilt`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: C800 Mantis receives bottom-origin or `对原点` command, then spider/platform tilts after asymmetric climbing/foot-Z homing behavior.
  - Primary evidence: `HOME_MANTIS_FIRST_CODE`, `HomeFirstMove`, `FootHomeZ`, same-run side/node mapping, one-side completion plus other-side timeout, synchronized home-input/drive telemetry, and physical tilt.
  - Primary specialists: `mantis-handling`, `embedded-software`.
  - Secondary specialists: `can-bus`, `robot-motion`, `vision-media`.
  - Knowledge: `knowledge/mantis-foot-z-homing-right-motor-overtorque-tilt.md`.

## Evidence Status

- Treat `NODE402 OVERTORQUE` as a drive symptom until mechanical binding, brake release, home input, wiring, voltage/power, and decoded drive/CAN evidence are checked.
- A tilt image confirms physical outcome but does not identify root cause without log and motor-side evidence.
- Preserve event order: a timeout followed by overtorque, EMCY, or CAN error does not make those later records the initiating cause.
- Decode pcapng linktype 227 as SocketCAN. Continuous heartbeat/PDO excludes complete node/bus loss, not drive stress, missed home input, brake failure, or mechanical binding.
- A later torque plot supports recurrence only; do not treat it as incident telemetry without a matching timestamp window.
