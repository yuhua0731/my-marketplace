# Feeder Startup Stale Package State And First-package Multi-package Alarm

## Symptoms

- OmniSort / M123 reports `供包机多包` on the first normal parcel after startup or restart.
- The feeder may appear physically empty or contain only the new parcel.
- Operators may report reasonable parcel size and a normal light curtain.
- UI may show `未扫条码` and advise checking parcel/sensor state and removing feeder parcels before recovery.
- A source may attribute the alarm to package information retained across shutdown and propose startup `外部错误` / `强排`.

The timing makes retained logical state a high-value branch, not a confirmed
root cause. A generic multi-package alarm is also compatible with real physical
multiple parcels, a residual parcel, stale or blocked sensor input, duplicate
events, alarm mapping, or first-parcel admission before startup reconciliation.

## Evidence Boundary

- A popup proves the alarm text and displayed occurrence field only.
- Visible scan records do not prove which record triggered the alarm without a shared parcel/station identity.
- `未扫条码` is a displayed result, not proof that no-scan mode or barcode handling caused the alarm.
- An operator statement that parcel size and light curtain are normal remains a claim until physical and raw-input evidence corroborates it.
- Removing parcels or resetting the feeder can recover several branches and does not identify which branch was causal.
- A proposed external-error or force-discharge action is not a deployed fix without command, acknowledgement, terminal-state, build, and retest evidence.

## Fault Tree

1. **Identity and restart epoch**
   - Align station, feeder, parcel, last pre-shutdown operation, shutdown type,
     startup/reconnect epoch, first new parcel, and alarm.
2. **Physical occupancy**
   - Feeder empty, one residual parcel, one new parcel, or multiple parcels.
3. **Sensor initial state**
   - Light curtain blocked, stuck, noisy, stale, inverted, misaligned, unmapped,
     or correctly reflecting a physical parcel.
4. **Logical state ownership**
   - Retained package records in central control, feeder controller,
     persistence store, local cache, or an in-flight transport buffer.
5. **Restore and clear policy**
   - Incorrect survival or restoration after clean shutdown, power loss,
     process restart, controller reset, or communication reconnect.
6. **Startup recovery transaction**
   - Intake enabled too early; external-error/reset not sent, sent before the
     feeder is ready, unacknowledged, rejected, retried incorrectly, or lacking
     a proven terminal empty state.
7. **Stale events across epochs**
   - Delayed sensor events, package messages, commands, or acknowledgements from
     the old epoch mutate new state.
8. **First-parcel tracking**
   - Physical sensor edges and logical package-count transitions diverge for
     the first admitted parcel.
9. **Alarm/UI mapping**
   - Backend state differs from a generic or stale UI message.

## Diagnostic Workflow

1. Preserve evidence from the last pre-shutdown package through the first
   post-startup terminal event; record the exact shutdown/restart type.
2. Before reset or removal, snapshot physical occupancy, every relevant sensor
   input, feeder-controller package records, and central-control package records.
3. Select the authoritative package-state owner and compare all replicas by
   stable package ID and startup epoch/generation.
4. Trace startup in order:
   `inhibit intake -> communication ready -> snapshot/reconcile ->
   reset or force-discharge if required -> acknowledgement -> terminal empty
   state -> enable intake`.
5. For every reset/external-error/force-discharge operation, capture sender,
   receiver, payload, reason, operation ID, send/ack/terminal timestamps,
   retries, rejection reason, and resulting package count.
6. Follow the first new parcel with one stable identity through sensor edges,
   logical-count changes, alarm evaluation, and downstream handoff.
7. Locate the first edge where physical occupancy, raw sensor state, feeder
   state, and central state disagree.
8. Reproduce with controlled restart and occupancy variants before changing
   hardware thresholds or declaring stale cache.

## Diagnostic Rules

- Treat every shutdown/startup/reconnect as an explicit epoch boundary. Old
  events and acknowledgements must not mutate the new epoch.
- Reconcile physical occupancy, raw sensor state, feeder package state, and
  central package state before clearing any one of them.
- Do not assume UI reset, abnormal reset, external error, physical discharge,
  logical queue clear, and central-state clear are equivalent operations.
- Startup recovery must be ordered, acknowledged, terminal-state checked,
  idempotent, and complete before first-parcel admission.
- A retry must not duplicate discharge, clear a newly admitted parcel, or
  accept an acknowledgement from an older generation.
- Log each package-count mutation with package ID, prior/new count, event
  source, operation ID, generation, and causal sensor or command event.
- Treat first-event-after-restart concentration as a prioritization signal; it
  does not by itself identify the persistence location or prove causality.
- Preserve real residual parcels: a blanket startup clear can trade a false
  multi-package alarm for lost package tracking or unsafe physical motion.

## Evidence Needed

- Shutdown-to-startup logs covering the last old package and first new package.
- Physical occupancy plus raw light-curtain/sensor snapshots before any reset.
- Central-control and feeder-controller package-state snapshots with stable package and startup-epoch identities.
- External-error/reset/force-discharge payload, send, acknowledgement, terminal state, retry, and rejection evidence.
- Startup intake-inhibit/enable sequence and first-parcel lifecycle.
- Code/config/build/deployment identity and controlled before/after restart tests.

## Logs And Files To Inspect

- Shutdown reason, last package lifecycle, persistence write, process/controller stop, and final sensor state.
- Startup generation/session, persistence restore, package-cache load, queue count, and state-owner election.
- Feeder connection/heartbeat readiness and central-control intake-enable transition.
- `external error`, `强排`, reset, forced-discharge, clear-state, command/ack/result, timeout, retry, and rejection logs.
- Raw light-curtain and package sensor levels/edges around startup and first admission.
- First parcel's stable ID, sensor sequence, logical package-count changes, alarm decision, and terminal handoff.
- Search terms: `供包机多包`, `开机后第一次`, `重启后首包`, `包裹信息没有被清除`, `残留包裹状态`, `缓存未清`, `外部错误`, `强排`, `package cache`, `package queue`, `restore`, `startup epoch`, `reset ack`, `terminal empty`, `intake enable`.

## Likely Causes

- Package records survive or are restored into a new startup epoch when physical occupancy is empty.
- Central control and the feeder controller disagree about the authoritative package queue.
- First-parcel admission occurs before reset/reconciliation reaches an acknowledged terminal-empty state.
- Delayed old-epoch events or acknowledgements recreate cleared state.
- A physical residual parcel or stale sensor level is misclassified as retained software state.

These are branches to prove, not conclusions inferred from startup timing or a generic popup.

## Exclusion Checks

- Do not replace or tune the light curtain from the generic alarm alone; do not
  exclude it from an uncorroborated claim that it was normal.
- Do not clear logical state blindly while a physical parcel may remain.
- Do not execute force discharge without occupancy, ownership, interlock,
  safety, and destination preconditions.
- Do not use UI clock or occurrence fields as a sequence until their clocks and
  capture context are reconciled.
- Do not bind visible scan records to the alarm without shared identities.
- Route to feeder length-undermeasurement/stop-position analysis only when
  package measurements, sensor sequence, or physical stop evidence supports it.
- Route to helper-robot dispatch recovery only after forced discharge requests
  assistance and candidate/task lifecycle evidence exists.
- Route to CAN/network/robot-motion only when same-epoch IO transport,
  connectivity, or motion evidence points there.

## Confirmed Examples

- A reviewed M123 report directly confirms a first-post-startup
  `供包机多包` UI symptom and recovery instruction. It does not directly
  confirm physical occupancy, sensor state, retained package records, or the
  proposed startup recovery action.

## Unresolved Examples

- The reviewed startup-first-package pattern remains root-cause and fix
  unresolved because shutdown/startup logs, state snapshots, command
  acknowledgements, deployment identity, and post-change restart tests are absent.

## Closure Criteria

Require an identified defect and deployed build plus repeated tests for:

- clean shutdown and cold startup with an empty feeder;
- warm process restart and controller reconnect;
- abrupt power/process loss;
- a real residual parcel at restart;
- first and subsequent parcels;
- lost acknowledgement, timeout, and retry;
- duplicate old events or acknowledgements;
- sensor blocked/stuck and genuine multiple-parcel negative controls.

Pass only when physical and logical states converge before intake, the first
parcel does not false-trigger `供包机多包`, real multi-package conditions still
alarm, retries remain idempotent, and no parcel is lost or discharged unsafely.

## Specialist Routing

- Start with `embedded-software` for package-state ownership, persistence,
  generation boundaries, idempotency, and first-parcel state transitions.
- Add `scheduler-traffic` for central-control startup ordering, admission gates,
  command lifecycle, and state reconciliation across services/controllers.
- Use `vision-media` to verify UI evidence and physical feeder occupancy.
- Add `can-bus` only when raw sensor/feeder-node transport evidence points to an IO communication branch.
