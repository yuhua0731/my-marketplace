# M141 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## EasyBox Power-cycle State Snapshot Missing

Knowledge file: `docs/m141/knowledge/easybox-power-cycle-safety-state-stale.md`

### First Checks

1. Start from the recovery state after power returns, not only from the initial motor/CAN alarms.
   - If controller/feeder indicators are green but `动力电源` or `一类急停` remains red, inspect the safety-state reporting path.
   - If all devices are offline, diagnose power/network first before stale safety state.
2. Separate real emergency-stop state from stale imported node state.
   - Check whether the physical emergency-stop button is pressed, whether the door is locked, and whether safety-lock/electromagnetic-force inputs are actually triggered.
   - If physical inputs are normal but UI still shows red, suspect stale state in EasyBox/CAN Gateway or imported EasyBox table nodes.
3. Check whether EasyBox also powered off.
   - If EasyBox loses power, it may not emit a change event on reboot because the imported node state did not change while it was offline.
   - On reboot, EasyBox should actively query all imported node states and report one complete startup snapshot; do not wait only for change edges.
   - Confirm every configured node has a disposition and the upper system accepts the snapshot for the current boot epoch/version after subscriptions are ready.
4. Check the upper-system state store and UI cache.
   - If a full startup snapshot was emitted, compare boot epoch, sequence/version, timestamp, retained state, subscription readiness, and UI refresh behavior.
   - Prevent a retained or delayed older snapshot from overwriting the current state.
5. Review the changed safety logic.
   - In branch `I-1472-mini-power-status-as-power-stop-signal`, power-supply feedback was treated as an emergency-stop signal.
   - This changes the recovery flow: door lock can fail before power is restored, and the user may need to restore power with the blue button before locking the door again.
6. Validate the fix with gateway version and reboot behavior.
   - `CAN Gateway 1.0` / EasyBox version `V3.1.4` is the confirmed fix path in `m141-pt-0171`.
   - After update/restart, verify that emergency-stop button and safety-lock states are refreshed accurately.

### Evidence

- UI event timeline around power loss and recovery.
- Physical emergency-stop, door-lock, electromagnetic-force, and safety-lock state at recovery time.
- EasyBox/CAN Gateway version and reboot/update records.
- Logs or screenshots showing feeder CAN heartbeat loss and conveyor error codes.
- Operator recovery sequence: door lock, blue power button, refresh status, one-key apply/release electromagnetic force.
- Raw EasyBox/CAN logs if available; screenshots alone confirm UI state but not frame-level CAN timing.
- A same-station, complete incoming-mains-cut/reconnect retest with physical inputs, gateway report, upper-state acceptance, and UI aligned on one timeline.

### Exclusions

- If the physical emergency-stop is still pressed or the door is not actually locked, do not classify as stale state.
- If EasyBox/CAN Gateway remains offline, diagnose network/power for the gateway first.
- If version is already updated and reboot-time state report is confirmed, inspect upper-system state clearing and UI refresh logic.
- If raw CAN/EasyBox logs are missing, do not claim exact frame-level missed report timing.
- Do not use a screenshot or post-update video from an unmatched station/device set as M141-3 closure evidence.

### Examples

- `m141-pt-0171`: M141-3 cut incoming power at `2026-06-16 15:34`, reconnected at `15:36`, and class-1 emergency stop could not recover by `16:42`.
  - Event UI shows `2026-06-16 15:34:39` `电机报错`, `15:34:44` `供包机CAN节点心跳丢失`, and `15:34:54/55` `导轨供电电源1/2异常`.
  - Debug page at `2026-06-16 16:37:14` shows line-stick cart electromagnetic-force, position, and safety-lock states as triggered.
  - Runtime overview at `2026-06-16 16:41:29` shows `动力电源` red and `一类急停` red while feeder and controller indicators are green, but its visible `M123-SITE-2` label makes it pattern evidence rather than independent M141-3 identity proof.
  - Log screenshot shows `M141-3-SITE-2-CONVEYOR` `CONVEYOR_EVENT_0X03` and `M141-3-SITE-1_CONVEYOR` `CONVEYOR_EVENT_0X0F`.
  - Chat analysis states EasyBox also powered off; after EasyBox powers on, the mobile rack electromagnetic-force state had not changed, so it did not actively report. The proposed rule is to query imported EasyBox table nodes on power-up and report once.
  - Resolution screenshot confirms `CAN Gateway 1.0` current version `V3.1.4`; source text says updating EasyBox to `3.1.4` and restarting can correctly refresh emergency-stop button state. A 25.069-second post-update video was fully decoded, but it does not repeat the complete M141-3 mains cycle and therefore is not acceptance closure.

- `m141-pt-0171` lacks raw EasyBox/CAN logs, so the exact missed CAN/report frame timing is not confirmed.
- The source records `3.1.4` as the fix path, but no same-condition M141-3 acceptance record proves closure; verify startup snapshot contents and same-station behavior before generalizing.

## Feeder Startup App-layer Disconnect

Knowledge file: `docs/m141/knowledge/feeder-startup-app-layer-disconnect.md`

### First Checks

1. Confirm the site identity first.
   - Compare source title, URL/site UUID, runtime current-feeder label, parameter key prefix, feeder UUID, and station-control config.
   - If these disagree, fix site binding/config selection before replacing network hardware.
2. Separate IP reachability from application reachability.
   - A successful ping only proves Layer-3 reachability.
   - Test TCP service reachability on the configured port, such as `10.0.64.131:5000` and `10.0.64.132:5000`.
   - Inspect whether the feeder application is listening and accepting the expected protocol.
3. Check feeder mapping and UUID.
   - Verify `SITE-1` / `SITE-2` mapping, `conveyorIP`, `conveyorUuid`, and physical feeder/device labels.
   - A reachable but wrong feeder can still fail application handshake or be rejected by backend logic.
4. Inspect startup sequence and backend logs.
   - Search the raw `sort_conveyor.log`, station-control service logs, and UI/backend logs around the alarm timestamp.
   - Look for connection refused, timeout, handshake failure, UUID mismatch, stale config, or "all conveyors disconnected" aggregation logic.
5. Only then inspect lower network and hardware.
   - If ping or TCP is unstable, inspect ARP/MAC, DHCP lease, route, switch port, cable, VLAN, firewall, or feeder power.
   - If both ping and TCP are stable, prioritize app protocol/config/state-machine branches.

### Evidence

- UI alarm screenshot with exact timestamp.
- Parameter export for `conveyorIP`, `conveyorUuid`, station/site UUID, and feeder count.
- Raw `sort_conveyor.log` and station-control logs covering at least five minutes before and after the alarm.
- TCP port checks for every configured feeder IP/port.
- Feeder-side process/listener status and firewall/routing state.
- ARP/MAC/DHCP/switch-port evidence if TCP or ping is unstable.
- Clear confirmation that the UI, backend config, and physical site all refer to the same M141 site.

### Exclusions

- Do not declare network normal from ping alone.
- Do not declare parameters normal until site labels, feeder UUIDs, and current feeder identity match.
- Do not replace switches/cables before checking TCP `:5000`, feeder listener, and backend handshake logs.
- Do not classify as EasyBox stale safety state unless the dominant symptom is stale `一类急停` or `动力电源` after power-cycle.
- Do not claim final root cause from screenshot-only `tail -f` output that starts after the alarm.

### Examples

- `m141-pt-0167`: UI reports `开机失败，所有供包机断连` at `2026-06-16 14:13:58`.
  - Parameter screenshot shows `M141-3-SITE-1-conveyorIP` = `10.0.64.131:5000`, `conveyorUuid` = `0x01`, and `M141-3-SITE-2-conveyorIP` = `10.0.64.132:5000`, `conveyorUuid` = `0x02`.
  - Ping screenshot shows both IPs reachable with `0.0% packet loss`.
  - Log screenshot from `/var/log/station_control/sort_conveyor.log` starts around `2026-06-16T14:14:27+0800` and shows CAN threads plus ALLCAN4 IO initialization, but not the earlier feeder connect failure.
  - Site identity is inconsistent: title says M141-2, symptom/parameter table says M141-3, and runtime UI shows current feeder `M135-SITE-1`.

- `m141-pt-0167` lacks raw service logs, TCP port probes, feeder-side listener status, config export, and recovery/root-cause record; use it as a diagnostic pattern for app-layer/site-binding checks, not as a confirmed root cause.

## Leisai Lift Homing SDO/PDO Retry

Knowledge file: `docs/m141/knowledge/leisai-lift-homing-sdo-retry.md`

### First Checks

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

### Evidence

- Case body with startup timestamp, failed side, and recovery attempt.
- Lift/station logs around the startup click time and restart attempt.
- Raw CANopen/candump traces if communication timeout recurs.
- Node mapping from physical lift side to Leisai motor ID.
- Retry-loop code/config change and retest logs.
- UI screenshot or event log proving whether the error was surfaced.

### Exclusions

- Exclude M141 feeder app-layer disconnect when there is no `所有供包机断连`, feeder TCP/service, or handshake evidence.
- Exclude EasyBox stale safety-state recovery when there is no `一类急停`, `动力电源`, safety-lock, or EasyBox reboot-state evidence.
- Exclude M129 Leisai torque/physical-limit branch when there is no torque threshold, physical stop, blocked motion, or `exception_torque` evidence.
- Exclude pure mechanical origin-sensor failure until PDO/SDO communication and node status are healthy.
- Exclude package length sensor as primary cause unless `LENGTH_SENSOR_ERROR` persists after the motor communication fault is gone.

### Examples

- `m141-pt-0073`: M141-2 startup around `2026-06-08 16:16` caused one lift module to home normally and the other to fail homing with no UI alarm.
  - Log screenshot shows `2026-06-08T16:16:20.541192+0800 FATAL base_motor.c:805 PDO disable failed`.
  - Log screenshot shows `base_motor_PDO_disable() 15 ERROR`, then repeated `PDO enable failed` / `base_motor_PDO_enable(), id: 15`.
  - The retry loop reaches `Max retries reached: 5. Exiting.` at `16:17:32.975335`.
  - Later lines show `node_id: 15`, `homing complete, target reached`, then `timeout in can_bus_SDO_write()` and `base_motor_SDO_set_homing_speed(), id: 15`.
  - Source analysis identifies `提升模组雷赛电机SDO通信超时`.
  - Source resolution says adding 5 retries and re-homing two feeders 10 times each did not reproduce the issue.

- `m141-pt-0073` has no raw logs, candump, code diff, node-to-side mapping, or post-fix retest logs. Treat retry as the confirmed mitigation, not as frame-level proof of the exact bus timing root cause.

## M141 Motor Alarm Processing State Stale After Restart

Knowledge file: `docs/m141/knowledge/motor-alarm-processing-state-stale-after-restart.md`

### First Checks

1. Compare alarm occurrence time with current UI time and restart time.
   - In `m141-pt-0074`, source says the fault occurred around `13:42`, reset
     and restart occurred at `14:19:03`, but UI still showed the old error.
   - Screenshot at `2026-06-09 14:30:40` shows `异常：电机报错`, robot
     `K22A89MN`, voltage `56.88V`, occurrence time `2026-06-09 13:42:48`.
2. Treat stale processing state as the primary branch.
   - Source analysis says this is a known issue: errors in `处理中` cannot be
     processed away, even with forced close, and a newer version fixes it.
   - This points to alarm lifecycle cleanup, persistence, or notification-cache
     state rather than a fresh motor fault by default.
3. Check alarm lifecycle storage and UI cache.
   - Inspect event/alarm row status, close/force-close operation result, alarm
     ID, robot ID, occurrence time, and notification-list refresh.
   - If backend status is closed but UI remains stale, inspect frontend cache or
     polling.
   - If backend status remains processing, inspect reset/startup cleanup logic.
4. Check batch/order association.
   - Screenshot shows current batch `141testgroup02` and older batch
     `141testgroup`.
   - Determine whether the old alarm is still bound to an older batch/order and
     incorrectly carried into the new operation context.
5. Separate from physical power/safety branches.
   - Current evidence proves an old alarm display; it does not prove that the
     motor is still faulty after restart.

### Evidence

- Alarm/event table row for the `13:42:48` motor error, including status and
  close/force-close history.
- Backend logs around `13:42:48`, `14:19:03`, and `14:30:40`.
- Operation log for `关闭告警`, forced close, reset system status, and restart.
- Robot/motor telemetry proving whether `K22A89MN` still had an active motor
  fault after restart.
- Code diff or release note for the new-version fix.
- Post-fix retest showing old `处理中` alarms are cleared or scoped correctly.

### Exclusions

- Exclude Leisai lift homing SDO/PDO branch unless logs contain `PDO enable`,
  `PDO disable`, `can_bus_SDO_write`, or homing-speed timeout evidence.
- Exclude EasyBox stale safety state unless emergency-stop, safety-lock,
  rail-power, EasyBox, or CAN Gateway state is the stale signal.
- Exclude feeder startup disconnect unless startup fails with feeder service
  or app-layer connectivity errors.
- Do not infer a current physical motor fault solely from an old occurrence
  timestamp in the popup.
- Do not claim the new-version fix mechanism without code/release evidence.

### Examples

- `m141-pt-0074`: after a `13:42` drive-power cut and a `14:19:03` restart,
  the UI at `14:30:40` still showed `异常：电机报错` for `K22A89MN`, voltage
  `56.88V`, occurrence time `2026-06-09 13:42:48`. Source analysis says the
  error was stuck in `处理中`, forced close could not process it, and a newer
  version fixed the known issue.

- `m141-pt-0074`: no backend alarm table, operation log, code diff, current
  robot telemetry, or post-fix validation is local. The exact stale-state
  mechanism remains unconfirmed.
