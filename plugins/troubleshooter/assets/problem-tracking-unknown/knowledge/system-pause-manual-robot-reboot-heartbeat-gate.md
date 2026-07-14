# System Pause Manual Robot Reboot Heartbeat Gate

source_set: `problem-tracking-unknown-pt-0153`
case_count: 1 system-pause manual robot reboot availability case
status: runtime routing rules for cases where an operator pauses the system, manually power-cycles a robot, resumes the system, and the robot stays unavailable until a later command timeout

## Symptoms

- System is powered on and paused by the operator.
- Operator manually turns off a robot for a few seconds and turns it back on.
- Robot indicator light becomes green.
- Operator resumes the system.
- UI has no immediate error.
- When a parcel reaches the affected robot/layer, the robot does not receive it.
- Several minutes later the UI reports `END CMD TIMEOUT ERROR`.

## Fault Tree

1. Confirm the pause/manual-reboot precondition.
   - Manual robot power cycle occurs while the system is paused.
   - Resume happens after the robot indicator light turns green.
   - Do not treat this as an unexplained reboot until logs contradict the operator step.
2. Confirm late command timeout.
   - Screenshot shows robot `K16A36MN`.
   - Error is `END CMD TIMEOUT ERROR`.
   - Message includes `seq: 148033` and `timeout: 600s`.
   - Occurrence time is `2026-06-11 11:37:09`, about five minutes after the reported event window.
3. Inspect heartbeat/offline detection.
   - Source solution uses robot `HEALTH_EVENT` as heartbeat.
   - Expected heartbeat cadence: every 3 seconds.
   - Loss threshold: no heartbeat within 9 seconds means heartbeat lost.
   - Operator should receive a popup and acknowledge it.
4. Inspect startup/resume gates.
   - Final startup procedure: check heartbeat, check voltage, remove robot reboot step, release emergency stop, check state `IDLE`.
   - Green light alone is not sufficient readiness proof.
5. Decide reconnect policy.
   - Source follow-up says robot reconnection is intentionally not developed for this scenario.
   - Operational recovery is reboot or contact development if this unsupported operation causes failure.

## Diagnostic Rules

- For pause/resume after manual robot reboot, route to heartbeat/offline gating before physical pickup, generic command timeout, or robot mechanical branches.
- Preserve pause timestamp, power-cycle timestamp, resume timestamp, affected robot ID, layer/station, last `HEALTH_EVENT`, voltage state, `IDLE` state, command `seq`, and first alarm timestamp.
- Treat `END CMD TIMEOUT ERROR` as a late discovery signal; the useful fix is earlier heartbeat/offline detection.
- Verify `HEALTH_EVENT` cadence and 9-second loss threshold before claiming the new protection works.
- If the robot indicator is green but heartbeat or `IDLE` is missing, keep the robot unavailable and block or warn before issuing package-receive commands.

## Evidence Needed

- Robot heartbeat history before pause, during manual power cycle, after reboot, and after resume.
- Scheduler command logs for `seq: 148033`, including creation time, command type, target layer, and timeout path.
- Robot NXP/system logs proving reboot/reconnect lifecycle.
- UI event logs showing whether pre-fix heartbeat/offline warning was absent.
- Post-fix retest showing the heartbeat-lost popup appears within the 9-second threshold.

## Logs And Files To Inspect

- Case body: `cases/accepted/problem-tracking-unknown/0153-WMbrw7tbGiDPKgkPzGGccasrnRd-2026-06-11系统开机暂停的情况下手动重启机器人-恢复暂停后机器人不可用.md`.
- Local image: `assets/problem-tracking-unknown-pt-0153/retry-image-001-McMTbK3CQoBZiQx7uXqcWtTdnYe.png`.
  - 2876 x 1718 PNG.
  - Shows operation desk error dialog: `END CMD TIMEOUT ERROR`, robot `K16A36MN`, `seq: 148033`, `timeout: 600s`, occurrence `2026-06-11 11:37:09`.
- Local image: `assets/problem-tracking-unknown-pt-0153/retry-image-002-BD4ybYp3MoE8BFxa1uscsIxWneb.png`.
  - 1852 x 100 PNG.
  - Shows later warning summary at `2026-06-16 13:52:06`: `机器人因心跳丢失而离线`.
- Search terms: `problem-tracking-unknown-pt-0153`, `系统开机暂停`, `手动重启机器人`, `恢复暂停`, `机器人不可用`, `END CMD TIMEOUT ERROR`, `K16A36MN`, `seq: 148033`, `timeout: 600s`, `HEALTH_EVENT`, `心跳丢失`, `机器人因心跳丢失而离线`, `3s`, `9s`, `IDLE`.

## Likely Causes

- System pause/resume flow trusted a local/visual robot state and did not require fresh heartbeat before issuing commands.
- Manual robot power cycle during pause caused robot connectivity or command-channel state to be lost while the UI did not immediately surface the offline condition.
- The absence of a heartbeat gate let the next package command wait until the long command timeout path.

## Exclusion Checks

- Do not diagnose physical receiving failure before proving the robot is online, heartbeating, powered, and `IDLE` after resume.
- Do not treat green indicator light as equivalent to scheduler command readiness.
- Do not diagnose unexplained robot reboot/power instability when the operator intentionally power-cycled the robot.
- Do not route to `QUEUE RESET` unless logs show queue reset or task lock failure; this case's visible symptom is robot heartbeat/offline and command timeout.
- Do not assume automatic reconnect is expected; this case's final decision explicitly does not develop robot reconnect for this unsupported operation.

## Confirmed Examples

- `problem-tracking-unknown-pt-0153`: during system pause, an operator manually powered a robot off for about 3 seconds and powered it on again. After the robot indicator became green and the system was resumed, the UI initially had no error. When a parcel reached the affected layer, the robot did not receive it; screenshot later shows `END CMD TIMEOUT ERROR` for `K16A36MN`, `seq: 148033`, `timeout: 600s`. Final solution adds `HEALTH_EVENT` heartbeat detection with a 3-second cadence and 9-second missing-heartbeat threshold.

## Unresolved Examples

- `problem-tracking-unknown-pt-0153`: no raw heartbeat logs, scheduler command logs, robot reboot logs, exact target layer, or post-fix retest logs are local.

## Specialist Routing

- Start with `scheduler-traffic` for pause/resume gating, command timeout, and package-receive command lifecycle.
- Add `embedded-software` for robot `HEALTH_EVENT`, voltage, reboot, and `IDLE` state readiness.
- Add `vision-media` for UI screenshots and operator-facing alarm proof.
- Add `network-infra` only if heartbeat loss aligns with AP/MQTT/network evidence.
