# Test-mode No Available Grid Feeder Stuck Unrecoverable

source_set: `minisort-test-pt-0162`
case_count: 1 Mini Plus test/report-no-scan no-available-grid feeder recovery case
status: runtime routing rules for test/report-no-scan mode where `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` occurs while a parcel is already in the feeder/lift flow, leaving feeder/conveyor stopped and unrecoverable

## Symptoms

- Mini Plus has an active wave whose tasks occupy almost all grids.
- System is shut down without closing the wave, then restarted in report/no-scan or test-order mode.
- Feeding a parcel reports grid unavailable.
- Closing the wave later releases grids, but the grid-unavailable error is not cleared.
- Feeder/conveyor remains stopped and cannot recover.
- Triggering another error recovery, such as over-height, only force-discharges robots; feeder/conveyor remains stopped.
- Logs show `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` and `onParcelBeginLeaveEvent in test mode fail`.

## Fault Tree

1. Confirm no-available-grid source.
   - In `minisort-test-pt-0162`, a wave occupied almost all grids before restart.
   - The log screenshot shows `create random test order` followed by `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`.
2. Confirm parcel already in feed/lift flow.
   - Source analysis says a parcel was already on the lift module.
   - The log screenshot shows conveyor parcel events and `parcel scan timeout` before the failed test-order creation.
3. Inspect target-layer generation.
   - Source analysis says central control did not send a target layer to the lift module when grids were unavailable.
   - Without a target layer or task, the parcel cannot finish the normal feeder flow.
4. Inspect stuck state after later grid release.
   - Closing the wave later can release grids, but that does not complete the already-broken parcel state transition.
   - A second unrelated recovery path may move robots, but feeder/conveyor remains stopped.
5. Fix branch.
   - In test/report-no-scan mode, if all grids are unavailable and a parcel is already in the feed/lift flow, route the parcel to abnormal mouth and complete the parcel state transition.

## Evidence Needed

- Full backend/frontend logs around 2026-06-12 13:36:38 to 13:36:40 and subsequent wave close/recovery.
- DB/cache snapshots for grid occupation, wave task ownership, released grids, parcel UUID, lift target layer, and feeder/conveyor error state.
- Source diff for the test-mode abnormal-mouth fallback.
- Post-fix retest showing no-available-grid parcels go to abnormal mouth and feeder/conveyor recovers.
- Video/UI record of feeder stop and recovery behavior.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0162-VPJvwnXK1iZ4xukh9STc8cepnhd-2026-06-12-系统发生格口不可用后供包机停止运行-并无法恢复.md`.
- Log screenshot: `assets/minisort-test-pt-0162/retry-image-001-NFBvbPmqXodUjQxDSfVcnqx7nEg.png`.
- Search terms: `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`, `NO_AVAILABLE_GRID_FOUND`, `create random test order`, `onParcelBeginLeaveEvent in test mode fail`, `parcel scan timeout`, `格口不可用`, `上报不扫码模式`, `测试模式`, `提升模组`, `异常口`.

## Likely Causes

- Test/report-no-scan order creation returns no available grid and central control skips target-layer generation.
- Parcel state transition is ignored after no task is created, leaving a parcel on the lift/feeder path without terminal handling.
- Later grid release does not retroactively complete the parcel flow.
- Error recovery acts on robot force-discharge but not the feeder/conveyor parcel state that caused the stop.

## Exclusion Checks

- Do not route to M123 self-test grid cache mismatch unless DB/cache evidence shows grids exist but runtime cache cannot find them.
- Do not stop at "grid unavailable" after grids are released; inspect the already-started parcel flow and whether it reached a terminal state.
- Do not diagnose feeder hardware first when logs show `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` plus `onParcelBeginLeaveEvent in test mode fail`.
- Do not treat over-height recovery as proof of recovery; verify feeder/conveyor state and original parcel UUID.
- Exclude this branch only after proving no parcel was on the feeder/lift path when order creation failed.

## Confirmed Examples

- `minisort-test-pt-0162`: source sequence restarts into report/no-scan mode while wave tasks occupy grids. Feeding reports grid unavailable; after closing the wave, feeder/conveyor remains stopped. Log screenshot shows `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` and `onParcelBeginLeaveEvent in test mode fail`. Source analysis says the parcel on the lift module did not complete the full feed flow; resolution is to send such parcels to abnormal mouth in test mode.

## Unresolved Examples

- `minisort-test-pt-0162`: no full log bundle, DB/cache snapshot, source diff, video, or post-fix artifact is local. Source says verification passed, but local proof is limited to visible text plus log screenshot.

## Specialist Routing

- Start with `scheduler-traffic` for grid allocation, test-order creation, wave/grid occupancy, and parcel-flow terminal state.
- Add `embedded-software` for feeder/lift state-machine recovery and abnormal-mouth fallback implementation.
- Add `vision-media` only for log screenshot inspection.
