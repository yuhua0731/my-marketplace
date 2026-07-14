# M137 Safety-light-curtain Recovery Leaves Robot And Grid Task Occupied

source_set: `m137-pt-0152`
case_count: 1 M137 lift-module safety-light-curtain recovery case
status: runtime routing rules for M137 cases where a lift-module safety-light-curtain alarm is cleared but robot current task and grid task are not reset, leaving robots occupied and feeder flow stopped

## Symptoms

- M137 package reaches the lift module and triggers a safety-light-curtain / `安全光栅` alarm.
- After the alarm is cleared, the robot current task and grid-task state are not reset.
- The affected robot remains occupied and cannot take a new package task.
- If all robots become occupied by this stale state, the feeder stops and cannot recover automatically.
- A full device restart may be used as a workaround, but it is not the desired recovery path.

## Fault Tree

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

## Evidence Needed

- RCS/scheduler logs around `2026-06-11 09:58`, including safety-light-curtain alarm, recovery command, robot assignment, and task cleanup.
- Feeder/lift controller logs confirming the lift-module safety-light-curtain trigger and whether the lift was runnable.
- Robot current-task table before alarm, after alarm cleared, and after fix.
- Grid-task / wall-task table before alarm, after alarm cleared, and after fix.
- Code diff showing the cleanup branch for lift-module-unable-to-run errors.
- Post-fix retest proving the same alarm can be recovered and the robot accepts a new package without device restart.

## Logs And Files To Inspect

- Case body: `cases/accepted/m137/0152-QpHxwF6odisG6okC1y7ckVDynfd-2026-06-11-M137触发安全光栅报错恢复后任务不清空-导致机器人一直被占用无法进行新任务.md`.
- Local video: `assets/m137-pt-0152/retry-source-H8u1b8RyOodFFDxumMYcIp5nnvg.mov`.
- Extracted representative frames:
  - `training/m137/evidence-frames/m137-pt-0152/frame-00.0s.jpg`
  - `training/m137/evidence-frames/m137-pt-0152/frame-05.0s.jpg`
  - `training/m137/evidence-frames/m137-pt-0152/frame-10.0s.jpg`
  - `training/m137/evidence-frames/m137-pt-0152/frame-15.0s.jpg`
- Search terms: `安全光栅`, `光栅触发`, `提升模组无法运行`, `机器人当前任务`, `格口任务`, `机器人被占用`, `供包机停止运行`, `无法自行恢复`, `M137-SITE-1`.
- In task tables, compare robot occupied status, current task id, package id, grid/wall task id, and station parcel state across recovery.

## Likely Causes

- Recovery logic handles feeder-section errors as lift-continuable and does not clear robot package/task state.
- Lift-module safety-light-curtain errors are different: the lift cannot continue, so stale robot and grid-task state must be cleared.
- Missing cleanup leaves robot occupancy and grid task attached to a package that can no longer progress.
- Once every robot is stale-occupied, feeder assignment starves and stops.

## Exclusion Checks

- Do not replace the safety-light-curtain sensor just because it triggered; first determine whether it was a real obstruction and whether recovery cleanup ran.
- Do not solve by normalizing restart as the recovery action; restart only proves state can be cleared globally.
- Do not route to M137 shutdown-disabled-grid logic unless the symptom is shutdown stuck and disabled layers/grid state are involved.
- Do not route to M137 ALLCAN-DM center offset unless forced-discharge position offset, scan failure, or sideways motion appears.
- Do not use feeder-section continuation logic when the abnormal says the lift module itself cannot run.

## Confirmed Examples

- `m137-pt-0152`: around `2026-06-11 09:58`, a package at the lift module triggered a safety-light-curtain alarm. After recovery, robot current task and grid-task state were not reset; the robot stayed occupied and could not accept new package tasks. When all robots were occupied, the feeder stopped and required restart. Source analysis says lift-module-unable-to-run errors must run the same cleanup handling needed to clear robot package/task state, and follow-up says verification passed.

## Unresolved Examples

- `m137-pt-0152`: local evidence lacks raw scheduler logs, feeder/lift controller logs, before/after task table snapshots, code diff, and post-fix retest logs. Video frames confirm field UI/equipment context but not exact popup text or task-table values.

## Specialist Routing

- Start with `scheduler-traffic` for robot current task, grid-task state, package assignment, recovery cleanup, and feeder starvation.
- Add `embedded-software` for lift/feeder controller alarm semantics and application recovery branches.
- Add `vision-media` for the local video and physical package/lift-module context.
