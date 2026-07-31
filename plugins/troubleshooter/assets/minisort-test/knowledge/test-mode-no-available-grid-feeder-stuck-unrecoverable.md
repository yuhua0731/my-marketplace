# Test-mode No-grid Rejection Strands Feeder Parcel Flow

source_set: `minisort-test-pt-0162`
case_count: 1 Mini Plus report/no-scan test-mode case
status: runtime rules for a no-grid test-order rejection that occurs after a
parcel enters feeder/conveyor leave processing and is not reconciled when
grids later become available

## Symptoms

Use this branch when the issue combines:

- OmniSort Mini Plus report/no-scan or test mode;
- `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`;
- a parcel already in conveyor/feeder/lift processing;
- `onParcelBeginLeaveEvent in test mode fail` or equivalent failed handoff;
- feeder/conveyor remaining stopped after grid release or unrelated recovery.

Do not route here from `NO_AVAILABLE_GRID_FOUND` alone. A pure candidate-pool,
retained-mission, cache-binding, or WCS synchronization case belongs to the
resource-selection branch unless an already accepted parcel flow is also
stranded.

## Evidence Boundary

Directly observed in the source screenshot:

- `M137-SITE-1` has busy order group `260612104355`;
- event parcel UUID `1781242596075-1` reports scan timeout, arrive, and begin
  leave; `parcel-model` also reports parcel ID `6025796122959872`;
- four free shuttles exist and `K16A39MN` is selected;
- random test-order creation uses `trackName: HT2`;
- order creation returns
  `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`;
- one millisecond later the conveyor reports
  `onParcelBeginLeaveEvent in test mode fail` for the same parcel and target;
- another parcel soon enters while `can sort flag is false`.

Source-reported, not directly proven by the screenshot:

- a retained production wave occupied nearly all grids across shutdown;
- closing the wave later released grids but did not clear the feeder stop;
- the affected parcel was physically on the lift and no target layer was sent;
- the no-task path ignored parcel state transition;
- over-height recovery moved only robots;
- an abnormal-mouth fallback was implemented and `验证通过`.

No raw or later logs, state snapshots, code diff, deployment identity, physical
media, or post-fix replay are available. Treat the immediate failure sequence
as high-confidence; keep root cause and fix effectiveness unconfirmed.

## Diagnostic Model

Separate two state machines:

1. **Resource eligibility**
   - grid candidate query;
   - wave/order ownership;
   - DB status, ban, type, scope, and reservation;
   - runtime cache/binding and rejection reason.
2. **Physical parcel flow**
   - scan/intake;
   - arrive and begin-leave;
   - shuttle/lift target;
   - normal order or fallback;
   - command and device acknowledgement;
   - terminal parcel disposition;
   - feeder/conveyor error-latch clear.

A correct no-grid business rejection can coexist with an incorrect parcel-flow
error path. Once physical intake has begun, returning the resource error is
not sufficient: the parcel operation needs exactly one committed compensation
outcome.

## Fault Tree

1. Confirm the exact boundary.
   - Correlate site, parcel UUID/ID, queue event, mode, track, target shuttle,
     order operation, and timestamps.
   - Find whether no-grid occurs before intake, after intake, after shuttle
     selection, after begin-leave, or after a physical transfer.
2. Explain the no-grid candidate set.
   - At the failure version, enumerate candidate grid IDs and one rejection
     reason each.
   - Reconcile retained wave/order ownership, DB result, cache binding, and
     publication epoch.
3. Locate parcel ownership after rejection.
   - Identify the current owner, physical stage, lifecycle state, reservation,
     pending event, and feeder/lift FSM node.
   - A source statement that the parcel is on the lift is a lead, not state
     proof.
4. Audit compensation.
   - Require exactly one rollback, bounded retry, safe return, quarantine, or
     abnormal-mouth diversion.
   - A bare `errorReturn` plus failed leave handler is an incomplete terminal
     story.
5. Audit later release and recovery.
   - Grid release must wake/re-evaluate pending work or provide a reason-coded
     manual recovery.
   - Resource availability alone does not repair old parcel ownership or clear
     an error latch.
6. Keep alternatives open.
   - stale post-restart or post-release grid state;
   - retained wave/order ownership;
   - event-handler compensation gap;
   - feeder/lift FSM latch;
   - command/acknowledgement failure;
   - hardware or sensor fault;
   - unrelated indicator/MQTT warnings.

## Likely Causes

Ordered diagnostic branches, not confirmed root causes:

1. The no-grid return occurs after parcel intake, but the error path has no
   committed rollback, bounded retry, quarantine, safe return, or abnormal
   diversion.
2. Parcel ownership or feeder/lift FSM state remains non-terminal, so the
   matching error/busy latch cannot clear.
3. Later grid release updates the candidate pool without waking or reconciling
   the already failed parcel operation.
4. Retained wave/order ownership or stale post-restart/post-release resource
   state continues to remove all eligible grids.
5. Fallback command, acknowledgement, physical disposition, terminal commit,
   and readiness publication diverge across partial failure or restart.

## Correlation Tuple

Capture all of:

- product/build/configuration and process epoch;
- mode, site, track, busy order group, wave, and test-order operation;
- event parcel UUID, parcel-model ID, hardware index, current owner, and
  lifecycle state;
- free-shuttle list, selected target shuttle, target layer/grid, and
  reservation;
- DB candidate snapshot, cache/binding version, and per-grid rejection reason;
- queue event, handler entry/return, transaction/commit, retry, and callback
  IDs;
- feeder/lift FSM node, error/busy latch generation, and ready state;
- fallback command, device acknowledgement, physical disposition, and
  terminal parcel state;
- release event/version, wake/re-evaluation result, and all published
  projections.

## Invariants And Rules

- Grid eligibility and parcel-flow terminalization are separate obligations.
- After begin-leave, every no-grid result commits exactly one rollback, retry,
  quarantine, safe return, or fallback transition.
- Parcel ownership remains singular and durable until a terminal disposition
  is acknowledged.
- Clearing the feeder/conveyor latch requires the same parcel's committed
  terminal or compensated result.
- A later grid release must either re-evaluate pending work or expose a
  bounded, reason-coded recovery path.
- Duplicate scan, leave, release, fallback, acknowledgement, and recovery
  events must converge idempotently.
- Abnormal-mouth policy is not complete at command send: require device
  acknowledgement, physical disposition, parcel terminal state, reservation
  cleanup, and conveyor-ready transition.
- Preserve event and resource versions. Reject or reconcile stale callbacks;
  never infer recovery from wall-clock order alone.

## Logs And Files To Inspect

- `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`
- `createRandomTestOrderAndSet`
- `create random test order`
- `onParcelBeginLeaveEvent in test mode fail`
- `parcel scan timeout`
- `parcel arrive`
- `parcel begin leave`
- `can sort flag is false`
- `on-parcel-into-create-parcel`
- `busyOrderGroup`
- `trackName`
- grid candidate IDs and rejection reasons
- order/task commit or rollback
- parcel owner and lifecycle transition
- feeder/lift FSM and error-latch generation
- abnormal-mouth command and acknowledgement
- wave close, grid release, wake, retry, and cache publication

Inspect the complete raw log files for central control, order/grid selection,
queue/transaction handling, feeder/lift state machines, device commands and
acknowledgements, plus synchronized physical media. Do not put raw files into
plugin runtime assets.

## Exclusion Checks

- Do not diagnose scanner hardware from `parcel scan timeout`: the same parcel
  proceeds through arrive and begin-leave.
- Do not call this "no shuttle": four free shuttles and a selected target are
  visible. Grid/layer assignment remains separate.
- Do not diagnose feeder hardware first when the software boundary records a
  no-grid return and failed test-mode leave event.
- Do not force this into the M123 retained-mission/cache branch without
  matching product context and candidate/grid/cache evidence.
- Do not treat grid release as parcel recovery.
- Do not treat over-height handling or robot force-discharge as feeder
  recovery.
- Do not claim target-layer absence from the screenshot; it is a source claim.
- Do not attribute the initiating failure to later stack-light MQTT
  `no handler found` warnings without causal evidence.
- Do not call the abnormal-mouth change fixed from `验证通过` alone.

## Acceptance Tests

1. Reproduce the retained-wave restart into report/no-scan mode with all
   eligible grids unavailable.
2. Admit a stable-ID parcel through begin-leave and inject no-grid at each
   boundary: before target selection, after shuttle selection, after leave
   begins, and during fallback acknowledgement.
3. Require one explicit compensation result and no duplicate test order,
   abnormal delivery, reservation, or parcel owner.
4. For abnormal diversion, prove command, acknowledgement, physical arrival,
   terminal parcel state, resource cleanup, error-latch clear, and conveyor
   resume.
5. Release grids after the initial failure and prove a pending parcel is
   re-evaluated or remains in a reason-coded manual-recovery state.
6. Replay duplicate, delayed, missing, and out-of-order scan, leave, release,
   fallback, and acknowledgement events; require idempotent convergence.
7. Restart the service during each partial state and prove persisted ownership
   and deterministic recovery.
8. Verify DB, cache, API/service state, feeder/lift controller state, and
   physical outcome agree on one operation/version.
9. Record exact diff, build/configuration identity, deployment/readback, and
   repeated before/after results before closing the fix.

## Evidence Needed

- Full raw logs before intake through post-release recovery, with complete
  payloads and correlated clocks.
- Failure-time and post-release candidate/grid ledgers with one rejection
  reason per stable grid ID.
- Parcel ownership/lifecycle, feeder/lift FSM, reservation, command/ACK,
  terminal-disposition, latch-generation, and readiness snapshots.
- Synchronized media proving physical parcel position and fallback outcome.
- Exact source/configuration diff, tests, build artifact, deployment/readback,
  and service restart/reload state.
- Exact pre-fix and deployed-candidate replay, including duplicate,
  reordered-event, and partial-state restart matrices.

## Confirmed Examples

- `minisort-test-pt-0162`: the immediate screenshot confirms
  `M137-SITE-1`, busy order group `260612104355`, parcel UUID
  `1781242596075-1`, parcel-model ID `6025796122959872`, selected shuttle
  `K16A39MN`, track `HT2`, two no-grid returns, and the failed test-mode leave
  boundary. This example confirms event ordering, not persistent state, cause,
  implementation, or fix.

## Unresolved Examples

- `minisort-test-pt-0162`: the source reports a persistent feeder stop after
  grid release and an abnormal-mouth repair marked `验证通过`, but no later raw
  logs, state snapshots, physical evidence, diff, deployment identity, or
  exact replay confirms those claims.

## Specialist Routing

- Start with `scheduler-traffic` for grid candidates, wave/order ownership,
  test-order creation, parcel ownership, release/retry, and fallback policy.
- Add `embedded-software` for event-handler compensation, feeder/lift FSM,
  error latch, idempotency, and command acknowledgement.
- Add `vision-media` when screenshots or video are needed to establish the
  event or physical chronology.
