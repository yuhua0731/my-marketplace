# Baffle Drop, Wheel Jam, Encoder Abnormal, And Motor Alarms

source_set: `component-test-pt-0135`
status: runtime rule for OmniFlow baffle-robot obstruction/encoder events followed by drive/CAN-emergency/short alarms

## Symptoms

- Two baffle robots collide or stop abnormally; the first named robot may show encoder abnormality before both robots show motor alarms.
- `ERROR ENCODER ABNORMAL ERROR` or `error_phy_cal_pos` appears before `main motor disable detected`, `主电机CAN总线紧急事件`, or `短路`.
- Source or field report mentions `挡板掉落`, `卡住行走轮`, inaccurate position, or an avoidance-sensor stop.

## Fault Tree

1. Start with physical obstruction and encoder-position integrity.
   - A fallen/loose baffle, bracket interference, debris, or a jammed driving wheel can disturb motion and encoder position before drive alarms.
   - Inspect the baffle, wheel, encoder wheel/sensor, bracket, harness, and clearance before replacing CAN or motor parts.
2. Reconstruct the alarm order per robot.
   - In the confirmed example, raw encoder-position errors begin at `01:51:30.964`; the UI assigns encoder-abnormal alarms to `I39B45S` at `01:51:31`, `01:51:32`, and `01:51:36`.
   - Raw statusword/disable evidence starts around `01:51:39.7`; both `I39B45S` and `I39B67S` then show CAN-emergency/short alarms from `01:51:40`.
   - Encoder-before-drive ordering favors a mechanical/encoder initiating branch. It does not prove the exact obstruction.
3. Keep collision/avoidance separate from encoder causality.
   - One anonymous log shows C-side avoidance stop and halt at `01:51:35.542` to `01:51:35.561`.
   - Avoidance activation proves a protective stop, not collision identity or that the sensor caused the encoder error.
4. Treat drive and CAN-worded alarms as possible consequences.
   - Statuswords, motor disable, drive EMCY presentation, and UI short alarms can follow jam, overload, collision, or drive-state changes.
   - A CAN physical-layer initiating fault needs raw frames, node identity, termination/voltage evidence, or a bus fault that precedes the encoder/mechanical event.
5. Verify recovery beyond reboot.
   - `ESP32 startup -> STM32 startup -> CAN_MOTOR_STATE_WAIT_INIT_ON -> CAN_MOTOR_STATE_NORMAL` proves reinitialization after restart.
   - Require documented obstruction removal/repair, encoder check, and repeated representative-load motion before declaring durable recovery.

## Diagnostic Rules

- Route `挡板掉落`, `卡住行走轮`, `ERROR ENCODER ABNORMAL ERROR`, `error_phy_cal_pos`, paired robot IDs, or later motor CAN-emergency/short alarms to `omniflow.component_test.baffle_drop_wheel_jam_encoder_short`.
- Build a device-specific timeline before choosing root cause. Preserve anonymous-log identity as unknown unless metadata maps it to a robot.
- Preserve raw decimal statuswords when the exact vendor dictionary is absent; do not invent bit meanings.
- A telemetry screenshot with unknown fields is a separate evidence stream. Do not label values as encoder counts without producer/schema evidence.
- Keep source statements such as `挡板掉落，卡住行走轮导致` as source conclusions until physical media or inspection corroborates them.
- `CAN_MOTOR_STATE_NORMAL` after startup is not mechanical-repair or loaded-retest proof.

## Evidence Needed

- Photo/video of the obstruction, collision ordering, and post-repair motion.
- Per-file mapping to `I39B45S`/`I39B67S`, motor node IDs, and synchronized clocks.
- Encoder wheel/sensor, driving wheel, baffle bracket, clearance, and harness inspection.
- Raw CAN capture with EMCY/status frames, exact drive dictionary, firmware version, bus voltage, termination, and error counters.
- Repair record and repeated representative-load cycle test.

## Logs And Files To Inspect

- `挡板掉落`, `卡住行走轮`, `I39B45S`, `I39B67S`, `ERROR ENCODER ABNORMAL ERROR`, `error_phy_cal_pos`, `physical_calibration_pos`, `avoidance c side sensor`, `statusword:4920`, `statusword:4664`, `statusword:4671`, `main motor disable detected`, `主电机CAN总线紧急事件`, `短路`, `ESP32 startup`, `STM32 startup`, `CAN_MOTOR_STATE_WAIT_INIT_ON`, `CAN_MOTOR_STATE_NORMAL`.
- Inspect exact windows around first encoder error, protective stop, first drive disable, UI alarms, recurrence, and restart. Counts without windows do not establish causality.

## Likely Causes

- Highest priority: a fallen/loose baffle, bracket interference, debris, or other driving-wheel obstruction that disturbed motion and encoder position.
- Encoder wheel/sensor movement, calibration/index inconsistency, wiring disturbance, or position-computation failure associated with the obstruction or collision.
- Drive disable and CAN-emergency/short alarms as consequences of jam, overload, collision, or drive state.
- Lower priority without earlier raw-CAN evidence: a primary CAN wiring, transceiver, termination, or bus-state fault.

## Exclusion Checks

- Do not call UI `主电机CAN总线紧急事件` proof of a primary CAN wiring, transceiver, or bus-off fault.
- Do not call an avoidance-sensor stop proof of collision or the initiating cause.
- Do not map anonymous logs to named robots by timing alone.
- Do not claim direct visual proof of a jam when available images show only telemetry and alarm screens.
- Do not decode unknown statuswords or telemetry fields without the matching vendor/schema definition.
- Do not call source `已恢复` or post-startup `CAN_MOTOR_STATE_NORMAL` a durable fix without repair and retest evidence.

## Confirmed Examples

- `component-test-pt-0135`: CS002 source says `67S` collided with `45S`; its analysis identifies `I39B45S` encoder inaccuracy and later possible collision with `I39B67S`. One raw log shows encoder errors and halt before statusword/disable; a second shows C-side avoidance/halt before repeated statusword/disable. The alarm image maps encoder abnormality to `I39B45S` before both robots' CAN-emergency/short alarms. The source follow-up attributes the issue to a fallen baffle jamming the wheel, but no physical media, per-log robot mapping, repair action, raw CAN, or loaded retest is available. Diagnose mechanical/encoder first while preserving those gaps.

## Unresolved Examples

- `component-test-pt-0135`: physical obstruction and collision order are not independently visible; the two logs are not mapped to named robots; statusword/EMCY semantics, repair action, and representative-load retest remain unknown. The source-supported mechanical-jam branch is operationally useful but not a fully proven root cause or durable fix.

## Specialist Routing

- `vision-media`: inspect obstruction/collision media and distinguish physical evidence from UI screenshots.
- `embedded-software`: align encoder, robot-state, sensor, startup, and motor-state transitions.
- `can-bus`: distinguish drive consequence alarms from a primary CAN transport fault and request raw frames/dictionaries.
- `robot-motion`: reconstruct inaccurate-position, collision, avoidance, and wheel-obstruction ordering.
- `hardware`: inspect baffle, wheel, encoder, bracket, motor, and harness.
