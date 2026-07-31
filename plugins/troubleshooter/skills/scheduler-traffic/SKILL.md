---
name: scheduler-traffic
description: Use when diagnosis involves scheduler/service task assignment, SAS, RCS, RMS, WAS, reservations, locks, deadlock/interlock, no-action symptoms, duplicate tasks, Redis, Kafka task state, or robot/device availability.
---

# Scheduler Traffic Specialist

## Focus

- task and command generation
- robot reservations and interlocks
- duplicate assignment
- no-task/no-action after state change
- Redis timeout and lock behavior
- SAS/RCS/RMS/WAS service timelines

## Robot Migration Direction Release Gate

1. Treat add, import, replacement, cross-project transfer, restore and version
   change as configuration-migration events. Preserve robot identity,
   source/destination project, layer/station, map/config revision, central
   control build and transaction ID.
2. Keep walking direction, receiving/throwing orientation, physical heading,
   map/lane direction, station-side convention, command sign and motor polarity
   as separate named fields with explicit reference frames.
3. Record destination expectation, current robot/runtime value, authoritative
   owner, write/readback channel, persistence and revision. An add-robot UI,
   default display or reboot does not prove the effective value or storage
   location.
4. Before traffic release, require a fresh authoritative expected/current
   match. Missing, stale, unreadable, ambiguous or mismatched state must inhibit
   dispatch with a named error; never silently apply a default.
5. Treat central-control set/readback and robot-side mismatch detection as
   independent barriers. Fault-inject each wrong/missing value and verify
   deterministic stop, no reservation/command release and an auditable reason.
6. Validate under an approved isolated or restrained low-speed procedure before
   staged shared traffic. Correlate command, localization, actual motion,
   reservation, stop behavior and physical direction; keep map, localization,
   scheduler, embedded, drive and mechanical branches open until discriminated.

## Checks

- Build a timestamped task/command/reservation timeline.
- Confirm whether robot received a next command.
- For long-running startup/shutdown controls, trace request ID, authoritative
  precondition snapshot/version, guard decision, command acceptance, each
  state transition and side effect, timer/cancellation, terminal reason, and
  rendered state. Reject a known-invalid request before the long-running state;
  make direct, replayed, concurrent, and retried requests idempotent, and leave
  no orphan timer or stale in-progress projection.
- When shutdown sends semantically different destinations to one physical
  position, preserve shutdown generation, semantic stage, position, request
  ID, response correlation ID, dedupe decision, immediate-reached reason, and
  state transition as separate fields. A response echoing its request ID is
  normal in many protocols and is not an ID collision by itself; require two
  distinct request lifecycles or a proven wrong-generation/stage association.
  Test immediate, duplicate, delayed, and out-of-order responses and keep the
  frontend projection tied to the authoritative backend terminal state.
- When several startup blockers are active, preserve every predicate result and
  apply a documented deterministic priority or return the complete blocker
  set. Do not let a later generic timeout mask the first already-known invalid
  condition; distinguish pre-request rejection from safe mid-flow abort.
- For `leave time is too long`, record the planned leave, preceding command
  `PROCESSING`/terminal states, next command creation/publish, occupancy and
  reservation release, and every conflicting robot dispatch. Determine which
  layer is late instead of treating the warning itself as a network cause.
- When a preceding command overruns its planned duration or status is stale,
  verify that occupancy/reservations remain held until observed physical or
  command completion, or a conservative timeout. Planned leave time alone
  must not authorize another robot into the contested path.
- If a robot generates local failure before MQTT/broker/RCS visibility, treat
  the robot as stale/unknown and preserve its conflict occupancy. Do not infer
  safe release from absent upstream terminal status during a disconnect.
- For no-action with healthy robot, inspect scheduler/service state before robot hardware.
- For cross-site no-action after load-failure or forced-unload recovery, trace
  both sites through recovery completion, local mission cleanup, opposite parcel,
  yield-predicate inputs, reason-coded decision, displacement command/ACK,
  physical move, and opposite mission continuation. Distinguish a missing
  recovery callback from a callback that evaluates false/unknown and from a
  command that is issued but not executed. If the recovered robot has no local
  work yet blocks queued opposite-site work, silent wait is invalid: require a
  reason-coded yield, standby, or explicit safe block. Treat a later parcel as
  an external wake source, not proof that recovery triggered the action.
- When feeder recovery has forward and backward force-discharge branches,
  require both directions to preserve the same parcel, station, mission,
  reservation, robot, and dispatch terminal contract under one recovery
  generation. A direction-specific special case must not silently omit
  cleanup or redispatch in the opposite direction; verify one and two occupied
  stations and require exactly one continuation or an explicit safe block.
- For consecutive work where one item remains `created` while robots appear to
  charge/rest and later progresses autonomously, trace submission -> creation
  -> candidate inventory -> one rejection reason per robot -> assignment and
  reservation -> command/ack -> physical start -> terminal/cleanup. Treat a
  `created` UI item as persistence only, and charging/rest/production labels or
  historical task-failure notifications as insufficient proof of eligibility
  or causal exclusion. Record the reevaluation generation and exact wake source:
  work event, robot/fault/battery/charge/rest transition, reservation release,
  poll, retry/backoff timer, or operator/system refresh. Later pickup proves
  eventual progression, not the wake source, root cause, or fix.
- For a reached robot that does not take the next pickup, pair every
  idempotent same-target request with its generated event ID and matching ACK.
  If rapid duplicate requests create distinct reached-event IDs and the first
  event is ACKed while the second retries indefinitely, trace receiver receipt,
  duplicate decision, ACK generation/send, sender correlation, pending-state
  clear, and next-mission issue. Healthy sibling traffic excludes a total
  channel outage, not selective loss or per-event dedupe/correlation failure.
- For load-point arrival followed by `LOAD_NO_ITEM_DETECTED`, correlate the
  accepted request generation, robot, track, offset, reached-event ID/time,
  odometry, and load start. A requesting/requested state split is necessary
  but not sufficient when an old event arrives after target acceptance; reject
  mismatched generations or offsets. Test with stale events both before and
  after acceptance, because a physically successful load can still consume an
  old event. Trace post-ACK retransmission as a separate cleanup branch.
- For lift-to-shuttle no-feed followed by `LOAD_NO_ITEM_DETECTED`, separate
  load command send/retry, command ACK, robot execution, terminal result,
  application ACK, feed-gate evaluation and physical transfer. Correlate robot,
  parcel, site and generation; snapshot every gate predicate and result. A
  matching failed terminal event is not success, and static gate code does not
  prove which incident-time predicate blocked feed.
- For recovery whose command ACK and terminal result succeed while the operator
  reports no recovery, keep request acceptance, ACK, endpoint terminal result,
  robot error/FSM clear, task/queue/parcel convergence, physical behavior and UI
  projection as separate checkpoints under one recovery generation. Pre-END
  fault lines do not prove post-END persistence, and a handler name does not
  prove its mutation. Render success only from authoritative operational
  postconditions, then verify the exact later exception belongs to that
  transaction.
- For no-item followed by abnormal diversion after a physical handoff, keep
  station, robot, barcode, load operation, per-UID sensor sequence, FSM fault,
  fallback command and video parcel path on one timeline. Treat no-item and
  diversion as downstream until the first missing load-success gate is found.
  Do not infer station/robot ownership from camera pixels or classify this as
  target-arrival/ACK failure without matching lifecycle evidence.
- For a baffle robot whose next load must lower a gate, treat gate DOWN plus
  load-detection armed as one feeder-release barrier. Correlate previous
  unload/occupancy, empty movement, gate UP/DOWN, release command, Loading
  entry, per-UID edges and fallback by operation ID. A source policy that
  suppresses gate-up on empty moves reduces the setup, but scheduler/feeder
  ordering still needs fail-closed handling when gate or arm state is stale,
  delayed or unknown.
- For WRS/RCS parcel no-action, keep consecutive parcels separate by stable
  barcode/container/task IDs and locate the first missing gate: command not
  issued, device acknowledgement absent, or acknowledgement present without
  physical action. After exception fallback or missing-robot routing, verify
  parcel ownership, slot/robot reservation, module-busy release, and the
  documented busy/queueing contract before calling a rapid second scan an
  operator error. Treat untimestamped UI state as display evidence only.
- For multi-wall station layouts, treat managed walls as an eligibility set,
  not an implicit standby ordering. Freeze the effective config version, full
  wall set/order, site/side/direction, origin point, standby candidates, and
  the selected point plus rejection reasons. Prefer an explicit standby ID or
  a topology/reachability derivation; validate target ownership before calling
  a failure `path blockage`. Reconstruct both sites' parcel ownership,
  occupancy, reservations, opposite-site leave decisions, target ack/reason,
  retry cadence, and physical arrival. An unchanged rejected target must end
  in a reason-coded bounded result, not a millisecond resend loop. Keep this
  separate from simultaneous-arrival candidate filtering.
- For same-floor concurrent parcel arrivals, freeze one pre-filter snapshot of
  both sites, parcel timestamps, current robot, track, occupancy, reservations,
  and dispatch entries. A subject robot's own current-site reservation must not
  satisfy the competing-robot `hasShuttleDispatching` gate. Record one rejection
  reason per candidate, sort only after candidate invariants pass, and stop an
  unchanged `A -> B -> A` decision loop at a bounded threshold while preserving
  parcel ownership. Successful alternating target execution excludes motion
  hardware as the primary cause; it does not prove the scheduler decision safe.
- For feeder/lift recovery during a robot handoff, correlate error generation,
  service receipt, state commit, recovery request, guard result, command, and
  physical action per parcel. Treat active, pending, delayed, or unknown
  load/throw state as non-terminal; keep ownership and lift destination held,
  serialize retries, and fail closed until the handoff is reconciled. Popup
  display order is not event order.
- For lift safety/light-curtain recovery with a physical parcel, keep alarm
  acknowledgement, obstruction removal, lift readiness, and ownership release
  separate. Freeze new assignment and capture site, lift, robot, parcel,
  current task, grid reservation, state versions, and recovery generation.
  Resume only by retaining the same ownership generation; otherwise safely
  dispose or quarantine the parcel and reconcile robot task, parcel owner, grid
  reservation, station/lift state, and pending work atomically or as an
  idempotent saga. Reject stale callbacks and reconcile partial commits before
  releasing resources. Restart or popup dismissal does not prove convergence.
- For helper-robot recovery after a product adds waiting, standby, parking, or
  other robot states, treat the state expansion as a compatibility-schema
  change. Trace inventory -> discovery -> eligibility -> selection -> assist
  task -> command ack -> arrival -> operation terminal. Waiting does not imply
  idle or eligible: preserve layer/reachability, reservation, lock, emergency,
  fault, payload, battery, heartbeat, and current-task gates. Record a rejection
  reason for every candidate, distinguish no candidate from task-creation
  failure, and keep recovery retries serialized and idempotent.
- For station recovery reporting no idle robot while an overview and expected
  receive position appear inconsistent, retain one rejection reason per
  candidate and reconcile physical pose, robot-reported pose,
  scheduler-normalized pose, UI projection, and receive-slot mapping at one
  timestamp and coordinate frame. An overview is not the scheduler source of
  truth, and physical idleness is not eligibility.
- For partial fleet operation immediately after reset/start, compare every
  robot across online, homed, first arrival, error visibility, mission create,
  mission finish, and next arrival. Preserve millisecond ordering between
  station error generation/set, service receipt/state commit, and each guard;
  a robot that gets one mission between set and receipt is a race witness.
  When one robot per site continues, test site-local first-arrival ownership
  before hardware. A single-origin fallback must return a reason-coded terminal
  outcome plus bounded wake/retry behavior instead of silently starving future
  missions. For config-gated fake actions, require event-time effective value,
  site/process scope, consumer build/predicate, reload/restart, and repeated
  per-robot before/after counts.
- For shuttle registration bounds failures, join each robot's raw position,
  transformed/serialized offset, event-time track bound, registration response
  and resulting per-robot status. A global startup-success event is not fleet
  readiness while a required robot is rejected. Same-track peer success lowers
  broad dispatcher/track outage but does not validate the affected robot's
  coordinate source, transform or map.
- For duplicate deposit contention, verify available PD/tunnel count and simultaneous decisions.
- For Redis timeout, inspect whether orchestration logs stopped or lock was not released.
- For shutdown blocked after robot locking, correlate UI/API request and backend
  shutdown state, then inventory each lock's owner, reason, lease/TTL,
  persistence, robot registration/availability, mission, and stop/park
  acknowledgement. Check whether a robot is excluded from dispatch while still
  counted in an all-robots-stopped/parked/offline barrier. Treat `初始化`,
  offline, emergency, reservation, mission-held, and locked as separate states;
  require a named blocker or bounded safe recovery instead of a silent wait.
- For shutdown blocked on disabled-grid layers, reconstruct every robot's
  target candidates and rejection reasons, event-time grid configuration,
  physical pose, mode, operational state, task/command ownership, and shutdown
  terminal predicate. Keep destination eligibility, physical arrival,
  `装货完成`, and `到达站点` separate. A state equivalence must be fresh,
  shutdown-generation-scoped, idle, physically safe, idempotent, and auditable;
  otherwise fail closed with a named blocker instead of mutating robot state or
  waiting forever. A workstation supply counter such as `0/2` is not robot
  arrival progress unless its label and producer explicitly prove that meaning.
- Preserve exact task labels and command labels.
- For mechanical wear attributed to PD/PT stalling, do not infer scheduler
  causality from wear alone. Count dwell, retry, stop/start, reversal, and
  reservation events; align command, position, velocity, acceleration/current,
  and rack height. Separate a physical obstruction from repeated command
  issuance and from a reservation/interlock that legitimately holds position.
- For RCS robot identity/address records, preserve the exact stored six bytes,
  robot row, physical serial, source record, and provisioning timestamp.
  Separator/case normalization is safe; any prefix change, byte mutation, or
  derived value needs a documented rule and a direct device-to-RCS retest.
- For RCS/library-body config import, treat staging bytes, active file, parsed
  object, in-memory config, derived DB records, and UI/API projection as one
  versioned transaction. Strict-parse and validate schema/semantics before
  active mutation; preserve active/backup hashes and DB rows before recovery;
  use atomic replacement plus rollback; and verify the same effective version
  after restart. An API error, `local config is empty`, or recovery after
  deleting derived records does not prove zero-byte storage, atomicity, or DB
  root cause.
- For concurrent station exception recovery, preserve the per-station ownership
  vector and parcel-owner set, not only the aggregate quantity. Replay both
  recovery orders from the same immutable/versioned snapshot; they must
  converge. Trace operation IDs through state read, commit, cache publication,
  and UI refresh. Treat pre-allocation, in-transit, completed, abnormal, and
  recoverable as distinct identity-ledger states; make retries idempotent and
  reject or reconcile stale versions. Popup order is not commit order.
- For same-SKU split-line quantity changes at mother/child handoff, freeze one
  operation ID and cache generation, then enumerate stable parcel IDs in
  feeder, lift, robot, completed, abnormal, mother, and child states. Calculate
  set intersections and derive in-transit quantity from one ownership ledger or
  a union, not the sum of overlapping bucket counts. Remove only proven
  duplicate membership; a lift label alone must not exclude legitimate work.
  Conserve the full quantity vector and publish both station projections from
  one committed version. A child popup showing zero proves only the projection,
  not backend absence or a verified overlap cause.
- For same-SKU split-line recovery after the old mother explicitly closes its
  task, treat `closed` as terminal for that task generation. Correlate
  operation, split generation, task lifecycle, site, role epoch, JOB owner,
  scan/admission, callback ID and projection version. Separate a still-active
  final-delivery exception that may reopen a popup from closed-task role
  promotion: commit old-mother removal, child promotion and both projections
  from one version; admit the repaired station only as a new child after
  explicit admission; reject old-generation callbacks idempotently. Popup
  appearance, unchanged sampled scan lists and zero UI fields do not prove
  backend admission, task resurrection or ownership.
- For a same-SKU split-line lift fault on the claimed last parcel of a current
  JOB, treat the abnormal parcel and interrupted JOB owner as a recovery
  barrier. Correlate operation, split generation, task lifecycle, JOB owner,
  parcel owner/disposition, site, role epoch, exception/recovery/callback IDs,
  quantity vector and projection version. Equipment recovery does not make the
  parcel terminal or authorize JOB close/advance. Require explicit,
  versioned, quantity-conserving reassignment; reject stale callbacks
  idempotently; publish both station projections from one committed version.
  A recovered station quantity matching its peer is a triage signal, not
  ownership proof.
- For same-SKU split-line route optimization that changes parcel destination
  order, bind route, order number, destination layer and owner to stable parcel
  IDs rather than reordered positions. Require route and feeder-metadata
  revisions to match before in-transit marking or cache recomputation. Derive
  disjoint mother/child partitions from one ownership-ledger snapshot,
  conserve their union and quantity, reject mixed-version or duplicate events
  idempotently, and publish both station projections from one committed cache
  revision. Simultaneous same-SKU dialogs do not prove one JOB without IDs.
- For locked-sowing allocation or one-side close while parcels are on the
  feeder, lift or robot, separate the new allocatable pool from active
  in-transit ownership and progress. Keep every stable parcel ID in exactly one
  lifecycle set; excluding it from new allocation must not erase it from the
  active-work projection. Correlate allocation, close, completion, reopen,
  cache, API and UI versions; preserve both the per-station vector and
  aggregate; reject stale or duplicate callbacks idempotently. A sequence such
  as `0/21 + 3/21 -> 0/41`, later `0/19 + 0/20 -> 0/39`, proves a count-vector
  discontinuity, not the formula, backend cause or deployed fix.
- For report/no-scan test-order rejection after a parcel has entered
  scan/arrive/begin-leave, separate grid eligibility from parcel-flow
  compensation. Correlate site, mode, busy order group, parcel UUID/ID, track,
  shuttle, candidate snapshot/version, error-latch generation and terminal
  disposition. Every `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` after
  physical intake requires exactly one rollback, bounded retry, quarantine,
  safe return or acknowledged abnormal-mouth transition. Later grid release or
  unrelated robot force-discharge does not clear parcel ownership or a feeder
  latch. Distinguish this branch from M123 retained-mission/cache exhaustion by
  product context and failure-time candidate/grid/cache evidence.
- For locked-sowing full-grid recovery through an abnormal mouth, correlate
  full-grid detection, operator recovery, parcel transitions, abnormal-mouth
  acknowledgement, quantity reconciliation, projection refresh, commit, cache
  publication, and UI refresh by station, parcel, exception, operation ID, and
  version. Keep first-belt, lift, robot, abnormal-mouth, completed, recoverable,
  and locked memberships mutually exclusive in the parcel ledger. Block or
  version-gate terminal projections while recovery is unreconciled; make
  callbacks and retries idempotent. A post-event count, dismissed popup, or
  Toast does not prove the transition, backend commit, or fix.

## Output

- task/command/reservation timeline
- service-side root cause or exclusion
- recovery and logging recommendations
