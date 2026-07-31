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
   - Compare source title, browser tab, URL query, page footer, runtime
     current-feeder label, parameter key prefix, feeder UUID, physical label,
     and station-control config.
   - If these disagree, fix site binding/config selection before replacing network hardware.
2. Separate IP reachability from application reachability.
   - A successful ping only proves Layer-3 reachability.
   - Preserve ping sample count, duration, loss, minimum/average/maximum, and
     jitter. Do not call a path stable from a three- or seven-packet sample.
   - Test TCP service reachability on the configured port, such as `10.0.64.131:5000` and `10.0.64.132:5000`.
   - Inspect whether the feeder application is listening and accepting the expected protocol.
3. Check feeder mapping and UUID.
   - Verify `SITE-1` / `SITE-2` mapping, `conveyorIP`, `conveyorUuid`, and physical feeder/device labels.
   - A reachable but wrong feeder can still fail application handshake or be rejected by backend logic.
4. Inspect startup sequence and backend logs.
   - Search the raw `sort_conveyor.log`, station-control service logs, and UI/backend logs around the alarm timestamp.
   - Look for connection refused, timeout, handshake failure, UUID mismatch, stale config, or "all conveyors disconnected" aggregation logic.
   - Align process start/restart, config load, listener bind, per-feeder connect,
     readiness publication, and the aggregate alarm. A `tail -f` window that
     begins after the alarm cannot establish the initiating event.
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
- A longer bidirectional loss/latency test when a short ping sample has high
  jitter or outliers.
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
  - Ping screenshot shows `10.0.64.131` reachable for 7/7 probes but with
    `4.489/37.427/110.881/44.318 ms`, and `10.0.64.132` reachable for only 3/3
    probes at `4.703/6.415/9.332/2.073 ms`. These samples establish momentary
    ICMP reachability, not stable service.
  - Log screenshot from `/var/log/station_control/sort_conveyor.log` starts at
    `2026-06-16T14:14:27.774+0800`, about 29 seconds after the alarm, and shows
    CAN threads plus ALLCAN4 IO initialization, but not an earlier feeder
    connect attempt or process-start marker.
  - Site identity is inconsistent: title and browser tab say M141-2,
    symptom/parameter table say M141-3, and URL query, footer, and current
    feeder show `M135-SITE-1`.

- `m141-pt-0167` lacks raw service logs, TCP port probes, feeder-side listener status, config export, and recovery/root-cause record; use it as a diagnostic pattern for app-layer/site-binding checks, not as a confirmed root cause.

## Leisai Lift Homing SDO/PDO Retry

Knowledge file: `docs/m141/knowledge/leisai-lift-homing-sdo-retry.md`

### First Checks

1. Make lift motion safe and identify feeder, host/process, physical side,
   controller/CAN channel, node/drive, and startup attempt.
2. Rebuild one attempt through startup request, PDO disable, PDO enable, SDO
   object write, physical homing/sensors, completion, and UI alarm.
3. Keep PDO, UDP, motion, and SDO failures separate; identify the first failed
   operation and compare with the healthy side in the same startup.
4. For SDO timeout, capture request/response/abort plus node NMT, heartbeat,
   EMCY, statusword, bus counters, and drive state before naming mechanism.
5. Bind any retry to its exact idempotent operation, safe-state predicate,
   attempt ID, timeout/backoff, and terminal result. Do not infer that an
   existing five-attempt PDO loop is the later source-reported retry change.
6. Trace lower-layer fatal errors to UI mapping/rendering independently; UI
   silence is an observability gap, not the initiating cause.

### Evidence

- Raw two-side startup logs with feeder/host/process and request/attempt IDs.
- Side-to-controller/channel/node/drive mapping.
- CANopen SDO object/index/subindex/value/response/abort, NMT, heartbeat, EMCY,
  statusword, and bus counters.
- Synchronized encoder/current/torque, origin sensor, target tolerance, and
  identifiable physical motion.
- Retry diff/build/config and raw normal plus exhaustion/injection retests.
- Error-event mapping and UI alarm-delivery trace.

### Exclusions

- Node ID alone does not identify the physical failed side.
- One UDP disconnect does not prove a full feeder app-layer disconnect or cause
  every PDO/SDO failure.
- `homing complete` does not prove the later SDO operation succeeded or belongs
  to the reported failed side/attempt.
- A visible five-attempt PDO loop does not prove the source solution changed
  that operation.
- Source-reported non-recurrence does not independently prove root cause/fix.
- Do not exclude physical/sensor failure or replace hardware from this
  screenshot alone.
- Keep `LENGTH_SENSOR_ERROR` and `LOADING_ERROR` secondary until causally linked.
- Exclude EasyBox stale safety and M129 torque/physical-limit branches without
  their branch-specific evidence.

### Examples

- `m141-pt-0073`: the source reports one-side homing failure/no UI alarm. The
  screenshot directly shows node-15 PDO disable, five PDO enable failures, UDP
  loss/recovery, `homing complete`, and a later SDO homing-speed write timeout.
  Attempt/side boundaries and causal ownership are absent. Adding five retries
  and twenty total non-reproducing tests are source claims without diff/build
  or raw post-change evidence.

## M141 Motor Alarm Lifecycle Residue After Restart

Knowledge asset: `m141/knowledge/motor-alarm-processing-state-stale-after-restart.md`

### First Checks

1. Compare occurrence, reset/startup, and current UI times, but treat an old
   timestamp only as a lifecycle-residue signal.
2. Establish the current motor/controller condition independently from the
   alarm representation.
3. Follow one stable alarm key/event ID through storage, transition history,
   API response, notification list, and popup across the boot epoch.
4. Separate popup dismissal, acknowledgement, forced close, business
   processing, recovery, and physical clear; capture request, response, and
   resulting state for each.
5. If storage is terminal but API/UI is stale, inspect polling/cache/rendering.
   If storage remains `处理中`, inspect lifecycle and startup reconciliation.
6. Treat visible old/new waves as context only until an alarm record carries a
   task or wave identifier.
7. Require fixed-build identity and same-condition restart tests for both a
   recovered fault and a still-active fault.

### Evidence

- Motor/controller telemetry and expected/commanded power state.
- Reset/startup log with boot epoch and readiness.
- Alarm key, event ID, state/history rows, and lifecycle evaluator decisions.
- Close/acknowledge/force-close request, response, mutation, and audit record.
- API payload and frontend request/render state for the same event.
- Task/wave binding fields when session leakage is suspected.
- Fix diff, release/build identity, deployment proof, and post-fix regression.

### Exclusions

- An old occurrence timestamp does not prove either physical recovery or a
  currently active motor fault.
- One `56.88V` display does not prove motor health without thresholds and
  telemetry context.
- `继续运行`, popup close, acknowledgement, and forced close are not physical
  clear unless the product contract explicitly says so.
- Concurrent wave rows do not prove alarm ownership.
- Do not assign persistence, state-machine, cache, or wave-binding root cause
  until the first wrong storage/API/UI transition is located.
- Do not call the source-reported newer-version fix verified without build and
  same-condition retest evidence.

### Example And Boundary

- `m141-pt-0074`: source says drive power was cut around `13:42` and restart
  occurred at `14:19:03`. At UI time `14:30:40`, the screenshot still shows
  `异常：电机报错` for `K22A89MN`, `56.88V`, occurrence `13:42:48`, while
  `141testgroup02` is displayed as `进行中`.
- This confirms old-timestamp visibility. `处理中`, failed forced close, and a
  newer-version fix are source claims. Current motor state, event identity,
  backend/API/UI ownership, exact code defect, and repair closure remain
  unknown.
