# M123 Feeder Exception Lift Continues Version Skew Recovery Stall

source_set: `m123-pt-0150`
case_count: 1 M123 Mini Pro feeder/lift exception recovery case
status: runtime routing rules for M123 site-2 feeder upper-car light-curtain plus multi-package alarms where central-control and feeder versions do not share the same abnormal-recovery branch

## Symptoms

- M123 / Mini Pro site 2 feeder has a parcel entering the lift module.
- At `2026-06-08 11:54:12`, the upper-car / lift-entry light curtain is triggered while the lift is moving.
- UI reports both `提升机移动时上车段光幕传感器触发` and `供包机多包`.
- Pressing the recovery button does not make the feeder or lift module move.
- Log screenshot shows station/conveyor errors and dispatch recovery attempting but not clearing the station state.

## Fault Tree

1. Confirm the combined alarm pattern.
   - Source symptom says site 2 had a parcel entering the lift module at `11:54:12`.
   - The UI simultaneously reported `提升机移动时上车段光幕传感器触发` and `供包机多包`.
   - Recovery button did not move either the feeder or the lift module.
2. Inspect station/conveyor error propagation.
   - Local screenshot of `all-logs-2026-06-08.log` shows `M123-SITE-2-CONVEYOR: receive-conveyor-error: CONVEYOR_EVENT_0X01`.
   - The same screenshot then shows `CONVEYOR_EVENT_0X01,CONVEYOR_EVENT_0X10`.
   - It also shows `Shuttle is not at Site, shuttleIsAt: false`.
3. Inspect dispatch/recovery behavior after the station error.
   - Screenshot shows `setMissionToTargetShuttle: no targetShuttle`.
   - `J42A60MN` returns `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME`.
   - Later `J42A60MN dispatchingShuttleOnShuttleArrive, site has errors: ["CONVEYOR_EVENT_0X01","CONVEYOR_EVENT_0X10"], try empty loop`.
   - It then logs `has single origin point, skip send empty loop` and `shuttle errorReturn`.
4. Distinguish this from a pure light-curtain or package-length issue.
   - The source root analysis says central-control version and feeder version are mismatched.
   - Required recovery is to merge the central-control branch `供包机发生异常时提升机上的包裹继续运行`, then retest.
5. Treat the local text log attachment as mismatched evidence.
   - Local file `assets/m123-pt-0150/retry-source-P3bpbPZrqo0K5VxsirVc0ug0npc.47` is a 2026-05-06 manualpace log and does not contain the 2026-06-08 11:54 window or screenshot terms.
   - Use it only as an evidence-gap marker for this case, not as proof of the 6月8日 fault.

## Evidence Needed

- Raw `all-logs-2026-06-08.log` around `2026-06-08T11:54:11` to `11:54:14`, not only screenshot.
- Feeder controller logs for site 2 around the same timestamp, including upper-car light-curtain state and multi-package detection.
- Central-control and feeder software versions, branches, and commit IDs.
- Code diff or merge proof for `供包机发生异常时提升机上的包裹继续运行`.
- Post-merge retest proving the feeder/lift can recover after the same upper-car light-curtain plus multi-package condition.
- Station/shuttle state snapshot showing why `setMissionToTargetShuttle` had no target shuttle and why `single origin point` blocked empty-loop recovery.

## Logs And Files To Inspect

- Case body: `cases/accepted/m123/0150-JVtlwqR7LiyUz6kGCrkcz6aKn0f-2026-06-08-M123-迷你播Pro-2号供包机上车段光幕触发后-多个报错无法恢复.md`.
- Local screenshot: `assets/m123-pt-0150/retry-image-001-UIE3bG3GEo1J4BxFkpscN9bnnhc.jpg`.
  - Shows `all-logs-2026-06-08.log` around `2026-06-08T11:54:11` to `11:54:13`.
  - Shows parcel barcode `111113`, site 2 conveyor, `setMissionToTargetShuttle: no targetShuttle`, `CONVEYOR_EVENT_0X01`, `CONVEYOR_EVENT_0X10`, `J42A60MN`, `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME`, `site has errors`, and `has single origin point, skip send empty loop`.
- Local mismatched text log: `assets/m123-pt-0150/retry-source-P3bpbPZrqo0K5VxsirVc0ug0npc.47`.
  - 90,498 lines.
  - Covers `2026-05-06T12:51:51` to `2026-05-06T12:57:56`.
  - Repeats `manualpace_load_lift_2belt_controller.c` `PACING_PAUSE`, `LOADING_PAUSE`, `SCANNING_PAUSE`, and `LOADING_ERROR`.
  - Does not contain the local 2026-06-08 incident terms; record as wrong-window evidence.
- Search terms: `m123-pt-0150`, `M123 迷你播Pro 2号供包机`, `上车段光幕`, `提升机移动时上车段光幕传感器触发`, `供包机多包`, `中控版本`, `供包机版本`, `版本不匹配`, `供包机发生异常时提升机上的包裹继续运行`, `CONVEYOR_EVENT_0X01`, `CONVEYOR_EVENT_0X10`, `setMissionToTargetShuttle: no targetShuttle`, `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME`, `site has errors`, `has single origin point`, `skip send empty loop`, `J42A60MN`.

## Likely Causes

- Central-control and feeder versions are out of sync for feeder-abnormal recovery behavior.
- Feeder reports upper-car light-curtain and multi-package errors while the lift/package state still needs controlled continuation or clearing.
- The central-control branch that should let the lift package continue running after feeder abnormal is missing or not merged.
- Station errors then block dispatch/recovery, and empty-loop recovery can be skipped by single-origin-point constraints.

## Exclusion Checks

- Do not route to `target_reached_ack_timeout_global_reached_no_pickup` from generic words such as `有包裹` or `不接货`; this case does not show repeated target-reached ACK timeouts.
- Do not replace the upper-car light curtain solely because it triggered; first verify version compatibility and feeder-abnormal recovery logic.
- Do not merge with M147 coordinate-boundary package-not-found cases unless logs show `package not found on belt`, `belt_end`, and `package_tail` boundary mismatch.
- Do not treat `供包机多包` as the startup stale-cache branch unless this is first delivery after startup with retained package state evidence.
- Do not use the local 2026-05-06 text log as proof for this 2026-06-08 event.

## Confirmed Examples

- `m123-pt-0150`: at `2026-06-08 11:54:12`, site 2 feeder/lift reported both `提升机移动时上车段光幕传感器触发` and `供包机多包`; recovery button did not move the feeder or lift. Source analysis says central-control and feeder versions were mismatched and central control needed to merge `供包机发生异常时提升机上的包裹继续运行`. Local screenshot shows station 2 conveyor errors `CONVEYOR_EVENT_0X01` and `CONVEYOR_EVENT_0X10`, no target shuttle, `J42A60MN` wrong-time return, and empty-loop recovery skipped due single origin point.

## Unresolved Examples

- `m123-pt-0150`: local raw 2026-06-08 all-log text, feeder controller log, version/commit IDs, branch merge diff, station/shuttle state dump, and post-merge retest are not local. The downloaded `.47` log is a mismatched 2026-05-06 log and is recorded as an evidence gap.

## Specialist Routing

- Start with `embedded-software` for feeder/lift abnormal-recovery version compatibility and state-machine behavior.
- Add `scheduler-traffic` for station errors, shuttle target selection, empty-loop recovery, and single-origin-point gating.
- Add `vision-media` for UI/log screenshot inspection and parcel/lift visual state if more images or video become available.
