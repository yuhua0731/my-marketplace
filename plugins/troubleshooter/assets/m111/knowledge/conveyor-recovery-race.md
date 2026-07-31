# Conveyor Recovery Race Across Robot Handoff

## Symptoms

- An OmniSort / Mini feeder overheight recovery overlaps a robot throw or load
  failure and an in-flight parcel handoff.
- Recovery reports `当前存在正在交接的包裹`, `错误正在处理中`, or
  `供包机恢复失败，请先恢复装货错误`.
- The lift changes floor or enters forced discharge before robot, parcel, and
  feeder states have converged.
- Popup display order differs from each alarm's occurrence timestamp.

## Fault Tree

- Pending-handoff gate is missing, stale, or evaluated too early.
  - A recovery request can arrive before the robot load-failure event is
    received and committed, so absence of a visible error is incorrectly
    treated as a terminal handoff.
- Recovery events race across feeder, lift, and robot state machines.
  - Event generation, transport, state commit, guard evaluation, command
    emission, and physical motion must be ordered on one transaction timeline.
- Parcel ownership or lift destination is released non-atomically.
  - Floor transition or forced discharge must not start while any paired
    robot-station exchange is active, pending, or unknown.
- UI, backend, and physical state diverge.
  - Popup occurrence time is evidence about the alarm record, not proof of
    when the operator opened the popup or when the controller changed state.
- Sensor or mechanical behavior produces the triggering errors.
  - It does not explain unsafe recovery progression unless correlated logs
    show that the state machine was correctly gated and physical feedback was
    wrong.

## Diagnostic Rules

1. Keep source-body and video reproductions separate unless their clocks and
   transaction IDs prove they are the same run.
2. For each parcel, correlate error generation, backend receipt, state commit,
   operator recovery request, guard result, command emission, lift floor, and
   physical transfer with stable IDs and timestamps.
3. Treat an active, pending, delayed, or unknown robot load/throw exchange as
   non-terminal. Recovery must fail closed until parcel ownership and physical
   location are reconciled.
4. Gate feeder recovery on all dependencies: no in-flight handoff, paired robot
   action terminal, lift stationary at the expected floor, parcel ownership
   resolved, and no forced-discharge transition queued.
5. Serialize recovery and make retries idempotent. `错误正在处理中` must map to
   one backend operation and repeated clicks must not create a second state
   transition.
6. Preserve dependency order: resolve the robot load failure before clearing
   the upstream feeder condition when the same parcel exchange connects them.
7. Use alarm occurrence timestamps rather than popup display order, but do not
   promote either to controller-state timing without logs.
8. Close only with the code/state-machine change, pre/post correlated traces,
   and repeated permutations where load failure arrives before, during, and
   after feeder recovery.

## Evidence Needed

- Parcel, task, station, robot, and handoff IDs for each reproduction.
- UI operation/audit records for every recovery request and result.
- Feeder/lift/robot service logs showing event generation, receipt, state
  commit, guard evaluation, command, acknowledgement, floor, and force-discharge
  transitions.
- Controller and sensor telemetry for parcel presence and lift position.
- The exact code diff or commit and the changed guard/state invariant.
- Repeated post-fix tests over relevant event-order permutations and retries.

## Logs And Files To Inspect

- UI recovery audit records and backend request/result IDs.
- RCS/WRS or feeder-service logs for parcel ownership, robot action lifecycle,
  alarm receipt, state commit, and recovery guard decisions.
- Lift/controller logs for floor target, position feedback, command/acknowledge,
  parcel sensor, and forced-discharge transitions.
- Code diff, state-machine definition, unit/integration tests, deployed version,
  and post-fix regression report.

## Likely Causes

- Recovery treats the absence of a committed load error as a successful or
  terminal handoff while the event is still in flight.
- Parcel ownership and lift destination are released by different callbacks or
  services without one atomic terminal-state invariant.
- Recovery requests are concurrent or retryable without a single idempotent
  operation key and dependency-aware state transition.
- The UI reflects alarm records correctly while backend recovery or controller
  state advances on a different clock/order.

## Exclusion Checks

- Do not merge the `14:57-14:58`, `14:34-14:35`, and `18:52-18:54` records;
  available evidence shows they are separate runs.
- Do not blame the operator for using exposed recovery actions; backend guards
  must preserve parcel and device invariants under permitted action order.
- Do not diagnose a sensor or mechanical root cause merely because errors were
  induced by removing parcels or triggering overheight.
- Do not infer an exact floor transition or force discharge from handheld video
  without a fixed reference or controller telemetry.
- Do not treat popup dismissal, a green toast, or `已修复` as proof of the exact
  code cause or production-wide closure.
- Do not infer that a load error was generated late merely because its popup was
  opened after another popup; compare the occurrence timestamps first.

## Confirmed Examples

- `m111-pt-0037`: the current source claims that feeder overheight recovery was
  initiated while the lift was still at floor 1 and that the lift rose before
  D001 reported load failure. It labels the issue as code logic and says a code
  change fixed it. The problem-section video independently shows a throw error
  at `14:34:18`, overheight at `14:34:26`, load error at `14:34:53`, and feeder
  recovery failure at `14:35:04`. The solution-section video shows the same
  dependency messages at `18:52-18:54` and eventual popup clearance. No code
  diff, correlated service trace, or repeated regression proves the exact
  implementation cause.

## Unresolved Examples

- Exact function, state variable, event-delivery boundary, and permanent fix in
  `m111-pt-0037` remain unverified.

## Specialist Routing

- Start with `scheduler-traffic` for transaction ownership, interlocks, and
  cross-service event order.
- Add `embedded-software` for recovery guards and state-machine transitions.
- Use `mantis-handling` for the lift/parcel physical-state branch and
  `vision-media` for bounded video confirmation.

## Search Terms

`供包机恢复失败，请先恢复装货错误`, `当前存在正在交接的包裹`,
`错误正在处理中`, `抛货时没有检测到商品`, `装货时没有检测到商品`,
`检测包裹异常(超高)`, `恢复供包机超高异常`, `提升模组`, `强排`,
`parcel ownership`, `handoff pending`, `recovery guard`, `state commit`,
`idempotent recovery`, `event ordering`.
