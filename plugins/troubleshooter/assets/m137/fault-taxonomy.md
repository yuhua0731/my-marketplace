# M137 Fault Taxonomy

## `omnisort.m137.shutdown_disabled_grids_load_complete_state_gate`

- Product line: `omnisort`
- Corpus: `m137`
- Primary specialists: `scheduler-traffic`, `embedded-software`
- Secondary specialists: `vision-media`
- Runtime knowledge: `m137/knowledge/shuttle-mode-shutdown-disabled-grids-load-complete-state-gate.md`
- Pattern: in M137 shuttle/test-robot mode, shutdown waits for all robots to become `到达站点`. If the affected robots are on disabled-grid layers, they can remain in `装货完成` with no active task and never satisfy the shutdown gate. During shutdown, only in test robot mode, no-task robots in `装货完成` may need to be treated as `到达站点`; verify disabled layers, task table, and robot state before diagnosing power or motion hardware.

## `omnisort.m137.allcandm_center_offset_default_after_mainboard_replacement`

- Product line: `omnisort`
- Corpus: `m137`
- Primary specialists: `robot-motion`, `vision-media`
- Secondary specialists: `scheduler-traffic`, `embedded-software`, `can-bus`
- Runtime knowledge: `m137/knowledge/allcandm-center-offset-default-after-mainboard-replacement.md`
- Pattern: after mainboard replacement, ALLCAN-DM center-offset config returns to default; during station forced discharge the robot can scan poorly, oscillate after arrival, move slightly sideways, and misalign with the lift module. Restore calibrated center offset, for this case `10` pixels, before treating it as lift mechanical alignment or generic CAN failure.

## `omnisort.m137.safety_light_curtain_recovery_task_state_not_cleared`

- Product line: `omnisort`
- Corpus: `m137`
- Primary specialists: `scheduler-traffic`, `embedded-software`
- Secondary specialists: `vision-media`
- Runtime knowledge: `m137/knowledge/safety-light-curtain-recovery-task-state-not-cleared.md`
- Pattern: when a package at the lift module triggers `安全光栅` / safety-light-curtain recovery, do not reuse feeder-section "lift can continue" assumptions. If the lift module cannot run, clear robot current task, package info, and grid-task state during recovery; otherwise robots remain occupied, feeder assignment starves, and the system may require restart.
