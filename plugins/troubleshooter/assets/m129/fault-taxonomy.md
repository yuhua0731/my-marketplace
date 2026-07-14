# M129 Fault Taxonomy

## Lift Homing And Servo Control

- `omnisort.m129.leisai_lift_homing_controlword_parse_loss`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: No.1 lift module keeps moving downward during homing until physical limit, then reverses upward and can stall halfway.
  - Primary evidence: complete host controlword sequence and SDO responses, vendor-reported drive parsing loss, drive firmware context, and a cross-project swap in which the symptom follows the suspect unit.
  - Primary specialists: `can-bus`, `embedded-software`, `vision-media`, `scheduler-traffic`.
  - Knowledge: `knowledge/leisai-lift-homing-controlword-parse-loss.md`.

## Evidence Status

- Treat screenshot CAN bytes as useful triage evidence, but require raw candump/pcap for exact protocol decoding.
- Treat `Err000 / 没有报警` in Motion Studio as "no persistent alarm visible", not proof that homing control was healthy.
- Distinguish wire-level command acknowledgement from drive state-machine consumption; neither proves homing completion.
- A fault that follows the moved drive/motor unit strongly excludes project scheduling, but does not separate firmware, retained parameters, and drive hardware without a controlled swap matrix.
- Do not diagnose all lift homing failures as Leisai firmware bugs; require command/version/vendor/swap evidence and preserve hardware and parameter alternatives.
