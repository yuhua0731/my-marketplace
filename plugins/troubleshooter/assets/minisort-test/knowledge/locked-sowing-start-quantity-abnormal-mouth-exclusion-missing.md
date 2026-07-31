# Locked-sowing Count Reconciliation Across Site Close And Abnormal State

source_set: `minisort-test-pt-0048`
case_count: 1 Mini Plus same-SKU locked-sowing case
status: runtime rules for a site-close denominator mismatch followed by scan failure; root cause and fix remain unconfirmed

## Symptoms

- Two Mini Plus feeder sites use same-SKU locked sowing with 50%/50% allocation.
- Site 1 is closed while one parcel is already on its feeder.
- Source expectation: site 2 should inherit `0/5`; source actual: it remains `0/6` after the site 1 feeder parcel drops, and a later scan fails.
- Video post-failure context directly shows site 2 barcode `111114`, `锁定数: 5/6`, red record `扫码失败:111114`, and global `系统状态: 正在运行`.
- The source says four split-line delivery quantities were abnormal-mouth unhandled goods, says the later scan failure stopped the operational flow, and proposes excluding abnormal-mouth quantity before locked-sowing start. These are source claims; the count, attribution, stop layer, and remedy are not independently verified.

## Evidence Boundary

- Direct video evidence is post-failure `5/6`, not the earlier `0/6` transition.
- The video proves a recognized barcode and business failure record, not the exact rejection predicate or scanner I/O result.
- Global running state and local task/device flow can differ; narration that the flow is stuck does not prove the whole service stopped.
- The data screenshot shows one `status = already` record with `M123-SITE-2`, order group `260326170336`, barcode `111114`, and `specification = 4`.
- Screenshot fields are truncated and schema/query context is absent. It does not prove abnormal-mouth membership, four parcels, unresolved state, or causality.

## Fault Tree

1. Confirm the count semantics and transaction.
   - Define the producer and meaning of `锁定数 x/y`, including numerator `x` and denominator `y`; do not infer one from the other.
   - Bind allocation, site close, feeder drop, scan, task/device command, persistence, cache, and UI events by operation ID, parcel ID, site, barcode, order group, and generation.
2. Reconcile parcel memberships.
   - Build identity sets for candidate, per-site locked/assigned, completed, in-flight, abnormal-mouth unresolved/resolved, closed-site remainder, and eligible deliverable.
   - Require each parcel to occupy exactly one active counted membership.
3. Test the source-proposed branch.
   - Determine whether abnormal-mouth unresolved parcels were included in the eligible denominator.
   - Require authoritative parcel rows, state semantics, and the exact count query; do not use `specification = 4` as a parcel count by assumption.
4. Test competing branches.
   - Site 1's feeder parcel may have remained or transferred twice during close.
   - Allocation/close/abnormal events may have used stale versions or wrong recompute order.
   - Barcode/order-group/site/package/second-match scope may have admitted wrong rows.
   - Persistence, service cache, and browser projection may disagree.
   - The scan can be rejected by an independent business guard.
5. Separate global and local stop states.
   - Correlate service state, task state, command/acknowledgement, device telemetry, and physical movement.

## Diagnostic Rules

- `transaction binding`: capture allocation, close, feeder, abnormal-state, scan request/result, command/acknowledgement, commit, cache publication, and UI update in one correlated timeline.
- `counter semantics`: never infer denominator cause from numerator progress or unrelated current-wave counters.
- `identity ledger`: derive the denominator from parcel identities, not aggregate subtraction prose.
- `exactly-once close`: transfer each remaining parcel once; make close callbacks idempotent and preserve explicit ownership for in-flight parcels.
- `versioned abnormal reconciliation`: exclude non-deliverable abnormal memberships on a versioned snapshot and reconcile again when abnormal, close, or in-flight state changes. A one-time pre-start subtraction can become stale.
- `image boundary`: require full schema, predicate, row set, identities, and status meanings before using the screenshot as quantity evidence.
- `scan boundary`: capture the business error code, predicate branch, matched rows, and scanner I/O before choosing business-state versus hardware causes.
- `running versus stalled`: do not collapse global service health, station task state, device command state, and observed physical movement.

## Evidence Needed

- Correlated frontend/backend logs with operation, parcel, site, barcode, order group, generation, error code, command, and acknowledgement IDs.
- Before/after parcel ledgers and DB/cache/UI snapshots for every counted membership.
- Authoritative definitions for `锁定数`, current-wave counters, screenshot fields, `already`, and `specification`.
- Screenshot query and complete row set tied to the failing transaction.
- Code/query diff and deployed-build identity for any abnormal-mouth exclusion or close reconciliation change.
- End-to-end post-fix replay with identity-set and UI convergence.

## Logs And Files To Inspect

- Allocation, site-close, feeder-drop, scan-request/result, task/device command, acknowledgement, persistence, cache-publication, and UI-update logs sharing operation and parcel IDs.
- Parcel identity/state snapshots before and after close, abnormal-state change, feeder drop, scan failure, reconnect, and restart.
- Locked-count query, scan business predicate, screenshot query/schema, generated predicates, matched rows, source diff, build manifest, and deployment record.

## Likely Causes

- Leading source-proposed branch: abnormal-mouth unresolved memberships remained in the eligible locked-sowing denominator.
- Competing branches: duplicate in-flight ownership during close, stale version or recompute order, wrong identity scope, DB/cache/UI divergence, or an independent scan business guard.
- Scanner hardware is lower priority because the barcode is recognized and a business failure record is visible, but scanner I/O remains unknown.

## Regression Matrix

- Both site-close directions.
- Abnormal-mouth unresolved count 0, 1, and many.
- Feeder/in-flight count 0, 1, and many.
- Abnormal transitions before locked-sowing start and after start.
- Duplicate close, retry, concurrent close, stale version, and partial commit.
- Current barcode versus unrelated abnormal barcode.
- Reconnect/restart with DB/cache/UI convergence.
- Assert the displayed denominator equals the reconciled eligible identity set, scanning continues, and no task/device flow stalls.

## Exclusion Checks

- Do not call `specification = 4` four abnormal parcels without schema and row-set proof.
- Do not claim the MOV shows the earlier `0/6` transition, task close, feeder drop, exact reject predicate, or measured physical stop.
- Do not diagnose scanner hardware solely from `扫码失败`; barcode recognition and a business failure record are visible.
- Do not treat global `正在运行` as proof of healthy task/device flow, or narration as proof of global service failure.
- Keep `0029` unrelated-barcode trash-bin query scope, `0045` peer assignment clearing, `0046` allocation-time robot in-transit count, `0049` dual-recovery ownership shift, and `0051` full-box recovery separate.
- Do not call abnormal-mouth exclusion the confirmed root cause or a verified fix without state, code, deployment, and retest evidence.

## Confirmed Examples

- `minisort-test-pt-0048`: source expects site 2 `0/5` after site 1 closes with one parcel on its feeder, reports persistent `0/6`, then scan failure; video later shows `5/6` and `扫码失败:111114` while the global UI still says running.

## Unresolved Examples

- The source-proposed abnormal-mouth exclusion is the leading hypothesis, but in-flight duplicate ownership, stale/versioned reconciliation, identity scope, layer divergence, and an independent scan guard remain open.

## Search Terms

- `minisort-test-pt-0048`, `M123`, `Mini Plus`, `锁定播种`, `50%和50%`
- `0/5`, `0/6`, `5/6`, `锁定数`, `扫码失败:111114`, `系统状态: 正在运行`
- `关闭供包台1号任务`, `异常口未处理`, `拆行投递`, `去除异常口数量`
- `M123-SITE-2`, `260326170336`, `111114`, `status = already`, `specification = 4`

## Specialist Routing

- Start with `scheduler-traffic` for parcel ownership, site-close transfer, abnormal-state membership, count projection, versions, and idempotency.
- Add `embedded-software` for query predicates, event/recompute order, business scan guards, and DB/cache/UI writers.
- Add `vision-media` to preserve post-failure UI, narration, and physical-motion evidence boundaries.
