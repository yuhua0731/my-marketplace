# Feeder Startup Stale Package Cache Causes First-delivery Multi-package Alarm

## Symptoms

- M123 / Mini Pro starts up, then the first normal delivery in no-scan or unscanned feeding mode triggers feeder abnormal.
- UI reports `供包机多包`.
- Parcel size and feeder light curtains appear normal.
- Source analysis says feeder parcel information from the previous shutdown was not cleared.

## Fault Tree

1. Confirm the startup-first-delivery timing.
   - In `m123-pt-0014`, the source says the problem appeared several times just after device startup during normal parcel delivery.
2. Confirm the alarm class and UI state.
   - Local screenshot shows `异常: 供包机多包`, occurrence time `2026-03-23 14:16:52`, and the instruction `将供包机包裹全部取下后恢复`.
   - The station panels show `上包结果: 未扫条码`.
3. Check for stale feeder package state.
   - Source analysis says package information from the previous shutdown was not cleared and remained inside the feeder after startup.
   - When a new parcel entered, stale internal state plus the new parcel state was treated as multiple packages.
4. Verify startup clear/forced-discharge behavior.
   - Source action says central control needs to send an external error to the feeder at startup for forced discharge/clearing.

## Diagnostic Rules

- For M123 `供包机多包` on the first normal delivery after startup, inspect feeder retained package state before replacing light curtains or changing package length thresholds.
- Search central-control and feeder startup logs for package-cache recovery, site package list, external-error injection, forced clear, force discharge, and whether old parcel records survive startup.
- If no physical extra parcel exists and sensor state is normal, treat the multi-package alarm as possible stale software state.
- Add startup clear/forced-discharge logic only with a post-startup retest proving the first delivery no longer misreports `供包机多包`.

## Evidence Needed

- Feeder/conveyor logs from shutdown through next startup and first delivery.
- Central-control startup logs showing whether an external error / forced-clear / forced-discharge command was sent.
- Site package cache or feeder internal package-state dump before first parcel enters.
- Light-curtain input trace proving the physical sensor path was normal.
- Post-fix startup retest for at least one cold or full process restart.

## Logs And Files To Inspect

- Case body: `cases/accepted/m123/0014-BXvuwVXFyiNfGjkyBLYcQsjsnRe-2026-03-23-M123-上报不扫码模式开机后第一次正常投包容易触发供包机异常.md`.
- Local image: `assets/m123-pt-0014/001-image-7cecc5c7a9ef.png`.
- Search terms: `m123-pt-0014`, `第一次正常投包`, `供包机多包`, `供包机异常`, `未扫条码`, `包裹信息没有被清除`, `外部错误`, `强排`, `forced clear`, `force discharge`, `package cache`, `package state`.

## Likely Causes

- Feeder package cache or package-tracking state is persisted across shutdown/startup when it should be cleared.
- Central control does not send startup external-error / forced-clear action to synchronize physical empty state and feeder internal state.
- A new parcel entering after startup is combined with stale internal package information and classified as multi-package.

## Exclusion Checks

- Exclude real physical multi-package only after checking the feeder surface and light-curtain/sensor state at the alarm time.
- Exclude light-curtain length undermeasurement unless raw logs show short `pkt len`, `abnormal trigger`, `scan_trigger_on/off`, or stop-position evidence.
- Exclude forced-discharge helper-dispatch failure unless the recovery step fails with `等待空闲机器人前来处理` or helper robot candidate evidence.
- Exclude robot dispatch/load-stall branches unless a shuttle already has a parcel and station dispatch state is stale.

## Confirmed Examples

- `m123-pt-0014`: after startup, the first normal delivery in M123 no-scan/unscanned mode easily triggered `供包机多包` even though parcel size and feeder light curtains were reported normal. The source analysis says old feeder parcel information was not cleared from the previous shutdown; the source action was for central control to send a startup external error to the feeder for forced discharge/clear.

## Unresolved Examples

- `m123-pt-0014`: local evidence lacks feeder logs, central-control startup command logs, raw package-cache state, light-curtain traces, and post-fix retest proof.

## Specialist Routing

- Start with `embedded-software` for feeder package-tracking state, startup clear logic, and external-error/forced-discharge command handling.
- Add `scheduler-traffic` for central-control startup sequencing and site/package cache synchronization.
- Use `vision-media` to confirm the UI alarm and whether the feeder is physically empty or has multiple parcels.
- Add `can-bus` only if sensor-state traces or feeder node communication contradict the stale-state branch.
