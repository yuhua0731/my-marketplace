# M137 Shutdown Convergence With Disabled Grids And Load-complete State

source_set: `m137-pt-0076`
case_count: 1 M137 shuttle-mode shutdown case
status: runtime guidance for a shutdown barrier that does not converge when a test-mode robot remains `装货完成` on a disabled-grid layer

## Symptoms

- M137 / OmniSort is in shuttle or test-robot mode.
- Shutdown remains `正在关机` because one or more robots do not satisfy the
  shutdown terminal predicate.
- The source may describe normal grids on the affected layers as disabled,
  with only abnormal grids enabled.
- The blocking robot may be reported as `装货完成` rather than `到达站点`.

## Evidence Boundary

- A direct M137 UI photo at `2026-06-10 13:15:24` shows
  `系统状态: 正在关机` and a shutdown spinner. It corroborates an in-progress
  shutdown, but it does not identify the blocking robots, their states, or the
  cause.
- The same photo's `0/2` value is labelled as the current wave/workstation
  supply count. It is not proof that zero of two robots reached shutdown
  positions.
- A direct `13:38` chat screenshot says layers 37 and 38 were disabled because
  the project wanted only the middle three layers. This is a configuration
  claim, not an effective configuration readback or robot-to-layer mapping.
- The document attributes the stall to `装货完成` not transitioning to
  `到达站点` and proposes treating an idle test-mode robot as arrived. Raw
  logs, task/config snapshots, code, deployment, and a post-change retest are
  absent, so root cause and fix effectiveness remain unconfirmed.

## Fault Tree

1. Reconstruct the shutdown convergence barrier.
   - Capture shutdown request/generation, coordinator state, required terminal
     predicate, and one blocker reason for every robot.
   - Identify the exact robots that fail the barrier; do not infer them from a
     workstation package counter.
2. Check destination eligibility and topology.
   - Snapshot effective normal/abnormal grid enablement, robot layer, assigned
     shutdown target, candidate rejection reasons, and whether an abnormal
     grid is a legal shutdown destination.
   - Separate “no eligible destination” from “destination exists but arrival
     state is not normalized.”
3. Check mode-specific state semantics.
   - Verify the event-time mode and the robot/coordinator state contract for
     `装货完成`, `到达格口`, and `到达站点`.
   - Determine whether `装货完成` is a physical terminal condition, an
     operational task state, or merely a transient status in this build.
4. Check task, command, and physical safety state.
   - Prove no active/pending task, no command or acknowledgement in flight, no
     payload/ownership ambiguity, and a safe stationary physical pose.
   - A status field alone must not authorize an arrived-state substitution.
5. Check snapshot freshness and ownership.
   - Compare config version, mode, task ownership, robot telemetry, scheduler
     projection, and UI time. A stale or split snapshot can create either a
     false blocker or an unsafe false completion.
6. Check transition implementation and convergence.
   - Prefer an explicit shutdown-terminal equivalence predicate over mutating
     the robot's operational state solely to satisfy the coordinator.
   - If a state transition is required, scope it to the current shutdown
     generation and make it guarded, idempotent, auditable, and reversible on
     abort/restart.
7. Retain independent branches.
   - Robot offline, motion failure, power loss, network loss, emergency state,
     lock/reservation, and target rejection remain branches until their direct
     signals are checked.

## Diagnostic Rules

1. Build a per-robot shutdown table: robot ID, layer, target, target
   eligibility, mode, operational state, task/command ownership, physical
   pose, terminal-predicate result, blocker reason, and sample time.
2. Keep four dimensions separate: grid eligibility, physical arrival, task
   lifecycle, and shutdown-orchestrator state. One must not stand in for the
   others.
3. Treat disabled normal grids plus an enabled abnormal grid as a topology
   clue, not proof that a legal shutdown destination exists.
4. Treat `装货完成` as shutdown-equivalent only after proving the exact mode,
   current generation, no active/pending task or command, safe pose/occupancy,
   and the deployed state contract.
5. Emit a named blocker and bounded recovery when no robot destination or
   terminal equivalence is safe; do not wait indefinitely.
6. Log predicate inputs and the selected transition/equivalence reason so a
   post-event trace can distinguish target failure, state normalization, and
   physical non-arrival.
7. Close only after normal and disabled-grid matrices converge physically and
   in backend/UI state without duplicate transitions, lost ownership, or
   unsafe completion.

## Evidence Needed

- Shutdown/RCS logs from before the `13:13` request through terminal outcome,
  including request/generation ID, robot IDs, target selection/rejections,
  state transitions, and blocker reasons.
- Event-time effective mode and grid/layer configuration, including layers 37
  and 38, normal/abnormal grid semantics, version, consumer, and load time.
- Per-robot task/command/reservation/payload snapshot and physical position at
  one timestamp.
- Deployed state-machine contract and exact code/build/deployment evidence for
  any `装货完成` / `到达站点` equivalence.
- Post-change tests for enabled and disabled grids, idle and active tasks,
  commands in flight, unsafe/wrong positions, stale snapshots, duplicate
  shutdown requests, restart/reconnect, mixed robot states, backend/UI
  convergence, and recurrence.

## Logs And Files To Inspect

- Shutdown request, generation, coordinator barrier, per-robot predicate, and
  terminal reason.
- Candidate shutdown positions plus rejection reasons and effective grid
  configuration version.
- Robot mode, location, velocity, payload/occupancy, task, reservation,
  command/ack, and status transitions.
- State-equivalence or transition audit event with all guard inputs.
- Backend terminal state, robot state, physical state, and rendered UI after
  completion, abort, retry, and restart.
- Search terms: `M137`, `穿梭车模式`, `测试机器人模式`, `关机失败`,
  `正在关机`, `指定关机位`, `格口被禁用`, `37层`, `38层`, `异常口`,
  `装货完成`, `到达格口`, `到达站点`, `没有任务`, `shutdown generation`,
  `terminal predicate`, `candidate rejection`.

## Likely Causes

- Candidate: the shutdown coordinator requires `到达站点`, while an otherwise
  safe test-mode robot on a disabled-grid layer remains represented as
  `装货完成`.
- Candidate: all legal shutdown destinations are filtered by effective grid
  configuration, so the robot cannot reach a valid terminal target.
- Candidate: stale mode/task/config state causes the coordinator to wait on an
  impossible or unsafe transition.
- None is confirmed for `m137-pt-0076` without the missing runtime evidence.

## Exclusion Checks

- Do not read the UI `0/2` supply counter as a two-robot arrival counter.
- Do not treat the chat statement as effective configuration or proof that the
  two blocking robots occupied layers 37 and 38.
- Do not diagnose power, reboot, network, or motion hardware without matching
  telemetry, command, heartbeat, voltage, or reset evidence.
- Do not equate an open abnormal grid with a legal shutdown position.
- Do not infer “no task” from `装货完成`; inspect active, pending, reserved, and
  in-flight ownership.
- Do not rewrite `装货完成` to `到达站点` outside the exact guarded shutdown
  context or before physical safety and state freshness are proven.
- Do not call the source proposal implemented, deployed, effective, safe,
  closed, or release-ready without code/build identity and post-change tests.

## Confirmed Examples

- `m137-pt-0076`: direct evidence confirms that M137 still displayed
  `正在关机` at `13:15:24`, and a chat participant stated that two layers were
  disabled for project configuration. The source reports two robots missing
  shutdown positions and proposes a test-mode `装货完成` terminal equivalence;
  those causal and fix claims are not independently confirmed.

## Unresolved Examples

- `m137-pt-0076`: blocking robot IDs, effective configuration, runtime mode,
  target candidates, task/command state, physical pose, transition logs, code
  change, deployed build, shutdown outcome, and post-change retest are absent.

## Specialist Routing

- Start with `scheduler-traffic` for shutdown barrier, destination eligibility,
  robot/task ownership, and convergence.
- Add `embedded-software` for mode-specific state semantics, command/state
  transitions, freshness, generation, and deployed code/build evidence.
- Add `vision-media` to constrain what UI and chat images directly prove.
