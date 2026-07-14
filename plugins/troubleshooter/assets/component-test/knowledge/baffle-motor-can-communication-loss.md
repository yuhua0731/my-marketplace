# Baffle Motor CAN Communication Loss And Recovery Failure

source_set: `component-test-pt-0086`, `component-test-pt-0087`
case_count: 2 baffle robot CAN communication cases with log screenshots, one raw text log, and CAN-bus resistance photo
status: runtime routing rules for baffle robot / baffle motor CAN communication loss, failed baffle-up command, and recovery failure

## Symptoms

- Baffle robot stops abnormally with CAN communication exception during operation.
- Main walking motor temperature and voltage telemetry stop or become stale.
- Baffle-up command fails with a flow/baffle motor error.
- Recovery is attempted but fails or enters a repeated recovery state.
- Example `component-test-pt-0086`: CS002 `I39B67S` shows stale main-motor telemetry and `CAN_MOTOR_ERROR` while host logging and ESP heartbeats continue. A separate S209 `401S` event shows a baffle-turn send error followed by wait and recovery/retry states. The source groups both as motor communication abnormality and recommends checking wiring, but the screenshots do not prove a common physical root cause.
- Example `component-test-pt-0087`: CS002 `67S` baffle robot had main-motor CAN communication abnormal stop; main motor telemetry froze at `main motor temp: 76732, voltage: 26689`; automatic reset activity failed; a meter displayed `112.4Ω`, but the measurement endpoints, power state, topology, and expected resistance are unknown.

## Fault Tree

1. Separate main walking motor CAN loss from baffle actuator CAN loss.
   - CS002 branch: source says walking motor temperature and voltage data stopped reporting and communication disconnected.
   - S209 branch: baffle motor communication abnormal caused baffle-up command failure.
2. Anchor on the last valid telemetry before the fault.
   - pt-0086 screenshots show telemetry changing from `76101/26733` to `75930/26932`, then freezing at `75764/27088` from `2026-04-12T22:19:35.637Z` through at least `22:19:39.640Z`; `CAN_MOTOR_ERROR` occurs at `22:19:38.355Z`.
   - Other state lines and ESP heartbeats continue. Treat this as stale motor telemetry, not a complete logger, MQTT, or Wi-Fi stop in the visible window.
   - The pt-0086 local-time screenshot (`2026-04-13T06:19:xx+0800`) and UTC screenshot (`2026-04-12T22:19:xx+0000`) are the same event; normalize timezones before counting events.
   - Raw-log evidence in `component-test-pt-0087` shows changing telemetry through `2026-04-14T21:06:08.356+0800`, then `main motor temp: 76732, voltage: 26689` from `21:06:09.359` onward. That pair appears `10,375` times through `23:59:59.737`, while `20,053` ESP heartbeats and other host lines continue.
   - `CAN_MOTOR_ERROR` follows the first stale sample by about `2.254s`. Anchor onset on the last changing and first stale samples; the later application error is a detector outcome, not necessarily the physical-fault start.
   - Treat repeated identical telemetry before the error as possible stale data; require raw logs to prove whether the motor was still reporting live values.
3. Inspect command/state transition around the actuator failure.
   - S209 screenshot shows `BAFFLE_RUN_UP_START` at `13:40:34.340+0800`, then `set_flow_motor_baffle_turn error` at `13:40:34.567+0800`, followed by target setup and `BAFFLE_RUN_WAIT_OK`.
   - Recovery screenshot shows `BAFFLE_RUN_RECOVERY`, `retry_baffle_send`, and repeated `lifter sensor block: 181551` around `13:40:36.439..36.783+0800`.
   - These prove send-error and recovery-state entry, not physical CAN disconnection, the sensor value's meaning, or terminal recovery failure.
4. Check wiring and connector branches before firmware changes.
   - Source conclusion explicitly says both issues are motor communication abnormal and motor wiring should be checked.
   - Treat wiring as a high-value branch, not the diagnosed root cause. Inspect motor power/CAN connector seating, cable strain, shielding, termination, node connector, and intermittent harness movement with measurements and before/after evidence.
   - If a meter displays `112.4Ω`, do not label it normal or abnormal until the measured endpoints, bus power state, expected topology, and termination design are known. A conventional two-terminator CAN segment often measures near `60Ω`, but the actual design governs; either result still requires intermittent connector, node-power, and raw-CAN checks.
5. Use raw logs/CAN frames to decide cause direction.
   - If CAN heartbeat/SDO/PDO stops before command failure, prioritize physical bus or node power.
   - If CAN remains healthy but command returns actuator error, inspect baffle state machine, sensor block, and actuator calibration.
   - If only screenshots exist, keep cause as likely communication/wiring, not confirmed CAN physical-layer failure.

## Evidence Needed

- Raw robot/NXP/shuttle MQTT logs around the fault, not only screenshot snippets.
- CAN candump/pcap around the stop, with heartbeat, PDO/SDO, node ID, and error frames.
- Exact robot IDs, library/project, firmware version, motor node ID, and actuator node ID.
- Photos or inspection notes for motor CAN cable, power cable, connector, terminal resistor, and harness strain points.
- Recovery logs showing whether `BAFFLE_RUN_RECOVERY` succeeds, retries, or fails permanently.
- Producer/source dictionary for `lifter sensor block: 181551` and the shown motor/state values.
- Retest evidence after cable reseating/replacement or controller/motor swap.
- Bus resistance measurement point and power-off state when measuring resistance.

## Logs And Files To Inspect

- Search terms: `CAN_MOTOR_ERROR`, `CAN通讯异常`, `通讯断开`, `main motor temp`, `voltage`, `BAFFLE_RUN_UP_START`, `set_flow_motor_baffle_turn error`, `BAFFLE_RUN_RECOVERY`, `retry_baffle_send`, `lifter sensor block`, `baffle_send_target_position`, `flow_motor_baffle_stop_pos`.
- CS002 / `67S` logs around `2026-04-13T06:19:35+0800` to `2026-04-13T06:19:39+0800`.
- CS002 / `67S` logs around `2026-04-14T21:06:09+0800` to `2026-04-14T21:06:13+0800`, then later lines proving whether telemetry stays frozen.
- S209 / `401S` logs around `2026-04-12T13:40:34+0800` to `2026-04-12T13:40:37+0800`.
- Raw CAN frames if available, especially heartbeat loss, bus-off, SDO timeout, PDO stop, and node reset markers.
- Search terms: `belt_servo_reset_error`, `servo_reset_error`, `statusword:5688`, `statusword:4664`, `76732, voltage: 26689`, `112.4`.

## Likely Causes

These are investigation branches, not confirmed or probability-ranked causes.

- Loose, intermittent, or damaged motor CAN wiring/connector.
- Motor node power or ground interruption causing telemetry stop and CAN error.
- Baffle actuator CAN communication loss during baffle-up command.
- Recovery loop blocked by stale sensor state such as repeated `lifter sensor block`.
- Servo reset failure after CAN motor error, shown by `belt_servo_reset_error` and repeated `servo_reset_error`.
- Less likely without raw evidence: firmware state-machine bug or command sequencing issue after communication recovers.

## Exclusion Checks

- Do not treat screenshots alone as proof of physical CAN-layer failure; require raw CAN/log evidence for confirmation.
- Do not describe pt-0086 as a complete logger/MQTT/Wi-Fi stall: ESP heartbeats and unrelated log lines continue while motor values are stale.
- Do not count the pt-0086 UTC and `+0800` screenshots as separate events.
- Do not merge CS002 walking-motor communication loss and S209 baffle-up failure into one identical root cause unless wiring or node evidence links them.
- Do not interpret `set_flow_motor_baffle_turn error` alone as proof of physical CAN disconnection, or recovery-state entry as proof of terminal recovery failure.
- Do not diagnose scheduler/traffic unless commands are valid and motor/CAN telemetry remains healthy.
- Do not replace the baffle motor before checking cable, connector, termination, node power, and recovery logs.
- If telemetry values continue changing normally after the reported failure, inspect state-machine or actuator command errors before CAN wiring.
- If CAN-bus resistance is near the expected value, do not exclude intermittent connector, node power, or single-node communication loss.
- Do not decode statuswords `5688` or `4664` without the exact vendor and firmware dictionary.
- Application logs are not raw CAN traces; retain node-level evidence gaps even when the application chronology is complete.

## Confirmed Examples

- `component-test-pt-0086`: current revision 158 and all four images were reviewed. CS002 telemetry values freeze at `75764/27088` before and after `CAN_MOTOR_ERROR`, while ESP heartbeat and host logging continue. S209 records `BAFFLE_RUN_UP_START`, `set_flow_motor_baffle_turn error`, target/wait state, then `BAFFLE_RUN_RECOVERY`, retry, and repeated sensor-block lines. The source recommends checking wiring; no raw CAN, wiring result, repair, or retest confirms it.
- `component-test-pt-0087`: current revision 63 and all three images plus the complete `17,830,898`-byte text log were reviewed. Telemetry changes normally through `21:06:08.356+0800`, freezes at `76732/26689` from `21:06:09.359`, and remains identical `10,375` times through `23:59:59.737`. `CAN_MOTOR_ERROR` occurs at `21:06:11.613`, followed by statuswords `5688`/`4664`, `belt_servo_reset_error`, and repeated `servo_reset_error`; ESP heartbeats and halt/state logging continue. The resistance image proves a `112.4Ω` display but not its normality because measurement context is absent.

## Unresolved Examples

- `component-test-pt-0086`: raw text logs, CAN frames, node maps, sensor-value semantics, wiring/power measurements, final recovery result, repair, and retest evidence are missing. The case supports a motor telemetry/CAN/node branch plus a separate baffle command/recovery branch, but not a common electrical root cause.
- `component-test-pt-0087`: raw CAN frames, node map, statusword dictionary, measurement topology/endpoints/power state, wiring and node-power measurements, repair, and retest evidence are missing. The available application log proves stale telemetry and failed automatic reset activity, not a physical root cause.

## Operational Conclusion

- pt-0086 proves stale CS002 motor telemetry with continuing host-side activity and a separate S209 send-error/recovery sequence. It does not prove where communication failed.
- Inspect wiring, node power, termination, and node-level CAN first for CS002; for S209, align command response, node traffic, sensor semantics, and terminal recovery state before calling it the same failure.
- `component-test-pt-0087`: first inspect node heartbeat/PDO/SDO and power around the first stale sample at `21:06:09.359+0800`; interpret `112.4Ω` only against named endpoints and the actual topology; require before/after raw CAN plus application logs to close any repair.

## Specialist Routing

- `can-bus`: CAN heartbeat/SDO/PDO loss, node power, termination, connector, and raw candump/pcap timing.
- `embedded-software`: robot state transitions, stale telemetry, `CAN_MOTOR_ERROR`, baffle command state, and recovery loop.
- `vision-media`: screenshot evidence, connector photos, wiring inspection photos, and physical harness routing.
- `mantis-handling`: only for baffle/lift actuator mechanics after communication and sensor evidence are checked.
