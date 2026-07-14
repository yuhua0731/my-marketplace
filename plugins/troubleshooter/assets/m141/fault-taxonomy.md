# M141 Fault Taxonomy

## Lift Homing And Motor Communication

- `omnisort.m141.leisai_lift_homing_sdo_retry`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: one lift module fails to home during startup while the other side homes normally, often with no UI alarm.
  - Primary evidence: `PDO disable failed`, repeated `PDO enable failed`, `base_motor_PDO_enable(), id: 15`, `timeout in can_bus_SDO_write()`, `base_motor_SDO_set_homing_speed(), id: 15`, and bounded retry/retest result.
  - Primary specialists: `can-bus`, `embedded-software`, `robot-motion`, `vision-media`.
  - Knowledge: `knowledge/leisai-lift-homing-sdo-retry.md`.

## Feeder Startup Connectivity

- `omnisort.m141.feeder_startup_app_layer_disconnect`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: startup fails with `开机失败，所有供包机断连` even though configured feeder IPs respond to ping.
  - Primary evidence: UI alarm timestamp, `conveyorIP` / `conveyorUuid` parameters, ping/TCP checks, `sort_conveyor.log`, station-control logs, feeder service listener state, site/current-feeder identity.
  - Primary specialists: `network-infra`, `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/feeder-startup-app-layer-disconnect.md`.

## Safety And Power Recovery

- `omnisort.m141.easybox_power_cycle_safety_state_stale`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after incoming power is cut and restored, devices do not publish an initial state snapshot; physical emergency-stop/door-lock state is normal but UI still shows class-1 emergency stop or power fault red.
  - Primary evidence: EasyBox/CAN Gateway boot epoch and startup snapshot, imported-node disposition, upper-system acceptance/UI refresh, line-stick cart inputs, power/emergency-stop UI indicators, and feeder CAN/conveyor events.
  - Primary specialists: `embedded-software`, `can-bus`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/easybox-power-cycle-safety-state-stale.md`.

## Alarm Lifecycle And Restart Cleanup

- `omnisort.m141.motor_alarm_processing_state_stale_after_restart`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after drive-power cut, reset, and restart, the UI still shows an earlier `电机报错` with the old occurrence time; the alarm can remain in `处理中` and cannot be cleared by forced close.
  - Primary evidence: UI screenshot with current time later than restart, old occurrence time such as `2026-06-09 13:42:48`, robot ID such as `K22A89MN`, alarm text `异常：电机报错`, and source analysis that newer version fixes stuck processing-state alarms.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`; add `robot-motion` only if current telemetry proves a fresh motor fault.
  - Knowledge: `knowledge/motor-alarm-processing-state-stale-after-restart.md`.

## Evidence Status

- Treat ping success as IP-layer evidence only; it does not prove feeder service, TCP port, or application handshake health.
- Treat M141/M135/M141-2/M141-3 label mismatches as blocking evidence until the active site, config, and physical feeder mapping are reconciled.
- Treat motor/CAN heartbeat loss during intentional incoming-power cut as consequence until it persists after power and safety-state refresh.
- Treat old motor alarms after restart as alarm-lifecycle residue when occurrence time predates restart; verify alarm row status and close history before diagnosing a fresh motor fault.
- Treat Leisai lift-motor PDO/SDO failures as motor communication evidence first; do not collapse them into feeder disconnect, EasyBox stale safety state, or M129 torque/physical-limit homing without matching evidence.
- Treat UI red emergency-stop state as unconfirmed physical emergency stop until door lock, emergency-stop button, and safety-lock input state are checked.
- Treat screenshots and videos as UI-state evidence only; raw EasyBox/CAN logs are needed for frame-level reporting conclusions.
- Treat mismatched station labels or device sets as pattern evidence only; they cannot close a named-station acceptance test.
