# M141 Motor Alarm Processing State Stale After Restart

source_set: `m141-pt-0074`
case_count: 1 M141-2 stale motor-alarm lifecycle case
status: runtime routing rules for M141 cases where an old motor alarm remains
visible after reset/restart because the alarm is still in processing state

## Symptoms

- M141/M141-2 has a drive-power cut or similar power event.
- After system reset and restart, the UI still reports an earlier motor alarm.
- The old alarm may remain in `处理中` and cannot be cleared by forced close.
- The visible popup can show an old occurrence time, robot ID, voltage, and
  `继续运行` even while a later batch is active.

## Fault Tree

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

## Evidence Needed

- Alarm/event table row for the `13:42:48` motor error, including status and
  close/force-close history.
- Backend logs around `13:42:48`, `14:19:03`, and `14:30:40`.
- Operation log for `关闭告警`, forced close, reset system status, and restart.
- Robot/motor telemetry proving whether `K22A89MN` still had an active motor
  fault after restart.
- Code diff or release note for the new-version fix.
- Post-fix retest showing old `处理中` alarms are cleared or scoped correctly.

## Logs And Files To Inspect

- Case body:
  `cases/accepted/m141/0074-JKyZwlbj2iH45Pkf7m7cF7QTnkh-2026-06-09-M141-2重新开机后原来的异常错误未被完全清空.md`.
- UI screenshot:
  `assets/m141-pt-0074/001-image-01402a7afd9f.png`.
- Search backend/event logs for `电机报错`, `K22A89MN`, `13:42:48`,
  `14:19:03`, `处理中`, `强制关闭`, `关闭告警`, `141testgroup02`, and
  `141testgroup`.

## Likely Causes

- Alarm status remains in `处理中` across system reset/restart.
- Forced-close path does not transition the stored alarm row to a terminal
  handled/closed state.
- UI notification list or alarm cache continues showing a stale row after
  backend state changes.
- Alarm is still associated with an older batch/order and leaks into a new
  batch session.

## Exclusion Checks

- Exclude Leisai lift homing SDO/PDO branch unless logs contain `PDO enable`,
  `PDO disable`, `can_bus_SDO_write`, or homing-speed timeout evidence.
- Exclude EasyBox stale safety state unless emergency-stop, safety-lock,
  rail-power, EasyBox, or CAN Gateway state is the stale signal.
- Exclude feeder startup disconnect unless startup fails with feeder service
  or app-layer connectivity errors.
- Do not infer a current physical motor fault solely from an old occurrence
  timestamp in the popup.
- Do not claim the new-version fix mechanism without code/release evidence.

## Confirmed Examples

- `m141-pt-0074`: after a `13:42` drive-power cut and a `14:19:03` restart,
  the UI at `14:30:40` still showed `异常：电机报错` for `K22A89MN`, voltage
  `56.88V`, occurrence time `2026-06-09 13:42:48`. Source analysis says the
  error was stuck in `处理中`, forced close could not process it, and a newer
  version fixed the known issue.

## Unresolved Examples

- `m141-pt-0074`: no backend alarm table, operation log, code diff, current
  robot telemetry, or post-fix validation is local. The exact stale-state
  mechanism remains unconfirmed.

## Specialist Routing

- Start with `embedded-software` for alarm lifecycle, reset cleanup,
  force-close behavior, and persistence.
- Add `scheduler-traffic` for batch/order binding and whether stale alarms
  affect new batch execution.
- Use `vision-media` for UI popup and timestamp evidence.
- Add `robot-motion` only if fresh telemetry proves an active motor fault.
