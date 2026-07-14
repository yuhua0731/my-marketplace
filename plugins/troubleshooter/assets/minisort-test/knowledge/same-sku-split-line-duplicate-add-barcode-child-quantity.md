# Same-SKU Split-line Duplicate Add-barcode Child Quantity

source_set: `minisort-test-pt-0021`
case_count: 1 Mini Plus same-SKU split-line duplicate scanner request / child inherited quantity case
status: runtime routing rules for same-SKU split-line or multi-piece delivery where the child side inherits a smaller job quantity than the mother side's displayed remaining maximum after near-duplicate `add-barcode` requests

## Symptoms

- Mini Plus production mode has both stations enabled for multi-piece delivery.
- Mother and child sides are sorting the same SKU in split-line mode.
- After the mother side completes two deliveries and faults, the child side continues sorting.
- After the mother side fault is repaired, the child side scans the SKU again.
- Expected: child side finishes the current job, then blocks the next job because the mother side still has a fault, closes the split-line task window, and later selects the intended next job.
- Actual: child side automatically selects JOB `2`, while the mother side still has JOB `5`.
- UI/video shows mother side with large remaining delivery capacity and child side with only `可投递量(2)` / `当前投递个数 2` / `剩余的投递次数 1`.

## Fault Tree

1. Confirm same-SKU split-line business state.
   - Both stations are in production / multi-piece delivery mode.
   - Mother side and child side are operating the same product barcode.
   - The symptom is inherited child job quantity, not missing popup or mission creation failure.
2. Inspect duplicate scan input.
   - Local log screenshot shows `POST /api/site/conveyor/add-barcode HTTP/1.1` from `10.0.64.141`.
   - The same `productBarcode: 111112` and `siteUuid: M123-SITE-2` appear twice at `2026-03-26T14:18:00.595000+0800` and `2026-03-26T14:18:00.608000+0800`.
   - The interval is about `0.013s`, matching the source analysis that the scanner likely sent two interface calls.
3. Inspect split cache queue.
   - The screenshot shows `push event to queue: split-father-site-cache-to-son-site-cache-queue`.
   - The queue task info remains on the same split cache transfer queue after the duplicate add-barcode requests.
   - A following error appears on that queue with `TypeError: Cannot set properties of undefined`.
4. Inspect UI quantity result.
   - Video frames show operation desk 1 still has JOB quantity/remaining capacity while operation desk 2 inherits only `可投递量(2)`.
   - This points to a duplicate scan / repeated cache transfer corrupting or shrinking the child-side inherited quantity.
5. Fix branch.
   - Source resolution says to intercept the second request.
   - Treat duplicate `add-barcode` calls inside a very short idempotency window as scanner/input dedupe, before pushing another split cache transfer.

## Diagnostic Rules

- For same-SKU split-line child-side quantity mismatch, check duplicate `add-barcode` timestamps before debugging allocation formulas.
- Use `(siteUuid, productBarcode, split-line context, active job/cache identity)` as the dedupe key; do not dedupe unrelated later scans for a completed job.
- If two `add-barcode` requests for the same SKU/site arrive within tens of milliseconds and both enqueue `split-father-site-cache-to-son-site-cache-queue`, suspect non-idempotent split cache transfer.
- Preserve the before/after UI quantities on both stations: mother current job/remaining maximum, child inherited `可投递量`, current delivery count, and remaining delivery count.
- If the queue error is `Cannot set properties of undefined`, inspect whether the first queue task moved or cleared the child cache that the second task tries to mutate.
- The recovery/fix should reject or no-op the duplicate request; it should not merely mask the final UI quantity.

## Evidence Needed

- Raw backend logs around `2026-03-26 14:18:00.590~14:18:00.720`, not only the screenshot.
- Scanner/device logs proving whether the duplicate request was hardware repeat, debounce failure, or client retry.
- DB/cache snapshots for mother/child job quantities before the two `add-barcode` requests and after queue processing.
- Source diff for the duplicate-request intercept/idempotency check.
- Post-fix retest proving only the first scan is accepted and child-side inherited quantity matches the intended mother-side remaining maximum.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0021-HI2DwG6PziKwkUkDBL5cxQJVn1b-2026-03-26-Mini-Plus-扫描同一SKU拆行模式下子侧继承的数量不是母侧展示的剩余最大量.md`.
- Local image: `assets/minisort-test-pt-0021/001-image-9f5dfcf71440.png`.
  - Shows duplicate `POST /api/site/conveyor/add-barcode HTTP/1.1` requests for `productBarcode: 111112`, `siteUuid: M123-SITE-2`, timestamps `14:18:00.595` and `14:18:00.608`.
  - Shows `split-father-site-cache-to-son-site-cache-queue` and a later queue error `Cannot set properties of undefined`.
- Local video: `assets/minisort-test-pt-0021/002-source-Z9Jmbl9Bwoc6ORxHVlFcAU4Rnyh.mp4`.
  - 9.2s H.264 MP4, 2780 x 1440.
  - Representative AVFoundation frame inspection at `0s`, `4s`, and `8s` shows operation desk 1 and operation desk 2 split-line SKU details and mismatched inherited quantities.
- Search terms: `minisort-test-pt-0021`, `扫描同一SKU`, `拆行模式`, `子侧继承`, `剩余最大量`, `add-barcode`, `/api/site/conveyor/add-barcode`, `split-father-site-cache-to-son-site-cache-queue`, `0.013S`, `111112`, `M123-SITE-2`, `Cannot set properties of undefined`, `对第二次的进行拦截`.

## Likely Causes

- Scanner or client sent two `add-barcode` requests for the same SKU/site inside a 13 ms window.
- Split-line father-to-child cache transfer was not idempotent; the first queue task changed cache state, and the second task reused stale or cleared structures.
- Child-side job selection used the corrupted/repeated transfer result and inherited JOB `2` while the mother side still had JOB `5`.
- Less likely as primary cause: normal allocation formula bug, because the source analysis and log screenshot point to duplicate scan input and split-cache queue handling.

## Exclusion Checks

- Do not route to same-SKU popup cache-key mismatch unless station 2 scan succeeds but no popup opens.
- Do not route to `ORDER_NOT_FOUND_IN_ORDER_GROUP` / LockMission unless mission creation or order lookup fails.
- Do not route to locked-sowing allocation branches unless the mode is locked sowing rather than split-line/multi-piece delivery.
- Do not diagnose scanner hardware alone; the durable rule is backend idempotency/debounce around duplicate `add-barcode` requests.
- Do not accept final UI quantities without timestamp-aligned request and queue evidence.

## Confirmed Examples

- `minisort-test-pt-0021`: child side automatically selected JOB `2` while mother side still had JOB `5`. Log screenshot shows two `add-barcode` requests for `111112` / `M123-SITE-2` 13 ms apart and split-cache queue processing; source resolution says to intercept the second request.

## Unresolved Examples

- `minisort-test-pt-0021`: no raw backend logs, scanner logs, DB/cache snapshots, source diff, automated idempotency test, or post-fix retest is local.

## Specialist Routing

- Start with `scheduler-traffic` for same-SKU split-line job/cache ownership and queue sequencing.
- Add `embedded-software` for backend API idempotency, queue mutation, and scanner/client retry handling.
- Add `vision-media` for UI/video quantity confirmation.
