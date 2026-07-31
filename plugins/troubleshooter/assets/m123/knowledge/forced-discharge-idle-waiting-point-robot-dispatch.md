# M123 Forced Discharge Helper Dispatch And Waiting-Point State Compatibility

source_set: `m123-pt-0017`
case_count: 1 reviewed M123 Mini Pro feeder-recovery/helper-dispatch case
status: runtime diagnostic rules with direct UI evidence, source-attributed waiting-point analysis, and explicit closure boundaries

## Symptoms

- M123 / Mini Pro no-scan delivery encounters a feeder abnormality.
- UI records `供包机包裹超长`, then reports
  `恢复感应输送机失败，等待空闲机器人前来处理` during recovery.
- Source says forced discharge fails and the feeder does not return to origin.
- Source analysis attributes the branch to a new Mini Pro waiting/standby state
  that older helper-robot dispatch did not classify.

The discriminating symptom is not overlength alone. It is feeder recovery
waiting for a helper robot while candidate state compatibility, task creation,
and the downstream discharge/home lifecycle are unresolved.

## Reviewed Evidence Pattern

- Direct UI evidence shows the overlength exception at `2026-03-18 09:50:58`,
  recovery failure at `09:52:33`, and UI clock `09:52:34`.
- The visible recovery message asks for an idle robot, but does not expose robot
  inventory, candidate evaluation, selection, task creation, or backend state.
- A separate M123 layout image highlights `B0-8`. It has no timestamp, robot ID,
  occupancy, waiting/idle state, task, or shared incident identifier.
- The layout's green-dot legend says `一类急停` / `二类急停`; it is not a
  waiting-state legend.
- The waiting-point mechanism and proposed fix are source claims. No scheduler
  trace, code diff, build identity, or post-fix test confirms them.

## Fault Tree

1. **Feeder abnormal trigger**
   - Determine whether overlength is genuine, false, or stale. It triggers but
     does not explain helper dispatch failure by itself.
2. **Recovery preconditions**
   - Verify package removal, abnormal clear, ownership, station state, and
     interlocks before helper selection.
3. **Candidate discovery and state compatibility**
   - A new waiting/standby state may be absent from an older helper predicate.
4. **Eligibility and reachability**
   - A discovered robot may be rejected for layer, path, reservation, lock,
     emergency stop, fault, payload, battery, heartbeat, or current task.
5. **Selection and assist-task creation**
   - Eligible candidates may exist while scoring, race, reservation, or
     transaction failure prevents a task.
6. **Command and station arrival**
   - Task may exist while publish, acknowledgement, motion, route reservation,
     or arrival fails.
7. **Forced discharge and feeder home**
   - Robot may arrive while discharge, physical clear, terminal acknowledgement,
     or return-to-origin transition fails.
8. **UI/backend divergence**
   - A generic or stale UI message may not represent current candidate/task state.

## Diagnostic Rules

- Treat a new robot state as a schema change. Maintain an explicit
  consumer-by-state compatibility matrix for dispatch, recovery, occupancy,
  reservation, shutdown, and UI behavior.
- Trace `inventory -> discovered -> eligible -> selected -> assist task created
  -> command acknowledged -> robot arrived -> discharge terminal -> feeder home`.
  Locate the first missing edge.
- For every robot record stable identity, state, layer, position, station
  reachability, reservation, lock, emergency stop, fault, payload, battery,
  heartbeat, task, eligibility result, and rejection reason.
- Never equate waiting/standby with idle and eligible. Apply the same safety,
  ownership, reachability, and conflict gates as other helper candidates.
- Emit a reason-coded outcome when all candidates are rejected. Do not collapse
  no discovery, no eligibility, no selection, and task-creation failure into
  `等待空闲机器人`.
- Serialize recovery under one operation ID and make retries idempotent across
  candidate selection, reservation, assist task, discharge, and homing.
- Treat failure to home as downstream until helper arrival and discharge
  terminal state are proven; only then branch to feeder command/ack/position.
- Close only with exact state enum/predicate/build and repeated waiting-point,
  station, other-station, no-eligible-robot, concurrent, and retry tests.

## Evidence Needed

- RCS/scheduler robot inventory and per-candidate discovery, eligibility,
  rejection reason, score, selection, reservation, and assist-task trace.
- Stable recovery operation, station, parcel, robot, state, layer, position,
  destination, and task identifiers.
- Robot command publish, acknowledgement, motion, arrival, and terminal state.
- Feeder/conveyor overlength clear, package presence, forced-discharge
  interlocks, command/ack, position, and home feedback.
- Exact old/new robot state enum, helper predicate, code/config diff, commit,
  build, deployment, and post-fix repeated test.
- Labeled, timestamped layout/robot state proving which position is a waiting
  point and which eligible robot occupied it.

## Logs And Files To Inspect

- Scheduler/RCS: recovery operation ID, station, robot inventory, raw state,
  state enum, layer, reachability, reservation, lock, heartbeat, task,
  rejection reason, score, selection, assist-task create/publish/result.
- Robot: command receipt, acknowledgement, route reservation, motion, arrival,
  fault/emergency state, payload, and terminal result.
- Feeder/controller: overlength input, clear condition, package presence,
  forced-discharge state, command/ack, position, physical clear, and home transition.
- UI/backend: exception occurrence, recovery request, operation ID, backend
  reason code, current candidate/task state, and display refresh time.
- Media: use the current UI screenshot for exact visible messages/times and the
  layout only for labels/selection; do not infer hidden robot state.
- Search terms: `恢复感应输送机失败`, `等待空闲机器人前来处理`, `供包机包裹超长`,
  `强排`, `等待位`, `待机点`, `candidate`, `eligible`, `rejection reason`,
  `assist task`, `recovery operation`, `return to origin`, `idempotency`.

## Likely Causes

- New Mini Pro waiting/standby state is absent from an older helper-candidate predicate.
- Candidate is discovered but correctly or incorrectly rejected by eligibility gates.
- Candidate is eligible but selection, reservation, or assist-task creation fails.
- Assist task exists but command/arrival lifecycle stalls.
- Forced-discharge or home transition fails after helper arrival.
- Backend progresses while the UI retains a generic wait message.

These are branches, not confirmed causes, until the first missing lifecycle edge
is demonstrated with stable IDs and timestamps.

## Exclusion Checks

- Do not claim `B0-8` is a waiting point or occupied robot from the layout alone.
- Do not call the layout's emergency-stop legend waiting/stop markers.
- Do not conclude no idle robot exists without full inventory and rejection reasons.
- Do not make every waiting-point robot eligible without safety/reachability gates.
- Do not diagnose feeder motor, CAN, or homing hardware before dispatch reaches
  the corresponding command/feedback edge.
- Do not make overlength sensing the forced-discharge root cause without sensor evidence.
- Do not bind Operation 2 scan records to Operation 1 recovery without shared IDs.
- Do not treat the source solution as deployed or regression-tested.
- Keep separate from shuttle loaded-but-not-leaving, target-reached ack stalls,
  and light-curtain length-undermeasurement cases.

## Confirmed Examples

- `m123-pt-0017`: direct UI records overlength at `09:50:58` and recovery
  failure waiting for an idle robot at `09:52:33`. A separate layout selects
  `B0-8` but does not show robot or waiting state. Source attributes the problem
  to an unhandled Mini Pro waiting-point state; that mechanism remains unconfirmed.

## Unresolved Examples

- `m123-pt-0017`: no candidate ledger, robot-state snapshot, shared incident
  identity, assist-task lifecycle, feeder/controller trace, code/build evidence,
  or post-fix repeated test proves the waiting-point mechanism or closure.

## Specialist Routing

- Start with `scheduler-traffic` for state compatibility, candidate eligibility,
  rejection reasons, selection, reservation, assist-task lifecycle, and recovery ID.
- Add `vision-media` to preserve exact UI/layout facts and prevent hidden-state inference.
- Add `embedded-software` after task/arrival is proven when forced-discharge or
  feeder-home command/ack/state-machine behavior remains.
