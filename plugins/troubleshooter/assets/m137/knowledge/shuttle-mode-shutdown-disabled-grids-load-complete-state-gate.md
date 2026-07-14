# M137 Shuttle-mode Shutdown Blocked By Disabled Grids And Load-complete State Gate

source_set: `m137-pt-0076`
case_count: 1 M137 shuttle-mode shutdown case
status: runtime routing rules for M137 shutdown failure where robots on disabled-grid layers stay in load-complete state and never become arrived-at-site

## Symptoms

- M137 runs in shuttle mode.
- Operator clicks shutdown at about `2026-06-10 13:13`.
- Shutdown remains in progress and fails because two robots do not reach the expected shutdown positions.
- The affected robots are on layers where normal grids are disabled; only the corresponding abnormal grids remain open.
- UI may show the system status as `正在关机`.

## Fault Tree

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

## Evidence Needed

- Shutdown/RCS logs around `2026-06-10 13:13` to `13:15`, including robot IDs, target shutdown positions, and state transitions.
- Grid/layer configuration showing layers 37 and 38 disabled and abnormal grids still enabled.
- Robot task table proving the two affected robots have no active task when in `装货完成`.
- State-machine code or logs for test robot mode shutdown, especially `装货完成` -> `到达站点`.
- Post-fix shutdown retest with disabled layers still configured.

## Logs And Files To Inspect

- Case body: `cases/accepted/m137/0076-OHuwwrnRGiML6UkJFA3c1Qb3nVh-2026-06-10-M137出现关机失败.md`.
- Local image: `assets/m137-pt-0076/001-image-bb3ffc606268.jpg`.
  - Shows M137 UI at `2026-06-10 13:15:24`.
  - UI indicates shutdown in progress, with `系统状态: 正在关机`.
- Local image: `assets/m137-pt-0076/002-image-385ccddf245b.png`.
  - Chat at `13:38` confirms layers `37` and `38` grids were disabled because the project only wanted the middle three layers.
- Search terms: `m137-pt-0076`, `M137出现关机失败`, `穿梭车模式`, `关机失败`, `正在关机`, `指定关机位`, `37和38层`, `格口被禁用`, `异常口`, `测试机器人模式`, `装货完成`, `到达站点`, `没有任务的机器人`.

## Likely Causes

- Shutdown completion waits for all robots to be marked `到达站点`.
- In test robot mode, robots on disabled-grid layers can remain in `装货完成` because their normal grid destination is disabled.
- Since they have no task but do not transition to `到达站点`, shutdown stays in progress.

## Exclusion Checks

- Do not diagnose power, reboot, or battery shutdown failure unless logs show robot power loss, low voltage, or reboot.
- Do not diagnose robot motion hardware before checking whether the target layer's grids are disabled.
- Do not treat open abnormal grids as equivalent to normal shutdown positions; verify the shutdown state gate.
- Do not apply the `装货完成` -> `到达站点` shortcut outside test robot mode or while the robot still has an active task.

## Confirmed Examples

- `m137-pt-0076`: M137 shuttle-mode shutdown failed at about `2026-06-10 13:13`; two robots did not reach specified shutdown positions. Source analysis says their layers' grids were disabled and only abnormal grids were open. In test robot mode, disabled grids blocked transition from `装货完成` to `到达站点`, so shutdown stayed in progress. The fix makes no-task robots in `装货完成` become `到达站点` during shutdown only in test robot mode.

## Unresolved Examples

- `m137-pt-0076`: local evidence lacks raw shutdown logs, affected robot IDs, grid config export, robot task table, state-machine code diff, and post-fix shutdown retest. The local evidence is source text plus UI/chat screenshots.

## Specialist Routing

- Start with `scheduler-traffic` for shutdown state gates, grid/task availability, and robot state transitions.
- Add `embedded-software` if robot-side state reporting or shutdown command handling must be verified.
- Add `vision-media` for UI and chat screenshot confirmation.
