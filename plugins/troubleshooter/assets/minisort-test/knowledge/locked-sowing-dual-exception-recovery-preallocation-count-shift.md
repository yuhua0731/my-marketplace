# Locked-Sowing Dual Exception Recovery Shifts Station Ownership

source_set: `minisort-test-pt-0049`
case_count: 1 reviewed locked-sowing dual-station exception-recovery case
status: runtime rules for a conserved aggregate with an incorrect per-station ownership vector; the exact implementation cause and proposed pre-allocation fix remain unverified

## Symptoms

- Mini Plus production mode has two stations locked to the same SKU.
- A stable `0/2 + 0/8` allocation later becomes `1/2 + 1/8` while one parcel is active on each side.
- Both stations show exception popups; station 1 is recovered before station 2.
- After station 1 recovery, station 1 is `0/3` while station 2 still shows `1/8`; after station 2 recovery the final vector is `0/3 + 0/7`.
- The aggregate denominator remains 10, but one unit of station ownership moves from station 2 to station 1.
- UI may show `锁定条码可投递数量发生变化`.

## Fault Tree

1. Confirm the exact dual-recovery sequence.
   - Record both station IDs, SKU, numerator/denominator values, exception types, and popup times.
   - In `minisort-test-pt-0049`, original video shows `0/2 + 0/8`, then `1/2 + 1/8`, both popups, `0/3 + 1/8` after station 1 recovery, and `0/3 + 0/7` after station 2 recovery.
2. Test the station-ownership invariant before aggregate arithmetic.
   - Compare the ordered pair `(station1Qty, station2Qty)` and parcel-owner set after every recovery step.
   - `2 + 8 == 3 + 7` does not make the recovery correct.
3. Test for a non-commutative aggregate/peer-state read.
   - Replay both recovery orders from the same snapshot.
   - The source claims the first side is derived from total deliverable quantity minus the later side's mutable quantity while an in-transit unit remains there; treat this as a hypothesis until logs or code identify the read and writer.
4. Inspect per-side allocation snapshots and state ownership.
   - Trace pre-allocated, in-transit, grid-arrived/completed, abnormal, recoverable, and deliverable states by parcel ID and station ID.
   - Check whether recovery uses the station's own immutable/versioned snapshot or rebalances from peer live state.
5. Inspect concurrency, retries, and versions.
   - Correlate popup generation, operator action, API receipt, state version read, write/commit, cache publication, and UI refresh.
   - Check duplicate callback idempotency, stale-version rejection, partial commits, and retry reconciliation.
6. Separate UI, cache, and persistence.
   - The video proves the displayed transition, not the backend formula, persisted owner, or deployment of a fix.

## Diagnostic Rules

- Compare per-station ownership vectors and parcel-owner sets; aggregate conservation alone is insufficient.
- `recover(A); recover(B)` and `recover(B); recover(A)` must converge to the same station vector and parcel ownership from the same starting snapshot.
- Restore each side from its own immutable/versioned allocation snapshot; do not compute it from `aggregate - peerCurrentQty` while peer state is mutable.
- Treat counters as projections of an identity ledger spanning pre-allocated, in-transit, grid-arrived/completed, abnormal, and recoverable states.
- Make recovery operation-ID idempotent and reject or reconcile stale-version writes.
- Preserve backend event/commit order separately from popup display/close order.
- Treat `锁定条码可投递数量发生变化` as an observed refresh signal, not proof of writer, formula, persistence, or repair.
- A fix requires both recovery orders, either-side in-transit placement, duplicate callback, partial-commit retry, and post-deployment tests that assert aggregate and owner vector.

## Evidence Needed

- Frontend and backend logs with station, SKU, parcel, exception, allocation, and recovery operation IDs.
- State reads/writes with versions and commit results for both recovery orders.
- DB/cache snapshots of per-station pre-allocation, in-transit, completed, abnormal, recoverable, deliverable, and parcel owner.
- Definitions for the displayed numerator and denominator at each transition.
- Source diff and deployed build showing the actual rollback source and idempotency/version behavior.
- Post-fix video/log regression for both orders and single-side recovery.

## Logs And Files To Inspect

- Runtime knowledge source case: `minisort-test-pt-0049`.
- Original video identity: token `CDHJbiragoZUT0xMtmWcu3ncn3c`, SHA-256 `524ffcb2569c540c414b6df6ae0197a8e05d42dd7c475a8c884e7b72b719e705`, 148.235s, 2560x1486.
- Key video windows: `68-88s` first dual recovery; `98-123.5s` second setup; `123.5-143.5s` second dual recovery and ownership shift.
- Service searches: station ID, SKU, parcel ID, allocation/recovery operation ID, version, pre-allocation, in-transit, abnormal, commit, retry, and cache publication.
- Search terms: `双异常`, `恢复顺序`, `0/2`, `0/8`, `1/2`, `1/8`, `0/3`, `0/7`, `站点归属`, `总量守恒`, `预分配数量`, `在途量`, `顺序无关`, `幂等`, `锁定条码可投递数量发生变化`.

## Likely Causes

- Non-commutative recovery reads aggregate quantity plus peer-side mutable state, causing the first recovered side to absorb a peer in-transit unit.
- Per-side pre-allocation/ownership snapshot is missing, stale, overwritten, or not selected as the rollback source.
- Duplicate or out-of-order recovery callbacks, stale versions, or partial commits rebalance one side without atomically preserving the ownership vector.
- UI cache and persisted ownership diverge. This remains open until snapshots identify the affected layer.

## Exclusion Checks

- Do not diagnose scanner hardware from `扫码失败:111112`; it does not explain a conserved-total cross-station ownership transfer.
- Do not infer backend event or commit order from popup order alone.
- Do not call `aggregate - peerCurrentQty` the confirmed implementation without logs or code.
- Do not call the source's pre-allocation proposal a verified fix without a source diff, deployed build, and post-fix regression.
- Keep `minisort-test-pt-0046` separate: it is allocation-time in-transit exclusion (`0/37` vs `0/38`), not ordered dual recovery (`0/2 + 0/8 -> 0/3 + 0/7`).
- Do not close the incident because the aggregate denominator remains 10.

## Confirmed Examples

- `minisort-test-pt-0049`: revision 239 and the current source-visible MP4 were reviewed. Video directly shows the two station popups, the expected baseline `0/2 + 0/8`, the second-cycle `1/2 + 1/8`, station 1 recovery producing `0/3 + 1/8`, and station 2 recovery producing `0/3 + 0/7`. The source claims a later-side in-transit unit and proposes per-side pre-allocation rollback; neither the exact formula nor the fix is independently verified.

## Unresolved Examples

- `minisort-test-pt-0049`: no service logs, operation/version trace, DB/cache/parcel ledger, field definitions, source diff, deployed build identity, reverse-order regression, or post-fix retest is available.

## Specialist Routing

- Start with `scheduler-traffic` for per-station ownership, allocation/recovery transaction ordering, idempotency, and state versions.
- Add `embedded-software` for service/cache/UI writers, formulas, and implementation diff.
- Add `vision-media` for the exact popup/count timeline and evidence boundary.
