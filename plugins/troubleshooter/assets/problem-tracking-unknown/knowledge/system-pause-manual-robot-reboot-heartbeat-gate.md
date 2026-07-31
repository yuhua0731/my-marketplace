# Pause/Power-Cycle/Resume Robot Readiness Gate

source_set: `problem-tracking-unknown-pt-0153`
case_count: 1
status: runtime guidance for a deliberately power-cycled robot that appears visually ready after system resume but remains unavailable until a later command timeout

## Symptoms

- The system is running, then an operator pauses it.
- While paused, the operator powers one robot off briefly and back on.
- The robot indicator becomes green and the operator resumes the system.
- No immediate error is reported by the operator.
- A later package command reaches that robot/layer, the robot does not receive, and the UI eventually reports `END CMD TIMEOUT ERROR`.

## Evidence Boundary

- Directly observed: a later operation-desk popup shows `END CMD TIMEOUT ERROR`, robot `K16A36MN`, `seq: 148033`, `timeout: 600s`, and occurrence `2026-06-11 11:37:09`.
- Directly observed: a separate later alert row at `2026-06-16 13:52:06` says `机器人因心跳丢失而离线`.
- Source claim: the pause/power-cycle/green-indicator/resume sequence produced no immediate error and later no receive action.
- Source-defined policy: `HEALTH_EVENT` every 3 seconds, heartbeat loss after 9 seconds without one, operator notification, and startup checks for heartbeat, voltage, and `IDLE`.
- Not proven: exact heartbeat samples, threshold enforcement, scheduler gate, command start/timeout calculation, transport layer, same-scenario post-change result, or root cause.

## Fault Tree

1. Establish the intentional operation timeline.
   - Record pause, robot power-off/on, green indication, resume, package arrival, command creation, and first alarm.
   - Do not relabel an intentional power cycle as an unexplained reboot.
2. Prove robot runtime readiness beyond LED color.
   - Require boot completion, acceptable voltage, fresh heartbeat, `IDLE`, session/command-channel readiness, and scheduler-online state.
3. Trace heartbeat end to end.
   - Align robot-emitted `HEALTH_EVENT`, network/session transport, scheduler last-seen state, offline transition, and UI alert.
   - Verify configured cadence and loss threshold instead of inferring them from documentation.
4. Inspect pause/resume gating.
   - Determine whether power cycling invalidates stale online/readiness state.
   - Block queued and new package commands until fresh post-reboot readiness checks pass.
5. Trace the command lifecycle.
   - Preserve command ID, type, target layer, create/dispatch/ack/end times, timeout configuration, and final error.
   - Resolve narrative elapsed time separately from displayed timeout configuration.
6. Verify alert and recovery behavior.
   - Check detection time, operator notification, acknowledgement, task suppression, recovery action, and state after recovery.
7. Separate transport/process alternatives.
   - Robot boot/process, power, AP/network/MQTT, scheduler session, stale cache/state, and command-channel loss can all suppress heartbeat or readiness.
8. Verify policy and regression closure.
   - Exercise normal, pause-only, power-cycle-only, combined pause/power-cycle/resume, restart, and repeated-cycle paths under the supported reconnect policy.

## Diagnostic Rules

- Green robot indication is not scheduler readiness. Require fresh heartbeat, voltage, `IDLE`, session, and command-channel evidence before dispatch.
- Pause/resume must invalidate or revalidate robot availability after a power cycle before releasing queued or new work.
- Correlate one robot ID and command ID across power, heartbeat, scheduler online state, dispatch, acknowledgement, timeout, alert, and recovery.
- Treat 3-second `HEALTH_EVENT` and 9-second loss detection as source-defined requirements until code/config and timestamped samples prove them.
- Treat `END CMD TIMEOUT ERROR` as a late command boundary, not a root cause or a reason to tune timeout first.
- An alert screenshot proves presentation only; verify detection timing, task gating, acknowledgement, and recovery separately.
- Investigate AP/network/MQTT only when heartbeat loss aligns with transport evidence; missing heartbeat alone does not locate the fault.
- Preserve the explicit reconnect product decision; do not silently add automatic reconnect when the supported policy excludes it.

## Evidence Needed

- Exact pause, power-off/on, green-indicator, resume, package-arrival, command-create, and first-alarm timestamps.
- Raw `HEALTH_EVENT` send/receive history, scheduler last-seen state, offline transition, configured cadence, and threshold implementation.
- Robot boot/NXP logs, voltage, `IDLE`, session/reconnect, MQTT/network, and command-channel state.
- Scheduler records for the affected command: type, target, create/dispatch/ack/end times and timeout calculation.
- UI event history before and after the change, including alert details, acknowledgement, task suppression, and recovery.
- Post-change reproduction across normal, pause-only, power-cycle-only, combined, restart, and repeated-cycle paths.

## Logs And Files To Inspect

- Robot `HEALTH_EVENT`, boot, power/voltage, state, session, and command-channel logs.
- Scheduler robot registry/last-seen/offline transitions and command lifecycle records keyed by robot and command ID.
- AP, network, MQTT, or transport logs only for the same robot and time window.
- UI alert/event logs with detection, presentation, acknowledgement, and task-gate timestamps.
- Exact build/configuration for heartbeat cadence, loss threshold, resume gate, reconnect policy, and timeout semantics.

## Likely Causes

- Strong candidate: stale or insufficient robot-readiness state survived pause/resume and allowed dispatch before fresh post-reboot heartbeat/`IDLE`/session evidence.
- Competing branch: robot boot, power, process, or command channel was not ready despite a green indicator.
- Competing branch: heartbeat was emitted but lost in network/session transport or not reflected in scheduler state.
- Competing branch: command target/lifecycle or stale scheduler state, rather than heartbeat itself, produced the timeout.
- Product-policy branch: unsupported manual power cycling has no automatic reconnect path and requires explicit recovery.

## Exclusion Checks

- Do not treat intentional power cycling as spontaneous reboot or power instability.
- Do not equate green indication with heartbeat, scheduler-online, `IDLE`, or command readiness.
- Do not diagnose physical receiving mechanics before proving online/readiness and command dispatch.
- Do not call heartbeat loss the confirmed command-timeout root cause without aligned robot, transport, scheduler, and command logs.
- Do not route to network/AP/MQTT first without transport or multi-robot evidence.
- Do not infer actual elapsed time from `timeout: 600s`; correlate command creation and timeout semantics.
- Do not claim the 3s/9s gate, task block, acknowledgement, or post-change success from a heartbeat-loss summary row alone.
- Do not assume automatic reconnect is required when the recorded product decision excludes it.
- Read timestamps from original pixels; generated descriptions may confuse popup occurrence and screenshot-header times.

## Confirmed Examples

- A later popup records `END CMD TIMEOUT ERROR` for `K16A36MN`, `seq: 148033`, `timeout: 600s`, occurrence `11:37:09`. A separate later UI row records robot offline due to heartbeat loss. Together they justify readiness/heartbeat gating as the first diagnostic path, but do not establish causal linkage or post-change success.

## Unresolved Examples

- Exact operation and command timestamps, heartbeat samples, threshold enforcement, robot/session state, command lifecycle, product identity, reconnect requirement, and post-change reproduction remain unknown.

## Specialist Routing

- Start with `scheduler-traffic` for pause/resume availability gates and command lifecycle.
- Add `embedded-software` for robot boot, heartbeat, voltage, state, and command-channel readiness.
- Add `vision-media` for exact UI timestamps and alert-boundary evidence.
- Add `network-infra` only when same-window transport evidence supports that branch.
