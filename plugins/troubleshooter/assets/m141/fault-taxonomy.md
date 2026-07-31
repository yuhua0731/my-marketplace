# M141 Fault Taxonomy

## Lift Homing And Motor Communication

- `omnisort.m141.leisai_lift_homing_sdo_retry`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: one lift module fails to home during startup while the other side homes normally, often with no UI alarm.
  - Primary evidence: preserve node/side/attempt scope across `PDO disable failed`, repeated `PDO enable failed`, UDP loss/recovery, `homing complete`, and later `timeout in can_bus_SDO_write()` / `base_motor_SDO_set_homing_speed()`. The screenshot proves distinct operation failures, not one causal chain; the source-reported retry and non-recurrence remain unverified without diff/build/raw retest.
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
  - Typical symptom: after reset/restart, the UI still shows an alarm whose occurrence time predates the boot epoch; source text may describe `处理中` or failed forced close.
  - Primary split: establish current physical condition separately from alarm storage/API/UI lifecycle; the old timestamp prioritizes residue but does not prove physical recovery.
  - Primary evidence: alarm key/event ID and transition history, boot epoch, motor/controller telemetry, close/force-close request and response, storage/API/UI state for the same event, and fixed-build restart regression.
  - Primary specialists: `alarm-lifecycle`, `embedded-software`, `vision-media`; add `scheduler-traffic` only for proven task/wave binding and `robot-motion` only for a current physical fault.
  - Knowledge: `knowledge/motor-alarm-processing-state-stale-after-restart.md`.

## Evidence Status

- Treat ping success as IP-layer evidence only; it does not prove feeder service, TCP port, or application handshake health.
- Treat a three- or seven-packet ping sample as momentary reachability only;
  preserve latency spread and require a longer test before claiming link
  stability.
- When an alarm predates the visible log tail, do not infer startup order from
  the tail. Align process start/restart, listener bind, per-feeder connect, and
  aggregate-alarm timestamps.
- Treat M141/M135/M141-2/M141-3 label mismatches as blocking evidence until the active site, config, and physical feeder mapping are reconciled.
- Treat motor/CAN heartbeat loss during intentional incoming-power cut as consequence until it persists after power and safety-state refresh.
- Treat old motor alarms after restart as alarm-lifecycle residue when occurrence time predates restart; verify alarm row status and close history before diagnosing a fresh motor fault.
- Treat Leisai lift-motor PDO/SDO failures as motor communication evidence first; do not collapse them into feeder disconnect, EasyBox stale safety state, or M129 torque/physical-limit homing without matching evidence.
- Treat UI red emergency-stop state as unconfirmed physical emergency stop until door lock, emergency-stop button, and safety-lock input state are checked.
- Treat screenshots and videos as UI-state evidence only; raw EasyBox/CAN logs are needed for frame-level reporting conclusions.
- Treat mismatched station labels or device sets as pattern evidence only; they cannot close a named-station acceptance test.
