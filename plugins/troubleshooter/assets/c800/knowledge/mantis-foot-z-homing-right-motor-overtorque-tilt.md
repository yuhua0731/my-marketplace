# C800 Mantis Foot-Z Homing Right Motor Overtorque Tilt

## Symptoms

- C800 Mantis receives a bottom-origin or `对原点` command, reaches or appears to reach the bottom, then the spider/platform becomes tilted.
- One foot-Z/climbing side completes homing while the other stays active or times out.
- Logs may show `HOME_MANTIS_FIRST_CODE`, `FootHomeZ`, `Homing Timeout on motor: FOOT_MOTOR_RIGHT`, `NODE402 OVERTORQUE`, and `FaultReaction -> Fault`.

## Safety First

- Stop repeated automatic homing while the platform is tilted.
- Secure/support the platform before controlled low-energy checks.
- Do not independently drive one side at full energy or raise the homing torque limit before the asymmetric cause is known.

## Fault Tree

1. Confirm device-side homing entry.
   - Find `HOME_MANTIS_FIRST_CODE -> HomeFirstMove -> FootHomeZ` in NXP.
   - If the command and state transitions are present, deprioritize scheduler/task delivery.
2. Map each side from the same run.
   - Record physical side, node id, polarity, home method, and home input.
   - In the confirmed C800 example, left is id 3/method 18 and right is id 4/method 17.
3. Compare side completion and telemetry.
   - Left completion followed by right timeout is an asymmetric foot-Z homing failure, not a generic origin stop.
   - Compare home input, position, velocity, current/torque, statusword, and brake output in one synchronized window.
4. Check right-side home detection and direction.
   - Verify method 17 direction/polarity and the right home input's physical state, edge, wiring, and debounce.
   - Do not map informal source labels such as "axis 2" to a motor id without project evidence.
5. Check mechanical load and brake release.
   - Inspect skew, rail/guide binding, chain/belt/lead-screw resistance, hard-stop contact, asymmetric load, and brake release.
6. Check drive, wiring, and power.
   - Correlate node-4 telemetry, EMCY, supply/DC-bus voltage, wiring, and brake state with the homing interval.
   - `OVERTORQUE`, current/voltage abnormal, and drive EMCY are stress/fault evidence, not standalone proof of the initiating cause.
7. Check CAN timing without overclaiming.
   - Decode pcapng linktype 227 as SocketCAN and align frame UTC with NXP.
   - Continuous heartbeat/PDO excludes complete node disconnection or bus loss, but does not prove the drive or mechanism healthy.
8. Change global parameters only after side-specific checks.
   - When both sides receive the same protective torque limit and only one fails, side-specific inspection has higher value than raising the limit.

## Temporal-Causality Rule

Preserve event order before naming a cause. In `c800-pt-0002`:

- Right homing timeout: `07:12:42.857Z`.
- First overtorque warning in that event: about 24 ms later.
- Node-4 EMCY `00ff811007000000`: `07:12:46.344Z`.
- NXP `current abnormal, voltage abnormal`: `07:12:46.609Z`.
- Sole captured can1 protocol-error frame: `07:12:53.047Z`.

These records prove the timeout/fault sequence, but they do not prove that CAN failure, motor failure, current abnormality, or voltage abnormality initiated the timeout.

## Evidence Interpretation

- A tilt image confirms physical outcome, not a specific defect.
- A later ID4/ID3 torque comparison can show repeated asymmetry, but it is not incident telemetry unless its window aligns with the event.
- Operational heartbeat/PDO means a node is communicating; it does not exclude missed home input, brake failure, mechanical binding, or drive stress.
- A previous cycle where both homing branches terminate is not closure if warnings, disable failures, reset, and recurrence follow.
- Torque limiting during homing is protection. Treating the limit itself as the fault or raising it first can increase damage.

## Evidence Needed

- Exact command time and synchronized NXP/CAN window.
- Same-run physical-side, node-id, polarity, homing-method, and home-input mapping.
- Left/right home input, position, velocity, current/torque, statusword, and brake output.
- Right-side mechanical and brake-release inspection under controlled support.
- Supply/DC-bus measurements and drive/vendor alarm semantics.
- Same-load repeated post-correction homing acceptance.

## Logs And Files To Inspect

- NXP boot/config and `HOME_MANTIS_FIRST_CODE` through timeout/fault window.
- SocketCAN can1/can2 capture decoded for heartbeat, PDO, SDO, EMCY, and error chronology.
- Same-window left/right drive telemetry and home-input trace.
- Original physical-state images and timestamp-aligned torque plots.
- Search terms: `HomeFirstMove`, `FootHomeZ`, `FOOT_MOTOR_LEFT`, `FOOT_MOTOR_RIGHT`, `Homing Timeout`, `NODE402 OVERTORQUE`, `0xff00`, `current abnormal`, `voltage abnormal`.

## Likely Causes

- Right-side home input is not reached or recognized because of direction, polarity, wiring, sensor, edge, or debounce behavior.
- Right-side mechanical skew, guide/rail/transmission resistance, hard-stop contact, asymmetric load, or incomplete brake release prevents completion.
- Right-side drive, wiring, or power condition creates stress during the protected homing interval.
- A global parameter/timer defect is lower priority when the same limit is applied to both sides and only one side fails.

## Ordered Checks

1. Align source local time and NXP/CAN UTC; select one event window.
2. Confirm command receipt and `FootHomeZ` state entry.
3. Map left/right node, polarity, method, and home input from the same runtime.
4. Compare side completion and home-input transition.
5. Inspect right-side mechanics and brake release with the platform secured.
6. Correlate position/velocity/current/torque/statusword/EMCY and supply voltage.
7. Decode SocketCAN for heartbeat, PDO, SDO abort, EMCY, and error frames before and after the timeout.
8. Retest repeated same-condition homing only after the suspected branch is corrected.

## Acceptance Gate

- Both sides start and complete homing in the expected order and remain level.
- Both home inputs and physical positions agree with the mapped side/method.
- No timeout, overtorque/EMCY, current/voltage fault, or CAN error precedes completion.
- Repeated same-condition cycles pass without renewed skew; load and safety conditions match field use.

## Exclusion Checks

- Scheduler/task delivery once NXP receives and starts the homing command.
- Complete CAN outage when synchronized heartbeat/PDO continue through the event.
- `NODE402 OVERTORQUE`, EMCY, or current/voltage abnormal as standalone proof of motor failure or first cause.
- Informal "axis 2" wording as automatic proof of id4/right.
- Later torque plots as synchronized incident evidence.
- Motor replacement or higher torque limit before home input, brake, mechanics, wiring, drive, and power checks.

## Search Terms

`HOME_MANTIS_FIRST_CODE`, `HomeFirstMove`, `FootHomeZ`, `FOOT_MOTOR_LEFT`, `FOOT_MOTOR_RIGHT`, `Homing Timeout on motor: FOOT_MOTOR_RIGHT`, `set_torque_limit 3.80`, `set_homing_method 17`, `set_homing_method 18`, `NODE402 OVERTORQUE`, `0xff00`, `current abnormal`, `voltage abnormal`, `SocketCAN`, `linktype 227`.

## Confirmed Examples

- `c800-pt-0002` confirms asymmetric homing: left/id3 completes, right/id4 times out, and the platform tilts.

## Unresolved Examples

- The exact right-side initiating cause remains unresolved because no physical inspection, synchronized pre-timeout drive telemetry, repair record, or same-condition acceptance result is present.

## Specialist Routing

- `mantis-handling`: platform safety, guide/rail/transmission, brake, home input, and physical skew.
- `embedded-software`: NXP homing state, side mapping, timer, limit, timeout, and fault reaction.
- `can-bus`: SocketCAN heartbeat/PDO/SDO/EMCY/error chronology.
- `robot-motion`: homing direction, polarity, origin semantics, and level-motion acceptance.
- `vision-media`: physical tilt and motor-analysis plot interpretation.
