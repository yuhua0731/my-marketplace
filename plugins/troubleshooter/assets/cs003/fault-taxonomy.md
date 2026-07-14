# CS003 Fault Taxonomy

CS003 belongs to OmniFlow / 慧仓穿云箭. Classify by the observed failure chain:
lift-entry coordinate conversion, scheduler path/mission state, robot-motion
trace, lift hardware/IO, or unrelated site/conveyor effects.

## Lift Entry And Position Map

- `omniflow.cs003.lift_entry_mileage_track_switch_deviation`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: CS003 CEnd lift status `12` with `I39B67S 到达目的时里程异常偏差，停止运行!`.
  - Primary evidence: robot trace switches from `HT0@488.4` to `HT1@-6.19`, then remains around `HT1@30.52/30.63`; source expects lift-internal coordinate near `HT1@0`; UI/debug state shows `CEnd.status:"12"`.
  - Primary specialists: `scheduler-traffic`, `robot-motion`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/lift-entry-mileage-track-switch-deviation.md`.

## Evidence Status

- For lift status `12`, pair UI alarm with shuttle trace and position map before replacing hardware.
- For boundary issues, record `horizontalTrackLength`, `verticalTrackLength`, site position, target grid, and the exact track/offset transition.
- For CS003 self-test mode, separate site/conveyor load warnings from the later lift-entry coordinate fault unless the same timestamp proves causality.

