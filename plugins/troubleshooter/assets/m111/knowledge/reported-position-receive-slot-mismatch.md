# M111 Reported Position And Receive-slot Mismatch

## Symptoms

- Mini / M111 startup or recovery flow has performed forced discharge or feeder abnormal recovery.
- UI reports safety light curtain or parcel overlength, then recovery says there is no idle robot.
- Overview/prediction view shows the involved robot is not at the expected station or receiving slot.
- The issue may appear as `机器人上报位置和接货位置不一致`, not as a simple sensor or robot hardware fault.

## Fault Tree

1. Confirm the recovery blocker.
   - If the UI says `没有空闲机器人`, inspect robot availability, station occupancy, and reservation state before tuning conveyor sensors.
   - Capture the overview timestamp and the involved robot IDs.
2. Compare reported position with expected receive slot.
   - Check whether the robot shown in overview is at the station lane, a neighboring grid, a layer boundary, or a stale predicted cell.
   - Compare UI overview, scheduler position state, robot telemetry, and physical video if available.
3. Inspect forced-discharge cleanup.
   - Startup forced discharge can leave stale reservation, station occupancy, load/throw transaction, or predicted-position state.
   - Verify that the robot participating in forced discharge is released before feeder abnormal recovery asks for an idle robot.
4. Keep upstream conveyor alarms secondary until linked.
   - Safety light curtain and parcel overlength can trigger recovery, but the no-idle-robot prompt depends on robot/station eligibility.
   - Only promote the conveyor/sensor branch if logs prove package length or light-curtain state remains wrong after robot availability is correct.
5. Distinguish from nearby M111 branches.
   - Sensor-position branch requires evidence such as `/etc/station_config/sensor.json`, light-curtain geometry, `LENGTH_SENSOR_ERROR`, package slide, or multi-package logs.
   - Conveyor-recovery race branch requires timestamped ordering between conveyor recovery and robot load/throw failure acknowledgement.

## Evidence Needed

- UI operation log for startup, forced discharge, safety light curtain/overlength trigger, feeder abnormal recovery, and no-idle-robot prompt.
- RCS/scheduler logs for robot idle state, lock state, station occupancy, reservations, and assigned task/order.
- Robot telemetry/localization report for actual versus reported position.
- Feeder/conveyor logs for the light-curtain and overlength trigger.
- Physical video or site confirmation of robot position relative to the receive station.

## Logs And Files To Inspect

- Search scheduler/RCS logs for `没有空闲机器人`, `idle robot`, `free robot`, `station`, `reservation`, `occupy`, `lock`, `D002`, `force discharge`, `force unload`, `强排`, and `接货位置`.
- Search feeder/conveyor logs for `安全光栅`, `包裹超长`, `overlength`, `light curtain`, `recover conveyor`, and `恢复供包机异常`.
- Compare overview timestamps with robot heartbeat/pose/position updates.
- Inspect overview screenshots for robot IDs, grid cell labels, station labels, layer, and whether the robot is visually inside the receiving lane.

## Likely Causes

- Robot position or predicted-position state is stale or outside the expected receiving station.
- Forced-discharge cleanup did not release station occupancy, task reservation, or robot eligibility.
- Scheduler idle-robot query is using a different station/slot model than the UI overview or robot telemetry.
- Conveyor abnormal recovery is blocked by robot/station availability even though the first visible alarm was light curtain or overlength.

## Exclusion Checks

- Exclude feeder sensor-position configuration until `/etc/station_config/sensor.json`, physical light-curtain order, or package-tracing logs support it.
- Exclude pure conveyor recovery race unless timestamped logs show recovery ordering raced robot load/throw failure acknowledgement.
- Exclude WRS lift no-action unless WRS scan/exception-slot/lift receiving evidence is present.
- Exclude robot localization hardware fault until raw position telemetry or physical video proves actual/report divergence.

## Confirmed Examples

- `m111-pt-0036`: M111 startup at `2026-04-09 15:16:53`; at `15:24:09`, `D002` began assisting startup forced discharge. After forced discharge, the system did not perform scan-and-deliver. Safety light curtain was triggered, the UI reported parcel overlength, and recovery of feeder abnormal state prompted `没有空闲机器人`.
  - Overview screenshot at `2026-04-09 16:33:54` for `M111-SITE-1` shows `D002` near the right-side `A2-11` / `B2-15` boundary with an orange top band, while `D004` and `D001` are displayed in central station lanes.
  - The visible evidence supports a robot-position/receive-slot mismatch diagnosis path, but not a final root cause.

## Unresolved Examples

- `m111-pt-0036` lacks RCS/scheduler logs, robot telemetry, task IDs, operation logs, physical video, feeder logs, and final resolution. Use it as a diagnostic routing pattern, not a confirmed final root cause.

## Specialist Routing

- `scheduler-traffic`: idle-robot query, station occupancy, reservations, recovery eligibility, and forced-discharge cleanup.
- `robot-motion`: robot position report, predicted overview position, receive-slot alignment, and localization state.
- `vision-media`: overview screenshots and physical videos showing robot/station geometry.
- `embedded-software`: feeder abnormal recovery and lower-level light-curtain/overlength state propagation.
