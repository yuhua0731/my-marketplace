# Ant 3 Test Fault Taxonomy

## `omniflow.ant3.drive_wheel_slip_rotation_floor_depression_control_tuning`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `robot-motion`, `vision-media`, `embedded-software`
- Secondary specialist: `can-bus`
- Runtime knowledge: `ant-3-test/knowledge/drive-wheel-slip-rotation-floor-depression-control-tuning.md`
- Pattern: Ant 3.0 rotation deviates with drive/walking-wheel slip. Split rotation lag from overshoot: negative `heading` error and "旋转不到位" point to mild slip plus rotation-control tuning; "旋转过头" after startup/deceleration slip points to floor depression, low traction, drive-wheel contact/load, and inertia. Inspect floor flatness, anti-slip tape, drive-wheel height/contact, and before/after motion-error metrics before blaming localization, CAN, or firmware.

## `omniflow.ant3.lift_home_sensor_sheetmetal_gap_misalignment`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `robot-motion`, `vision-media`, `embedded-software`
- Runtime knowledge: `ant-3-test/knowledge/lift-home-sensor-sheetmetal-gap-misalignment.md`
- Pattern: Ant 3.0 lift origin sensors disagree after homing, for example `inductiveSensorFront: true` and `inductiveSensorRear: false`. Prioritize physical sensor-target gap, sheet-metal bend tolerance, and dual-side installation datum. A `2.5mm` design gap equals the sensor maximum working distance but exceeds the stable `0~2.1mm` range, so small machining or assembly errors can cause missed trigger or collision.

## `omniflow.ant3.lift_motor_direction_nxp_firmware`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `embedded-software`, `robot-motion`
- Secondary specialists: `can-bus`, `vision-media`
- Runtime knowledge: `ant-3-test/knowledge/lift-motor-direction-nxp-firmware.md`
- Pattern: Ant 3.0 lift motor runs opposite after initialization even though servo config shows `polarity(0x607E)=reversed`. Compare Bate/previous-version and 3.0.0 lift-up direction semantics, then inspect NXP firmware axis sign/direction mapping before rewiring hardware or repeatedly changing servo parameters.

## `omniflow.ant3.allcan4_copper_standoff_insulation_short`

- Product line: `omniflow`
- Corpus: `ant-3-test`
- Primary specialists: `vision-media`, `can-bus`, `embedded-software`
- Runtime knowledge: `ant-3-test/knowledge/allcan4-copper-standoff-insulation-short.md`
- Pattern: Ant 3.0 ALLCAN-4 sparks, smokes, burns, or resets with the camera
  during `init+move`, lift homing, or lift motor start. Prioritize board
  mounting and insulation inspection when CAN1 24V dips or ALLCAN node `0x10`
  emits boot-up heartbeat `00` while wider CAN traffic remains continuous.
  Copper standoff or metal mounting hardware may press through insulation and
  expose routing. Normal static `25.0V` input or later normal operation does
  not clear the safety risk; replacement action alone does not prove closure.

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
- Primary specialists: `vision-media`, `robot-motion`, `embedded-software`
- Runtime knowledge: `ant-3-test/knowledge/bumper-bracket-fastener-fracture.md`
- Pattern: Ant 3.0 bumper bracket fixed screw/fastener fracture or missing/broken bracket fastening point. Prioritize physical structure inspection: confirm whether the failed object is screw shank, insert/standoff, bracket boss, or loosened/missing fastener; then check witness-paint movement, torque/process record, thread engagement, bumper impact/collision history, bracket deformation, and same-batch fleet risk. Do not route to CAN/ALLCAN/power unless logs show aligned electrical symptoms.
