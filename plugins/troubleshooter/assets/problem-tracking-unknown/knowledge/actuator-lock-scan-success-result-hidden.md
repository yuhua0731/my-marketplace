# Actuator Manual Scan: History Visible, Result Surface Empty

source_set: `problem-tracking-unknown-pt-0111`
case_count: 1 actuator/manual-scan UI projection case
status: runtime rules for separating scan acceptance, scan history, result
surface, mode predicates, and deployed frontend behavior

## Symptoms

- The source says an OmniSort actuator-mode manual scan in `锁定播种` reports
  success but does not display the expected concrete barcode.
- Current revision 64 labels the issue as a frontend code error and says
  `修复显示`; those are source claims.
- The available UI screenshot shows:
  - a `扫码成功` toast at `2026-04-24 09:44:34`;
  - a `扫描完成` notification;
  - four concrete wrapped barcode records under each of two `扫码记录` panes;
  - both `上包结果` panes empty.
- Therefore "barcode not displayed" must be localized to the expected result
  surface. It is false as a global statement about the screenshot.

## Evidence Boundary

The screenshot is not labeled before or after the change. It proves one
rendered state, not the reported failure phase or a successful retest.

The first code image shows this directional diff:

```text
- !autoScan && !isPackage
+ !autoScan && !isPackage &&
+ (currentModeInfo.type === 'orderGroupType' ||
+  currentModeInfo.type === 'actuatorType')
```

The added conjunct narrows an already broader predicate. It cannot, by itself,
prove that `actuatorType` was previously omitted from eligibility or that this
change enabled a failed actuator case.

The second code image changes:

```text
- locked
+ locked && modeType === 'orderGroupType'
```

This visibly scopes lock-quantity rendering to order-group mode. It supports a
mode-semantics correction, not proof that barcode/result rendering was fixed.

Neither image supplies file path, surrounding branches, source revisions,
runtime values, deployed bundle identity, or execution evidence.

## Fault Tree

1. **Wrong missing surface**
   - Distinguish `扫码成功`, `扫描完成`, `扫码记录`, `上包结果`, lock quantity,
     and any detail panel.
   - Record which surface was expected and whether A01 is before or after fix.
2. **Physical scan/source acceptance**
   - Correlate scanner identity, station, raw barcode, operation ID, and
     timestamp.
   - Visible history lowers total scanner/format failure for these records but
     does not prove every backend or result-surface data path.
3. **Transport or client store divergence**
   - Trace one operation through backend response/socket event, normalization,
     store mutation, selector, and each surface's data source.
4. **Conditional-render predicate**
   - Capture event-time values and types for `autoScan`, `isPackage`,
     `currentModeInfo.type`, `modeType`, `locked`, and result data.
   - Build the old/new truth table before assigning a missing branch.
5. **Mode-semantic cross-leakage**
   - Share the generic scan result deliberately.
   - Keep order-group-only lock quantity out of actuator mode unless the
     product contract says otherwise.
6. **Frontend artifact mismatch**
   - Verify source commit, build/chunk hash, service worker/cache state, and
     loaded runtime revision.
7. **Fix and regression**
   - Test actuator/order-group, manual/auto, package/non-package,
     locked/unlocked, two stations, refresh/reconnect, and reset/cleanup.

## Diagnostic Rules

- Name the exact empty/stale UI surface before diagnosing "barcode display."
- A toast or visible history proves a client path rendered; it does not prove
  backend persistence or another surface's selector/render path.
- Trace event -> store -> selector -> predicate -> props -> DOM using one
  operation/barcode ID.
- Snapshot every predicate input with value, type, source, and timestamp.
- Read boolean diffs directionally. Adding `&& condition` narrows eligibility;
  do not describe it as enabling a previously excluded mode without missing
  surrounding evidence.
- Separate generic barcode/result rendering from order-group lock-quantity
  semantics.
- Bind code reasoning to exact base/head commits, file path, deployed bundle,
  and runtime state.
- Compare before/after DOM and state for both positive and negative mode
  controls; a source `修复显示` statement is not a retest.

## Evidence Needed

- Marked pre-fix and post-fix captures naming the expected surface.
- Scanner/station/operation/barcode correlation and backend/socket payload.
- Client store, selector, component props, DOM, and all predicate values.
- Full file path, surrounding JSX, base/head commits, build/chunk identity, and
  service-worker/cache state.
- Mode-matrix and reset/cleanup regression results.

## Logs And Files To Inspect

- Current Feishu document
  `BX4ldRIrNoS9JAxiInlcY3UHnGe`, revision 64.
- `assets/problem-tracking-unknown-pt-0111/retry-image-001-YuZPb3NNhoPtsDxXaVFcELUNnzh.png`
- `assets/problem-tracking-unknown-pt-0111/retry-image-002-ZpNObuEPFoworLxk2sgcEOtrnKd.png`
- `assets/problem-tracking-unknown-pt-0111/retry-image-003-Fa0Rbcgjto6JiSxPXIOchRDvnFb.png`
- Search terms: `扫码成功`, `扫描完成`, `扫码记录`, `上包结果`,
  `renderScanResultFromSocket`, `productBarcodePool`, `autoScan`,
  `isPackage`, `currentModeInfo.type`, `actuatorType`, `orderGroupType`,
  `modeType`, `locked`, `scanedResult`, `lockQty`.

## Likely Causes

These are branches, not confirmed causes:

- the expected result surface uses a different selector/data object from scan
  history;
- one event-time predicate is false, stale, unset, or typed differently;
- actuator and order-group semantics were combined incorrectly;
- a changed source build was not the artifact loaded by the browser;
- the screenshot is post-fix and the actual pre-fix state is missing.

## Exclusion Checks

- Do not call the barcode globally invisible: A01 visibly contains eight
  concrete scan-history records.
- Do not call total scanner failure for the visible accepted records; success
  notifications and history lower that branch.
- Do not call backend persistence proven; the result surface may use a separate
  response or state path.
- Do not claim `actuatorType` was the missing enabling branch from A02; its new
  conjunct narrows the shown predicate.
- Do not claim A03 fixed barcode rendering; it scopes lock quantity to
  `orderGroupType`.
- Do not merge with the non-lock stale-barcode-after-delivery route; this case
  concerns an expected result surface around scan time.
- Do not claim root cause, deployed fix, or sustained recovery without runtime
  state, artifact identity, and before/after regression evidence.

## Confirmed Examples

- `problem-tracking-unknown-pt-0111`: current pixels show scan success,
  completion, and eight concrete scan-history values while both `上包结果`
  surfaces are empty. Two static diffs narrow mode-specific rendering. This
  confirms a useful client-projection diagnostic pattern, not the exact root
  cause or fix.

## Unresolved Examples

- `problem-tracking-unknown-pt-0111`: screenshot phase, expected surface,
  operation correlation, backend persistence, client state/predicate values,
  full source diff, deployed bundle, exact cause, and post-change mode-matrix
  result remain unresolved.

## Specialist Routing

- Start with `frontend-application` for data flow, render predicates,
  mode semantics, and deployed bundle identity.
- Add `vision-media` for exact screenshot/diff observations and phase limits.
- Add `scheduler-traffic` for actuator/manual-scan workflow and mode lifecycle.
- Add `scanner-integration` only if physical source/station identity or scan
  acceptance remains disputed.
