# Locked-Sowing Allocation Does Not Exclude Fresh In-Transit State

## Symptoms

Use this branch for Mini Plus locked-sowing count changes when allocation or one-side close happens while parcels are still on the feeder, lift, robot, or delivery path.

Typical signals:

- a 50%/50% allocation produces `0/37` and `0/38` instead of the expected `0/37` and `0/37`;
- the allocation dialog remains open while a station counter changes;
- the UI warns `另一侧站点上有包裹正在投递，请在投递完后再执行这个操作`;
- unlocking one side later produces a peer total such as `0/74`, one less than the prior `37 + 38` denominator sum;
- after one station closes, unfinished feeder/lift/robot parcels are absent from the peer display, such as actual `0/41` instead of source-expected `2/41`;
- the first close yields `0/41`, but a later reopen recomputes `0/19 + 0/20` and a second close yields `0/39`, exposing a stale or mixed-lifecycle count boundary.

This branch covers allocatable-pool semantics, snapshot freshness, exactly-once parcel membership, split remainder, validation atomicity, and peer-cache propagation. It does not by itself prove an implementation defect or completed fix.

## Evidence Boundary

### Direct UI observations from `minisort-test-pt-0046`

- At modal open, station 2 shows `1/76`.
- While the modal remains open, station 2 changes to `2/76`.
- Confirm produces the in-delivery warning; the modal subsequently closes and the two displays become `0/37` and `0/38`.
- After station 1 is unlocked, station 2 changes to `0/74` and the UI reports `锁定条码可投递数量发生变化`.
- The 23.9-second video proves this visible chronology. It does not expose request payloads, snapshot versions, parcel identities, backend state, transaction outcome, or field definitions.

### Direct UI observations from `minisort-test-pt-0047`

- The 36.06-second, 2644x1440 recording shows both locked-sowing panels on SKU `111113`.
- Station 1 remains `0/21` while station 2 advances `1/21 -> 2/21 -> 3/21`.
- Between `8.25s` and `8.50s`, station 1 becomes unlocked and displays `未扫条码`; station 2 changes to `0/41`, and `锁定条码可投递数量发生变化` appears at UI event time `15:30:26`.
- The peer remains `0/41` through at least `30.25s`.
- Re-enabling station 1 changes the pair to `0/19 + 0/20` by `30.50s`.
- A second station-1 unlock between `33.75s` and `34.23s` changes station 2 to `0/39`; the same quantity-change toast appears at event time `15:30:52`, and `0/39` persists to the end.
- The AAC track is completely silent: all 1,590,208 decoded frames measured `-120 dBFS` peak/RMS.
- The recording proves UI chronology and count-vector changes. It does not show physical parcel locations, numerator/denominator semantics, backend data, calculation paths, transaction outcomes, callback handling, or a deployed fix.

### Source claims

- For `minisort-test-pt-0046`, a parcel was on a robot and had not reached the target grid during allocation. The source diagnosis is that locked sowing did not calculate in-transit quantity; its proposed repair is to subtract in-transit quantity.
- The source proposes a test with total 20, two undelivered products on robots, and one on the lift: deliverable should be 17; after the lift product is force-discharged and recovery completes, it should become 18.
- For `minisort-test-pt-0047`, one parcel was on the feeder/lift path and one on a robot when a station closed. The source expected the peer to show `2/41`, reports that `0/41` remained after both parcels dropped into bins, attributes the issue to missing robot/lift in-transit exclusion, and proposes excluding in-transit quantity during allocation.

Treat these statements as source claims until backend state, formula/version, transaction, and post-fix test evidence corroborate them.

## High-Value Inference

For `minisort-test-pt-0046`, `37 + 38 = 75` matches `76 - 1`, while the dialog later showed `2/76` and the peer eventually showed `0/74`. This is consistent with a modal-open snapshot being reused after one more item entered a counted/excluded state, or with confirm-time in-transit exclusion being incomplete.

It is not proof: `锁定数` numerator/denominator semantics are undocumented, and the later unlock operation may invoke a different calculation path. Keep snapshot freshness and state-membership errors as high-priority hypotheses, not confirmed internals.

For `minisort-test-pt-0047`, the first close leaves the peer at `0/41`,
whereas a later reopen produces `0/19 + 0/20` and a second close conserves
those denominators as peer `0/39`. This is consistent with two parcel
lifecycle changes being reconciled only at the later allocation boundary, or
with the first-close projection mixing an old denominator with a cleared
active-work numerator. It is not proof of either mechanism: the field
definitions, parcel identities, backend values, and versions are unavailable.

## Likely Causes

- The allocation command reused a modal-open snapshot after parcel state changed before confirm.
- Robot/lift/feeder/reserved states were omitted, overlapped, or reconciled with stale ownership.
- Allocation and one-side-close redistribution used inconsistent count formulas or cache versions.
- In-transit parcels were excluded from new allocation by being removed from the active ownership/progress set instead of remaining visible exactly once.
- Bin-drop completion updated parcel state but did not republish the closed-side aggregate; reopen forced a fresh calculation from a newer snapshot.
- Validation warned about an in-delivery parcel after or independently of an allocation mutation.
- An odd-unit split policy contributed to the visible 37/38 result, but only after the allocatable pool itself was already stale or wrong.

These are prioritized hypotheses. None is end-to-end confirmed without the evidence listed below.

## Fault Tree

1. **Snapshot freshness / TOCTOU**
   - Allocation inputs were captured when the UI showed `1/76` and reused after it changed to `2/76`.
   - Confirm-time recomputation or optimistic version validation is missing or ineffective.
2. **In-transit state membership**
   - Feeder, lift, robot, reserved, abnormal, or force-discharge states are omitted or double-counted.
   - A parcel changes owner/stage without atomic removal from the previous bucket.
3. **Count formula**
   - Total, completed, locked, reserved, abnormal, and in-transit terms use inconsistent signs or data sources.
   - Allocation and one-side-close redistribution use different formulas.
4. **Pool versus active-work semantics**
   - An in-transit parcel is correctly excluded from new allocation but incorrectly deleted from active ownership or the displayed unfinished count.
   - The denominator and numerator consume different parcel-lifecycle snapshots.
5. **Close/reopen reconciliation**
   - One-side close publishes a stale aggregate and later bin-drop callbacks do not refresh it.
   - Reopen or a second close forces a fresh calculation from a newer state/version.
6. **Split remainder**
   - The allocatable pool is correct, but odd-unit ownership for a 50%/50% split is wrong or undocumented.
7. **Validation and mutation atomicity**
   - The in-delivery warning may occur after mutation or on a separate path.
   - A rejected operation may still change persisted allocation or cache state.
8. **Cache/version propagation or UI rendering**
   - Persisted allocation may be correct while one station renders stale data.
9. **Recovery transition**
   - Force discharge or pickup-failure recovery does not reconcile parcel membership exactly once.

Investigate in that order. Do not begin with scanner or robot hardware when the evidence is a post-allocation count mismatch.

## Evidence Needed

- Frontend request/response and backend service logs for one allocation operation.
- Modal-open and confirm snapshot/version, plus pre/post persisted readback and cache versions.
- Parcel-level feeder/lift/robot/station/destination/abnormal/force-discharge state ledger.
- Exact definitions for the locked-count numerator and denominator.
- Formula or code/config diff, deployment evidence, and synchronized post-fix regression results.
- Explicit odd-remainder policy and no-mutation-on-warning transaction proof.

## Logs And Files To Inspect

- Allocation API request/response, operation ID, validation result, and transaction commit/rollback record.
- Scheduler/service logs for parcel state and station ownership changes between modal open and confirm.
- DB/cache snapshots for total, completed, locked, reserved, abnormal, in-transit, allocatable, and per-station values.
- Feeder/lift/robot callbacks for pickup, delivery, failure, force discharge, retry, and terminal transitions.
- Frontend store/cache version and render inputs for both desks.
- Source diff and tests for allocation, one-side close redistribution, recovery, and odd-remainder handling.

## Diagnostic Procedure

### 1. Capture one operation and one parcel ledger

Record at modal open and confirm:

- allocation operation ID, SKU/product UUID, both site UUIDs, percentages;
- source snapshot/version and confirm snapshot/version;
- total, completed, locked, reserved, abnormal, force-discharge, and allocatable counts;
- each relevant parcel ID and its feeder/lift/robot/station/destination state;
- close/reopen operation IDs, parcel-lifecycle callback IDs, and the exact
  numerator/denominator producer for each rendered value;
- request, validation result, transaction result, persisted readback, cache
  version, projection version, and rendered values.

The same operation ID and parcel identities must connect these records.

### 2. Prove snapshot freshness

- If any parcel changes state while the modal is open, confirm must recompute atomically or fail on version mismatch.
- A stale confirmation must not silently commit old quantities.
- Compare modal-open and confirm inputs directly; timestamps alone are insufficient without a version or consistent state snapshot.

### 3. Prove count conservation

Define the state sets before evaluating the arithmetic. A useful invariant is:

```text
allocatable = total_remaining
            - excluded_in_transit
            - other_explicitly_excluded_states

sum(per_station_allocations) == allocatable
```

The exact production formula may differ, but every parcel identity must belong
to exactly one counted or explicitly excluded state. Excluding a parcel from
new allocation must not remove it from authoritative ownership or active-work
progress. Never subtract an aggregate in-transit number without proving that
its parcel set does not overlap completed, abnormal, reserved, or locked sets.

For a one-side close, preserve both the aggregate and ordered station vector:

```text
before_close_allocations = (site_1, site_2)
after_close_peer_total == sum(before_close_allocations)
active_in_transit is preserved exactly once under its current owner
```

The observed `0/19 + 0/20 -> 0/39` sequence is a useful conservation example,
not a definition of the production fields.

### 4. Separate split policy from pool calculation

- Record the deterministic owner of an odd remainder for 50%/50%.
- First prove the allocatable pool; then verify the split.
- Do not call `37/38` harmless rounding when a later independently rendered total is 74 or when in-transit state changed during the dialog.

### 5. Prove warning atomicity

When the UI says to wait and retry:

- the rejected operation must make no persisted allocation change;
- pre/post state, transaction outcome, and cache versions must be compared under the same operation ID;
- a warning toast alone is not proof of rejection or rollback.

### 6. Validate recovery transitions

For feeder error, robot pickup failure, or force discharge:

- remove the parcel from its old in-transit bucket exactly once;
- add it to the terminal, retry, or deliverable bucket exactly once;
- recompute and publish the new quantity only after the transition commits.

### 7. Compare first close with forced recomputation

- Preserve the first-close, parcel-completion, reopen, and second-close
  operations as separate IDs and versions.
- If the first close stays `0/41` but reopen yields `0/19 + 0/20`, identify
  which state/version changed and which callback or operation published it.
- Compare DB/cache, API, and UI values at each boundary. A later corrected
  vector does not prove whether the earlier defect was formula, state
  membership, commit, cache propagation, or rendering.

## Required Test Matrix

- Modal opens with one in-transit parcel; a second enters in transit before confirm.
- Confirm with unchanged snapshot and with changed snapshot/version.
- 50%/50% split for even and odd allocatable totals, with explicit remainder ownership.
- One parcel each on feeder/lift and robot during allocation.
- One station closes while peer parcels remain unfinished.
- Exact pt0047-class sequence: `0/21 + 3/21`, first close, both in-transit
  parcels complete, reopen to `0/19 + 0/20`, then second close to `0/39`.
- Assert that active in-transit parcels are excluded from new allocation but
  remain represented exactly once in ownership and active-work progress.
- Duplicate, delayed, missing, and out-of-order bin-drop/close/reopen callbacks
  converge under one version without a stale peer projection.
- Warning/rejection path proves zero persisted or cache mutation.
- Source-proposed total 20, robot in-transit 2, lift in-transit 1 gives 17.
- Force-discharge recovery of one lift parcel changes 17 to 18 only after committed recovery.
- Duplicate and out-of-order callbacks preserve exactly-once parcel membership.
- Post-fix UI, API, persisted state, and parcel ledger agree under the same operation IDs.

The 20/2/1 and recovery-to-18 values are a source-provided test design, not proof that a fix already passed.

## Exclusion Checks

- Do not diagnose robot hardware failure merely because a parcel is on a robot.
- Do not diagnose scanner failure when both desks show the same SKU and the mismatch appears after allocation.
- Do not equate `1/76` or `2/76` with exact in-transit quantity until field semantics are documented.
- Do not infer transaction abort from the warning text.
- Do not accept odd rounding until the allocatable pool and remainder policy are both proved.
- Do not call the source-proposed subtraction a confirmed fix without code/config diff, deployment evidence, and a synchronized post-fix retest.
- Do not equate "exclude in-transit from allocatable" with deleting in-transit
  parcels from ownership or active-work display.
- Do not infer that persistent `0/41` is backend-only or UI-only before
  comparing ledger, DB/cache, API, and projection versions.
- Do not use the later `0/19 + 0/20 -> 0/39` result as proof that the first
  close path was correct.
- Keep WRS timeout rollback, abnormal-mouth ownership, close-site feedback ordering, dual-exception preallocation shift, and full-box slow movement on their separate routes.

## Confirmed Examples

- `minisort-test-pt-0046`: the UI chronology directly shows modal-open `1/76 -> 2/76`, the in-delivery warning, post-confirm `0/37 + 0/38`, then peer `0/74` after station 1 unlocks. This confirms the visible count mismatch and one-item reconciliation pattern, not its backend cause.
- `minisort-test-pt-0047`: the reviewed recording directly shows
  `0/21 + 1/21 -> 0/21 + 2/21 -> 0/21 + 3/21`, first close to peer `0/41`,
  persistence through `30.25s`, reopen to `0/19 + 0/20`, and second close to
  peer `0/39`. It confirms the UI chronology and arithmetic contrast, not the
  source-reported physical parcel state or backend cause.

## Unresolved Examples

- `minisort-test-pt-0046`: snapshot freshness, field semantics, exactly-once parcel membership, formula, warning atomicity, persisted result, and source-proposed fix remain unverified.
- `minisort-test-pt-0047`: field definitions, physical parcel state, stable
  identities, first-close/reopen versions, callback outcomes, redistribution
  data source, implementation change, deployment identity, and post-fix retest
  remain unresolved.

## Case Mappings

- `minisort-test-pt-0046`: allocation-dialog state changes during 50%/50% confirmation; observed `0/37 + 0/38`, then peer `0/74` after unlock. Highest-value checks are snapshot freshness, state membership, count conservation, and warning atomicity.
- `minisort-test-pt-0047`: one-side close with source-reported unfinished
  feeder/lift/robot parcels; direct UI sequence reaches `0/41`, later
  recalculates `0/19 + 0/20`, then closes to `0/39`. Reuse pool-versus-progress
  membership, identity-ledger, versioned redistribution, callback, projection,
  and conservation invariants while keeping its source claims distinct from
  direct observations and from case 0046.

## Search Terms

`minisort-test-pt-0046`, `minisort-test-pt-0047`, `锁定播种`, `扫描同一SKU`, `50%`, `0/37`, `0/38`, `0/74`, `1/76`, `2/76`, `0/21`, `3/21`, `0/41`, `2/41`, `0/19`, `0/20`, `0/39`, `包裹未投递完成前关闭一侧站点任务`, `另一侧站点上有包裹正在投递`, `锁定条码可投递数量发生变化`, `在途量`, `机器人上`, `提升模组`, `可投递量`, `在途归属`, `站点关闭重分配`, `快照版本`, `在途状态`, `分配守恒`, `强排`.

## Specialist Routing

- Start with `scheduler-traffic` for allocation ownership, state sets, snapshot/version, transaction, and cache semantics.
- Add `embedded-software` for formula, event ordering, exactly-once state transitions, and fail-on-stale implementation review.
- Add `vision-media` to preserve what the UI chronology proves and what it cannot prove.
