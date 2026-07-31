# Same-SKU Split-line Duplicate Add-barcode Child Quantity

source_set: `minisort-test-pt-0021`
case_count: 1 reviewed Mini Plus same-SKU split-line case
status: runtime diagnostic rules for duplicate add-barcode admission, mother-to-child state transfer, quantity conservation, and API outcome consistency

## Symptoms

- Both Mini Plus stations are in multi-piece delivery mode and operate the same SKU in a mother/child split-line flow.
- After a mother-side fault/recovery sequence, the child selects or displays a smaller quantity than the mother-side state implies.
- A child popup may transiently display one value and then stabilize at another while the mother still exposes larger remaining quantity.
- Backend evidence may show two visibly equivalent `/api/site/conveyor/add-barcode` calls within milliseconds, followed by a second split-transfer task that dereferences missing state.
- An API can still return HTTP 200 after the queue task throws; success status alone is not proof that the split transition committed.

## Fault Tree

1. Correlate the operation before assigning cause.
   - Align UI, request, queue, cache/DB, and response clocks.
   - Require stable scan/request/operation, site, side, split-session, job/cache-version, package, and queue-task identities where available.
   - Keep unsynchronized UI and backend captures as separate reproductions.
2. Determine whether input is one replayed operation or two business-distinct packages.
   - Check physical scanner/device events.
   - Check frontend handler invocation and request construction.
   - Check timeout retry, reconnect, proxy replay, and server duplicate admission.
   - Do not equate same site, barcode, and short interval with the same physical package.
3. Audit idempotent admission.
   - The same operation ID must create at most one state mutation and one queue job.
   - Persist accepted, in-progress, committed, and failed outcomes and replay the same terminal result.
   - Scope identity to the active split generation and package operation, not only `(siteUuid, productBarcode, time window)`.
4. Audit the mother-to-child transition.
   - Select mother state, bind child state, conserve quantity, update ownership, and advance cache versions as one transaction or compare-and-set transition.
   - A replay or stale caller must receive the stored result or an explicit stale/conflict outcome, not reach an undefined object.
   - Queue serialization does not prove that admission, all stores, projections, and responses are atomic.
5. Audit exception and response semantics.
   - Treat `Cannot set properties of undefined (setting 'isLock')` as a state-lifecycle symptom.
   - Trace object creation, version check, move/removal, rollback, exception propagation, and task completion.
   - Tie HTTP/business outcome to the committed queue result; do not report success after failed mutation.
6. Audit quantity and UI convergence.
   - Record mother available quantity, child inherited quantity, delivered, in-flight, abnormal, and committed-operation deltas.
   - Require a conservation invariant across every transition.
   - Expose operation/version identity to the UI and render only committed or explicitly pending state.
7. Close with adversarial replay tests.
   - Replay one operation at 0, 13, and 50 ms.
   - Submit two legitimate same-SKU packages with distinct operation IDs at the same intervals.
   - Cover different sites, sides, split generations, jobs, stale versions, timeout/retry, reconnect/restart, exception/rollback, and partial commit.
   - Require one mutation per operation, conserved quantity, result/status consistency, and converged UI.

## Diagnostic Rules

- Preserve stable identities and clocks before treating UI, request, queue, and cache evidence as one transaction.
- Separate transport duplication from business duplication. Same barcode and elapsed time are evidence for investigation, not an idempotency key.
- Propagate a stable operation ID from the earliest trustworthy input boundary through admission, queue task, state transition, response, and UI projection.
- Persist idempotency outcomes and replay the same result; do not enqueue a second mutation for the same operation.
- Use split-session/generation and cache/job version checks so a stale replay cannot mutate a newly assigned mother/child state.
- Make mother selection, child inheritance, ownership, and quantity conservation one atomic transition.
- Return explicit duplicate-replay, stale-version, conflict, or failure outcomes. HTTP 200 must not conceal a queue exception.
- Treat missing `isLock` state as a lifecycle lead, not proof that the first request cleared a particular cache.
- Validate both duplicate protection and legitimate rapid same-SKU throughput; a blanket short-window debounce can lose real packages.
- Diagnose the exact defect only after raw traces and state snapshots connect duplicate admission to the quantity result.

## Evidence Boundary From Reviewed Pattern

- Direct backend evidence showed two visibly equivalent requests for barcode `111112` at site `M123-SITE-2`, 13 ms apart.
- The first split-transfer task ended; the second task later threw while setting `isLock` on undefined.
- Both visible calls returned HTTP `200 51`, including the failed second task.
- Separate UI evidence showed a mother quantity choice `5` disappear, a transient child value `5`, and a stable child value `2` while the mother retained larger capacity.
- The backend capture and UI recording were about 36 minutes apart and had no shared operation ID, so they are not proven to be one transaction.
- The source attributed the duplicate to the scanner and proposed intercepting the second request. Those remain unverified source claims.

## Evidence Needed

- Raw backend trace with operation/request, queue-task, split-session, mother/child job, package, cache-version, exception, and response identities.
- Scanner/device, frontend, transport, proxy, and retry traces that distinguish duplicate origin.
- Timestamped mother/child cache and DB snapshots before, between, and after repeated admission.
- Quantity-conservation ledger for available, inherited, delivered, in-flight, abnormal, and committed-operation deltas.
- Exact source/build/deployment identity for idempotency, transaction, rollback, exception propagation, and response handling.
- Regression results for same-operation replay and distinct rapid same-SKU operations across retry, restart, stale-version, and failure paths.
- Post-change UI/backend synchronized replay and recurrence/closure record.

## Logs And Files To Inspect

- Add-barcode ingress logs with raw arrival time, operation/request ID, client identity, retry metadata, site, side, barcode, package identity, split generation, and active job/cache version.
- Scanner/device and frontend event traces covering trigger, debounce, handler invocation, request construction, timeout, retry, reconnect, and response receipt.
- `split-father-site-cache-to-son-site-cache-queue` enqueue/start/end/error records correlated to operation ID and queue-task ID.
- State-transition logs or snapshots for father/child cache creation, selection, version comparison, ownership move, quantity delta, commit, rollback, and removal.
- Exception stack and response-generation path around `splitFatherSiteCacheToSonSiteCache`, `isLock`, and `Queue.autoExecute`.
- Idempotency-store records for accepted, in-progress, committed, failed, replayed, stale, and conflict outcomes.
- UI state/projection trace carrying operation ID and committed cache/job version.
- Source/config/build/deployment diff and focused replay/conservation test results.

## Likely Causes

- One physical/business operation is admitted more than once because a stable operation identity or durable idempotency record is missing.
- The first task changes split father/child state and a replay reaches stale or missing state without a version/conflict guard.
- Queue execution is serialized, but the multi-store state transition and HTTP response are not transactionally coupled.
- UI projection renders intermediate or stale state without a committed version boundary.

These are diagnostic branches, not confirmed root causes until raw traces, state history, and code/deployment evidence connect them.

## Exclusion Checks

- Do not diagnose scanner hardware from two requests alone; frontend, transport, proxy, retry, and server duplication remain open.
- Do not suppress every second same-site/same-barcode call in a short window; it may represent a legitimate next package.
- Do not infer a specific cache deletion or race from `Cannot set properties of undefined` alone.
- Do not treat queue serialization as proof of end-to-end atomicity.
- Do not treat HTTP 200 as proof of committed split state after a queue exception.
- Do not join captures from different clocks without a stable shared identity.
- Do not infer backend root cause from a transient UI value.
- Do not route to popup cache-key mismatch unless scan succeeds but the second popup does not open.
- Do not route to lift double-count unless quantity accounting counts one lift parcel in two buckets.
- Do not route to LockMission/order-group miss unless order lookup or mission evidence shows that failure.
- Do not call the intercept a verified fix without protecting legitimate scans and passing state-conservation/replay tests.

## Confirmed Examples

- Reviewed field pattern: two same-site/same-barcode add-barcode requests are visible 13 ms apart; the second serialized split-transfer task throws on undefined `isLock`, yet both calls return HTTP 200. A separate UI reproduction ends with child quantity `2` while mother retains larger capacity. This confirms the duplicate-admission, state-lifecycle, response-consistency, and quantity-conservation investigation path, not scanner root cause.

## Unresolved Examples

- Duplicate origin, physical package identity, exact missing object, first-task commit state, relation between the two evidence windows, exact code change, deployed build, regression result, recurrence, and closure remain unknown.

## Specialist Routing

- Start with `scheduler-traffic` for split-session ownership, mother/child job transition, quantity conservation, and queue lifecycle.
- Add `embedded-software` for operation identity, API idempotency, versioned mutation, exception propagation, retry, and response semantics.
- Add `vision-media` to extract UI transitions and enforce the boundary between visible state and backend inference.
