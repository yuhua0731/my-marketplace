# M123 Shutdown Stuck At Same-position Destination Correlation Boundary

source_set: `m123-pt-0025`
case_count: 1 M123 shutdown-flow messaging case
status: runtime rules for an M123 shutdown UI that remains in progress after
shuttle mode, with a source-claimed same-position destination and immediate
reached-response interaction

## Symptoms

- After long-running M123 shuttle mode, the operator requests shutdown.
- The UI remains in `正在关机`; the shutdown card keeps spinning.
- The source may report no system error before the shutdown request.
- Scanner records, wave summaries, station supply state, and emergency/status
  indicators may remain visible while shutdown is pending.

## Fault Tree

1. Establish the visible state and time boundary.
   - Record the operator request time, UI timestamp, frontend version, system
     ID, shutdown status, and any visible blocker.
   - A persistent spinner proves rendered state, not the backend shutdown
     stage, command delivery, or hardware power state.
2. Separate frontend projection from authoritative backend state.
   - Trace UI request, API receipt, shutdown generation, backend state
     transition, polling or push updates, timeout/cancellation, terminal
     result, and rendered state.
   - Check whether the backend is pending, rejected, failed, complete but
     projected stale, or blocked on a named predicate.
3. Reconstruct persisted state after shuttle mode.
   - Capture the last shuttle command, active destination, pending response,
     task generation, current semantic stage, and shutdown initialization.
   - Test whether a stale generation or pending destination survives into the
     shutdown flow.
4. Reconstruct both destination intents.
   - Preserve each semantic purpose, physical position, request ID, generation,
     send time, sender state, and expected transition.
   - The same coordinate can legitimately represent different semantic stages;
     position equality must not collapse their identities.
5. Reconstruct scheduler `reached` behavior.
   - Determine whether the scheduler returns immediate `reached` because the
     device is already at the physical position.
   - Verify which request and semantic stage the response belongs to, and
     whether the behavior is specified as idempotent.
6. Resolve correlation-ID semantics.
   - A response echoing its request ID is normal in many protocols and is not
     an ID collision by itself.
   - Call an ID collision only when two distinct requests reuse an ID contrary
     to the protocol, or when evidence shows a response was matched to the
     wrong generation or semantic stage.
7. Keep alternate shutdown barriers open.
   - Inventory robot/task locks, active missions, station predicates,
     registration and safety state, backend exceptions, and the final
     power/shutdown command.
   - Visible scanner or wave data does not identify the blocking predicate.

## Evidence Needed

- Frontend request and status-update records around the shutdown window.
- Central-control logs with shutdown generation, pre-state, destination
  creation, semantic stage, physical position, request ID, response handling,
  state transition, timeout, rollback, and terminal result.
- Scheduler/RCS logs with request receipt, dedupe or same-position decision,
  `reached` generation, correlation fields, and send result.
- Exact request/response payloads and the protocol schema defining request-ID,
  response-correlation, timestamp, uniqueness, and idempotency semantics.
- Persisted task/state snapshot before shutdown and after the immediate
  `reached` response.
- Every shutdown blocker predicate and the evidence used to clear or retain it.
- Code diff, build/config identity, deployment record, and migration or state
  cleanup associated with the source-stated abnormal-flow change.
- Controlled post-change replay under the same shuttle-mode precondition,
  including duplicate, delayed, out-of-order, and immediate `reached`
  responses.

## Logs And Files To Inspect

- Frontend browser or application logs: shutdown click, API request/response,
  polling/push update, rendered status, timeout, and error boundary.
- Central-control state-machine logs: `shutdown`, `正在关机`, generation,
  semantic stage, `destination`, `target`, `message id`, `timestamp`,
  `reached`, duplicate, rollback, and terminal reason.
- Scheduler/RCS logs: destination payload, physical position, semantic field,
  request ID, dedupe decision, immediate-reached reason, response correlation,
  and send result.
- Protocol definitions and correlation middleware for ID generation, request
  uniqueness, response echo, dedupe key, and stale-generation rejection.
- Task/state database snapshots, deployment diff, and post-change replay
  report.

## Likely Causes

These are evidence-gated branches, not confirmed causes:

- Central control collapses two semantic destination stages because they share
  one physical position.
- Separate destination requests incorrectly reuse an ID or timestamp-derived
  key.
- Scheduler correctly emits immediate `reached`, but central control applies it
  to a stale or different shutdown generation.
- Central control lacks an idempotent transition for an immediate same-position
  response and leaves the shutdown state pending.
- Backend reaches a terminal state but the frontend keeps a stale
  `正在关机` projection.
- An independent named shutdown barrier remains active.

## Exclusion Checks

- Do not call equal request/response correlation IDs a collision without the
  protocol contract and at least two distinct request lifecycles.
- Do not call the source-authored message mechanism confirmed without raw
  central-control and scheduler payload or log evidence.
- Do not classify the fault as scanner/RFID from `未扫条码`, scan records, or
  archive metadata.
- Do not infer emergency-stop activation or safety-clear state from indicator
  color without the UI legend and raw producer.
- Do not infer backend shutdown progress, power-command delivery, or hardware
  health from a frontend spinner.
- Do not merge this branch with repeated target-reached ACK timeout unless the
  event shows timeout/retry rather than an immediate response.
- Do not merge it with robot-lock or disabled-grid shutdown without a matching
  blocker predicate.
- Do not call `修复异常流程` a verified fix without a code/deployment identity
  and controlled post-change result.

## Repair Acceptance

- Define the exact state-machine or correlation change and its deployed
  build/config identity.
- Reproduce the overnight-shuttle or equivalent persisted-state precondition.
- Exercise same-position destinations with distinct semantic stages and prove
  request identity, response association, and shutdown-generation isolation.
- Inject immediate, duplicate, delayed, and out-of-order `reached` responses;
  each must produce an idempotent transition or a named safe rejection.
- Verify frontend state follows the authoritative backend terminal result and
  no stale spinner remains.
- Verify all shutdown blockers and the final shutdown command complete or fail
  closed with a named reason.
- Predeclare workload, repetitions, observation window, and pass/fail criteria;
  this case provides no numeric acceptance threshold.

## Confirmed Examples

- `m123-pt-0025`: after overnight shuttle mode, the source says shutdown was
  requested at about `09:00`; a `09:20:46` M123 UI screenshot directly shows
  both the shutdown card and footer still in `正在关机`. The screenshot does
  not contain destination, scheduler, message-ID, backend-stage, or repair
  evidence.

## Unresolved Examples

- `m123-pt-0025`: the source attributes interruption to same-position
  destinations, an immediate `reached` response using the same message ID or
  timestamp, and missing central-control abnormal-flow handling. Raw requests,
  responses, protocol semantics, state snapshots, code diff, deployment, and
  post-change retest are absent, so exact ID reuse, misassociation, root cause,
  and repair remain unconfirmed.

## Specialist Routing

- Start with `scheduler-traffic` for destination semantics, immediate-reached
  behavior, task generation, dedupe, correlation, and shutdown blockers.
- Add `embedded-software` for central-control state-machine, persisted state,
  ID generation, response handling, rollback, and process logs.
- Add `vision-media` to establish rendered UI state and visible boundaries.
- Add `network-infra` only when transport loss, duplication, or reconnect
  evidence appears.
