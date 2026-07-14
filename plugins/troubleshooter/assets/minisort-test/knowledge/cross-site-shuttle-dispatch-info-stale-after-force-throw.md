# Cross-Site Shuttle Dispatch Info Stale After Force Throw

## Symptoms

- MiniSort Pro / Mini Pro has B3 or another high-layer wall parcel on one station while the target shuttle is at the opposite station.
- The sequence includes `LOAD_NO_ITEM_DETECTED` and `TRIGGER_CONVEYOR_LIFT_FORCE_THROW` before the no-action or delayed-action symptom.
- A later parcel is scanned successfully, mission lock succeeds, and a destination such as `M123-WALL-B-3` / `B3-3` is selected, but the robot does not immediately come to the current station.
- After force-throw recovery, the failed robot may have no local mission and log `there is no mission at site, wait for setting mission`, while the opposite site still has an HT3 parcel waiting and the robot should yield or go to standby.
- Logs may show `tryToLetOtherSiteShuttleLeave`, `has shuttle dispatching, trackName: HT3`, `setMissionToTargetShuttle: no targetShuttle`, `unsetDispatchShuttleInfo, shuttleUuid: undefined`, or `setDispatchShuttleInfo error ... hasShuttleDispatching`.

## Fault Tree

- Confirmed branch: force-throw recovery leaves stale dispatch metadata on the original station.
  - In `minisort-test-pt-0069`, line `129848` shows `K02A11MN-LOAD_NO_ITEM_DETECTED` with `TRIGGER_CONVEYOR_LIFT_FORCE_THROW`.
  - Lines `129857-129863` show K02A11MN status `81 -> 30`, station 1 clearing barcode pool/mission, but station 1 `dispatchShuttleInfo` still contains `K02A11MN` on HT3/A3.
- Confirmed branch: the current station cannot immediately call the shuttle back from the opposite site.
  - Lines `130062-130076` show station 1 barcode `111115`, mission `6895022926312073.8`, destination `M123-WALL-B-3` / `B3-3`, HT3, and shuttle K02A11MN.
  - Lines `130080-130093` show `hasShuttleDispatching` on HT3, `tryToLetOtherSiteShuttleLeave` returning on `has shuttle dispatching`, and `setMissionToTargetShuttle: no targetShuttle`.
- Evidence-backed branch: the later successful arrival is delayed recovery, not proof that the first dispatch was valid.
  - Lines `130251-130256` show a later dispatch opportunity still sees stale HT3 dispatch info, logs `setDispatchShuttleInfo error`, then sends K02A11MN to site 1.
  - Lines `130292-130303` show K02A11MN finally arriving at site 1 and setting the mission at `10:06:12.080`.
- Confirmed branch: force-throw recovery can also miss the yield reevaluation immediately after the original mission is cleared.
  - In `minisort-test-pt-0067`, lines `119130-119146` show K02A11MN force throw succeeds, status changes `81 -> 30`, site 1 clears barcode pool/mission, `dispatchingShuttleOnShuttleArrive` still sees opposite site parcel `1778747546760-2`, but K02A11MN logs `there is no mission at site, wait for setting mission`.
  - Lines `119263-119284` show SRW400 2.0.0 only receives mission `9977066343627132.2` after a later site-1 parcel makes K02A11MN leave site 1.
- Confirmed branch: dispatch-info cleanup can be called with an empty shuttle UUID and leave the intended shuttle as a stale track blocker.
  - In `minisort-test-pt-0068`, lines `129851-129863` show K02A11MN force throw completes, but site 1 logs `unsetDispatchShuttleInfoByTrackName, shuttleUuid: undefined` and `unsetDispatchShuttleInfo, shuttleUuid: undefined` while `dispatchShuttleInfo` still contains K02A11MN on HT3/A3.
  - Lines `130250-130256` show site 1 parcel `1778810744289-2` waiting for B3/HT3, but site 1 hits `setDispatchShuttleInfo error, shuttleUuid: K02A11MN, trackName: HT3, hasShuttleDispatching` before sending K02A11MN to site 1.
- Likely code fault: force-throw/cross-site handoff cleanup does not remove or validate `dispatchShuttleInfo` by current shuttle site, shuttle UUID, trackName, and mission ownership before refusing a new cross-site request.
- Likely code fault: the post-load-failure recovery path does not re-run the normal cross-site yield decision when the recovered shuttle has no local mission and the opposite site has a waiting parcel.

## Evidence Needed

- Raw logs around `LOAD_NO_ITEM_DETECTED`, force-throw recovery, station `clear mission`, `dispatchShuttleInfo`, and `tryToLetOtherSiteShuttleLeave`.
- Raw logs around `dispatchingShuttleOnShuttleArrive`, `oppositeSiteParcel`, `there is no mission at site`, and `dispatchShuttleToSiteOrStandby` immediately after force-throw completion.
- Raw logs around `unsetDispatchShuttleInfoByTrackName`, `unsetDispatchShuttleInfo`, empty `shuttleUuid`, and `setDispatchShuttleInfo error`.
- Site/shuttle cache or DB snapshots for both stations before and after force-throw recovery.
- Source diff for the dispatch-info cleanup or validation path.
- Retest showing the first post-recovery cross-site request immediately sends the shuttle without waiting for a later dispatch cycle.
- Video only if robot identity and station/track can be correlated with logs.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0069-HSeawLDKiiAN0Yk0gbJc7zmFnIf-2026-05-15-Mini-Pro锁定二层三层机器人-投递三层格口的包裹强排报机器人装货失败.md`.
- Log: `assets/minisort-test-pt-0069/009-source-LcFwb9Or9oXvYYxVQsfcgziTnHf.17`.
- Key log windows: lines `129837-129900` for force-throw and site-2 handoff, `130024-130103` for station-1 relock and blocked cross-site request, `130251-130303` for delayed dispatch to site 1.
- Case body: `cases/accepted/minisort-test/0067-NnMKwxoeuiTquUkOBvRc2CqWnJg-2026-05-14-Mini-Pro机器人异常恢复后不会自动去另一侧接包.md`.
- Log: `assets/minisort-test-pt-0067/003-source-LvlkbKBtLoISjQxiI9Tc3F4pnXd.26`.
- Key log windows: lines `118877-119050` for initial site-1 B3 mission and K02A11MN load failure, `119062-119110` for site-2 B0 mission and SRW400 wrong-time/no-target-shuttle, `119111-119146` for force-throw recovery and missed yield, `119263-119400` for delayed recovery after another site-1 parcel.
- Case body: `cases/accepted/minisort-test/0068-CQDJwVNo9ipXGbk0FOecFERSnnb-2026-05-15-Mini-Pro机器人异常恢复后再次投递另侧墙的包裹时-机器人不来接包.md`.
- Log: `assets/minisort-test-pt-0068/003-source-JfBPbVxZtoXZrwxzU97cPi1zn3V.17`.
- Key log windows: lines `129832-129895` for force-throw recovery, empty-UUID cleanup, and K02A11MN moving to site 2; `130146-130168` for a later site-2 mission set to K02A11MN; `130250-130303` for stale dispatch-info error and delayed arrival at site 1.
- Screenshots: `003-image-8bd684b748c3.png` through `007-image-4b6b1ff8d9cf.png` show the same log sequence visually.
- Search terms: `K02A11MN-LOAD_NO_ITEM_DETECTED`, `TRIGGER_CONVEYOR_LIFT_FORCE_THROW`, `dispatchShuttleInfo`, `hasShuttleDispatching`, `tryToLetOtherSiteShuttleLeave`, `setMissionToTargetShuttle: no targetShuttle`, `M123-WALL-B-3`, `B3-3`, `HT3`.
- Additional search terms: `there is no mission at site, wait for setting mission`, `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME`, `M123-WALL-B-0`, `B0-3`, `123455`, `9977066343627132.2`.
- Additional search terms: `unsetDispatchShuttleInfo, shuttleUuid: undefined`, `setDispatchShuttleInfo error`, `1778810744289-2`, `6895022926312073.8`, `6895022926312073.10`.

## Likely Causes

- Stale `dispatchShuttleInfo` remains on the original station after force-throw recovery and/or cross-site handoff.
- `hasShuttleDispatching` treats the stale entry as an active interlock, so the current station refuses to call the target shuttle from the opposite station.
- Mission assignment is created successfully, but target-shuttle binding is skipped because the shuttle is not currently arrived at the station and the cross-site call was blocked.
- The system may recover only when a later parcel or dispatch cycle re-evaluates the waiting parcel.
- The recovered shuttle can remain at the original station with no mission, blocking or delaying the opposite site's shuttle until a later parcel forces the station-dispatch loop to run again.

## Diagnostic Rules

- Treat `hasShuttleDispatching` as suspect if the cached shuttle is the same one that is already reported at the opposite site.
- Check `dispatchShuttleInfo` cleanup immediately after `clear mission` and after `pre_arrive_load_point`; do not wait until a later successful arrival to declare normal behavior.
- Validate `dispatchShuttleInfo` by shuttle UUID and current arrived site before using it as a track-level blocker.
- If `setMissionToTargetShuttle: no targetShuttle` appears after a successful `lock-mission`, investigate station dispatch cache and cross-site shuttle selection before scanner, wall, or grid logic.
- If `oppositeSiteParcel` is populated immediately after force-throw recovery but the recovered shuttle logs `there is no mission at site`, verify that the recovery handler explicitly triggers yielding or sends the shuttle to standby.
- If cleanup logs `unsetDispatchShuttleInfo` with `shuttleUuid: undefined`, inspect the caller. The cleanup should remove the shuttle that actually arrived or completed recovery, not merely attempt a track cleanup with no shuttle identity.
- Preserve `siteUuid`, `trackName`, `sampleWallId`, `shuttleUuid`, `missionUuid`, `parcelUuid`, and `barcode` in every diagnosis note.

## Exclusion Checks

- Exclude scanner/barcode root cause when `add-barcode`, `lock-mission`, and destination selection succeeded for the same barcode.
- Exclude physical robot no-motion if later logs show valid `goto load point`, target command, and `arrive_site`; the issue may be delayed dispatch caused by state gating.
- Exclude generic locked-sowing count bugs unless the primary symptom is quantity/accounting mismatch.
- Exclude dirty-grid/standby-offset mismatch unless command offsets or odom prove the robot was sent to the wrong coordinate.
- Do not rely on videos that cannot identify the robot or station; use them only as context.

## Confirmed Examples

- `minisort-test-pt-0069`: K02A11MN reports `LOAD_NO_ITEM_DETECTED` and force-throw recovery on station 1. K02A11MN is sent to station 2 for a B3 parcel. Station 1 then scans barcode `111115`, locks mission `6895022926312073.8` to `M123-WALL-B-3` / `B3-3` and shuttle K02A11MN, but `tryToLetOtherSiteShuttleLeave` is blocked by stale HT3 `dispatchShuttleInfo` still containing K02A11MN. `setMissionToTargetShuttle` has no target shuttle. K02A11MN later comes back to station 1 only after another station-2 dispatch cycle.
- `minisort-test-pt-0067`: site 1 locks B3 parcel `111115` to K02A11MN, then K02A11MN hits `LOAD_NO_ITEM_DETECTED`. Site 2 locks B0 parcel `123455` to SRW400 2.0.0, but SRW400 gets `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME` / `setMissionToTargetShuttle: no targetShuttle`. After operator runs `TRIGGER_CONVEYOR_LIFT_FORCE_THROW`, K02A11MN changes `81 -> 30`, site 1 clears mission/barcode state, and `dispatchingShuttleOnShuttleArrive` still sees opposite parcel `1778747546760-2`, but K02A11MN logs `there is no mission at site, wait for setting mission`. SRW400 receives mission `9977066343627132.2` only after another site-1 parcel makes K02A11MN leave.
- `minisort-test-pt-0068`: after K02A11MN force-throw recovery, site 1 logs empty-UUID dispatch cleanup while K02A11MN remains in HT3 dispatch info. K02A11MN serves a site-2 B3 parcel, then site 1 has parcel `1778810744289-2` for B3/HT3. `setDispatchShuttleInfo error ... hasShuttleDispatching` fires because K02A11MN is already recorded as dispatching on HT3, and K02A11MN reaches site 1 only at `10:06:12.080`.

## Unresolved Examples

- `minisort-test-pt-0069`: no source diff, cache snapshot, or post-fix retest is local. The video does not identify K02A11MN or HT3 state.
- `minisort-test-pt-0067`: no source diff, cache snapshot, or post-fix retest is local. The video metadata and thumbnail only prove station/conveyor context; they do not identify robot names or HT3 state.
- `minisort-test-pt-0068`: no source diff, cache snapshot, or post-fix retest is local. The video thumbnail confirms K02A11MN load-no-item UI context but not station dispatch-cache state.

## Specialist Routing

- Start with `scheduler-traffic` for station dispatch cache, cross-site shuttle selection, interlocks, mission assignment, and yielding behavior.
- Add `embedded-software` only if robot command/ACK/arrive events are missing or contradict the scheduler command.
- Add `vision-media` only to correlate physical station state; this pattern is primarily log/state driven.
