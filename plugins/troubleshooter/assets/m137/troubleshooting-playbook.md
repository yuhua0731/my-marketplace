# M137 Troubleshooting Playbook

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

## M137 ALLCAN-DM Center Offset Default After Mainboard Replacement

Knowledge file: `docs/m137/knowledge/allcandm-center-offset-default-after-mainboard-replacement.md`

### First Checks

1. Check ALLCAN-DM center-offset config first after board replacement.
   - `m137-pt-0154`: source analysis says mainboard replacement caused robot ALLCAN-DM center-offset config to return to default.
   - Default center offset made scan failure more likely and caused the robot to oscillate after arrival.
   - Updating the ALLCAN-DM center-offset config to `10` pixels resolved the issue.
2. Confirm physical alignment symptom.
   - Source says station 1 triggered an exception; during forced discharge, the robot moved left a short distance after arriving.
   - This caused robot and lift module position mismatch.
3. Separate DM offset from generic dirty-floor/no-read cases.
   - There is no source evidence of dirty floor code.
   - The known fix is a center-offset calibration value, not floor-code replacement.
4. Keep scheduler context for forced-discharge reproduction.
   - Forced discharge may expose arrival-path and scan-window sensitivity that normal running does not show.
   - Collect command labels and station/slot context before changing software flow.

### Evidence

- Before/after ALLCAN-DM center-offset config, including default value and final `10` pixel value.
- DM image/decode logs around station 1 forced discharge at about `2026-06-11 10:59`.
- Robot localization/motion logs showing arrival, sideways correction, oscillation, and final pose.
- RCS/WRS command timeline for exception trigger and forced-discharge path.
- Mainboard replacement record and config restore checklist.
- Post-fix video or repeated forced-discharge verification after setting the offset to `10` pixels.

### Exclusions

- Do not blame lift mechanical alignment before checking robot camera center-offset after mainboard replacement.
- Do not merge with dirty floor-code loss unless there is image/log evidence of floor-code contamination or low scan count unrelated to center offset.
- Do not treat `system_area: CAN` as proof of CAN fault; this is primarily vision/localization calibration.
- Do not close without repeated station-1 forced-discharge verification after the offset is set to `10` pixels.

### Examples

- `m137-pt-0154`: M137 station 1 exception forced discharge caused the robot to move left after arrival and misalign with the lift module. Source analysis says mainboard replacement left ALLCAN-DM center offset at default, increasing scan failure and arrival oscillation. Updating center offset to `10` pixels solved the problem.

- `m137-pt-0154`: missing DM images/logs, exact before/after config dump, robot motion logs, forced-discharge command timeline, mainboard replacement record, and post-fix verification video.

## M137 Safety-light-curtain Recovery Leaves Robot And Grid Task Occupied

Knowledge file: `docs/m137/knowledge/safety-light-curtain-recovery-task-state-not-cleared.md`

### First Checks

1. Confirm the abnormal source.
   - In `m137-pt-0152`, source text says the package triggered a safety-light-curtain error at the lift module around `2026-06-11 09:58`.
   - This belongs to the "lift module unable to run" class.
2. Separate feeder-section abnormal from lift-module abnormal.
   - Existing business logic allowed the lift module to keep running after feeder-section errors.
   - Source analysis says applying the same behavior to lift-module safety-light-curtain errors conflicts with reality, because the lift module cannot continue.
3. Inspect stale task and grid-task state after recovery.
   - Source says after the alarm was cleared, robot current task and grid task were not reset.
   - The robot stayed occupied and could not receive new package tasks.
4. Inspect system-level starvation.
   - When every robot is stale-occupied, the feeder stops because no robot is available.
   - Restart clears the stale state, but the proper fix is recovery cleanup for lift-module-unable-to-run errors.
5. Verify the corrected branch.
   - Source follow-up says verification passed after adding the same cleanup handling for lift-module-unable-to-run errors.

### Evidence

- RCS/scheduler logs around `2026-06-11 09:58`, including safety-light-curtain alarm, recovery command, robot assignment, and task cleanup.
- Feeder/lift controller logs confirming the lift-module safety-light-curtain trigger and whether the lift was runnable.
- Robot current-task table before alarm, after alarm cleared, and after fix.
- Grid-task / wall-task table before alarm, after alarm cleared, and after fix.
- Code diff showing the cleanup branch for lift-module-unable-to-run errors.
- Post-fix retest proving the same alarm can be recovered and the robot accepts a new package without device restart.

### Exclusions

- Do not replace the safety-light-curtain sensor just because it triggered; first determine whether it was a real obstruction and whether recovery cleanup ran.
- Do not solve by normalizing restart as the recovery action; restart only proves state can be cleared globally.
- Do not route to M137 shutdown-disabled-grid logic unless the symptom is shutdown stuck and disabled layers/grid state are involved.
- Do not route to M137 ALLCAN-DM center offset unless forced-discharge position offset, scan failure, or sideways motion appears.
- Do not use feeder-section continuation logic when the abnormal says the lift module itself cannot run.

### Examples

- `m137-pt-0152`: around `2026-06-11 09:58`, a package at the lift module triggered a safety-light-curtain alarm. After recovery, robot current task and grid-task state were not reset; the robot stayed occupied and could not accept new package tasks. When all robots were occupied, the feeder stopped and required restart. Source analysis says lift-module-unable-to-run errors must run the same cleanup handling needed to clear robot package/task state, and follow-up says verification passed.

- `m137-pt-0152`: local evidence lacks raw scheduler logs, feeder/lift controller logs, before/after task table snapshots, code diff, and post-fix retest logs. Video frames confirm field UI/equipment context but not exact popup text or task-table values.

## M137 Shuttle-mode Shutdown Blocked By Disabled Grids And Load-complete State Gate

Knowledge file: `docs/m137/knowledge/shuttle-mode-shutdown-disabled-grids-load-complete-state-gate.md`

### First Checks

1. Confirm shutdown is waiting on robot arrival state.
   - Source says shutdown completes only when all robots are `到达站点`.
   - Local UI image at `2026-06-10 13:15:24` shows M137 `系统状态: 正在关机`.
2. Inspect layer/grid availability.
   - Source says the two robots' layers have grids disabled and only corresponding abnormal grids are open.
   - Local chat screenshot says layers 37 and 38 were disabled because the project only needed the middle three layers.
3. Inspect mode-specific robot state transition.
   - In test robot mode, after a robot reaches a grid, the state is checked as `装货完成`, not directly `到达格口` / `到达站点`.
   - During shutdown, disabled grids prevent the robot state from transitioning from `装货完成` to `到达站点`.
4. Apply the source fix branch.
   - In shutdown flow, only under test robot mode, convert robots that are `装货完成` and have no task directly to `到达站点`.
   - This lets robots on disabled-grid layers finish shutdown.

### Evidence

- Shutdown/RCS logs around `2026-06-10 13:13` to `13:15`, including robot IDs, target shutdown positions, and state transitions.
- Grid/layer configuration showing layers 37 and 38 disabled and abnormal grids still enabled.
- Robot task table proving the two affected robots have no active task when in `装货完成`.
- State-machine code or logs for test robot mode shutdown, especially `装货完成` -> `到达站点`.
- Post-fix shutdown retest with disabled layers still configured.

### Exclusions

- Do not diagnose power, reboot, or battery shutdown failure unless logs show robot power loss, low voltage, or reboot.
- Do not diagnose robot motion hardware before checking whether the target layer's grids are disabled.
- Do not treat open abnormal grids as equivalent to normal shutdown positions; verify the shutdown state gate.
- Do not apply the `装货完成` -> `到达站点` shortcut outside test robot mode or while the robot still has an active task.

### Examples

- `m137-pt-0076`: M137 shuttle-mode shutdown failed at about `2026-06-10 13:13`; two robots did not reach specified shutdown positions. Source analysis says their layers' grids were disabled and only abnormal grids were open. In test robot mode, disabled grids blocked transition from `装货完成` to `到达站点`, so shutdown stayed in progress. The fix makes no-task robots in `装货完成` become `到达站点` during shutdown only in test robot mode.

- `m137-pt-0076`: local evidence lacks raw shutdown logs, affected robot IDs, grid config export, robot task table, state-machine code diff, and post-fix shutdown retest. The local evidence is source text plus UI/chat screenshots.
