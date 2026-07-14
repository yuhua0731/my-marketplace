# IO Definition Table Retains Stale Emergency/Pause Signals

## Symptoms

- M135 reports `IO 表信息有误`.
- The physical library body has no abnormal-point emergency-stop or pause buttons, but the IO definition table still contains those signals.
- The case requires rebuilding and uploading the NXP9352 IO table.
- Source analysis says the IO definition table was copied from another project and stale emergency-stop/pause signal rows were not deleted.

## Fault Tree

- Confirmed branch: logical IO definition mismatch before hardware fault.
  - Case `m135-pt-0168` source says the physical site has no matching abnormal-point emergency-stop/pause buttons.
  - The reviewed screenshot of `M135_IO地址变量表_V01.xlsx` still maps DI01-DI04 under `ALL_CAN-4`, `1#9352 BUS-2`, CAN-ID `1` to `暂停（黄）NO反馈` and `急停（红）NO反馈` for abnormal slot and feeder entries.
- Confirmed branch: copied project table residue.
  - Source analysis says the M135 IO definition table was created from another project's IO definition table copy.
  - The stale abnormal-slot emergency-stop/pause signals were missed during editing.
- Likely branch: stale IO definitions create nonexistent safety/pause points in the system model.
  - The system may display or expect IO points that cannot exist physically.
  - Troubleshooting can be misdirected toward wiring or NXP9352 hardware if the definition table is not checked first.
- Blocked branch: runtime effect.
  - No original `.xlsx`, upload log, controller import log, DI readback, or post-upload retest is available, so the case cannot prove whether this caused runtime alarms, UI-only mismatch, or upload validation failure.

## Evidence Needed

- Original IO definition `.xlsx` and diff against the standard blank template.
- Physical IO point inventory or现场点位复核表 for M135.
- NXP9352 upload/import logs and controller DI mapping after upload.
- Before/after IO table and post-upload retest confirming nonexistent emergency/pause points are removed.

## Logs And Files To Inspect

- `cases/accepted/m135/0168-LRhwwuoxNi3RxakEwSac3dOenZc-2026-06-16-M135-IO表错误.md`: source body.
- `assets/m135-pt-0168/retry-image-001-ULBxbYWm3o3jwGxNZ7yctGFXnme.jpg`: spreadsheet screenshot showing `M135_IO地址变量表_V01.xlsx`, `ALL_CAN-4`, `1#9352 BUS-2`, CAN-ID `1`, and DI01-DI04 definitions for abnormal-slot/feeder pause and emergency-stop signals.
- Search terms: `IO表`, `IO定义表`, `IO地址变量表`, `NXP9352`, `9352 BUS-2`, `ALL_CAN-4`, `异常格口`, `急停`, `暂停`, `NO反馈`, `复制现有副本`, `空白模板`.

## Likely Causes

- IO definition table was copied from another project and not fully cleaned.
- Stale abnormal-slot emergency-stop/pause DI rows remained even though M135 physical equipment does not have those points.
- New project IO table creation lacked a blank-template baseline and physical-point reconciliation gate.

## Exclusion Checks

- Do not start with wiring repair or NXP9352 hardware replacement until the IO definition table is compared with the physical point inventory.
- Do not trust project-copied IO tables without searching for stale site-specific rows, CAN-ID/channel residues, and device remarks.
- Do not treat a screenshot-only table as full version proof; request the original `.xlsx` and upload logs for release-quality closure.
- Exclude physical button absence only with现场点位复核; exclude logical table residue only after a clean blank-template rebuild and controller import verification.

## Confirmed Examples

- `m135-pt-0168`: M135 IO table contains abnormal-slot pause/emergency-stop definitions, while the source says the library body has no corresponding physical abnormal-point buttons. Source analysis attributes the problem to copying another project's IO definition table and missing stale emergency/pause rows.

## Unresolved Examples

- `m135-pt-0168`: original `.xlsx`, NXP9352 upload log, controller DI mapping readback, and post-upload retest are missing, so runtime impact remains unproven.

## Specialist Routing

- Start with `embedded-software` for IO definition import, controller mapping, and validation behavior.
- Add `can-bus` when checking NXP9352/CAN-ID/DI channel mapping or controller bus evidence.
- Add `vision-media` only for screenshot/table reading or physical cabinet/point verification images.
