# Same-SKU Multi-piece Popup Missing After Scan Acceptance

## Route This Pattern

Use this branch when two Mini Plus operation desks are in same-SKU multi-piece or split-line delivery and:

- one desk opens `当前分类sku详情` and establishes a temporary delivery quantity;
- the peer desk scans the same SKU and shows `扫码成功` but does not open the popup; and
- there is no stronger mission, abnormal-mouth, robot, lift, or mechanical failure signature.

Primary area: `omnisort.minisort_test.same_sku_multi_piece_popup_cache_key_product_uuid`.

Specialists: `scheduler-traffic`, then `embedded-software`, then `vision-media`.

## Reviewed Pattern Evidence

- A 15.2-second, 2,868x1,540 recording shows operation desk 1 opening `当前分类sku详情` for barcode `111113` after `扫码成功`.
- The desk-1 popup shows temporary maximum delivery quantity `3`, deliverable quantity `185`, current quantity `3`, and remaining count `37`.
- Operation desk 2 shows `111113` and two visible `扫码成功` notifications while the peer popup remains open, but no corresponding popup appears through the recording end.
- The recording UI spans about `2026-03-24 15:12:26` to `15:12:41`; the two desk-2 success notifications carry send times `15:12:33` and `15:12:38`.
- Desk 2 briefly passes through `未扫条码` / single-piece display and returns to multi-piece input. The recording does not reveal the event or hidden state behind this transition.
- A reviewed code comparison shows one reader changing from `productPackageDataCache[siteUuid][productBarcode]` to `productPackageDataCache[siteUuid][productUuid]` before `createOrderFromSiteCache(cache)`.

These are reusable pattern observations from reviewed evidence. Do not present their timestamps, counts, or UI state as facts from a new incident unless the new incident independently contains them.

## Evidence Boundary

- The video confirms an application-visible scan-success event and popup asymmetry. It does not expose scanner transport, request correlation, cache values, popup predicates, exceptions, or deployed code.
- The comparison image confirms the displayed expression change only. It does not identify the source file, writer contract, repository, commit, build, deployment, execution, or test outcome.
- The source attributes the defect to a wrong field and proposes `productUuid`; this remains a source-attributed candidate cause until runtime evidence and a post-change replay close the loop.
- Same SKU does not prove that raw barcode, `productBarcode`, and `productUuid` are equal or interchangeable.

## Fault Tree

1. Scan acceptance and correlation
   - physical/browser input, duplicate/debounce handling, request creation, application acknowledgement, and stable event IDs.
2. Product identity resolution
   - raw/normalized barcode, SKU lookup, `productBarcode`, `productUuid`, and one-to-many barcode/product mappings.
3. Site-scoped cache contract
   - desk-to-`siteUuid` mapping, initialization, writer/read key symmetry, entry version, visibility, lifetime, and invalidation.
4. Same-SKU role and state
   - temporary quantity, mother/child or split-line role, ownership, multi-piece mode, inheritance, and concurrent update ordering.
5. Popup decision and rendering
   - `createOrderFromSiteCache`, eligibility predicate, suppression guard, exception, popup instance state, and render result.
6. Change closure
   - exact commit/build/deployment, before/after trace, and repeated regression.

## Ordered Checks

1. Join one scan using an event/request ID from browser input through scan acknowledgement, product resolution, cache lookup, popup decision, and render result.
2. Record both desks' station ID, `siteUuid`, raw and normalized barcode, SKU, `productBarcode`, `productUuid`, mode, role, and temporary-quantity state.
3. Snapshot `productPackageDataCache` before desk 1 scan, after desk 1 quantity update, and before/after each desk 2 scan. Record exact keys, values, versions, hits, misses, and mutations.
4. Compare the cache writer and every reader. Prove whether the writer uses `productUuid`, barcode, a composite key, or another identity; preserve `siteUuid` in the comparison.
5. Trace the cache value through `createOrderFromSiteCache`, eligibility/suppression predicates, exceptions, popup creation, and UI render acknowledgement.
6. Repeat with logging enabled before changing code. If the reader key mismatches the writer contract, test the smallest path-specific correction rather than globally replacing barcode keys.

## Diagnostic Rules

- `RULE-01`: locate the first missing edge in `input -> accepted -> product -> site -> cache -> eligibility -> popup decision -> render`.
- `RULE-02`: treat identity and site as one evidence tuple; a correct product key with the wrong `siteUuid` still misses.
- `RULE-03`: same SKU is a business grouping, not proof of identity equality. Capture actual barcode and UUID values.
- `RULE-04`: a `扫码成功` toast moves priority downstream of basic application acceptance but does not fully exclude transport, replay, duplicate, debounce, or event-correlation faults.
- `RULE-05`: variable names and a proposed diff are hypotheses about a cache schema. Confirm the writer/read contract and runtime entry before declaring root cause.
- `RULE-06`: keep cache miss, stale visibility, role ownership, suppression, exception, and render failure separate until the first missing edge is observed.
- `RULE-07`: do not replace all barcode-keyed caches mechanically; validate the contract of this `productPackageDataCache[siteUuid]` path.

## Exclusions

- Do not call scanner hardware confirmed healthy from a UI toast alone.
- Do not call `productBarcode -> productUuid` a verified fix from a screenshot or source statement alone.
- Do not route to `ORDER_NOT_FOUND_IN_ORDER_GROUP` / LockMission without mission or order-group miss evidence.
- Do not route to abnormal-mouth cache ownership without abnormal parcel display or redelivery ownership movement.
- Do not route to quantity inheritance/reallocation when the primary missing edge is popup creation.
- Do not diagnose robot dispatch, lift, CAN, or mechanical delivery before the popup/business-state chain reaches those systems.

## Closure Criteria

- Capture an exact source file, commit, reviewed diff, build or browser bundle identity, deployment target, and deployment time.
- In before/after traces, prove the cache writer and reader use the same intended key tuple and desk 2 reaches popup-render acknowledgement.
- Repeat the original order: both desks in multi-piece mode, desk 1 scans the SKU and sets temporary quantity, then desk 2 scans the same SKU and opens the correct popup state.
- Cover unequal barcode/UUID values, multiple barcodes for one product, separate `siteUuid` values, concurrent scans, retries, and mode off/on transitions.
- Regress neighboring same-SKU branches: LockMission/order-group miss, mother/child quantity inheritance, stale closed-task reopen, abnormal-mouth ownership, and lift-route/order synchronization.

## Search Terms

- `双站点扫描同一SKU`, `只提示扫描成功`, `未自动弹出多件投递弹窗`, `当前分类sku详情`, `临时最大投递量`
- `productPackageDataCache`, `productBarcode`, `productUuid`, `siteUuid`, `createOrderFromSiteCache`
- `cache hit`, `cache miss`, `popup decision`, `popup suppression`, `scan accepted`, `station role`, `multi-piece`, `split-line`

## Symptoms

- One operation desk opens the same-SKU multi-piece popup and sets temporary quantity; the peer desk shows `扫码成功` for that SKU but no popup.
- The primary missing edge is between application scan acceptance and popup render, not yet a confirmed cache miss.

## Evidence Needed

- Correlated scan, product-resolution, site-selection, cache lookup, popup-decision, exception, and render records for both desks.
- Actual barcode/SKU/UUID values, cache writer/read keys and snapshots, exact code/build/deployment identity, and repeated post-change replay.

## Logs And Files To Inspect

- Browser input and notification events; frontend/backend/API/websocket logs; product identity records; `productPackageDataCache` writer/read code and runtime snapshots; popup predicate and render traces; build and deployment manifests.
- Search the terms in `Search Terms` and preserve stable request, operation, station, site, product, and cache-entry identities.

## Likely Causes

- Strong candidate: a site-scoped cache entry is written under `productUuid` but one popup path reads it under `productBarcode`.
- Other live branches: wrong `siteUuid`, stale cache visibility, role/ownership state, duplicate/debounce suppression, exception, or render failure.

## Exclusion Checks

- Apply every item in `Exclusions`; especially do not promote a UI toast to complete scanner proof or a comparison image to a deployed fix.
- Keep LockMission, abnormal-mouth ownership, quantity inheritance, lift/robot, CAN, and mechanical branches separate unless their own signatures appear.

## Confirmed Examples

- Reviewed pattern evidence confirms two peer-desk application success notifications without a peer popup while desk 1's detail popup remains visible.
- Reviewed code-image evidence confirms the displayed reader-key substitution only; it does not confirm runtime causality or repair.

## Unresolved Examples

- No reviewed example yet includes correlated cache values, exact writer code, deployed build identity, and a successful two-station post-change replay.

## Specialist Routing

- Start with `scheduler-traffic` for station role, state ownership, cache lifecycle, and popup decision flow.
- Add `embedded-software` for identity schema, writer/read code, exceptions, build, and deployment evidence.
- Add `vision-media` for UI event order and for separating visible behavior from hidden-state claims.
