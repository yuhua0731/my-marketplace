# M002 Finger Motor Target Miss With Low Output And Live CAN

source_set: `m002-pt-0133`
case_count: 1 M002 single-depth Mantis finger-motor case
status: runtime diagnosis for a single finger motor that misses position while heartbeat, PDO, and SDO remain live

## Symptoms

- `FINGER_MOTOR_RIGHT1` / motor ID 2 is commanded to `9000` but reports actual `1810` at `2026-05-13T07:25:58.700Z`.
- The application enters `FutureCheck` after `ArticulateFingers::Move12` terminates and reports a target mismatch, not an SDO timeout.
- Current, torque, and speed are low while the other finger motors complete the same action.
- Node 2 remains CANopen operational and continues heartbeat, PDO, and successful SDO traffic through the target-miss window.

## Diagnostic Boundary

This pattern is not the same as `omniflow.m002.allcan_node_reboot_sdo_timeout`:

- Node 2 emits only operational `0x702=05` heartbeat in the capture; the largest observed heartbeat gap is about `500.903 ms`.
- Node 2 PDOs `0x182` and `0x282` continue, with maximum observed gaps of about `99.686 ms` and `149.861 ms`.
- All 98 node-2 SDO requests to object `0x6101:01` receive successful `0x582` responses; four successful pairs occur in the event window and there is no SDO abort.
- The NXP log has 11 earlier sporadic SDO failures, all before `07:15:17Z`; none occurs at the `07:25:58Z` target miss. The pcap begins at `07:20:04Z`, so it cannot explain or exclude those earlier episodes.

Live communication excludes only a broad, visible-window node power loss, reboot, or CAN response outage. It does not prove the motor output path, wiring, local supply, driver, command scaling, or mechanism is healthy.

## Fault Tree

1. Command and lifecycle mismatch.
   - Verify commanded target, control mode, scaling, timeout, and whether the application terminates its move before the physical response settles.
   - In this case, node-2 position continues changing slowly after the application terminates the move and reports failure, until about `07:26:03.535Z`.
2. Single-channel drive, power, or wiring weakness.
   - Compare command and feedback for motor 2 against motors 1, 3, and 4.
   - Measure motor-2 driver output, local supply, current, and voltage dynamically at the driver and motor terminals while the action runs.
   - Inspect connector pin fit, crimp, harness strain, and CAN/power/GND separation; use an A/B swap only with identity and safety controls.
3. Mechanical resistance or transmission interference.
   - Inspect the finger linkage, end stop, mounting, collision marks, and no-load movement.
   - Low current and torque do not prove a jam; a hard jam often raises current/torque, while weak drive or command limiting can keep them low.
4. Intermittent electrical short.
   - The source claims the right communication-belt CAN line was shorted to GND, but gives no CANH/CANL identity, instrument reading, power state, photograph, repair, or recurrence retest. Keep this as an unconfirmed source claim.
5. Separate earlier communication instability.
   - Investigate the earlier 11 SDO failures independently. Do not use them as the immediate explanation for the later target miss without a synchronized capture.

## Diagnostic Rules

- Distinguish target mismatch from power-off or SDO timeout by aligning the exact application event with heartbeat, PDO, SDO request/response, and error frames.
- A live heartbeat alone is insufficient. Require continued PDO feedback and successful node-specific SDO responses before excluding a broad communication outage for the observed window.
- Compare all finger nodes under the same command. One weak channel with three normal peers prioritizes channel-local command, driver, supply, wiring, connector, and mechanism checks.
- Preserve raw telemetry when the producer schema is missing. Here `error_code=192`, temperature raw `285`, object `0x6101:01`, and plot voltage/current/torque units must not be assigned undocumented semantics.
- Low current, torque, and speed prove weak observed output, not a specific jam, short, driver failure, or command limit.
- If position continues after the application declares termination, inspect command cancellation, controller timeout, feedback latency, and residual drive output before changing only the mechanical timeout.
- Use synchronized dynamic measurement, controlled connector/harness manipulation, motor/driver A/B substitution, and same-load recurrence retest to make a component cause follow the component.

## Exclusion Checks

- No broad node-2 CAN outage, reboot, CAN error-frame burst, EMCY burst, or SDO timeout is present at the target-miss event.
- The pcap does not cover the earlier SDO failures and cannot exclude intermittent communication faults outside its time range.
- The source's CAN-to-GND short statement is not a confirmed root cause without raw measurement and repair/retest evidence.
- No final fix is documented. Motor, driver, harness, connector, local supply, command scaling, control timing, and mechanical load remain open branches.
- Do not interpret temperature raw `285`, error code raw `192`, or object `0x6101:01` without the firmware/object dictionary.

## Evidence Needed

- Synchronized NXP log, raw CAN, and motor-terminal voltage/current capture from before command through settle or failure.
- Node-by-node command, position, velocity, current, torque, status, and driver-output comparison.
- Dynamic CANH/CANL-to-GND and local-power measurements with instrument, endpoints, power state, and movement condition.
- Physical linkage and connector/harness inspection, controlled A/B substitution, repair record, and same-load recurrence retest.
- Firmware/object dictionary for raw fields when their semantic names affect diagnosis.

## Logs And Files To Inspect

- NXP/application log covering the exact finger command, termination, target check, and later settling interval.
- SocketCAN pcapng covering node-2 heartbeat, PDOs `0x182`/`0x282`, SDO `0x602`/`0x582`, EMCY, NMT, and CAN error frames.
- Original target-mismatch screenshot and original multi-signal telemetry plot.
- Driver command/output and motor-terminal electrical traces acquired during reproduction.

## Likely Causes

- Single-channel command, driver-output, local-supply, motor-wiring, or connector weakness.
- Command cancellation, scaling, control-mode, or application timeout mismatch.
- Mechanical linkage resistance or interference.
- Intermittent wiring/power/GND short, still unconfirmed in this case.

## Confirmed Examples

- `m002-pt-0133`: motor 2 is commanded to `9000` and reports actual `1810`; three peers complete the action.
- `m002-pt-0133`: node-2 operational heartbeat, both PDO streams, and all 98 SDO responses remain live; no immediate CAN outage or SDO timeout accompanies the target miss.
- `m002-pt-0133`: node-2 position continues changing after the application terminates and reports failure.

## Unresolved Examples

- `m002-pt-0133`: the source-reported CAN-to-GND short has no raw measurement, repair, or retest proof.
- `m002-pt-0133`: motor, driver, command lifecycle, local supply, harness/connector, and mechanism branches remain unresolved.
- `m002-pt-0133`: the 11 earlier SDO failures precede the pcap and are not explained by the target-miss evidence window.

## Next Checks

1. Reproduce with synchronized NXP log, raw CAN, and motor-terminal voltage/current capture from before command through settle/failure.
2. Compare motor 2 with motors 1, 3, and 4 for command, position, velocity, current, torque, status, and driver output.
3. Measure CANH/CANL-to-GND and local power dynamically; record instrument, endpoints, power state, values, and motion condition.
4. Inspect linkage and connector/harness under movement, then perform controlled motor/driver/harness A/B swaps.
5. Require the symptom to follow a component and pass a same-load recurrence soak test before calling the root cause fixed.

## Specialist Routing

- `mantis-handling`: finger command, mechanism, target position, and physical interference.
- `can-bus`: node-specific heartbeat/PDO/SDO continuity and earlier communication episodes.
- `embedded-software`: command lifecycle, timeout, scaling, and state-machine termination.
- `hardware`: driver output, local supply, connector/harness, short measurement, and controlled substitution.
- `vision-media`: original screenshot and telemetry-plot inspection.
