# Same-SKU Multi-piece Popup Cache Key Uses Product UUID

## Symptoms

- Mini Plus production mode has two stations enabled for multi-piece delivery.
- Station 1 scans SKU `111113`, opens the current category/SKU multi-piece popup, and sets temporary delivery quantity.
- Station 2 scans the same SKU and gets scan success, but the same multi-piece popup does not auto-open.
- Source resolution says `productPackageDataCache[siteUuid][productBarcode]` was wrong and should use `productUuid`.

## Fault Tree

- Confirmed branch: scanner input succeeded, but popup/business context did not resolve.
  - Case `minisort-test-pt-0018` video frames show operation desk 1 with `当前分类sku详情`, SKU `111113`, temporary maximum delivery quantity `3`, and remaining delivery counts.
  - Operation desk 2 shows the same SKU in the scan/input path and scan-success notification, but no corresponding popup.
- Confirmed branch: cache key mismatch.
  - Source analysis says this is a code bug.
  - Source resolution changes cache lookup from `productPackageDataCache[siteUuid][productBarcode]` to `productPackageDataCache[siteUuid][productUuid]`.
- Likely branch: barcode-keyed lookup misses the product package cache entry when the same SKU must be shared/resolved by product UUID across stations.
  - The second station's scan succeeds, so the failure is after barcode acquisition.
  - The missing popup is consistent with a cache miss or wrong identity key in the same-SKU multi-piece state.
- Blocked branch: exact event sequence.
  - No raw frontend/backend logs, cache snapshots, source diff file, or post-fix retest are local.

## Evidence Needed

- Frontend/backend logs for station 1 scan, temporary delivery quantity setting, station 2 scan, and popup decision.
- Cache snapshots for `productPackageDataCache`, `siteUuid`, `productBarcode`, and `productUuid` before and after both scans.
- Full source diff and regression test for same-SKU two-station multi-piece popup opening.
- Post-fix retest video proving station 2 opens the popup after station 1 sets the temporary quantity.

## Logs And Files To Inspect

- `cases/accepted/minisort-test/0018-N8lywtcOKicpOWkBRL6cMnKUnUh-2026-03-24-Mini-Plus-双站点扫描同一SKU拆行模式下扫描功能不生效.md`: source body.
- `assets/minisort-test-pt-0018/001-source-KDnrbBWUgoYcrnxcCBecLRqJnYd.mp4`: 15.2s H.264 MP4, 2868x1540.
- `/tmp/minisort-test-pt-0018-frames/frame-02.5s.jpg`: station 1 popup and station 2 scan/input state are visible.
- Search terms: `minisort-test-pt-0018`, `扫描同一SKU`, `双站点`, `多件投递模式`, `当前分类sku详情`, `扫描成功`, `productPackageDataCache`, `productBarcode`, `productUuid`, `siteUuid`, `111113`.

## Likely Causes

- Product package multi-piece state is keyed by product UUID, but the popup path attempted to read it by product barcode.
- Same SKU across two stations exposed the difference between barcode identity and product UUID identity.
- The second station scan reached the scan-success path but did not find the multi-piece cache entry needed to open the popup.

## Exclusion Checks

- Do not diagnose scanner hardware when the UI reports scan success.
- Do not route to `ORDER_NOT_FOUND_IN_ORDER_GROUP` / LockMission unless logs show mission creation failure.
- Do not route to abnormal-mouth cache ownership unless the symptom is abnormal-mouth display or redelivery data moving to the wrong side.
- Do not diagnose robot dispatch, lift, or mechanical flow before checking the popup/cache path; this case fails before delivery dispatch matters.
- Exclude cache-key mismatch only after proving `productPackageDataCache` is read and written with the same identity key and station 2 still fails.

## Confirmed Examples

- `minisort-test-pt-0018`: station 1 scans SKU `111113`, opens the multi-piece popup, and sets temporary quantity. Station 2 scans the same SKU but only gets scan success and no popup. Source fix changes `productPackageDataCache[siteUuid][productBarcode]` to `[productUuid]`.

## Unresolved Examples

- `minisort-test-pt-0018`: no raw logs, cache snapshot, original source diff image, automated regression test, or post-fix retest is local.

## Specialist Routing

- Start with `scheduler-traffic` for same-SKU multi-piece station ownership and popup/business-state flow.
- Add `embedded-software` for cache-key/source-code review around `productPackageDataCache`.
- Add `vision-media` for UI video/frame confirmation.
