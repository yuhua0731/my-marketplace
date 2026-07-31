# Node402 CANopen Tx Overrun With Shared CAN-Path Evidence

## Symptoms

- Mantis stops during a MOVE and enters `Fault`.
- A field report may mention a motor indicator blinking red, including a
  count such as `22`.
- Logs contain Node402 `e.type 11`, error `33041` / `0x8111`,
  `canopen tx overrun`, PowerFsm fault reaction, SyncDrive fault events, or
  later `NODE402 OVERTORQUE`.
- Two or more logical axes may report the same transmit-overrun class within a
  short interval.
- A field repair may report reseating or reassembling a motor CAN connection.

## Fault Tree

- Confirm the incident identity and clock alignment before joining the source,
  screenshot, application log, raw CAN, and maintenance record.
- Find the earliest nonzero Node402 history.
  - Decode decimal and hexadecimal explicitly.
  - In `mantis-test-pt-0178`, `33041` is `0x8111`, named
    `FLOW_MOTOR_CANOPEN_TX_OVERRUN` in current tests.
- If the same error appears on multiple axes within tens of milliseconds,
  prioritize shared paths.
  - Inspect connector retention, pin contact, harness motion, termination,
    supply/ground, shared CAN segment, bus load, arbitration, heartbeat/TPDO
    timing, and transmit-queue pressure.
  - Do not replace one named motor before exact node/axis/connector mapping is
    reconciled for the deployed hardware and firmware.
- Keep source repair claims separate from direct evidence.
  - Reseating a loose CAN cable followed by non-recurrence supports an
    intermittent connection branch.
  - It does not identify the exact connector, conductor, electrical failure,
    affected segment, or long-term closure without as-found and retest data.
- Order downstream events.
  - PowerFsm/HSM fault reaction, SyncDrive fault events, held trajectory, and
    overtorque warnings are consequences unless they begin before the Node402
    history.
- Compare warning prevalence across the whole log.
  - A warning that is pervasive before and after the incident is baseline
    context, not an incident-specific precursor without a rate or timing
    change.

## Evidence Needed

- A centered application-log window around the first nonzero Node402 history,
  plus whole-log counts and comparison with earlier identical commands.
- Raw CAN capture or controller counters: load, arbitration loss,
  retransmission, bus-off/error states, heartbeat/TPDO timing, and queue depth.
- Exact deployed hardware/firmware identity and node/axis/connector map.
- As-found and post-repair photos, connector and pin identity, retention or
  torque record, powered-off termination, supply/ground, and CANH/CANL
  measurements while moving the harness.
- Original indicator photo/video and the exact drive vendor fault table before
  decoding a blink count.
- Exact runtime decoder for companion raw codes such as `0x00003001`.
- Same-duty post-repair test with cycles, duration, load, motion range,
  environment, logs, and before/after CAN counters.

## Logs And Files To Inspect

- Search for `node402 e.type 11`, `error_code 33041`, `0x8111`,
  `FLOW_MOTOR_CANOPEN_TX_OVERRUN`, `canopen tx overrun`, `PowerFsm`,
  `fault reaction active`, `SyncDrive fault event received`,
  `0x00003001`, and `NODE402 OVERTORQUE`.
- Preserve the command ID, target, motion parameters, uptime, UTC/local clock,
  node IDs, logical names, raw error/info values, and event ordering.
- Compare all same-target moves and warning counts before and after the event.
- Inspect exact deployed mapping/configuration, not a convenient file from a
  different hardware revision.
- Join maintenance records and post-repair logs to the same device and build.

## Likely Causes

- Intermittent or poorly retained CAN connector/harness contact on a shared
  path, especially when source maintenance records identify a loose motor CAN
  line.
- Shared CAN timing/load, arbitration, heartbeat/TPDO, driver-queue, or
  Node402 transmit-backlog pressure.
- Supply/ground or termination instability affecting multiple logical axes.
- A node-specific drive or cable issue only after exact mapping and
  single-node evidence exclude shared paths.

## Exclusion Checks

- Do not treat a pervasive sensor-data-delay warning as a proven trigger.
- Do not equate raw hexadecimal `0x00003001` with decimal enum `3001`.
- Do not treat post-fault SyncDrive or overtorque events as primary.
- Do not translate a blink count without original media and the exact manual.
- Do not use stale or mismatched hardware configuration to assign a physical
  side.
- Do not classify as the fork-arm CAN2 harness case without
  movement-correlated resistance or continuity evidence.
- Do not call reseating plus unspecified non-recurrence a confirmed physical
  root cause or completed endurance validation.

## Confirmed Examples

- `mantis-test-pt-0178`: a Mantis 3.1.0 MOVE began at `00:30:19.099`.
  Node402 errors `33041` / `0x8111` appeared on two logical axes `48 ms`
  apart, followed by PowerFsm/HSM fault reaction, three SyncDrive fault events,
  and seven overtorque warnings. The source says a motor CAN cable was not
  firmly fixed, was reassembled, and the issue did not recur. This supports a
  shared intermittent connection branch but does not independently prove the
  exact physical failure.

## Unresolved Examples

- `mantis-test-pt-0178`: no raw CAN, exact 3.1.0 mapping, as-found repair
  evidence, quantified retest, original indicator media/manual, or exact
  decoder for `0x00003001` is available. Pervasive sensor-delay warnings are
  non-discriminating, and physical location and long-term closure remain open.

## Specialist Routing

- `can-bus`: shared CAN path, physical-layer checks, bus timing/load,
  heartbeat/TPDO, queue pressure, and node mapping.
- `hardware`: connector retention, pins, harness, termination, power/ground,
  and controlled before/after measurements.
- `embedded-software`: Node402 decoding, state-machine ordering, command
  scheduling, and runtime build identity.
- `mantis-handling`: deployed Mantis axis and physical connector mapping.
- `vision-media`: original indicator media and as-found/post-repair evidence.
