# Leisai Lift Homing SDO/PDO Retry

## Symptoms

- OmniSort / M141 startup begins, but one lift module fails to home while the other side homes normally.
- UI may show no alarm even though the lift-side logs show motor communication failure.
- The fault appears around startup homing and may remain after a restart.
- Log evidence contains Leisai motor CANopen PDO enable/disable failures or SDO write timeout for the lift motor node.

## Fault Tree

1. Start from the failed homing side.
   - Confirm which lift side failed, which side homed normally, and whether the UI exposed any alarm.
   - Map the failed physical side to motor node ID before changing hardware.
2. Inspect motor communication before mechanical origin checks.
   - `PDO disable failed` / `base_motor_PDO_disable() <id> ERROR` indicates failure to transition the node into the expected disable/shutdown state.
   - `PDO enable failed` / `base_motor_PDO_enable(), id: <id>` indicates failure to re-enable the motor control path.
   - `timeout in can_bus_SDO_write()` followed by `base_motor_SDO_set_homing_speed(), id: <id>` points to CANopen SDO write timeout during homing parameter setup.
3. Decide whether retry is a valid mitigation or only a mask.
   - If the failure is transient and repeated homing succeeds after adding bounded retry, the retry can be an operational fix.
   - If retry still exhausts or the same node fails repeatedly, capture raw CANopen frames, Leisai drive state, and UDP/parser logs.
4. Keep secondary warnings in context.
   - Length-sensor or loading-error lines near the same timestamp may be consequences of the module not entering a valid running/homing state.
   - Do not promote them to root cause until PDO/SDO communication has been confirmed healthy.
5. Check UI alarm propagation.
   - If logs show fatal motor communication errors but UI has no alarm, diagnose both the motor communication path and upper-layer alarm/reporting path.

## Evidence Needed

- Case body with startup timestamp, failed side, and recovery attempt.
- Lift/station logs around the startup click time and restart attempt.
- Raw CANopen/candump traces if communication timeout recurs.
- Node mapping from physical lift side to Leisai motor ID.
- Retry-loop code/config change and retest logs.
- UI screenshot or event log proving whether the error was surfaced.

## Logs And Files To Inspect

- Search lift/station logs for `PDO disable failed`, `base_motor_PDO_disable`, `PDO enable failed`, `base_motor_PDO_enable`, `can_bus_SDO_write`, `base_motor_SDO_set_homing_speed`, `Max retries reached`, `node_id`, and `homing complete`.
- Search for side-effects such as `LENGTH_SENSOR_ERROR`, `LOADING_ERROR`, and `incoming UDP connection lost`, but keep them secondary until motor communication is cleared.
- Compare the healthy and failed lift side logs for node ID, PDO state transition timing, SDO response timing, and homing completion.
- If available, inspect Leisai drive model/firmware, CANopen node config, bus error counters, termination/power state, and cable/connector state.

## Likely Causes

- Transient CANopen SDO/PDO communication timeout during startup homing parameter setup or motor state transition.
- Leisai motor node or CAN bus timing instability around startup, especially if retry resolves repeated homing.
- Upper-layer retry window too short for the node to complete disable/enable and SDO write after startup.
- Alarm propagation gap when fatal motor communication errors remain in lower logs but the UI does not display a fault.

## Exclusion Checks

- Exclude M141 feeder app-layer disconnect when there is no `所有供包机断连`, feeder TCP/service, or handshake evidence.
- Exclude EasyBox stale safety-state recovery when there is no `一类急停`, `动力电源`, safety-lock, or EasyBox reboot-state evidence.
- Exclude M129 Leisai torque/physical-limit branch when there is no torque threshold, physical stop, blocked motion, or `exception_torque` evidence.
- Exclude pure mechanical origin-sensor failure until PDO/SDO communication and node status are healthy.
- Exclude package length sensor as primary cause unless `LENGTH_SENSOR_ERROR` persists after the motor communication fault is gone.

## Confirmed Examples

- `m141-pt-0073`: M141-2 startup around `2026-06-08 16:16` caused one lift module to home normally and the other to fail homing with no UI alarm.
  - Log screenshot shows `2026-06-08T16:16:20.541192+0800 FATAL base_motor.c:805 PDO disable failed`.
  - Log screenshot shows `base_motor_PDO_disable() 15 ERROR`, then repeated `PDO enable failed` / `base_motor_PDO_enable(), id: 15`.
  - The retry loop reaches `Max retries reached: 5. Exiting.` at `16:17:32.975335`.
  - Later lines show `node_id: 15`, `homing complete, target reached`, then `timeout in can_bus_SDO_write()` and `base_motor_SDO_set_homing_speed(), id: 15`.
  - Source analysis identifies `提升模组雷赛电机SDO通信超时`.
  - Source resolution says adding 5 retries and re-homing two feeders 10 times each did not reproduce the issue.

## Unresolved Examples

- `m141-pt-0073` has no raw logs, candump, code diff, node-to-side mapping, or post-fix retest logs. Treat retry as the confirmed mitigation, not as frame-level proof of the exact bus timing root cause.

## Specialist Routing

- `can-bus`: CANopen SDO/PDO timeout, node state, Leisai drive response, bus captures, and electrical bus checks.
- `embedded-software`: retry logic, UDP parser state, homing parameter setup, state-machine transitions, and UI alarm propagation.
- `robot-motion`: lift homing sequence, failed-side/healthy-side comparison, and mechanical origin flow after communication is stable.
- `vision-media`: visual confirmation of lift module layout, UI state, or future video evidence.
