# Actuator Lock Scan Success Result Hidden

source_set: `problem-tracking-unknown-pt-0111`
case_count: 1 actuator-mode scan-success display-missing case
status: runtime routing rules for actuator/manual-scan lock-sowing cases where scan succeeds but the upload/result panel does not render the scanned barcode

## Symptoms

- Customer requirement comes from M131-style actuator mode.
- The operator uses manual scan mode with `锁定播种`.
- Scanner input succeeds and the UI shows a green `扫码成功` notification.
- Scan records contain barcode strings such as `TEST.1776991707559.0.M123-WALL-A-0-1-2.1`.
- The upload/result panel does not display the specific scanned barcode as expected.
- Source resolution: `修复显示`; source analysis calls it a frontend display problem.

## Fault Tree

1. Confirm scanner input is successful.
   - The visible UI shows a `扫码成功` toast.
   - Scan record lists barcodes on both operation stations.
   - This is not scanner hardware, serial, or barcode-format failure.
2. Confirm the missing surface.
   - The defect is the upload/result panel not rendering the scanned barcode.
   - The scan record itself may still contain barcode text.
3. Inspect render gating by mode.
   - Code diff shows the old condition:
     `!autoScan && !isPackage ? renderScanResultFromSocket : null`.
   - Fix adds:
     `!autoScan && !isPackage && (currentModeInfo.type === 'orderGroupType' || currentModeInfo.type === 'actuatorType')`.
   - The missing branch was `actuatorType`, so actuator manual scan succeeded but the result renderer was not selected.
4. Inspect lock display semantics.
   - Second code diff restricts the lock quantity display to `modeType === 'orderGroupType'`.
   - This avoids showing order-group lock quantity semantics in actuator mode.
5. Verify after repair.
   - In actuator manual scan / lock-sowing mode, scan a barcode and confirm both scan record and upload/result panel display the expected barcode.
   - Confirm order-group lock display still works and actuator mode does not incorrectly show order-group lock quantity.

## Evidence Needed

- UI screenshot or video showing actuator/manual scan mode, `扫码成功`, scan record barcode, and missing upload/result display.
- Code diff or commit showing render condition includes `actuatorType`.
- Code diff or commit showing lock display remains limited to order-group semantics.
- Post-fix retest in actuator mode and order-group mode.
- Runtime values for `autoScan`, `isPackage`, `currentModeInfo.type`, and `modeType`.

## Logs And Files To Inspect

- Case body:
  `cases/accepted/problem-tracking-unknown/0111-Puzqw3taCidnP5kjX8AcdE1pn3c-2026-04-24-执行器模式下扫描条码-提示扫码成功-但是页面不展示具体条码.md`.
- UI screenshot:
  `assets/problem-tracking-unknown-pt-0111/retry-image-001-YuZPb3NNhoPtsDxXaVFcELUNnzh.png`.
- Render condition diff:
  `assets/problem-tracking-unknown-pt-0111/retry-image-002-ZpNObuEPFoworLxk2sgcEOtrnKd.png`.
- Lock display diff:
  `assets/problem-tracking-unknown-pt-0111/retry-image-003-Fa0Rbcgjto6JiSxPXIOchRDvnFb.png`.
- Search terms: `problem-tracking-unknown-pt-0111`, `执行器模式`, `手动扫码`, `锁定播种`, `扫码成功`, `不展示具体条码`, `renderScanResultFromSocket`, `currentModeInfo.type`, `actuatorType`, `orderGroupType`, `modeType`.

## Diagnostic Rules

- When scan success is visible but the result panel is empty, inspect frontend render gating before scanner hardware or backend scan ingestion.
- If the condition only handles order-group or package modes, add an actuator-mode branch deliberately; do not route actuator UI through unrelated order-group lock display semantics.
- Keep scan record and upload/result panel separate: scan record presence proves scan ingestion, while result-panel absence points to render/display state.
- Verify both positive display and negative lock-semantics behavior after the fix.

## Likely Causes

- Frontend render condition omitted `actuatorType` for manual scan result display.
- Actuator mode reused order-group UI pieces but did not include actuator-specific display eligibility.
- Lock quantity display logic was too broad and needed to remain scoped to `orderGroupType`.

## Exclusion Checks

- Do not diagnose scanner hardware, focus, serial framing, or barcode content when the UI already shows `扫码成功` and scan records contain barcodes.
- Do not merge with the non-lock stale-display branch unless the symptom is post-delivery barcode not clearing.
- Do not treat missing upload/result display as backend ingestion failure until scan record and frontend render conditions are checked.
- Do not show order-group lock quantity in actuator mode as a shortcut fix.

## Confirmed Examples

- `problem-tracking-unknown-pt-0111`: actuator manual-scan lock-sowing mode shows `扫码成功` and scan records, but the upload/result panel is blank. Code diff adds `currentModeInfo.type === 'actuatorType'` to `renderScanResultFromSocket` eligibility and scopes lock quantity display to `orderGroupType`.

## Unresolved Examples

- `problem-tracking-unknown-pt-0111`: raw frontend state dumps, source commit, and post-fix retest are not local. Root cause confidence is high for frontend display gating because the visible code diff directly matches the symptom and resolution.

## Specialist Routing

- Start with `scheduler-traffic` for workflow/mode state and scan-result lifecycle.
- Add `vision-media` for UI screenshot and code-diff inspection.
- Add `embedded-software` only if scan device or backend ingestion evidence contradicts visible UI scan success.
