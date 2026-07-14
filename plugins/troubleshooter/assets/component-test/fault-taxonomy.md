# Component Test Fault Taxonomy

## `component_test.baffle_light_curtain_bracket_clearance_wear`

- Product line: `unknown_or_new`
- Corpus: `component-test`
- Primary specialists: `vision-media`, `hardware`
- Secondary specialist: `embedded-software`
- Runtime knowledge: `component-test/knowledge/baffle-light-curtain-bracket-clearance-wear.md`
- Pattern: large baffle robot lifting/lowering motion rubs against a Keyence light-curtain bracket because the bracket installation position leaves insufficient clearance. Powder and rub marks are mechanical evidence; adjust bracket position to leave more than `1mm` gap and verify full-travel clearance plus sensor alignment.

## `omnisort.component_test.throw_motor_batch_parameter_abnormal`

- Product line: `omnisort`
- Corpus: `component-test`
- Primary specialists: `vision-media`, `embedded-software`, `hardware`
- Secondary specialist: `can-bus`
- Runtime knowledge: `component-test/knowledge/throw-motor-batch-parameter-abnormal.md`
- Pattern: multiple Flowser/Xinliu throw motors across lift, Mini, and baffle contexts report `短路`, `堵转`, and no-load abnormal noise, while supplier flags abnormal motor configuration parameters. Treat as a batch/configuration/mechanical-handling investigation; require parameter export/diff, electrical measurements, shaft/pulley inspection, and vendor teardown before declaring root cause.

## `omniflow.component_test.baffle_throw_motor_shared_7_5a_fuse_overload`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `hardware`, `embedded-software`
- Secondary specialists: `can-bus`, `vision-media`
- Runtime knowledge: `component-test/knowledge/baffle-throw-motor-shared-fuse-overload.md`
- Pattern: CS002 medium baffle robot stops because a `7.5A` fuse blows after the throwing motor and newly added baffle motor share the same fused branch. Treat as branch-load/fuse-sizing and power-distribution design first; verify combined current, inrush/stall margin, wiring capacity, and independent fuse branches before diagnosing CAN or motor parameter faults.

## `component_test.allcan_led_flash_tool_jlink_verify_failures`

- Product line: `unknown_or_new`
- Corpus: `component-test`
- Primary specialists: `embedded-software`, `vision-media`
- Secondary specialists: `can-bus`, `hardware`
- Runtime knowledge: `component-test/knowledge/allcan-led-flash-tool-jlink-verify-failures.md`
- Pattern: ALLCAN-LED flashing failures split into two branches: pre-connect J-Link runtime/DLL errors such as `Expected to be given a valid DLL`, and post-program verify failures such as `Error while verifying programmed data`. Treat verify failure as distinct from total programming failure when the device appears to boot after power cycle; compare passing/failing boards, fixture contact, power/SWD integrity, and raw J-Link verify logs.

## `component_test.allcan_led_esp_flash_tool_crash`

- Product line: `unknown_or_new`
- Corpus: `component-test`
- Primary specialists: `embedded-software`, `vision-media`
- Secondary specialist: `hardware`
- Runtime knowledge: `component-test/knowledge/allcan-led-esp-flash-tool-crash.md`
- Pattern: ALLCAN-LED ESP/WLED flash tool exits or crashes while GUI is configured for `Wled-esp8266` / `ESP8266`. Separate GUI wrapper failure from actual ESP flashing by running the visible `esptool.exe` command directly; if `Hash of data verified` appears, inspect packaged runtime, subprocess handling, port/baud arguments, and crash logs before blaming target hardware or CAN.

## `omniflow.component_test.allcan_dm_dirty_floor_code_loss`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `robot-motion`, `vision-media`, `embedded-software`
- Secondary specialist: `can-bus`
- Runtime knowledge: `component-test/knowledge/allcan-dm-dirty-floor-code-loss.md`
- Pattern: Ant 3.0 / ALLCAN-DM reports `DM code lost`; NXP barcode chronology and scan statistics isolate a route/code row or no-read segment. A centered stop pose does not exclude an upstream read gap. Decode SocketCAN linktype-227 captures before calling them unsupported; continuous traffic and operational heartbeats may exclude broad CAN outage/reboot but not undefined local signals. For aborted commands, distinguish unread coordinates from untraversed CSV zero-tail rows before blaming individual floor codes; require physical inspection and A/B retest before confirming dirty code or camera hardware.

## `omniflow.component_test.allcan_dm_flash_power_cycle_reset`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `embedded-software`, `can-bus`
- Secondary specialists: `mantis-handling`, `vision-media`
- Runtime knowledge: `component-test/knowledge/allcan-dm-flash-power-cycle-reset.md`
- Pattern: Mantis 3.0 / C144 ALLCAN-DM SD-card update is interrupted because whole-machine power-on causes the power baseboard to perform a secondary power-on and restart DM. Stabilize DM power with independent 24V or controlled baseboard power commands before blaming firmware image, SD card, or CAN.

## `omniflow.component_test.motor_drive_emergency_stop`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `can-bus`, `embedded-software`, `mantis-handling`, `vision-media`
- Runtime knowledge: `component-test/knowledge/motor-drive-emergency-stop.md`
- Pattern: motor/drive does not stop or hold correctly after emergency stop, or descending load generates back-EMF/DC-bus overvoltage. Correlate physical motion, drive parameters, NXP node402 behavior, SocketCAN SYNC/heartbeat, per-node SDO request/response, mapped EMCY/status transitions, and loaded retest evidence; do not equate application timeout with bus-wide loss.

## `component_test.allcan_s_can_transceiver_failure`

- Product line: `unknown_or_new`
- Corpus: `component-test`
- Primary specialists: `can-bus`, `embedded-software`, `vision-media`
- Runtime knowledge: `component-test/knowledge/allcan-s-can-transceiver-failure.md`
- Pattern: ALLCAN-S board powers normally and CAN transceiver supply is present, but CANAble/node scan cannot find the node; replacing CAN transceiver `U4` restores expected node IDs and operationally confirms the failed functional element. Keep upstream ESD/surge/wiring/ground/protection mechanism and the exact `V07` change scope unknown without separate evidence.

## `component_test.vh_flowser_motor_can_heartbeat_loss`

- Product line: `unknown_or_new`
- Corpus: `component-test`
- Primary specialists: `can-bus`, `hardware`, `embedded-software`, `vision-media`
- Runtime knowledge: `component-test/knowledge/vh-flowser-motor-can-heartbeat-loss.md`
- Pattern: VH / Flowser baffle motor loses heartbeat after short runtime; FlowCAN direct connection also cannot communicate or send messages, and the suspect motor can make the whole CAN bus unavailable. Similar failures across same- and previous-batch replacements, including a previously 300-hour unit failing after installation, prioritize common robot-side stress or a shared design weakness over a batch-only theory. Normal unnamed-pin static resistance and PCB photos without visible burn do not exclude CAN transceiver, TVS/protection, MCU/boot, connector/solder, or power/ground overstress.

## `omniflow.component_test.baffle_robot_lift_anti_pinch_low_voltage`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `vision-media`, `can-bus`, `embedded-software`
- Secondary specialists: `robot-motion`, `scheduler-traffic`
- Runtime knowledge: `component-test/knowledge/baffle-robot-lift-anti-pinch-low-voltage.md`
- Pattern: baffle robot or shuttle converges with a lift; lift reports anti-pinch vehicle protection while the robot reports `SHUTTLE CAN ERROR 12577` and the source maps it to `0x3121`. Treat vendor semantics, cable, and motherboard explanations as unverified until the exact alarm table and synchronized motion/interlock/voltage evidence establish direction of causality.

## `omniflow.component_test.baffle_drop_wheel_jam_encoder_short`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `vision-media`, `embedded-software`, `can-bus`
- Secondary specialists: `robot-motion`, `hardware`
- Runtime knowledge: `component-test/knowledge/baffle-drop-wheel-jam-encoder-short.md`
- Pattern: the source attributes an abnormal stop to a fallen baffle jamming a wheel, while reviewed evidence shows encoder abnormality before main-motor disable and CAN-emergency/short alarms. Prioritize mechanical/encoder inspection, but preserve the missing physical media, anonymous-log mapping, raw-CAN semantics, repair record, and loaded-retest gaps; post-startup motor normal proves reinitialization only.

## `component_test.baffle_raise_pause_completion_flag_recovery`

- Product line: `unknown_or_new`
- Corpus: `component-test`
- Primary specialists: `embedded-software`, `vision-media`
- Secondary specialists: `scheduler-traffic`, `can-bus`
- Runtime knowledge: `component-test/knowledge/baffle-raise-pause-completion-flag-recovery.md`
- Pattern: after baffle robot throw failure and recovery, loading fails because the baffle is raised again. If pause happens before baffle-up completes and the completion flag is only set in movement state, pause/recovery misses the completion event; set completion when the baffle-up state completes and regression-test pause during actuator motion.

## `omniflow.component_test.lift_motor_enable_fail_encoder_c90`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `embedded-software`, `vision-media`
- Secondary specialists: `can-bus`, `hardware`
- Runtime knowledge: `component-test/knowledge/lift-motor-enable-fail-encoder-c90.md`
- Pattern: dual-motor lift reports `D端提升机电机2使能失败` while the servo drive displays `Er.C90`. Treat it as encoder communication/intermittent connector/EMI branch first; power-cycle recovery argues against confirmed permanent wire break but does not close the case without connector, cable, grounding, parameter, and retest evidence.

## `omniflow.component_test.baffle_motor_can_communication_loss`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `can-bus`, `embedded-software`, `vision-media`
- Secondary specialist: `mantis-handling`
- Runtime knowledge: `component-test/knowledge/baffle-motor-can-communication-loss.md`
- Pattern: baffle robot or actuator reports CAN communication abnormality, stale motor telemetry, `CAN_MOTOR_ERROR`, baffle-up send error, or recovery/reset failure. Continuing host logs and ESP heartbeats with frozen motor values isolate a motor telemetry/node branch rather than a complete logger or Wi-Fi stall. Keep separate site incidents separate; a send wrapper error does not prove physical CAN loss, and a static resistance such as `112.4Ω` is uninterpretable without endpoints, power state, topology, and expected termination.
