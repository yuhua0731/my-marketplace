# M147 Lift-entry Belt Coordinate Boundary Causes Package-not-found And Light-curtain Alarm

source_set: `m147-pt-0145`
case_count: 1 M147 Mini Pro lift-entry belt-coordinate boundary case
status: runtime routing rules for feeder/lift-entry alarms where the package tail is just outside the configured belt end, so package tracing cannot find the package on the belt and the UI reports a lift-moving upper-car light-curtain trigger

## Symptoms

- M147 / Mini Pro runs in no-scan feeding mode.
- At `2026-06-18 10:10:13`, a parcel is fed toward site 2.
- When the parcel enters the lift module, UI reports `提升机移动时上车段光幕传感器触发`.
- Field/source note says the upper-car light curtain is not a false trigger; it is stably triggered while the parcel enters the lift.
- Log screenshot shows repeated `package_tracing.c:130 pack_num: 7, package not found on belt`.

## Fault Tree

1. Confirm this is a lift-entry/package-tracking boundary fault, not a simple light-curtain false trigger.
   - UI screenshot shows the exact alarm `提升机移动时上车段光幕传感器触发` at `2026-06-18 10:10:13`.
   - Source text says the upper-car light curtain did not false-trigger; it was stably triggered.
2. Inspect package-tracking coordinates at the same timestamp.
   - Local log screenshot shows `pack_num: 7, package not found on belt`.
   - The same screenshot shows `belt_start: 2.042000`, `belt_end: 3.062000`, `package_length: 0.243600`, and `package_tail: 3.062833`.
3. Compare configured belt end with package tail and upstream boundary configuration.
   - Source analysis says the upper-car segment tail coordinate is `3.063`, while belt end coordinate is `3.062`.
   - The package tail `3.062833` is just beyond `belt_end: 3.062000`, so the tracker can judge the package tail outside the belt even though the light curtain remains physically triggered.
4. Separate configuration boundary mismatch from sensor hardware failure.
   - If a package is physically at lift entry and light curtain is stably triggered, but package tracing says not found on belt, prioritize coordinate/config consistency.
5. Confirm package discharge/clearance state.
   - Source note says package 7 did not discharge correctly from the feeder (`7号包裹没有正确排出供包机`).

## Diagnostic Rules

- For `提升机移动时上车段光幕传感器触发`, first decide whether the light curtain is truly triggered by a package or is a false trigger.
- If the curtain is stably triggered and `package_tracing` says `package not found on belt`, inspect belt coordinate boundaries before replacing the sensor.
- Compare `belt_start`, `belt_end`, segment tail/head coordinates, `package_tail`, `package_length`, and package tracking state in the same timestamp window.
- A millimeter-level mismatch can matter: `package_tail: 3.062833` is outside `belt_end: 3.062000`, while source configuration says related tail coordinate is `3.063`.
- Treat `package not found on belt` as a coordinate/tracking consistency clue when it appears repeatedly for the same `pack_num`.
- Verify the correction by rerunning a parcel through site 2 and confirming package tracing keeps the parcel within the belt interval until lift handoff is complete.

## Evidence Needed

- Raw feeder/conveyor logs around `2026-06-18 10:10:12` to `10:10:14`, not only screenshots.
- Running configuration values for upper-car segment tail coordinate, belt start/end, scan/measure points, and lift-entry handoff point.
- IO timeline for upper-car light curtain and lift-entry sensors at the same timestamp.
- Video/frame sequence showing package 7 entering the lift and whether it remains on the feeder belt.
- Post-config-change retest with `pack_num` trace showing no `package not found on belt` and no `提升机移动时上车段光幕传感器触发` alarm.

## Logs And Files To Inspect

- Case body: `cases/accepted/m147/0145-RJC3w6W3oio2IrkBV8NcOXVXnYd-2026-06-12-M147-迷你播Pro-2号站点包裹进入提升模组时报错.md`.
- Local image: `assets/m147-pt-0145/retry-image-001-QuuNbxtAYophN9xGYW1cdgzWnVg.jpg`.
  - 2472 x 1348 JPEG.
  - Shows UI alarm at `2026-06-18 10:10:13`: `提升机移动时上车段光幕传感器触发`; recovery instruction says to remove all feeder parcels before recovery.
- Local image: `assets/m147-pt-0145/retry-image-002-CT0ZbHaoroq71dxv9JpcoPJOnHd.png`.
  - 2694 x 902 PNG.
  - Shows repeated `package_tracing.c:130 pack_num: 7, package not found on belt`.
  - Shows `belt_start: 2.042000`, `belt_end: 3.062000`, `package_length: 0.243600`, `package_tail: 3.062833`, `centered_tail_position: 2.430200`, `package_to_waiting_distance: 0.388200`, and state transition `LOADING_PACKAGE_INTO`.
- Search terms: `m147-pt-0145`, `M147`, `迷你播Pro`, `2号站点`, `上包不扫码模式`, `包裹进入提升模组`, `提升机移动时上车段光幕传感器触发`, `上车段光幕`, `package_tracing.c:130`, `pack_num: 7`, `package not found on belt`, `belt_start`, `belt_end`, `package_tail`, `package_length`, `LOADING_PACKAGE_INTO`, `上车段尾部坐标`, `皮带结束坐标`, `3.063`, `3.062`, `7号包裹`.

## Likely Causes

- Upper-car segment tail coordinate and feeder belt end coordinate are inconsistent by a small amount.
- Package tracking requires the package tail to remain within belt start/end boundaries, but package 7's tail lands just past the configured belt end after tracking.
- The light curtain is physically/stably triggered because the package is at lift entry, but software tracking can no longer associate the package with the belt.
- The resulting state mismatch surfaces as a lift-moving upper-car light-curtain alarm and package-not-found trace.

## Exclusion Checks

- Do not diagnose light-curtain false trigger if source/video says the curtain is stably triggered by the parcel.
- Do not replace the light-curtain sensor before comparing package tail and belt-end coordinates.
- Do not route to concave-parcel multi-parcel unless evidence shows multiple detection windows or package geometry split; this case's key evidence is coordinate boundary mismatch.
- Do not route to same-floor site dispatch unless robot/site reassignment logs appear; this case is feeder/lift-entry package tracking.
- Do not close from UI popup alone; require coordinate/log evidence or a post-config-change retest.

## Confirmed Examples

- `m147-pt-0145`: M147 Mini Pro site 2 parcel entered the lift at `2026-06-18 10:10:13` and UI reported `提升机移动时上车段光幕传感器触发`. Source analysis says upper-car segment tail coordinate `3.063` and belt end `3.062` are inconsistent. Local log screenshot shows `pack_num: 7, package not found on belt`, `belt_end: 3.062000`, and `package_tail: 3.062833`, supporting a coordinate-boundary mismatch rather than pure sensor false trigger.

## Unresolved Examples

- `m147-pt-0145`: local evidence lacks raw text logs, running config file, IO waveform/sensor timeline, video of package 7 entering the lift, exact corrected value, and post-fix retest.

## Specialist Routing

- Start with `embedded-software` for package tracking, coordinate config, and lift-entry state machine.
- Add `vision-media` for UI/log screenshot and package/lift-entry visual confirmation.
- Add `scheduler-traffic` only if parcel handoff to robot/station assignment becomes involved after package tracking succeeds.
