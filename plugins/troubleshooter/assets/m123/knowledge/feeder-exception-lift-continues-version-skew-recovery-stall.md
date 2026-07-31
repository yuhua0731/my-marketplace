# M123 Feeder Exception And Lift Recovery Transaction Stall

source_set: `m123-pt-0150`
status: runtime rules for combined feeder/lift alarms whose recovery request produces no physical feeder or lift progress

Runtime area: `omnisort.m123.feeder_exception_lift_continues_version_skew_recovery_stall`

## Symptoms

- M123 / Mini Pro reports both
  `提升机移动时上车段光幕传感器触发` and `供包机多包` while a parcel is
  entering or already on the lift.
- Pressing recovery produces no visible feeder or lift motion.
- The event window may contain `CONVEYOR_EVENT_0X01`,
  `CONVEYOR_EVENT_0X10`, `isPause is false, skip`, no-target/wrong-time shuttle
  state, or `has single origin point, skip send empty loop`.
- The source may attribute the condition to central-control/feeder version
  mismatch or a missing lift-continuation branch, but that attribution requires
  effective runtime and deployment proof.

## First Decision

Separate these stages before selecting a root branch:

1. Physical sensor/package condition.
2. Raw event-bit mapping and alarm aggregation.
3. Alarm latch and package/lift state ownership.
4. Recovery-button request and guard evaluation.
5. Clear/continue command, acknowledgement, and physical motion.
6. Station/shuttle secondary recovery.
7. Terminal state and UI convergence.

Two alarm labels do not prove two physical faults. A logged guarded no-op
explains only that path; it does not explain the complete no-motion outcome
without a correlated recovery transaction.

## Fault Tree

1. True obstruction, multiple package, stuck/noisy/misaligned curtain, or
   package/lift timing conflict.
2. `0X01`/`0X10` mapping, aggregation, debounce, or stale alarm-generation
   error.
3. Feeder, lift, and central control disagree on package ownership, pause
   state, recoverable state, or alarm-clear generation.
4. Recovery request is absent, stale, rejected, or routed into a guard such as
   `isPause == false` without another eligible continuation path.
5. Deployed components disagree on the feeder-abnormal/lift-package
   continuation capability or protocol semantics.
6. Target selection, wrong-time state, site-error empty-loop handling, or
   single-origin constraints block a secondary station/shuttle path.
7. A valid feeder/lift command is not emitted, not acknowledged, rejected, or
   executed without physical movement.
8. Backend and UI state fail to converge after physical or logical recovery.

## Diagnostic Rules

- Build one generation-scoped timeline for parcel, site, track, feeder, lift,
  shuttle, alarm set, recovery request, command, acknowledgement, physical
  motion, terminal state, and rendered UI.
- Resolve raw/filtered sensor levels and the deployed event-code mapping before
  assigning `0X01` or `0X10` to a physical alarm.
- Record every guard input and reason. `isPause is false, skip` and
  `single origin point, skip send empty loop` are observed no-op decisions,
  not standalone root causes.
- Keep detection, alarm latch, operator request, clear/continue command,
  acknowledgement, physical movement, terminal result, and UI convergence as
  separate directed edges.
- Treat `no targetShuttle` and wrong-time as transient until the complete
  lifecycle proves no later assignment or progress. Later dispatch/arrival is
  counter-evidence to a permanent robot-offline conclusion.
- Prove version skew using effective running versions, build hashes,
  configuration, and capability semantics on both sides. Intended versions,
  branch names, and source prose are insufficient.
- Capability incompatibility should fail closed with an explicit reason and
  preserved parcel ownership, not leave a silent split-brain recovery state.
- Reject wrong-date or wrong-rotation logs before semantic analysis. Record the
  required event window as missing instead of borrowing similar messages.
- A lift-continuation path must be generation-idempotent and preserve
  occupancy/collision interlocks, package ownership, bounded retry, and an
  auditable terminal result.

## Evidence Needed

- Raw central-control all-log around the complete alarm and recovery window.
- Site feeder/lift controller logs, raw and filtered light-curtain values,
  package occupancy, lift position/motion, belt state, and alarm latch/clear.
- Deployed `0X01`/`0X10` enum or configuration mapping.
- Recovery-button request ID, API receipt, every predicate, selected action,
  command/ack, physical movement, terminal reason, and UI update.
- Effective central-control and feeder versions, build hashes, capability
  readback, configuration source, and process identity.
- Old/new code and deployment mapping for the feeder-abnormal lift-continuation
  behavior.
- Station/shuttle/package snapshots for target selection, site errors,
  single-origin state, and ownership.
- Post-change event-order, stale-state, restart/reconnect, repeat, and
  recurrence evidence.

## Logs And Files To Inspect

- Central-control conveyor error reception and alarm-set transitions.
- Feeder/lift raw IO, filtered edges, FSM state, package-on-lift ownership, and
  clear/continue handling.
- Recovery API/UI request and response with one correlation ID.
- `resumeConveyStatistics`, pause state, alarm generation, and skip reason.
- Target-shuttle selection, robot status, dispatch metadata, site-error
  empty-loop predicates, and arrival lifecycle.
- Effective version/build/capability readback from both communicating
  processes, not package filenames alone.
- Deployment logs plus post-change physical and UI verification.

## Likely Causes

- Recovery-state ownership or clear/continue ordering does not represent a
  package already on the lift while the feeder is abnormal.
- A recovery prerequisite is false and the system performs a correct local
  no-op, but no higher-level branch reconciles the transaction.
- Central control and feeder expose incompatible recovery capabilities or
  event semantics.
- Physical sensor/package state remains unsafe, so motion is correctly blocked
  but the UI exposes only generic or aggregated alarms.
- A valid command fails later in acknowledgement or physical execution.

These are branches, not confirmed causes, until the evidence above selects one.

## Evidence Boundary

- Direct screenshot evidence can prove a narrow visible chronology of alarm
  bits, guarded skips, robot state transitions, and arrival. It cannot replace
  raw logs or reveal cropped line endings.
- A same-window `system recover from sleep, event: receive conveyor error`
  does not prove it represents the operator's recovery-button click.
- The error set growing from `0X01` to `0X01+0X10` proves aggregation order,
  not the physical meaning of either bit.
- `no targetShuttle`, wrong-time, and later arrival may all occur in one short
  window; use the full lifecycle instead of promoting the earliest line to
  root cause.
- Source-attributed version mismatch and proposed branch merge are claims until
  runtime versions, code, deployment, and retest align.
- A wrong-window attachment is useful only for proving evidence mismatch, not
  incident behavior.

## Exclusion Checks

- Do not replace a light curtain from alarm text without raw signal and
  physical package-position evidence.
- Do not map `0X01` or `0X10` to a named alarm without deployed mapping proof.
- Do not claim version mismatch, missing branch, or fix effectiveness from
  source prose alone.
- Do not equate a recovery entry log with a correlated operator request.
- Do not call one guarded skip the root of the whole recovery transaction.
- Do not blame a robot, target selection, or network solely from no-target or
  wrong-time when later state progress exists.
- Do not merge with first-delivery stale cache, package-length
  undermeasurement, target-reached ACK timeout, or load-no-item routes without
  their signatures.

## Confirmed Examples

- `m123-pt-0150` confirms the operational signature and a useful diagnostic
  sequence: combined alarm claims, observed `0X01 -> 0X01+0X10`, two
  `isPause == false` skips, a single-origin empty-loop skip, and later shuttle
  arrival. It does not confirm event-bit meaning, version skew, the first
  physical blocker, or a deployed fix.

## Unresolved Examples

- `m123-pt-0150`: raw event log, feeder IO/FSM, event map, recovery request,
  effective versions, code/build deployment, synchronized state, physical
  outcome, and post-change recurrence remain unknown.

## Closure Gate

- Prove stable identity across detection, alarms, recovery request, action,
  acknowledgement, physical motion, terminal state, and UI convergence.
- Test each alarm independently and both orders of the combined alarm.
- Test safe package-on-lift continuation and unsafe occupancy interlocks.
- Test no-target, single-origin, stale state, duplicate recovery clicks,
  message replay, process restart, and reconnect.
- Prove one recovery generation produces at most one physical action and a
  specific blocker when no action is safe.
- Verify exact deployed versions/builds and capability compatibility.
- Complete repeated recovery tests and an agreed production recurrence window.

## Search Terms

`提升机移动时上车段光幕传感器触发`, `供包机多包`,
`CONVEYOR_EVENT_0X01`, `CONVEYOR_EVENT_0X10`, `receive-conveyor-error`,
`isPause is false, skip`, `setMissionToTargetShuttle: no targetShuttle`,
`ROBOT_EXEC_ACTION_FAIL_WRONG_TIME`, `site has errors`, `try empty loop`,
`has single origin point`, `skip send empty loop`, `J42A60MN`, `K02A11MN`,
`111113`, `HT2`, `alarm latch`, `recovery request`, `capability mismatch`,
`effective version`, `供包机发生异常时提升机上的包裹继续运行`.

## Specialist Routing

- `embedded-software`: feeder/lift FSM, event mapping, capabilities, guards,
  command acknowledgement, and deployment identity.
- `scheduler-traffic`: station/shuttle target selection, site-error recovery,
  transaction identity, and state convergence.
- `vision-media`: screenshot/UI timing and physical package/lift evidence.
