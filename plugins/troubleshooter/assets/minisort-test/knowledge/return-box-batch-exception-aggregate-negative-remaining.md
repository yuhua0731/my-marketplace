# Return-Box Batch Exception Aggregate Invariant Failure

## Scope

Use this branch when WRS return-box counters become negative or semantically
inconsistent immediately after
`POST /api/return-boxes/batch-exception-handling`.

Route to:
`omnisort.minisort_test.return_box_batch_exception_aggregate_negative_remaining`.

Do not use this branch for timeout-only partial rollback, full-box sensor/CAN
mapping, exception-mouth robot motion, or a display-only defect with verified
correct backend values.

## Symptoms

- A batch exception request returns `200`, then the return-box row contains a
  negative `remaining_delivery_quantity`.
- Total arithmetic can still equal plan quantity while one component is
  impossible or unexplained.
- `on_the_way_quantity` may remain positive; determine whether a live ticket
  owns it before calling it stale or forcing it to zero.
- Relevant evidence includes box number and ID, request body, reason ID,
  timeout/completion callbacks, SQL update order, bound values, DB/API/UI
  snapshots, and ticket generations.

## Evidence-Calibrated Example

`minisort-test-pt-0028` is an unresolved M111 WRS example:

- UI pixels show box `0414142813`, status `等待投递`, plan `200`, remaining
  `-1`, on-the-way `1`, recorded `136`, and abnormal `64`.
- `136 + 64 - 1 + 1 = 200`, so conservation passes while the non-negative
  component invariant fails.
- Before the batch request, logs already record on-the-way `1`; do not claim
  the batch operation created `+1`.
- At `2026-04-14 17:38:16.018`, WRS receives
  `{"ids":[5],"abnormalReasonId":5}`; the service starts handling and returns
  `200` after `168 ms`.
- The same SQL thread selects reason/box/detail state, inserts `64`
  `return_box_sorting_details` rows, updates one `return_boxes` row, and updates
  two `return_box_details` rows.
- SQL uses only `?` placeholders. It proves path and ordering, not operands or
  persisted values.
- The source attributes `-1` to subtracting all detail remaining quantity from
  current box remaining and says terminal box remaining should be `0`. This is
  a high-value source claim, not independent code proof.
- The source says only that code was modified in an attempt to fix the issue;
  no deployed or post-fix result is available.

## Likely Causes

- Highest-priority branch: a stale or partially updated box aggregate is
  reduced by a detail-level remaining sum during batch exception handling.
- Competing branch: timeout, completion, or delivery callbacks interleave with
  the batch transition and change aggregate or detail counters independently.
- Competing branch: live-ticket cancellation/compensation is not coupled to
  the batch transition, leaving an unexplained on-the-way component.
- Lower-priority branch: DB state is correct but API cache/websocket/UI state
  is stale; prove this only by comparing values at every layer.

These are diagnostic branches. The exact implementation and root cause remain
unconfirmed without code and bound-value evidence.

## Fault Tree

### 1. Timeline And Identity

1. Preserve return-box number, internal ID, request body, abnormal reason,
   service thread, SQL thread, operator action, and UI refresh.
2. Align timeout recovery, mission finish, start/end delivery, batch exception,
   database updates, websocket/cache refresh, and later callbacks.
3. Preserve timestamps verbatim and state the timezone assumption.

### 2. Independent Invariants

Check these separately:

- each box/detail counter is non-negative;
- box and detail sums conserve plan quantity;
- each on-the-way unit maps to a live ticket and generation;
- each abnormal unit maps to the intended detail transition;
- terminal-state/status semantics match the operation.

Total equality alone is never closure.

### 3. Aggregate Computation And Transaction

1. Capture pre-mutation box aggregate and all detail rows.
2. Determine whether code subtracts old detail sums from a stale or partially
   updated aggregate, or recomputes from committed post-transition details.
3. Inspect transaction boundaries, lock order, optimistic versions, retries,
   callback interleaving, and atomicity between box and detail updates.
4. Require source code or bound-value evidence before confirming the exact
   formula and operands.

### 4. In-Flight Ticket Ownership

1. Resolve every positive on-the-way unit to ticket, parcel, lifecycle, and
   callback generation.
2. Define whether batch exception cancels, waits for, or compensates live
   tickets before terminal counters change.
3. Prevent timeout and mission-finish callbacks from double restoring,
   decrementing, or reintroducing quantity after the batch transition.

### 5. Persistence/API/UI Isolation

Compare one revision of:

- database box and detail rows;
- API response body;
- websocket/cache state;
- UI row.

SQL templates and `200 OK` prove execution only. A frontend-only branch is
valid only when backend values remain correct.

## Diagnostic Rules

- Require both conservation and per-component/state invariants.
- Derive bulk-transition aggregates from committed post-transition detail
  state, or update all levels through one explicit transactional state machine.
- Do not subtract a detail sum from an aggregate that can change independently
  through timeout, completion, or delivery callbacks.
- Do not zero on-the-way quantity until live tickets are cancelled, completed,
  or compensated.
- Align counter changes by ticket and event generation before attributing them
  to one endpoint.
- Treat SQL with unbound `?` values as table/order evidence only.
- Treat `200 OK` plus a refresh GET as request-path evidence, not state-quality
  proof.
- Treat source formulas and reason labels as claims until code, bound values,
  or the referenced record confirms them.
- Inspect original images; source-generated alt text may misclassify a terminal
  log screenshot as source code.

## Validation Matrix

Exercise at least:

- residual detail sum less than, equal to, and greater than current box
  remaining;
- zero, one, and multiple live on-the-way tickets;
- no callback, concurrent mission finish, concurrent timeout recovery, and
  callback after batch commit;
- duplicate request, client retry, server retry, optimistic-lock retry, and
  partial failure rollback;
- one detail and multiple details;
- UI refresh/cache invalidation after commit.

For every run, assert:

- box/detail counters are non-negative;
- plan conservation holds;
- each on-the-way unit has one live owner;
- residual details converted to abnormal exactly once;
- DB, API, websocket/cache, and UI converge;
- duplicate/retry execution is idempotent.

## Evidence Needed For Closure

- Bound SQL values or before/after DB snapshots.
- Source code diff, transaction model, deployed build identity, and rollback
  behavior.
- Full API response and websocket/cache state.
- Ticket/callback ledger for the positive on-the-way unit.
- Full abnormal-reason record for reason ID `5`.
- Post-fix regression results across the validation matrix.

## Logs And Files To Inspect

- WRS application log around timeout recovery, mission finish, box-number to
  ID mapping, start/end delivery, batch request/response, and refresh GET.
- Hibernate SQL log on the same request thread, including selects, sorting
  detail inserts, box/detail updates, bind values, transaction markers, and
  optimistic versions.
- Original return-box UI screenshot with all counters and status visible.
- Original terminal screenshot; do not rely on generated image alt text.
- DB snapshots, API response body, websocket/cache state, ticket ledger,
  source diff, build identity, and post-fix regression artifacts.

Search the exact box number, internal ID, endpoint, reason ID, quantity fields,
ticket IDs, and callback generations before widening the window.

## Exclusion Checks

- Do not infer that batch handling created on-the-way `1` when logs show it
  before the request.
- Do not call on-the-way `1` stale without disproving live ticket ownership.
- Do not promote the source subtraction formula to independently confirmed
  root cause without code or bound operands.
- Do not accept total equality or `200 OK` as semantic closure.
- Do not infer reason ID `5` means 少货 from narrative context alone.
- Do not diagnose robot, CAN, feeder, or mechanical failure unless a current
  WCS/device callback is actively changing the counters.
- Do not call the attempted code modification a verified repair.

## Confirmed Examples

- `minisort-test-pt-0028`: confirmed negative remaining UI state, exact batch
  request/service/SQL/response path, pre-batch on-the-way `1`, and placeholder
  SQL update order. These confirm the aggregate-invariant branch, not the exact
  formula root cause or repair.

## Unresolved Examples

- `minisort-test-pt-0028`: source subtraction formula, reason-ID label,
  ticket ownership, bound values, deployed change, and post-fix behavior remain
  unresolved.

## Search Terms

- `0414142813`
- `/api/return-boxes/batch-exception-handling`
- `批量异常处理开始`
- `abnormalReasonId`
- `remaining_delivery_quantity`
- `on_the_way_quantity`
- `abnormal_quantity`
- `return_box_sorting_details`
- `return_boxes`
- `return_box_details`
- `总数量校验`
- `timeout restore`
- `mission finish`
- `optimistic lock`
- `idempotent retry`

## Specialist Routing

- Start with `scheduler-traffic` for WRS state-machine, persistence, ticket,
  and aggregate-accounting analysis.
- Use `vision-media` to inspect original UI and terminal screenshots.
- Add `embedded-software` only when live WCS/device callbacks or deployed
  device-side runtime behavior are implicated.
