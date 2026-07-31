# M137 Fault Taxonomy

## `omnisort.m137.shutdown_disabled_grids_load_complete_state_gate`

- Product line: `omnisort`
- Corpus: `m137`
- Primary specialists: `scheduler-traffic`, `embedded-software`
- Secondary specialists: `vision-media`
- Runtime knowledge: `m137/knowledge/shuttle-mode-shutdown-disabled-grids-load-complete-state-gate.md`
- Pattern: M137 shutdown can fail to converge when the coordinator requires `到达站点`, grid filtering leaves no legal shutdown target, or a test-mode robot remains represented as `装货完成`. Reconstruct each robot's target eligibility, physical pose, task/command ownership, mode, state contract, and blocker reason. Treat `装货完成` as shutdown-equivalent only under a fresh, generation-scoped, idle and physically safe predicate; do not mutate operational state from one status field or read the UI `0/2` supply count as robot-arrival progress.

## `omnisort.m137.allcandm_center_offset_default_after_mainboard_replacement`

- Product line: `omnisort`
- Corpus: `m137`
- Primary specialists: `robot-motion`, `vision-media`
- Secondary specialists: `scheduler-traffic`, `embedded-software`, `can-bus`
- Runtime knowledge: `m137/knowledge/allcandm-center-offset-default-after-mainboard-replacement.md`
- Pattern: after mainboard replacement, the source reports that ALLCAN-DM center-offset config returned to default; during station forced discharge the robot then scanned poorly, corrected after arrival, and misaligned with the lift module. Verify the project baseline plus stored/effective runtime value and DM decode before mechanical changes. `10` pixels is the source-reported M137 remedy, not a universal product setting; the current video does not independently prove robot-only oscillation.

## `omnisort.m137.safety_light_curtain_recovery_task_state_not_cleared`

- Product line: `omnisort`
- Corpus: `m137`
- Primary specialists: `scheduler-traffic`, `embedded-software`
- Secondary specialists: `vision-media`
- Runtime knowledge: `m137/knowledge/safety-light-curtain-recovery-task-state-not-cleared.md`
- Pattern: when a parcel at the lift module triggers `安全光栅` / safety-light-curtain recovery, keep alarm acknowledgement, physical obstruction, lift readiness, parcel disposition, and logical ownership separate. Choose a generation-scoped resume or abort path; never blindly clear state. An abort must safely reconcile robot task, parcel owner, grid reservation, station/lift state, and pending scheduler work atomically or idempotently before releasing resources. Stale ownership can starve feeder assignment, while restart success and `已验证通过` do not prove causal closure.
