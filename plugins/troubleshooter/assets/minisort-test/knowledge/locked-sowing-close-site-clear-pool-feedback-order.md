# Locked-sowing Close-site Clear-pool Feedback Order

source_set: `minisort-test-pt-0045`
case_count: 1 Mini Plus locked-sowing one-side close/reassignment case
status: runtime rules for cross-site lock-assignment loss after one station closes

## Symptoms

- Two Mini Plus operation desks use same-SKU locked sowing.
- Closing/unlocking one desk should return or merge its remaining quantity to the active peer.
- Instead, the peer loses its locked barcode/count assignment. Its locked-sowing mode may remain enabled, so do not collapse mode, assignment, and accounting into one state.
- In the reviewed video, both desks show `111114 / 0/5`; desk 2 is closed, then desk 2 clears and desk 1 loses `111114 / 0/5` within about 0.1 seconds. Desk 1 remains mode-enabled while both cards show `未扫条码`.

## Fault Tree

1. Separate the three state layers.
   - Record mode-enabled, locked barcode/count assignment, and deliverable/remaining accounting independently for every site.
   - Case `0045` directly shows peer mode enabled while peer assignment disappears.
2. Reconstruct the cross-site transition.
   - Correlate close receipt, source remaining quantity, every pool clear, eligible-peer selection, feedback/merge, lock assignment, persistence, and UI publication by operation ID and generation.
3. Check global mutation order.
   - The old screenshot shape calls `clearProductBarcodePool()` and can immediately await `feedLockModelBack(barcodePool)` inside one site iteration.
   - The proposed shape clears participating pools and builds `feedBackList`, then performs feedback in a second loop.
   - Require all clears to finish before the first feedback reads shared state.
4. Check snapshot semantics.
   - Saving `const barcodePool = productBarcodePool` does not prove a value snapshot. If clear mutates the object in place, feedback may receive an emptied or stale reference.
   - Verify clone/immutability and log a pre-clear snapshot identity/hash.
5. Check target cardinality.
   - The shown feedback loop contains `break`; it processes only the first eligible entry.
   - Prove exactly one peer is a product invariant, or handle zero/one/many targets explicitly.
6. Check transaction and retry behavior.
   - Partial clear, duplicate close, concurrent close, stale generation, or retry can expose mixed station state or double-merge quantity.

## Diagnostic Rules

- Diagnose a peer lock-assignment clear even when its locked-sowing mode toggle stays enabled.
- Prove clear-all-before-feedback with timestamped per-site logs; source text and code shape alone do not prove deployed runtime order.
- Prove feedback receives an immutable pre-clear snapshot, not merely a variable holding a mutable reference.
- Log the complete eligible target set. A loop with `break` requires an exactly-one-target invariant.
- Make close/reassignment atomic by operation/generation and idempotent under duplicate, retry, and concurrent close events.
- Require both close directions, source `1/2 + 2/18`, video `0/5 + 0/5`, zero/in-transit/abnormal states, zero/one/many targets, mutable-reference behavior, and reconnect/restart in regression.
- Close only when the active peer retains mode and the expected barcode/count, receives one correct prompt, persists the merged quantity, and never transiently clears unintentionally.

## Evidence Needed

- Frontend/backend logs for close, prompt, `clearProductBarcodePool`, `feedLockModelBack`, target selection, versions, writes, and commits.
- Before/after cache or DB snapshots for each site's pool, locked barcode/count, remaining quantity, and mode flag.
- Complete source file/function/caller and proof of value-copy or reference semantics for `barcodePool`.
- Contract for `feedLockModelBack`, `sortModelIsFromLock`, `break`, and more-than-two-site topology.
- Deployment identity tying the change to `mini-v2.2.2-6-ge18663d6` or a later build.
- Same-state post-fix replay proving inherited quantity, persistence, retry safety, and no peer assignment clear.

## Logs And Files To Inspect

- Runtime area: `omnisort.minisort_test.locked_sowing_close_site_clear_pool_feedback_order`.
- Search terms: `关闭一侧任务`, `另一侧不会自动继承`, `模式开启`, `锁定条码清空`, `clearProductBarcodePool`, `productBarcodePool`, `feedLockModelBack`, `feedBackList`, `sortModelIsFromLock`, `break`, `111114`, `0/5`, `未扫条码`, `锁定条码可投递数量发生变化`.
- Preserve site UUID, source/target set, operation ID, generation/version, snapshot identity, before/after pool contents, remaining quantity, lock assignment, mode flag, and commit result.

## Likely Causes

- Strong candidate: feedback runs while participating station pools are only partially normalized because clear and feedback are interleaved.
- Open: saved pool data aliases an object mutated by clear, so two-phase syntax still does not preserve content.
- Open: `break` selects the wrong or only first target when eligibility cardinality is not exactly one.
- Open: partial transaction, stale generation, duplicate callback, concurrent close, or retry publishes mixed cross-site state.

## Exclusion Checks

- Do not say both mode toggles turn off; the reviewed peer remains mode-enabled while its assignment clears.
- Do not diagnose scanner/RFID when barcode assignment succeeds before the close transition.
- Do not diagnose robot dispatch without robot/task evidence.
- Keep allocation-time in-transit mismatch (`0046`), abnormal-mouth exclusion (`0048`), and dual-exception ownership shift (`0049`) on their distinct routes.
- Do not say `feedBackList` feeds all peers when the visible code contains `break`.
- Do not call the proposed change deployed or fixed without runtime and post-fix proof.

## Confirmed Examples

- `minisort-test-pt-0045`: video directly shows desk 2 close followed by peer desk 1 losing `111114 / 0/5` while desk 1's locked-sowing mode remains enabled. The original code screenshot directly shows interleaved clear/feedback versus a two-phase list and a first-target `break`.

## Unresolved Examples

- `minisort-test-pt-0045`: source `1/2 + 2/18` scenario, backend mutation order, pool snapshot semantics, more-than-two-site behavior, exact deployed code, inherited quantity, persistence, and post-fix result remain unverified.

## Specialist Routing

- Start with `scheduler-traffic` for site ownership, target set, operation/generation, transaction, and idempotency.
- Add `embedded-software` for mutation ordering, object-reference semantics, `break`, and state publication.
- Add `vision-media` to distinguish mode from assignment and preserve the observed UI chronology.
