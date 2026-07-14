# Target Reached Ack Timeout Causing Global Reached No-pickup

## Symptoms

- M123 / Mini Pro is running no-scan loading or shuttle mode.
- A station has a parcel ready for a shuttle, but the expected robot stays at a station or middle lane and does not come to receive it.
- UI or video may show parcel presence and normal-looking station flow, while the robot appears idle or already positioned.
- Dispatch logs repeatedly resend the same `target_reached_event` or report `ack timeout` for the same robot.

## Fault Tree

- Confirmed branch: robot command lifecycle is stuck after target reach.
  - In `m123-pt-0030`, `M003L` reached `HT2 @ 3.023` at `2026-04-01T17:02:23.762751+0800`.
  - `M003L` generated `target_reached_event` id `1775034146716` at `17:02:26.719685`.
  - `all.log` then repeatedly reported `M003L ack timeout, dispatch event id is: 1775034146716`.
  - `instructor_server_tcp.log` kept sending the same `target_reached_event` for `M003L`, `HT2`, `3.023` through at least `17:40`.
  - `M003L.log` around the reported no-pickup window logged `[IGNORE] update_next_distance: global reached`.
- Likely mechanism: event-ack loss or ack-state mismatch leaves the robot/dispatcher in a reached-but-not-cleared state.
  - The robot is not necessarily unable to move mechanically.
  - The scheduler may not advance the pickup/load mission because the previous target-reached lifecycle is still unresolved.
- Parallel station branch: station has parcel evidence but does not by itself explain robot no-pickup.
  - Station 132 `sort_conveyor.log` showed packages becoming `ready to aboard shuttle` around `17:29:28` and `17:29:32`.
  - Station 131 also showed package tracking and `ready to aboard shuttle` around the same window.
  - `scan_trigger_on/off() failed` appears in station logs, but in this case it is not connected to the stuck `M003L` ack lifecycle.
- Recovery branch: if FSM/service restart clears the state, confirm that new target commands are accepted afterward.
  - In `m123-pt-0030`, `M003L.log` shows FSM re-entry at `17:41:30`, but local evidence does not identify the exact recovery action.

## Evidence Needed

- Dispatch `all.log` around the first unacknowledged event.
- Robot-specific log around reach, `target_reached_event`, `handle_dispatch_event_ack confirmed`, and later target commands.
- TCP/instructor log proving repeated send or missing ack for the same event id.
- Station `sort_conveyor.log` around the reported parcel-ready time to separate station readiness from robot lifecycle.
- Scheduler task/state DB snapshot showing whether the parcel mission was waiting on the robot, station, or previous command cleanup.
- Network/TCP capture or service logs if the question is transport loss versus app-state bug.
- Recovery evidence: service restart, FSM reset, ack cleanup, command retransmission fix, or post-recovery target acceptance.

## Logs And Files To Inspect

- `log/d_logs/all/all.log`: search `ack timeout`, robot name, and event id.
- `log/d_logs/<robot>/<robot>.log`: search `REACHED AT`, `GLOBAL DESTINATION REACHED`, `update_and_send_dispatch_event`, `handle_dispatch_event_ack confirmed`, and `update_next_distance: global reached`.
- `log/d_logs/instructor_server_tcp/instructor_server_tcp.log`: search repeated `send` lines for the same `target_reached_event`.
- Station `sort_conveyor.log`: search `ready to aboard shuttle`, `package passed sensor_id`, `pack_num`, `package pop out of queue`, `scan_trigger_on`, and `scan_trigger_off`.
- UI/video assets: use them to confirm parcel presence and robot/station identity, not to infer ack state.

## Likely Causes

- Missing or dropped event ack for `target_reached_event`.
- Dispatcher or robot-side command lifecycle state mismatch after an idempotent same-target command.
- TCP/instructor channel degradation that allows repeated sends but not a valid ack path.
- Service/FSM state stuck in `global_reached` until reset or restart.

## Exclusion Checks

- Do not replace motors, drives, DM cameras, or CAN nodes unless the same timestamp has motion/CAN/DM errors.
- Do not blame station scan/light-curtain failures solely because `scan_trigger_on/off() failed` appears; prove the scanner failure blocked mission creation or station release.
- Do not merge this with "robot loaded a parcel but does not leave station" unless logs show the robot actually picked up the parcel.
- Do not treat repeated station package readiness as proof that dispatch generated a valid new robot command.
- Do not close the case without finding where the unacknowledged event was created, whether it was confirmed, and what cleared it.

## Confirmed Examples

- `m123-pt-0030`: M003L did not come to receive a station-2 parcel around `2026-04-01 17:30:35`. Logs show it had reached `HT2 @ 3.023`, generated `target_reached_event` id `1775034146716`, then the dispatcher repeatedly resent that same event and logged ack timeouts. Robot-side logs around the symptom window show `update_next_distance: global reached`, while station logs show packages were still being tracked and becoming ready to board shuttle.

## Unresolved Examples

- `m123-pt-0030`: local evidence does not prove whether the missing ack was due to transport loss, receiver logic, scheduler state, or a process restart. No code fix or packet capture is local.

## Specialist Routing

- Start with `scheduler-traffic` for target-reached lifecycle, mission advancement, station/robot assignment, and previous-command cleanup.
- Add `embedded-software` when robot-side FSM state, process restart, or app command handling must be inspected.
- Add `network-infra` if TCP/instructor communication shows asymmetric send/ack behavior or connection instability.
- Add `vision-media` only to confirm parcel presence, station number, and robot physical position.
