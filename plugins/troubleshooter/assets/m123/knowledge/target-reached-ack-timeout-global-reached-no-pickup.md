# Duplicate Same-Target Reached Event Stuck Without Matching ACK

## Symptoms

- M123 / Mini Pro runs in no-scan loading mode.
- A station has parcels ready, while the expected shuttle remains at another
  station or lane and does not come to receive them.
- The UI may say the robot is going to a load point even though physical motion
  is not observed.
- Dispatch repeatedly sends one `target_reached_event` and reports ACK timeout
  for the same event ID.
- Robot-side state remains `global_reached` and ignores distance updates.

## Confirmed Evidence Pattern

For `m123-pt-0030`:

- M003L reached `HT2@3.023` at `17:02:23.762751`, entered
  `global_reached`, and its reached event was acknowledged.
- At `17:02:26.646527`, an idempotent same-target request created event
  `1775034146650`; its matching ACK arrived 2.274 ms after send.
- A second idempotent `M003L HT2@3.023` request arrived 67.308 ms after the
  first and created a different event ID, `1775034146716`.
- The sender logged 4,507 sends and 4,506 ACK timeouts for that second event
  over 2,267.096 seconds, through `17:40:13.815473`, with no matching ACK
  receive in the supplied sender/TCP logs.
- During `17:29`, the same TCP log still records 347 inbound messages and 22
  other `dispatch_event_ack` messages. This excludes total channel loss.
- In the same minute, M003L logs 23
  `[IGNORE] update_next_distance: global reached` messages.
- Station 131 and 132 logs continue package sensing, readiness, lift waiting,
  and loading transitions. Each records five `ready to aboard shuttle`
  events during the observed `17:29` window.
- A system reset/unregister occurs at `17:40:13.949`; after re-registration at
  `17:41:30`, a new M003L move command and reached event both receive ACKs.
- The source has no analysis or solution. No receiver trace, packet capture,
  scheduler task snapshot, reset audit, code fix, or repeated fixed-build test
  is available.

## Fault Tree

1. Evidence identity
   - Join source station/robot, UI robot state, track/offset, parcel, mission,
     event ID, connection session, process instance, and timestamp.
2. Station package path
   - Verify package detection, ready state, lift waiting/loading, parcel
     ownership, and mission creation.
3. Duplicate same-target request
   - Compare request IDs, arrival gap, idempotent-hit result, generated event
     IDs, single-flight state, and duplicate-suppression key.
4. Event and ACK transport
   - Trace sender send, receiver receipt, receiver decision, ACK generation,
     ACK send, sender receipt, and session continuity.
5. Sender correlation and cleanup
   - Verify event-ID match, pending-event removal, retry cancellation, state
     clear, and permission to advance.
6. Scheduler mission progression
   - Verify parcel assignment, next-target generation, target acceptance, and
     why no later M003L target reached the sender before reset.
7. Robot physical and local FSM
   - Compare `global_reached`, command acceptance, actual departure, pose,
     motion/CAN/DM evidence, and station position.
8. Recovery and release
   - Identify reset initiator, exact build/config, controlled duplicate-request
     reproduction, post-fix no-scan result, rollback, and recurrence window.

## Diagnostic Rules

- Split completion into create -> send -> receiver receipt -> ACK generation ->
  ACK send -> sender receipt -> correlation -> pending clear -> next mission.
  Name the first missing edge.
- Repeated send plus sender ACK timeout proves only that the sender did not
  accept a matching ACK. It does not prove network loss, receiver non-receipt,
  or receiver failure.
- Rapid idempotent same-target requests must share or deterministically complete
  one lifecycle. If each request creates a distinct reached-event ID, inspect
  dedupe keys, single-flight, event ordering, process/session epoch, and ACK
  correlation.
- Use same-session controls. Healthy inbound traffic and sibling ACKs exclude a
  whole-channel outage, but not selective packet loss, receiver duplicate
  suppression, per-event rejection, or correlation mismatch.
- `global_reached` and ignored distance updates prove local state only. They
  do not prove scheduler ownership, physical position, or why no next target
  was issued.
- `ready to aboard shuttle` proves local station package progress, not
  parcel-to-robot assignment or successful mission generation.
- Scanner-trigger errors that coexist with ready/loading progress remain a
  parallel branch until a mission-creation or station-release dependency is
  demonstrated.
- Retry must be single-flight, idempotent, bounded, backed off, reason-coded,
  and rate-limited. Preserve request, event, robot, session, and receiver
  instance identity in every retry and ACK.
- A reset followed by successful ACKs is operational recovery evidence, not
  root-cause or permanent-fix proof.

## First Checks

1. Search `setTarget idempotent hit`, robot, track/offset, and exact event ID.
2. Pair every same-target request with generated event ID and matching ACK.
3. Compare the failed event with the nearest same-robot/same-target successful
   control.
4. Count retries and establish first send, last send, cadence, and stop reason.
5. Count unrelated inbound messages and sibling ACKs in the same connection
   window.
6. Trace the failed event through receiver/scheduler logs and packet capture.
7. Join station parcel/mission identity to robot assignment and target issue.
8. Verify pending-state cleanup, next target, physical pickup, and no duplicate
   action after recovery.

## Exclusion Checks

- Do not call this a total TCP outage when other inbound messages and ACKs
  continue.
- Do not name scheduler, receiver, network, or robot firmware as root cause
  without the missing receiver/transport edge.
- Do not replace motor, CAN, DM, or mechanical parts without aligned
  lower-layer evidence.
- Do not blame `scan_trigger_on/off() failed` solely from its presence when
  the same package cycle advances to ready/loading.
- Do not infer robot assignment from station readiness or a static layout.
- Do not treat UI `去装货点` as proof of command receipt or physical movement.
- Do not call a restart/reset a permanent fix.

## Evidence Needed

- Receiver/scheduler receipt, duplicate decision, ACK generation/send, and
  rejection logs for the exact event ID.
- Packet capture plus sender/receiver connection, session, process-instance,
  and clock alignment.
- Scheduler task DB and parcel/mission/robot assignment snapshot at the symptom
  time.
- Synchronized robot physical pose, HT coordinate mapping, and UI projection.
- Exact reset initiator, code commit, package/image hash, config, and process
  identity.
- Controlled duplicate same-target test and repeated fixed-build no-scan run.

## Logs And Files To Inspect

- Sender aggregate log: event creation, ACK timeout, pending clear, reset, and
  next command for the exact robot/event ID.
- Robot-specific FSM log: reached/global-reached transitions, idempotent target
  handling, generated event IDs, ACK confirmation, and ignored updates.
- TCP/instructor log: exact send/receive direction, event and ACK IDs, sibling
  controls, connection/session changes, and retry cadence.
- Receiver/scheduler log: event receipt, dedupe/rejection reason, ACK
  generation/send, mission state, and next-target decision.
- Station controller log: package identity, sensor progression, ready/loading
  state, mission handoff, and errors in the same window.
- Packet capture, task DB, build/config identity, reset audit, and synchronized
  UI/video when the exact failing component or release closure is required.

## Likely Causes

- Receiver duplicate suppression or state logic consumes the second same-target
  event without returning an ACK for its distinct event ID.
- An ACK is generated but selectively lost, delayed, sent on a stale session,
  or rejected by sender-side event/session correlation.
- Sender pending-event cleanup or retry cancellation fails after an ACK race.
- The unclosed reached-event lifecycle blocks or correlates with next-mission
  progress; a separate scheduler assignment failure remains possible until
  parcel/mission state is joined.

These are fault-tree branches, not confirmed root causes.

## Recovery And Closure

- Before clearing a stale event, freeze parcel ownership, robot pose, current
  mission, pending event, and receiver session to avoid duplicate movement or
  pickup.
- Clear or reconcile the exact stale lifecycle, then verify one next target,
  one accepted completion, physical departure/pickup, and no duplicate command.
- Closure requires the first missing edge to be observed on both sides, retries
  to terminate within policy, exact fixed build/config identity, and repeated
  no-scan tests beyond the original 37.8-minute window.

## Confirmed Examples

- `m123-pt-0030` confirms a sender-observed completion anomaly: two
  idempotent M003L `HT2@3.023` requests arrive 67.308 ms apart; the first
  reached event is ACKed in 2.274 ms, while the second distinct event is sent
  4,507 times without a matching sender-observed ACK before reset.

## Unresolved Examples

- `m123-pt-0030` does not identify the receiver decision, selective transport
  behavior, sender correlation defect, scheduler mission gate, reset initiator,
  code fix, recurrence result, or release state.

## Search Terms

- `m123-pt-0030`
- `M003L HT2 3.023`
- `IDEMPOTENT SET TARGET HIT`
- `setTarget idempotent hit`
- `target_reached_event`
- `1775034146650`
- `1775034146716`
- `dispatch_event_ack`
- `ack timeout, dispatch event id`
- `handle_dispatch_event_ack confirmed`
- `update_next_distance: global reached`
- `ready to aboard shuttle`
- `Unregister Robots And Reset All System Status`

## Confidence And Boundary

- High confidence: one rapid duplicate same-target reached event remains
  unacknowledged at the sender while its immediate control succeeds.
- High confidence: the channel is not wholly down and station package
  controllers continue progressing.
- Medium confidence: the unclosed event/global-reached state is related to the
  reported M003L no-pickup symptom.
- Unknown: first failing component, causal link to mission progression, reset
  initiator, code fix, recurrence, and release status.

## Specialist Routing

- Start with `scheduler-traffic` for duplicate same-target lifecycle,
  event/ACK correlation, pending cleanup, and next mission.
- Add `embedded-software` for sender FSM, retry, reset, and process state.
- Add `network-infra` for session-level asymmetric delivery only after
  preserving healthy same-window controls.
- Add `vision-media` for station, parcel, robot, and physical-motion identity.
