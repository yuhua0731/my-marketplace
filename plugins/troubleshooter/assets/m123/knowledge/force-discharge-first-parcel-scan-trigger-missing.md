# Force-discharge Recovery First Parcel Scan Trigger Missing

## Symptoms

- M123 / Mini Pro feeder hits `供包机包裹丢失` or another feeder abnormal, then operator performs forced discharge / recovery.
- After recovery appears complete and the robot/lift belts stop, the first package delivered immediately after recovery is `未扫到条码` or scan-fails.
- The next package can scan normally.
- The operator question is whether the feeder sent the scanner trigger signal for the first package.

## Fault Tree

1. Confirm the recovery-to-first-package timing.
   - In `m123-pt-0144`, the source records `14:20:17` feeder package lost, `14:20:39` forced discharge, `14:20:47` first post-recovery package scan failure, and `14:20:49` second package scan success.
2. Confirm the symptom is scan trigger/window, not persistent scanner failure.
   - Local video shows UI `未扫到条码` around the first post-recovery package.
   - Later video frames show scan/camera record UI with barcode history, consistent with the immediately following package being scanned.
3. Inspect scanner trigger and feeder package-tracking re-arm.
   - The key question is whether the feeder sent the scanner trigger at the first post-recovery package.
   - If no trigger was sent, inspect forced-discharge recovery state, feeder package-tracking transition, scan-window re-arm, and central-control sequencing.
   - If trigger was sent but no decode happened, inspect camera/scanner logs, exposure/lighting, barcode position, and decode timeout.
4. Treat final cause as blocked until trigger/scanner logs are available.
   - Video proves the UI-level symptom and physical context, but it does not prove command-level trigger behavior.

## Diagnostic Rules

- For "first package after forced discharge cannot scan, second package can", compare first and second package scanner-trigger paths before replacing hardware.
- Search logs around the tight recovery window, not only the later successful scan:
  - forced-discharge recovery complete;
  - feeder package lost cleared;
  - package enters feeder;
  - `scan_trigger_on` / `scan_trigger_off` or equivalent scanner command;
  - scanner/camera decode result;
  - package-tracking state transition.
- If the first package had no trigger but the second did, fix recovery-to-normal scan re-arm sequencing.
- If both packages had triggers but only the first failed decode, inspect barcode pose, exposure, camera ready state, and scanner warm-up/recovery latency.
- Do not close from UI video alone; require trigger or scanner logs for confirmed root cause.

## Evidence Needed

- Central-control, feeder, and scanner logs from `2026-06-15 14:20:17` through `14:20:49`.
- Explicit scanner trigger command/state for the first post-recovery package and the second package.
- Scanner/camera decode logs or screenshots showing whether the first package image was captured.
- Feeder package-tracking state around forced-discharge recovery and first package entry.
- Post-fix retest showing the first package after forced discharge scans.

## Logs And Files To Inspect

- Case body: `cases/needs-assets/m123/0144-KfrVwbVq2iC3EHkPlc8cjMX9nRg-2026-06-15-M123-强排后投递的第一个包裹不会扫码.md`.
- Local video: `assets/m123-pt-0144/retry-source-NmyXbgqvLo44q9x7sqTcYxAbnpd.mov`.
- Extracted frames: `/tmp/m123-pt-0144-frames/frame-00.5s.jpg`, `frame-16.0s.jpg`, `frame-20.0s.jpg`, `frame-24.0s.jpg`, `frame-32.0s.jpg`, `frame-36.0s.jpg`.
- Search terms: `m123-pt-0144`, `强排后投递的第一个包裹不会扫码`, `未扫到条码`, `扫码失败`, `供包机有没有给扫码器发扫码信号`, `14:20:47`, `scan_trigger_on`, `scan_trigger_off`, `scanner trigger`, `barcode`, `decode`.

## Likely Causes

- Forced-discharge recovery clears feeder error but does not immediately re-arm scanner trigger for the first normal package.
- Feeder package-tracking enters normal delivery before scanner/camera state is ready.
- Central-control recovery sequence marks robot/lift stopped as sufficient, while scanner trigger window still needs an explicit reset or ready condition.
- Camera/scanner warm-up or decode pipeline latency after recovery causes only the first package to miss.

## Exclusion Checks

- Exclude persistent scanner hardware failure if the immediately following package scans normally.
- Exclude bad barcode/label only after comparing first and second package barcode images and decode logs.
- Exclude startup stale package-cache multi-package unless the symptom is first delivery after startup with `供包机多包`.
- Exclude forced-discharge helper-dispatch failure when forced discharge has completed and the issue is scan trigger/decode.
- Exclude feeder length undermeasurement unless package length or light-curtain trigger logs show the package was physically mispositioned for scanning.

## Confirmed Examples

- None with command-level confirmation yet.

## Unresolved Examples

- `m123-pt-0144`: after `14:20:17` feeder package lost and `14:20:39` forced discharge, the `14:20:47` first post-recovery package failed to scan, while the `14:20:49` second package scanned. Local video shows the UI abnormal/recovery context, package/barcode presentation, `未扫到条码`, and later scan/camera record UI; logs are still needed to confirm whether the first scanner trigger was sent.

## Specialist Routing

- Start with `embedded-software` for feeder package-tracking recovery, scanner trigger commands, and scan-window state.
- Add `scheduler-traffic` for forced-discharge recovery lifecycle and central-control sequencing.
- Use `vision-media` to inspect barcode pose, camera view, UI state, and physical package timing.
- Add `network-infra` only if scanner/camera service connectivity or stream reachability fails in logs.
