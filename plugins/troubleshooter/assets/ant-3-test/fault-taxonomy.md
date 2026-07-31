# Ant 3 Test Fault Taxonomy

## `omniflow.ant3.drive_wheel_slip_rotation_floor_depression_control_tuning`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `robot-motion`, `vision-media`, `embedded-software`
- Conditional specialists: `can-bus`, `hardware`
- Runtime knowledge: `ant-3-test/knowledge/drive-wheel-slip-rotation-floor-depression-control-tuning.md`
- Pattern: Ant 3.0 rotation lags, overshoots, or deviates while a drive wheel spins with little body response. The mismatch confirms failed traction transfer, not whether surface/tire friction, drive-wheel normal load, command torque/control, drive asymmetry, or pose reference caused it. Segment startup/steady/deceleration/settle, measure wheel/body vectors and contact geometry, and use one-variable matched A/B tests before crediting firmware, parameters, tape, or wheel-height changes.

## `omniflow.ant3.lift_home_sensor_sheetmetal_gap_misalignment`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `hardware`, `robot-motion`, `vision-media`
- Secondary specialists: `embedded-software`, `can-bus`
- Runtime knowledge: `ant-3-test/knowledge/lift-home-sensor-sheetmetal-gap-misalignment.md`
- Pattern: Ant 3.0 lift origin sensors disagree after homing. Correlate physical indicators, raw inputs, MQTT, motion phase, and timestamps; then measure both sensor-target gaps, installation heights, bend geometry, datum, and coupling position. Design to the stable sensing range with tolerance margin rather than maximum working distance. Treat unscaled photos, conflicting side captions, proposed gap ranges, and coupling-slip statements as claims until measured and retested.

## `omniflow.ant3.lift_motor_direction_nxp_firmware`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `embedded-software`, `robot-motion`
- Secondary specialists: `can-bus`, `vision-media`
- Runtime knowledge: `ant-3-test/knowledge/lift-motor-direction-nxp-firmware.md`
- Pattern: Ant 3.0 lift output or shaft direction conflicts with an initialization, homing, lift-up, or lift-down intent. Trace operation semantics -> NXP axis sign/build -> CANopen target and event-time `polarity(0x607E)` -> node/drive/motor identity -> wiring and transmission parity -> shaft direction from a fixed viewing end -> measured lift output. A UI value, drive software version, component label, ambiguous video, or source-reported firmware fix cannot identify the causal layer. Use one-variable matched A/B and repeated restrained motion before closure.

## `omniflow.ant3.allcan4_copper_standoff_insulation_short`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `hardware`, `vision-media`
- Secondary specialists: `can-bus`, `embedded-software`
- Runtime knowledge: `ant-3-test/knowledge/allcan4-copper-standoff-insulation-short.md`
- Pattern: Ant 3.0 ALLCAN-4 sparks, smokes, burns, or resets with the camera
  during `init+move`, lift homing, or lift motor start. Prioritize board
  mounting and insulation inspection when CAN1 24V dips or ALLCAN node `0x10`
  emits boot-up heartbeat `00` while wider CAN traffic remains continuous.
  Copper standoff or metal mounting hardware may press through insulation and
  expose routing. Stop use on any arc, smoke, or char; normal static `25.0V`
  input or later normal operation does not clear the safety risk. Board-only
  replacement can recur, and nylon replacement is not closure until repeated
  loaded motion, insulation/chassis continuity, current, and thermal checks pass.

## `omniflow.ant3.allcan_power_and_dm_camera`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `can-bus`, `embedded-software`, `vision-media`
- Secondary specialist: `robot-motion`
- Runtime knowledge: `ant-3-test/knowledge/allcan-power-and-dm-camera.md`
- Pattern: Ant 3.0 ALLCAN/camera issues split into board/24V power reset and DM no-read/decode timing. Check the ALLCAN 24V rail, board reset, DM scan/decode statistics, and robot speed/path. For `DM code lost`, map the last read and first braking read before blaming the photographed stop-area code; the final code may lie after read recovery. Decode SocketCAN linktype-227 captures before calling them unsupported; continuous operational traffic can exclude broad outage/reboot but not undefined local signals. In aborted scan tables, separate traversed misses from untraversed zero tails. Do not merge boost-output protection into this branch.

## `omniflow.ant3.boost_output_overcurrent_low_soc_slope`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `boost-module`, `can-bus`, `embedded-software`
- Secondary specialists: `robot-motion`, `vision-media`
- Runtime knowledge: `ant-3-test/knowledge/boost-output-overcurrent-low-soc-slope.md`
- Pattern: the source reports five boost-board beeps during a 30 kg / 3 degree climb; audio independently proves only five tonal episodes. Low-SOC load events are followed by CAN restart sequences, but higher instantaneous current samples also occur without immediate restart. Segment by event/SOC; align 0x1FB/0x2FB, motor torque, sync loss, and boot-up. Treat SOC below 70% as a reproduction boundary, not root cause, and require threshold/protection-state evidence plus controlled battery/board/robot swaps.

## `omniflow.ant3.bumper_bracket_fastener_fracture`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `mechanical-structure`, `vision-media`
- Secondary specialists: `robot-motion`, `embedded-software`
- Runtime knowledge: `ant-3-test/knowledge/bumper-bracket-fastener-fracture.md`
- Pattern: Ant 3.0 bumper-bracket screw/bolt fracture or an abnormal recessed/missing fastening point. First preserve and identify the failed object: shank/head, removed fastener, threaded insert/standoff, boss, bracket, or design feature. Then discriminate impact overload, fatigue/vibration, assembly preload/engagement/bottoming, alignment/load-path, material, and design-margin branches. A visible red witness mark is not torque or movement proof without an as-built reference. Keep fracture mode and root cause unknown without the removed remnant, fracture close-ups, joint specification/process records, event history, comparison units, and controlled retest.
