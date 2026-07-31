# M123 No-scan Same-layer Task Misses Other-site Shuttle Trigger

source_set: `m123-pt-0012`
status: runtime rules for a station task that stops progressing when work-ready and shuttle-ready events are not reconciled

Runtime area: `omnisort.m123.no_scan_same_layer_task_other_site_trigger_missing`

## Symptoms

- M123 / Mini Pro no-scan delivery creates a station receive task, but a
  first-layer shuttle such as `M001R` does not come.
- Station UI raises `系统检测到未知异常` while the wider robot-status view may
  still show robots green/running.
- A parcel or station task waits at a final conveyor segment without a live
  dispatch intent.
- The known code path or design checks `ARRIVED_SITE`, `arrivedSiteUuid`, and
  `tryToLetOtherSiteShuttleLeave`.

## First Decision

Use `死锁` only as the source symptom label. First determine which state exists:

1. A cyclic resource wait with a wait-for graph.
2. A missed reevaluation/wakeup after event ordering changed.
3. A candidate-selection exclusion with an explicit reason.
4. A dispatch intent that was created but not consumed.
5. A downstream robot command or motion failure.

Without a cycle, classify the case as a no-progress/liveness stall rather than
a proven classic deadlock.

## Fault Tree

1. Task was absent, duplicated, stale, or assigned to the wrong station,
   layer, track, parcel, or shuttle.
2. No shuttle was eligible because of state, location, reservation, lock,
   mode, station ownership, or stale cache.
3. Task/parcel became ready before a shuttle was present, and the dispatch
   predicate was not reevaluated when the shuttle later arrived.
4. Predicate ran but failed `ARRIVED_SITE`, station UUID, same-layer, track,
   sample-wall, or candidate filters.
5. `tryToLetOtherSiteShuttleLeave` ran but dispatch intent was rejected,
   deduplicated incorrectly, overwritten, or not consumed.
6. Dispatch command was sent but robot motion or arrival failed downstream.
7. UI/task state was stale while backend state differed.
8. Watchdog raised a generic exception without recording the blocker.
9. Claimed same-layer recheck was not deployed, idempotent, or durable.

## Diagnostic Rules

- Build one timeline keyed by stable parcel, task, station, layer/track,
  shuttle, dispatch-intent, command, and alarm IDs.
- Check the rendezvous invariant: pending same-layer work plus no shuttle at
  the station plus an eligible shuttle elsewhere requires either a live
  dispatch intent or a recorded exclusion reason.
- Reevaluate on both edges: work becomes ready and resource becomes
  available/arrives. Add reconciliation when events can be lost or reordered.
- Make both triggers idempotent with a stable task/station generation so
  simultaneous events cannot create duplicate missions.
- Separate function skipped, function called, candidate rejected, intent
  created, command sent, robot moved, and robot arrived.
- Treat a later green robot-status snapshot as health evidence only at that
  time, not as proof of event-time eligibility or task handling.
- A near-watchdog interval is a search clue, not a timeout conclusion, until
  timer configuration and logs align.

## Evidence Needed

- Scheduler/RCS logs from task creation through alarm, with stable task,
  parcel, station, track, sample-wall, shuttle, and dispatch-intent IDs.
- Conveyor events proving when the parcel reached the final segment.
- Station/shuttle snapshots at both work-ready and robot-ready transitions.
- Predicate inputs, candidate list, per-candidate exclusion reasons, and
  `tryToLetOtherSiteShuttleLeave` call/result.
- Watchdog configuration and exact blocker recorded at alarm time.
- Old/new code and deployed build mapping for the robot-arrival same-layer
  recheck.
- Post-fix tests for both event orders, simultaneous triggers, no candidate,
  stale state, restart/reconnect, repeated delivery, and recurrence.

## Logs And Files To Inspect

- Station-task creation, update, completion, cancellation, and timeout logs.
- Package-shuttle state transitions including `ARRIVED_SITE`, final segment,
  and `arrivedSiteUuid`.
- Shuttle eligibility, reservation, lock, current station, layer/track, and
  candidate-rejection logs.
- Dispatch-intent lifecycle and robot command/motion/arrival logs.
- Source around `tryToLetOtherSiteShuttleLeave`, same-layer task lookup, event
  handlers, idempotency key, and reconciliation timer.
- UI/backend snapshots with aligned timestamps and stable IDs.

## Likely Causes

- The old implementation evaluated dispatch only on one event edge. Work was
  already pending when a robot later arrived, but robot arrival did not
  recheck the same-layer task.
- A predicate input or candidate filter excluded the shuttle without exposing
  the reason.
- Dispatch intent was created but dropped, replaced, or considered a duplicate
  using the wrong identity.
- The source-proposed recheck addresses the missed-edge family, but exact event
  cause and fix remain unconfirmed without logs, code, build, and retest proof.

## Evidence Boundary

- Direct screenshot: unknown exception occurred at `11:12:53`; capture time is
  `11:13:27`.
- Direct later screenshot: at `11:14:42`, eight listed robots are green/running
  and `B3-20` is blue/`分拣中`.
- Direct diagram observation: the source depicts a true/true path through
  `ARRIVED_SITE` and non-current station UUID before the other-site call.
- Source claim: station 1 created an M001R/B3 task at `11:11:53.501`, parcel
  readiness occurred without a robot present, and robot-arrival recheck is the
  proposed fix.
- Missing: event logs, stable ID correlation, executable code, deployed builds,
  and post-fix tests. Therefore trigger skip, root cause, and fix are
  source-supported rather than independently confirmed.
- The roughly 59.499-second task-to-alarm interval suggests a watchdog search
  window but does not prove a 60-second timeout.

## Exclusion Checks

- Do not claim a cyclic deadlock without a wait-for cycle.
- Do not blame scanner/RFID from no-scan mode alone.
- Do not infer M001R offline from non-arrival, or event-time eligibility from a
  later green status.
- Do not infer executed or skipped code from the explanatory flowchart.
- Do not infer a timeout setting from timestamp proximity.
- Do not close from source fix prose or UI screenshots without code/build and
  post-fix event-order tests.
- Do not merge with target-reached ACK timeout, load-no-item, or repeated
  go-to-target routes without their specific signatures.

## Confirmed Examples

- `m123-pt-0012` confirms the observable pattern: source-stated M001R/B3 task,
  later unknown exception, later all-green robot view, and a source diagram
  whose other-site trigger is guarded by `ARRIVED_SITE` and station UUID.
- It confirms a useful liveness diagnostic route; it does not independently
  confirm that the depicted function was skipped in the event.

## Unresolved Examples

- `m123-pt-0012`: exact task/parcel identity, event ordering, current-station
  shuttle state, predicate inputs, candidate exclusions, dispatch-intent
  lifecycle, timeout, deployed fix, and recurrence remain unverified.

## Closure Gate

- Prove one stable timeline from work-ready through robot-ready, dispatch,
  command, motion, arrival, and alarm cancellation.
- Pass work-first, robot-first, and simultaneous-event tests without missed or
  duplicate missions.
- Pass no-candidate and stale-state tests with an explicit blocker reason.
- Pass process restart, reconnect, retry, and repeated no-scan delivery tests.
- Observe an agreed recurrence-free production window.

## Search Terms

`系统检测到未知异常`, `M001R`, `B3`, `B3-20`, `ARRIVED_SITE`,
`arrivedSiteUuid`, `tryToLetOtherSiteShuttleLeave`, `trackName`,
`sampleWallId`, `同层轨道`, `机器人到达站点`, `漏触发`, `漏唤醒`,
`missed wakeup`, `liveness`, `pending task`, `dispatch intent`,
`reconciliation`, `event ordering`.

## Specialist Routing

- `scheduler-traffic`: task, candidate, reservation, dispatch, and liveness.
- `embedded-software`: event handlers, state machine, idempotency, and timeout.
- `vision-media`: UI timing/status and topology evidence only.
