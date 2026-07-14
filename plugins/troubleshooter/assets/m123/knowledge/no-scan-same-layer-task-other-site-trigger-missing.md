# M123 No-scan Same-layer Task Misses Other-site Shuttle Trigger

source_set: `m123-pt-0012`
case_count: 1 M123 Mini Pro no-scan station deadlock case
status: runtime routing rules for no-scan delivery deadlock where a same-layer task exists but the other-site shuttle dispatch trigger is not fired

## Symptoms

- M123 / Mini Pro runs in reported no-scan delivery mode.
- Parcel delivery enters a deadlock or no-pickup state during normal delivery.
- A first-layer shuttle such as `M001R` does not come to receive the parcel.
- Station 1 reports `系统检测到未知异常`.
- The UI may still show the shuttle fleet online; this is not automatically a robot-offline or global startup problem.

## Fault Tree

1. Confirm station and layer context.
   - In `m123-pt-0012`, the source states station 1 set a task for `M001R` to pick a parcel toward `B3` at `2026-03-18T11:11:53.501000+0800`.
   - The visible symptom is that the first-layer robot never came to pick the parcel.
2. Check whether the package reached the final conveyor segment before a shuttle was at the current station.
   - Source analysis says when the parcel reached the final segment, the current station still had no robot.
   - That state did not enter the existing branch that asks another-site shuttle to leave for pickup.
3. Inspect the `tryToLetOtherSiteShuttleLeave` trigger conditions.
   - The local flowchart shows the old trigger only calls `conveyor.tryToLetOtherSiteShuttleLeave(trackName, sampleWallId)` when package-shuttle status is `ARRIVED_SITE` and `arrivedSiteUuid != 当前站点 uuid`.
   - If the parcel is at the final segment but no shuttle is at the current station, this condition can be missed.
4. Separate trigger-missing deadlock from robot health.
   - The Sort Control System screenshot at `2026-03-18 11:14:42` shows robots such as `M001R`, `M001L`, `M002R`, `M002L`, `M003R`, `M003L`, `M004R`, and `M004L` in green running state.
   - The layout shows `B3-20` in blue `分拣中`, supporting a task/parcel flow stall rather than a full robot fleet outage.
5. Verify the fix branch.
   - Source resolution adds detection after a robot arrives at a station to check whether the same-layer track has pending tasks.

## Evidence Needed

- Scheduler/RCS logs around `2026-03-18T11:11:53.501000+0800`, including station 1 task creation, track name, sample wall ID, `M001R`, and `B3`.
- Conveyor/package-state logs proving when the parcel reached the final segment.
- Station/shuttle state table showing whether a shuttle was present at the current station when the parcel reached the final segment.
- Source or runtime logs around `tryToLetOtherSiteShuttleLeave`, including whether it was skipped, called, or called with the wrong station/track parameters.
- Code diff and post-fix retest showing that same-layer task detection after robot-arrival causes a shuttle to go pick the parcel.

## Logs And Files To Inspect

- Case body: `cases/accepted/m123/0012-Qn4owNKJ5iVGg8kYefYccqZDnNf-2026-03-18-M123-Mini-pro发生死锁.md`.
- Local image: `assets/m123-pt-0012/001-image-5eb3e08c20ed.jpg`.
  - Sort Control System at `2026-03-18 11:14:42`.
  - Robot status row shows M123 robots green/running.
  - Layout shows `B3-20` blue `分拣中`.
- Local image: `assets/m123-pt-0012/002-image-ebb9375f0496.png`.
  - Flowchart gate: `ARRIVED_SITE?`.
  - Gate: `arrivedSiteUuid != 当前站点 uuid?`.
  - Action: call `conveyor.tryToLetOtherSiteShuttleLeave` with `trackName` and `sampleWallId`.
- Search terms: `m123-pt-0012`, `M123 Mini pro发生死锁`, `不扫码模式`, `系统检测到未知异常`, `M001R`, `B3`, `B3-20`, `ARRIVED_SITE`, `arrivedSiteUuid`, `tryToLetOtherSiteShuttleLeave`, `trackName`, `sampleWallId`, `同层轨道`, `机器人到达站点后新增检测逻辑`.

## Likely Causes

- Same-layer pickup task exists, but the old other-site shuttle dispatch trigger only runs when a package-shuttle has already arrived at a different station.
- When the package reaches the final segment before a shuttle is present at the current station, the branch that should make another station's shuttle leave for pickup is not triggered.
- The task remains waiting for a first-layer shuttle, eventually surfacing as a station unknown exception or deadlock.

## Exclusion Checks

- Do not diagnose robot offline or startup failure if the UI shows the relevant M123 shuttles green/running and no robot-specific reboot/offline evidence exists.
- Do not merge this with `target_reached_ack_timeout_global_reached_no_pickup` unless logs show repeated `target_reached_event` resend or `ack timeout`; this case's source points to a missing other-site trigger branch.
- Do not merge this with load-sensor `LOAD_NO_ITEM_DETECTED` branches unless the shuttle actually reached the load point and failed the loading sensor check.
- Do not blame scanner/RFID solely from no-scan mode; the symptom is no-pickup deadlock after a station task is set.
- Do not close from UI screenshots alone; logs or code/retest proof should confirm the trigger condition and same-layer task detection behavior.

## Confirmed Examples

- `m123-pt-0012`: M123 Mini Pro no-scan delivery deadlocked. Station 1 set a task at `2026-03-18T11:11:53.501000+0800` for `M001R` to pick toward `B3`, but `M001R` did not go. Source analysis says the old trigger only called `tryToLetOtherSiteShuttleLeave` when the package shuttle had `ARRIVED_SITE` at another station. When the parcel reached the last segment while the current station had no robot, that trigger was missed. The fix added same-layer task detection after robot arrival at the station.

## Unresolved Examples

- `m123-pt-0012`: local evidence lacks raw scheduler/RCS logs, conveyor package-state logs, station/shuttle DB snapshots, exact code diff, and post-fix retest logs. The source-visible analysis and images support the diagnostic branch, but exact runtime call/skip proof remains a gap.

## Specialist Routing

- Start with `scheduler-traffic` for station task creation, same-layer task detection, shuttle selection, and other-site leave trigger logic.
- Add `embedded-software` if conveyor package-state or station-state machine logs are needed to prove why the trigger condition was skipped.
- Add `vision-media` to confirm UI robot status, station layout, and physical/grid state when images or video are available.
