# Component Test Fault Taxonomy

## `component_test.baffle_light_curtain_bracket_clearance_wear`

- Product line: `unknown_or_new`
- Corpus: `component-test`
- Primary specialists: `mechanical-structure`, `vision-media`
- Conditional specialists: `hardware`, `embedded-software`
- Runtime knowledge: `component-test/knowledge/baffle-light-curtain-bracket-clearance-wear.md`
- Pattern: wear powder or witness marks appear where a lifting baffle passes an adjacent light-curtain bracket. Preserve the as-found interface, identify the true contact pair, measure worst-case full-travel dynamic clearance against an approved drawing/tolerance, and separately validate light-curtain alignment and safety behavior after adjustment. An unscaled view cannot measure the gap, and a reported `>1mm` field action is not a universal specification or durable-closure proof.

## `omnisort.component_test.throw_motor_batch_parameter_abnormal`

- Product line: `omnisort`
- Corpus: `component-test`
- Primary specialists: `vision-media`, `mechanical-structure`, `hardware`, `embedded-software`
- Conditional specialist: `can-bus` only after mapped drive/CAN evidence exists
- Runtime knowledge: `component-test/knowledge/throw-motor-batch-parameter-abnormal.md`
- Pattern: one record combines lift, Mini, and baffle throw-motor reports labeled `短路`, `堵转`, and no-load abnormal noise, while a supplier reportedly flags abnormal configuration. Build a per-unit ledger, decode each alarm, preserve pre-change profiles, isolate electrical/mechanical/application branches, and apply a common-cause gate; neither a batch nor parameter root cause is established without shared identity/profile evidence and unit-specific retests.

## `omniflow.component_test.baffle_throw_motor_shared_7_5a_fuse_overload`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialist: `hardware`
- Conditional specialists: `mechanical-structure` for jam/drag/stall evidence, `embedded-software` for command chronology, `can-bus` for aligned bus evidence, and `vision-media` for original physical evidence
- Runtime knowledge: `component-test/knowledge/baffle-throw-motor-shared-fuse-overload.md`
- Pattern: a CS002 medium baffle robot reportedly stops with a blown `7.5A` fuse; the source attributes it to throwing and later-added baffle motors sharing one fused branch and proposes separate `7.5A` fuses. Treat shared-load/protection coordination as the leading source claim, not a confirmed cause: identify the fuse and topology, compare branch/common current-time behavior with the exact fuse curve, isolate transient/stall/short/driver/fuse-selection branches, and prove every shared upstream path plus the installed remedy before closure.

## `component_test.allcan_led_flash_tool_jlink_verify_failures`

- Product line: `unknown_or_new`
- Corpus: `component-test`
- Primary specialists: `embedded-software`, `hardware`
- Secondary specialist: `vision-media`; add `can-bus` only for post-flash runtime CAN evidence.
- Runtime knowledge: `component-test/knowledge/allcan-led-flash-tool-jlink-verify-failures.md`
- Pattern: keep pre-connect J-Link DLL errors separate from post-program verification. For verify failures, map the reported address to the image and memory target: case `component-test-pt-0078` repeats `0x90020000`, offset `0x20000` in the UI-mapped external-QSPI region at `0x90000000`. Same-address recurrence prioritizes layout/erase/loader issues; moving or setup-sensitive addresses prioritize power/SWD/QSPI/fixture integrity. Runtime LED behavior proves execution, not bit-exact flash/QSPI success.

## `component_test.allcan_led_esp_flash_tool_crash`

- Product line: `unknown_or_new`
- Corpus: `component-test`
- Primary specialists: `embedded-software`, `vision-media`
- Secondary specialist: `hardware`
- Runtime knowledge: `component-test/knowledge/allcan-led-esp-flash-tool-crash.md`
- Pattern: ALLCAN-LED ESP/WLED GUI exits during chip detection and its PyInstaller parent may report `-1073740940` / `0xC0000374` (`STATUS_HEAP_CORRUPTION`). Treat process integrity as a separate stage from ESP serial flashing: preserve the exit code, capture WER/full dump and faulting stack, then run a same-board GUI/CLI matrix for esptool version, baud, packaging, command and reset behavior. Direct write/hash/reset success deprioritizes blanket target/image/port failure but does not prove the GUI fixed or the firmware operational; do not blame a visible DLL or CAN without evidence.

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
- Primary specialists: `embedded-software`, `hardware`
- Secondary specialists: `mantis-handling`; add `can-bus` for bus-specific command/communication evidence and `vision-media` for original setup/scope media.
- Runtime knowledge: `component-test/knowledge/allcan-dm-flash-power-cycle-reset.md`
- Pattern: G楼/C144 Mantis 3.0 ALLCAN-DM SD-card update reportedly becomes abnormal when the power-baseboard secondary event restarts DM. First isolate the exact update stage and correlate rail/current/reset/boot reason with baseboard state. External 24V requires baseboard-feed isolation and no-backfeed checks; controlled commands require acknowledged state and a stable settle window. After interruption, cleanly recover, rewrite, verify/read back, cold boot, and retest. Firmware/card and CAN remain evidence-conditional; the source has no waveform, log, successful workaround proof, or final fix.

## `omniflow.component_test.motor_drive_emergency_stop`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `hardware`, `mantis-handling`, `embedded-software`, `can-bus`, `vision-media`
- Runtime knowledge: `component-test/knowledge/motor-drive-emergency-stop.md`
- Pattern: motor/drive does not stop or hold correctly after emergency stop, or descending load is reported to generate regenerative/DC-bus overvoltage. Correlate calibrated motion and clearance, measurement chain, E-stop/STO/enable/quick-stop, brake command/coil/engagement, DC-link waveform, protection-device rating/wiring/thermal behavior, drive parameters, NXP node402 and SocketCAN evidence, then repeat the original loaded condition. Do not call a lower reported peak safe while alarms remain, and do not equate application timeout with bus-wide loss.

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
- Pattern: after baffle robot unload failure and recovery, the next Move raises the gate again and receiving fails. Trace physical/drive completion, `BeltGateFSM::Up`, event 20, durable completion-flag write, parent state and next-command decision separately. Source case 0117 attributes the defect to pause before gate-up completion and movement-state-only flag ownership, but its log has no readable pause/flag trace; treat that cause and the source-proposed actuator-owned completion fix as source-supported until code/runtime proof exists.
- Evidence boundary: failure video identifies D002/M111/`ROBOT_UNLOAD_ERROR`; follow-up video is a separate D004 run. Attached HEX shares commit/build strings with the log but conflicts on displayed version. Neither one follow-up clip nor `已验证修复` proves same-device repeated regression or deployment identity.

## `omniflow.component_test.lift_motor_enable_fail_encoder_c90`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `hardware`, `embedded-software`, `vision-media`
- Secondary specialist: `can-bus` when a drive or fieldbus trace exists
- Runtime knowledge: `component-test/knowledge/lift-motor-enable-fail-encoder-c90.md`
- Pattern: dual-motor lift reports `D端提升机电机2使能失败` while the servo drive displays `Er.C90`. Start at the encoder connector and moving harness, then signal integrity/grounding, cable identity, parameters, and endpoint hardware. Power-cycle recovery does not exclude an intermittent open or confirm EMI; closure requires preserved as-found evidence and repeated lift-motion verification.

## `omniflow.component_test.baffle_motor_can_communication_loss`

- Product line: `omniflow`
- Corpus: `component-test`
- Primary specialists: `can-bus`, `embedded-software`, `vision-media`
- Secondary specialist: `mantis-handling`
- Runtime knowledge: `component-test/knowledge/baffle-motor-can-communication-loss.md`
- Pattern: baffle robot or actuator reports CAN communication abnormality, stale motor telemetry, `CAN_MOTOR_ERROR`, baffle-up send error, or recovery/reset failure. Continuing host logs and ESP heartbeats with frozen motor values isolate a motor telemetry/node branch rather than a complete logger or Wi-Fi stall. Keep separate site incidents separate; a send wrapper error does not prove physical CAN loss, and a static resistance such as `112.4Ω` is uninterpretable without endpoints, power state, topology, and expected termination.
