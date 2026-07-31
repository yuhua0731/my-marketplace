# Cross-Site Shuttle Dispatch Info Stale After Force Throw

## Symptoms

- MiniSort Pro / Mini Pro has B3 or another high-layer wall parcel on one station while the target shuttle is at the opposite station.
- The sequence includes `LOAD_NO_ITEM_DETECTED` and `TRIGGER_CONVEYOR_LIFT_FORCE_THROW` before the no-action or delayed-action symptom.
- A later parcel is scanned successfully, mission lock succeeds, and a destination such as `M123-WALL-B-3` / `B3-3` is selected, but the robot does not immediately come to the current station.
- The first cross-site request can be blocked while the shuttle is already recorded at the opposite site; a later event may cause a delayed command and arrival.
- After force-throw recovery, the failed robot may have no local mission and log `there is no mission at site, wait for setting mission`, while the opposite site still has an HT3 parcel waiting and the robot should yield or go to standby.
- The recovery callback may execute rather than disappear: `dispatchingShuttleOnShuttleArrive` can see the opposite parcel, evaluate `oppositeParcelDestinationInArea:false` with incomplete area/target context, and then emit no displacement action.
- Logs may show `tryToLetOtherSiteShuttleLeave`, `has shuttle dispatching, trackName: HT3`, `setMissionToTargetShuttle: no targetShuttle`, `unsetDispatchShuttleInfo, shuttleUuid: undefined`, or `setDispatchShuttleInfo error ... hasShuttleDispatching`.

## Fault Tree

- Confirmed branch: force-throw recovery leaves stale dispatch metadata on the original station.
  - In `minisort-test-pt-0069`, line `129848` shows `K02A11MN-LOAD_NO_ITEM_DETECTED` with `TRIGGER_CONVEYOR_LIFT_FORCE_THROW`.
  - Lines `129857-129863` show K02A11MN status `81 -> 30`, station 1 clearing barcode pool/mission, but station 1 `dispatchShuttleInfo` still contains `K02A11MN` on HT3/A3.
- Confirmed branch: the current station cannot immediately call the shuttle back from the opposite site.
  - Lines `130062-130076` show station 1 barcode `111115`, mission `6895022926312073.8`, destination `M123-WALL-B-3` / `B3-3`, HT3, and shuttle K02A11MN.
  - Lines `130080-130093` show `hasShuttleDispatching` on HT3, `tryToLetOtherSiteShuttleLeave` returning on `has shuttle dispatching`, and `setMissionToTargetShuttle: no targetShuttle`.
  - The committed mission carries `shuttleUuid: undefined`; successful parcel selection and mission lock therefore do not prove that dispatch occurred.
- Evidence-backed branch: the later successful arrival is delayed recovery, not proof that the first dispatch was valid.
  - Lines `130251-130256` show a later dispatch opportunity still sees stale HT3 dispatch info, logs `setDispatchShuttleInfo error`, then sends K02A11MN to site 1.
  - The first block is at `10:05:46.936`, the command is sent at `10:06:10.366` after `23.430s`, and K02A11MN arrives at `10:06:12.080` after `25.144s`.
  - The source wording around `10:06:12` is not a permanent no-motion boundary: that timestamp is the logged arrival.
- Confirmed branch: force-throw recovery can run the yield reevaluation but end in a no-action predicate branch after the original mission is cleared.
  - In `minisort-test-pt-0067`, lines `119130-119146` show K02A11MN force throw succeeds, status changes `81 -> 30`, site 1 clears barcode pool/mission, and `dispatchingShuttleOnShuttleArrive` sees opposite parcel `1778747546760-2` and SRW400 status `133`.
  - The same callback records `oppositeParcelDestinationInArea:false`, `currentFloor:HT255`, `sampleWallId:undefined`, and `targetTrackName:undefined`, then logs both the area-wait and no-mission-wait branches. The defect boundary is therefore not an absent callback; no yield/standby action follows its decision.
  - Lines `119184-119284` show a new site-1 parcel `1778747611660-4` makes K02A11MN leave, after which SRW400 receives mission `9977066343627132.2`. This is a later wake source, not proof that recovery emitted the required action.
- Confirmed branch: dispatch-info cleanup can be called with an empty shuttle UUID and leave the intended shuttle as a stale track blocker.
  - In `minisort-test-pt-0068`, lines `129851-129863` show K02A11MN force throw completes, but site 1 logs `unsetDispatchShuttleInfoByTrackName, shuttleUuid: undefined` and `unsetDispatchShuttleInfo, shuttleUuid: undefined` while `dispatchShuttleInfo` still contains K02A11MN on HT3/A3.
  - Lines `130250-130256` show site 1 parcel `1778810744289-2` waiting for B3/HT3, but site 1 hits `setDispatchShuttleInfo error, shuttleUuid: K02A11MN, trackName: HT3, hasShuttleDispatching` before sending K02A11MN to site 1.
  - A later UUID-specific cleanup removes K02A11MN, providing a control against the relevant undefined-UUID call whose serialized map remains unchanged.
- Confirmed implementation mechanism in the pt-0068 source-attached code comparison: the old `unsetDispatchShuttleInfoByTrackName` uses `Object.values(this.dispatchShuttleInfo)` and then reads `shuttle.uuid`, although the serialized values contain only `trackName` and `sampleWallId`. The proposed code uses `Object.entries(...)` and passes the preserved `shuttleUuid` key to `unsetDispatchShuttleInfo`.
- State-level conclusion: the cached `{site, track, shuttle}` ownership is inconsistent with the shuttle's current arrived site and active mission ownership when the guard runs.
- Implementation conclusion: the shown old function loses the shuttle identity during by-track cleanup, exactly matching the observed `undefined` call and unchanged map. The screenshot does not identify repository, commit, deployed build, or rollout state, so fix deployment remains unproved.
- Recovery hypothesis: the waiting parcel is reconsidered only after a later station-2 parcel/dispatch event. Later success is event-driven recovery, not first-attempt correctness.

## Evidence Needed

- Raw logs around `LOAD_NO_ITEM_DETECTED`, force-throw recovery, station `clear mission`, `dispatchShuttleInfo`, and `tryToLetOtherSiteShuttleLeave`.
- Raw logs around `dispatchingShuttleOnShuttleArrive`, `oppositeSiteParcel`, `oppositeParcelDestinationInArea`, area/target inputs, `there is no mission at site`, and the first reason-coded yield/standby action after force-throw completion.
- Raw logs around `unsetDispatchShuttleInfoByTrackName`, `unsetDispatchShuttleInfo`, empty `shuttleUuid`, and `setDispatchShuttleInfo error`.
- Site/shuttle cache or DB snapshots for both stations before and after force-throw recovery.
- Authoritative repository diff, commit, review, and test for the source-attached `Object.values` to `Object.entries` correction.
- Exact application build/configuration proving whether the shown old or corrected implementation was deployed during the event and during retest.
- Retest showing the first post-recovery cross-site request immediately sends the shuttle without waiting for a later parcel, timer, or dispatch cycle.
- Video only if robot identity, station/track, and clock can be correlated with logs; use sampled physical blockage as context, not predicate proof.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0069-HSeawLDKiiAN0Yk0gbJc7zmFnIf-2026-05-15-Mini-Pro锁定二层三层机器人-投递三层格口的包裹强排报机器人装货失败.md`.
- Log: `assets/minisort-test-pt-0069/009-source-LcFwb9Or9oXvYYxVQsfcgziTnHf.17`.
- Key log windows: lines `129837-129900` for force-throw and site-2 handoff, `130024-130103` for station-1 relock and blocked cross-site request, `130251-130303` for delayed dispatch to site 1.
- Case body: `cases/accepted/minisort-test/0067-NnMKwxoeuiTquUkOBvRc2CqWnJg-2026-05-14-Mini-Pro机器人异常恢复后不会自动去另一侧接包.md`.
- Log: `assets/minisort-test-pt-0067/003-source-LvlkbKBtLoISjQxiI9Tc3F4pnXd.26`.
- Key log windows: lines `118877-119050` for initial site-1 B3 mission and K02A11MN load failure, `119057-119110` for site-2 B0 mission and SRW400 wrong-time/no-target-shuttle, `119111-119146` for force-throw recovery and no-action yield decision, `119184-119400` for delayed recovery after another site-1 parcel.
- Case body: `cases/accepted/minisort-test/0068-CQDJwVNo9ipXGbk0FOecFERSnnb-2026-05-15-Mini-Pro机器人异常恢复后再次投递另侧墙的包裹时-机器人不来接包.md`.
- Log: `assets/minisort-test-pt-0068/003-source-JfBPbVxZtoXZrwxzU97cPi1zn3V.17`.
- Key log windows: lines `129600-129751` for the initial site-1 dispatch and true `LOAD_NO_ITEM_DETECTED` at `10:04:34.981`; `129832-129895` for force-throw recovery, empty-UUID cleanup, and K02A11MN moving to site 2; `130048-130103` for the site-1 relock and blocked cross-site request; `130108-130175` for the later site-2 parcel/mission wake; `130222-130348` for stale dispatch-info error, delayed site-1 arrival, and UUID-specific cleanup.
- Screenshots: `004-image-V4Jlb2NXPoMgocxm9sLcEA25nPc.png` through `011-image-KwY5bUdHhoZEDBx531cclmysnoe.png` show the event sequence and the `Object.values` to `Object.entries` code correction.
- Search terms: `K02A11MN-LOAD_NO_ITEM_DETECTED`, `TRIGGER_CONVEYOR_LIFT_FORCE_THROW`, `dispatchShuttleInfo`, `hasShuttleDispatching`, `tryToLetOtherSiteShuttleLeave`, `setMissionToTargetShuttle: no targetShuttle`, `M123-WALL-B-3`, `B3-3`, `HT3`.
- Additional search terms: `there is no mission at site, wait for setting mission`, `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME`, `M123-WALL-B-0`, `B0-3`, `123455`, `9977066343627132.2`.
- Additional search terms: `unsetDispatchShuttleInfo, shuttleUuid: undefined`, `setDispatchShuttleInfo error`, `1778810744289-2`, `6895022926312073.8`, `6895022926312073.10`.

## Likely Causes

- Stale `dispatchShuttleInfo` remains on the original station after force-throw recovery and/or cross-site handoff.
- `hasShuttleDispatching` treats the stale entry as an active interlock, so the current station refuses to call the target shuttle from the opposite station.
- Mission assignment is created successfully, but target-shuttle binding is skipped because the shuttle is not currently arrived at the station and the cross-site call was blocked.
- The system may recover only when a later parcel or dispatch cycle re-evaluates the waiting parcel.
- The recovered shuttle can remain at the original station with no mission because the recovery-time yield predicate path emits no displacement action; a later parcel can become an unrelated wake source.
- In pt-0067, stale or incomplete area/target context is a candidate input problem, but the exact predicate and state owner remain unproved without source and state snapshots.
- In pt-0068, the source-attached code comparison and raw log jointly identify the old by-track cleanup mechanism; repository provenance, deployed version, and fix effectiveness still require independent proof.

## Diagnostic Rules

- Treat `hasShuttleDispatching` as suspect if the cached shuttle is the same one that is already reported at the opposite site.
- Check `dispatchShuttleInfo` cleanup immediately after `clear mission` and after `pre_arrive_load_point`; do not wait until a later successful arrival to declare normal behavior.
- Validate `dispatchShuttleInfo` by shuttle UUID and current arrived site before using it as a track-level blocker.
- If `setMissionToTargetShuttle: no targetShuttle` appears after a successful `lock-mission`, investigate station dispatch cache and cross-site shuttle selection before scanner, wall, or grid logic.
- If `oppositeSiteParcel` is populated immediately after force-throw recovery but the recovered shuttle logs `there is no mission at site`, first determine whether the recovery callback was absent, ran with a false/unknown predicate, or issued a command that was not executed. Pt-0067 is the predicate/no-action branch.
- Treat `oppositeParcelDestinationInArea:false` as a decision clue, not a root cause. Preserve its inputs, ownership, state generation, and expected recovery semantics before changing the predicate.
- Snapshot yield inputs before and after mission/dispatch cleanup, then re-evaluate from one stable generation. When the recovered robot has no local work but blocks opposite-site work, require a reason-coded yield, standby, or explicit safe block rather than silent wait.
- If cleanup logs `unsetDispatchShuttleInfo` with `shuttleUuid: undefined`, inspect the caller. The cleanup should remove the shuttle that actually arrived or completed recovery, not merely attempt a track cleanup with no shuttle identity.
- For keyed dispatch maps, preserve the key while filtering by track. `Object.values` cannot supply a shuttle UUID unless the value schema explicitly carries it; use keyed entries or otherwise pass the authoritative UUID and assert it is non-empty before deletion.
- Do not use an undefined-cleanup line alone as proof. In this log it occurs `1011` times; require the relevant before/after map, current arrived site, and active mission ownership.
- Reconstruct the actual error before anchoring recovery timing. In pt-0068, `LOAD_NO_ITEM_DETECTED` occurs at `10:04:34.981`; `10:05:19.426` is a second manual recovery POST whose response is `EVENT_IS_HANDING`, not the original robot error.
- A committed mission with `shuttleUuid: undefined` after successful lock is not evidence of dispatch; require the first outbound command and target binding.
- Measure first-request-to-command and first-request-to-arrival. A later event-driven success does not close the initial dispatch failure.
- Preserve `siteUuid`, `trackName`, `sampleWallId`, `shuttleUuid`, `missionUuid`, `parcelUuid`, and `barcode` in every diagnosis note.

## Exclusion Checks

- Exclude scanner/barcode root cause when `add-barcode`, `lock-mission`, and destination selection succeeded for the same barcode.
- Exclude physical robot no-motion if later logs show valid `goto load point`, target command, and `arrive_site`; the issue may be delayed dispatch caused by state gating.
- Do not treat `10:06:12` as the start of no-motion in this case; it is K02A11MN's logged site-1 arrival.
- Exclude generic locked-sowing count bugs unless the primary symptom is quantity/accounting mismatch.
- Exclude dirty-grid/standby-offset mismatch unless command offsets or odom prove the robot was sent to the wrong coordinate.
- Do not rely on videos that cannot identify the robot, station, direction, and clock; sampled aisle blockage and operator narration are context, not scheduler-predicate proof.

## Confirmed Examples

- `minisort-test-pt-0069`: K02A11MN reports `LOAD_NO_ITEM_DETECTED` and force-throw recovery on station 1. K02A11MN is sent to station 2 for a B3 parcel. Station 1 then scans barcode `111115`, locks mission `6895022926312073.8` to `M123-WALL-B-3` / `B3-3` and shuttle K02A11MN, but `tryToLetOtherSiteShuttleLeave` is blocked at `10:05:46.936` by stale HT3 `dispatchShuttleInfo` still containing K02A11MN. The mission carries `shuttleUuid: undefined` and `setMissionToTargetShuttle` has no target shuttle. A later station-2 dispatch cycle causes the site-1 command at `10:06:10.366` and arrival at `10:06:12.080`, delays of `23.430s` and `25.144s`.
- `minisort-test-pt-0067`: site 1 locks B3 parcel `111115` to K02A11MN, then K02 hits `LOAD_NO_ITEM_DETECTED`. Site 2 locks B0 parcel `123455` to SRW400 2.0.0, but SRW400 gets `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME` / `setMissionToTargetShuttle: no targetShuttle`. After forced-unload recovery, the callback executes with opposite parcel `1778747546760-2`, but `oppositeParcelDestinationInArea:false` and incomplete target context lead to area/no-mission wait branches and no yield action. Only new site-1 parcel `1778747611660-4` makes K02 leave, after which SRW400 receives mission `9977066343627132.2`.
- `minisort-test-pt-0068`: K02A11MN's real `LOAD_NO_ITEM_DETECTED` is at `10:04:34.981`; a force-throw starts at `10:05:18.449` and completes at `10:05:28.653`. Site 1 then calls by-track cleanup with an undefined UUID and leaves K02A11MN in HT3 dispatch info. Site 1 parcel `1778810744289-2` is blocked at `10:05:46.936`; only after a later site-2 parcel/mission cycle does K02A11MN receive the site-1 command at `10:06:10.366` and arrive at `10:06:12.081`. The attached code comparison explains the empty UUID: the old path drops the map key with `Object.values`, while the proposed path preserves it with `Object.entries`.

## Unresolved Examples

- `minisort-test-pt-0069`: no source diff, cache snapshot, application build, or post-fix retest is local. The source title's cleanup diagnosis remains a claim at function level, and the later video does not identify K02A11MN or HT3 state.
- `minisort-test-pt-0067`: no source diff, effective build, cache/predicate snapshot, raw dispatchSocket export, or post-fix retest is local. Full-span/dense video sampling and ASR corroborate the operator sequence and physical blockage context, but do not identify aisle robot IDs or prove HT3 predicate state.
- `minisort-test-pt-0068`: the source-attached code comparison has no repository, commit, deployed-build, or test metadata; no authoritative cache snapshot or post-fix replay is local. Full-span five-second sampling, full-clip one-second dense sampling, selected original frames, and bounded ASR corroborate the staged physical sequence and UI exception, but not the in-memory dispatch map or synchronized robot identity.

## Specialist Routing

- Start with `scheduler-traffic` for station dispatch cache, cross-site shuttle selection, interlocks, mission assignment, and yielding behavior.
- Add `embedded-software` only if robot command/ACK/arrive events are missing or contradict the scheduler command.
- Add `vision-media` only to correlate physical station state; this pattern is primarily log/state driven.
