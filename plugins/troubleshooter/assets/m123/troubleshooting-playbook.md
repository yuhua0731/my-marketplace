# M123 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Devtmpfs Daemon Log Leak Causing Shuttle Stop

Knowledge file: `docs/m123/knowledge/devtmpfs-daemon-log-leak-shuttle-stop.md`

### First Checks

1. Confirm long-duration and multi-robot pattern.
   - If two or more robots fail after hours or days in shuttle mode with different surface errors, look for shared resource pressure.
2. Check version and filesystem changes.
   - Identify whether the robots run a test version, SquashFS/SQUAFS rootfs, or modified app daemon scripts.
3. Inspect memory-backed filesystems.
   - `/dev` is usually `devtmpfs`; log writes there consume memory.
   - Check `df -h`, `mount`, `du -sh /dev/*`, `free -m`, and `/proc/meminfo`.
4. Inspect daemon/logging behavior.
   - A loop that writes logs every second to `/dev` can fill memory during long unattended tests.
   - Confirm log path, rotation, cleanup, file descriptors, and write cadence.
5. Treat CAN/DM/motor errors as downstream until memory pressure is excluded.
   - Memory exhaustion can cause node heartbeat loss, process stalls, DM decode failure, or motion-control error handling.

### Evidence

- Robot version/package list for all affected and unaffected shuttles.
- Mount table and filesystem usage, especially `/dev`, `/tmp`, and other tmpfs/devtmpfs paths.
- Memory state: `free`, `/proc/meminfo`, process RSS, OOM/kmsg, restart history.
- Daemon/app watchdog script source, log path, write cadence, and rotation/cleanup.
- Raw robot logs around the first error for each affected robot.
- Post-fix long-duration test showing stable memory/filesystem usage.

### Exclusions

- Do not replace motor/driver for `NODE402 ERROR` until memory/filesystem pressure and daemon logging are checked.
- Do not replace DM camera or barcode components for `MOVE MARKER ERROR` until shared resource pressure is excluded.
- Do not treat two robots' different alarms as unrelated when they share the same test version and long-runtime window.
- Do not accept a short restart test as proof; the failure needs long-duration soak with filesystem/memory monitoring.
- Do not call the root cause confirmed without script/log-path evidence or resource-usage proof; if only screenshots exist, keep resource pressure as source-confirmed but locally evidence-limited.

### Examples

- `m123-pt-0013`: Mini Pro was left in shuttle mode over the weekend. On Monday, M002L had `NODE402 ERROR` and M003R had `MOVE MARKER ERROR`. Source says both used a test version that changed filesystem to SQUAFS/SquashFS; an app daemon script bug wrote logs into `/dev` every 1 second; `/dev` is devtmpfs, so long-running operation filled memory. Screenshots show M002L `over current` / CANopen error, M003R `CO_EM_HEARTBEAT_CONSUMER` node 5 timeout, and later `datamatrix decode failed`. Source says the bug was fixed, long-duration tested, and deployed to M123.

- `m123-pt-0013`: local assets do not include raw robot logs, `df/free/meminfo`, daemon script source, OOM/kmsg logs, exact test-version checksum, or post-fix soak logs. The durable lesson is the shared devtmpfs log-leak diagnostic branch, not proof that every surface error was independently caused by a specific memory allocation failure.

## Dirty DM Code Causing Shuttle Home Fail

Knowledge file: `docs/m123/knowledge/dirty-dm-code-shuttle-home-fail.md`

### First Checks

- Confirmed branch: align UI alarm, robot ID, and timestamp.
  - In `m123-pt-0129`, M003R reports `SHUTTLE_HOME_FAIL` at `2026-05-09 15:17:13`.
  - The same event also reports `回原点时编码器异常`, robot `M003R`, voltage `55.02V`.
- Confirmed branch: inspect the DM/barcode image before declaring encoder hardware failure.
  - Local DM image shows the code strip around `C0002360`, `C0002400`, and `C0002440`.
  - Source analysis states the startup failure was caused by dirty DM codes.
- Confirmed branch: cleaning the barcode restored normal operation.
  - Source states `清洁条码后恢复正常`.
- Likely branch: dirty or low-contrast DM code causes localization/homing decode failure, which surfaces as `SHUTTLE_HOME_FAIL` or encoder abnormality.
- Related branch: dense-center offset or camera geometry can cause similar alarm text, but that requires center-line/config evidence. Do not merge this contamination case with offset cases.

### Evidence

- Raw robot/NXP logs around the alarm timestamp.
- DM camera decode debug output before cleaning, including confidence, decode result, and any `SCAN OUT OF AREA` or read failure.
- Before/after DM code photos under the same lighting/camera exposure.
- Repeated startup/homing retest after cleaning.
- Maintenance record identifying contamination type, cleaning method, and whether more DM strips are affected.

### Exclusions

- Do not route to M004 `dense_center_offset` solely from `SHUTTLE_HOME_FAIL` or `回原点时编码器异常`.
- Do not replace encoder or motor before checking DM code cleanliness and decode images.
- Do not treat normal-looking UI voltage as proof of power health beyond this event; it only makes low-voltage root cause less likely here.
- Do not close a repeat issue without post-clean repeated homing/startup retest.

### Examples

- `m123-pt-0129`: M003R failed startup at `2026-05-09 15:17:13` with `SHUTTLE_HOME_FAIL` and `回原点时编码器异常`; UI showed `55.02V`. The source says inspection found dirty DM codes, and cleaning the barcode restored normal operation. Local DM image shows nearby code labels `C0002360`, `C0002400`, and `C0002440`.

- `m123-pt-0129`: no raw robot log, no decode confidence frame, no post-clean image, and no repeated retest count are local.

## M123 Far-end Boot Homing Status Gate

Knowledge file: `docs/m123/knowledge/far-end-boot-homing-status-gate.md`

### First Checks

1. Confirm the reported startup mode and physical placement.
   - In `m123-pt-0140`, the source reports a `17:54:00` shuttle-test-mode
     startup and an `18:39:11` production-mode startup with four left-side
     robots placed at the farthest track side.
   - Local UI image timestamp `2026-05-28 17:54:07` shows `J42A59MN` and
     `J42A60MN` highlighted gray/idle while other shuttles are green/orange/blue.
2. Reconstruct far-end position before homing.
   - `logShuttlesPosition` at `2026-05-28T18:37:28.738+0800` records
     `J42A59MN: HT1@5.41` and `J42A60MN: HT2@5.42`.
3. Check whether homing really failed.
   - Both shuttles recover from urgent stop and enter `handleHomingStart`.
   - `J42A60MN` logs `handleHomingSuccess align origin successfully` at
     `18:38:50.904`.
   - `J42A59MN` logs `handleHomingSuccess align origin successfully` at
     `18:38:55.360`.
4. Inspect the post-homing eligibility gate.
   - Immediately after homing success, logs report:
     - `shuttle J42A59MN status: 10, validStatus: 20,200,220`.
     - `shuttle J42A60MN status: 10, validStatus: 20,200,220`.
   - This means the startup/dispatch path expected a valid running/booting
     status but the shuttle was still in status `10`.
5. Check whether the system later recovers or progresses.
   - In the same run, `J42A60MN` later changes `10 -> 220 -> 131` at
     `18:41:27` to `18:41:32`.
   - `J42A59MN` changes `10 -> 220 -> 131` at `18:41:32` and begins
     `go to loadPoint`.

### Evidence

- State-code dictionary for shuttle statuses `10`, `20`, `200`, `220`, `131`,
  and `133`.
- Startup state-machine source or logs showing why homing success did not
  immediately make the shuttle eligible for the valid status set.
- Full robot-side/NXP/CAN/MQTT logs for the same timestamps.
- Code/config diff and post-fix retest proving the far-end startup case no
  longer stalls after homing.

### Exclusions

- Exclude primary homing failure when `handleHomingSuccess align origin
  successfully` exists for the affected shuttle and timestamp.
- Exclude offline/network discovery when urgent-stop recovery, home command,
  and later load-point commands succeed.
- Exclude dirty DM code unless logs show DM decode/home failure, UI alarm text
  such as `SHUTTLE_HOME_FAIL`, or physical barcode evidence.
- Exclude test-mode single-origin empty-loop skip unless
  `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` and `has single origin point` appear
  in the same branch.

### Examples

- `m123-pt-0140`: `J42A59MN` and `J42A60MN` were reported as not auto-running
  after startup. Logs show both shuttles recovered from urgent stop and homed
  successfully, but immediately after homing they were still `status: 10` while
  the startup path required `validStatus: 20,200,220`. The issue is therefore
  a startup/status-gate branch, not a confirmed primary homing hardware fault.

- `m123-pt-0140`: no final source root cause, state-code dictionary, code diff,
  robot-side logs, or post-fix retest is local.

## M123 Feeder Exception Lift Continues Version Skew Recovery Stall

Knowledge file: `docs/m123/knowledge/feeder-exception-lift-continues-version-skew-recovery-stall.md`

### First Checks

1. Confirm the combined alarm pattern.
   - Source symptom says site 2 had a parcel entering the lift module at `11:54:12`.
   - The UI simultaneously reported `提升机移动时上车段光幕传感器触发` and `供包机多包`.
   - Recovery button did not move either the feeder or the lift module.
2. Inspect station/conveyor error propagation.
   - Local screenshot of `all-logs-2026-06-08.log` shows `M123-SITE-2-CONVEYOR: receive-conveyor-error: CONVEYOR_EVENT_0X01`.
   - The same screenshot then shows `CONVEYOR_EVENT_0X01,CONVEYOR_EVENT_0X10`.
   - It also shows `Shuttle is not at Site, shuttleIsAt: false`.
3. Inspect dispatch/recovery behavior after the station error.
   - Screenshot shows `setMissionToTargetShuttle: no targetShuttle`.
   - `J42A60MN` returns `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME`.
   - Later `J42A60MN dispatchingShuttleOnShuttleArrive, site has errors: ["CONVEYOR_EVENT_0X01","CONVEYOR_EVENT_0X10"], try empty loop`.
   - It then logs `has single origin point, skip send empty loop` and `shuttle errorReturn`.
4. Distinguish this from a pure light-curtain or package-length issue.
   - The source root analysis says central-control version and feeder version are mismatched.
   - Required recovery is to merge the central-control branch `供包机发生异常时提升机上的包裹继续运行`, then retest.
5. Treat the local text log attachment as mismatched evidence.
   - Local file `assets/m123-pt-0150/retry-source-P3bpbPZrqo0K5VxsirVc0ug0npc.47` is a 2026-05-06 manualpace log and does not contain the 2026-06-08 11:54 window or screenshot terms.
   - Use it only as an evidence-gap marker for this case, not as proof of the 6月8日 fault.

### Evidence

- Raw `all-logs-2026-06-08.log` around `2026-06-08T11:54:11` to `11:54:14`, not only screenshot.
- Feeder controller logs for site 2 around the same timestamp, including upper-car light-curtain state and multi-package detection.
- Central-control and feeder software versions, branches, and commit IDs.
- Code diff or merge proof for `供包机发生异常时提升机上的包裹继续运行`.
- Post-merge retest proving the feeder/lift can recover after the same upper-car light-curtain plus multi-package condition.
- Station/shuttle state snapshot showing why `setMissionToTargetShuttle` had no target shuttle and why `single origin point` blocked empty-loop recovery.

### Exclusions

- Do not route to `target_reached_ack_timeout_global_reached_no_pickup` from generic words such as `有包裹` or `不接货`; this case does not show repeated target-reached ACK timeouts.
- Do not replace the upper-car light curtain solely because it triggered; first verify version compatibility and feeder-abnormal recovery logic.
- Do not merge with M147 coordinate-boundary package-not-found cases unless logs show `package not found on belt`, `belt_end`, and `package_tail` boundary mismatch.
- Do not treat `供包机多包` as the startup stale-cache branch unless this is first delivery after startup with retained package state evidence.
- Do not use the local 2026-05-06 text log as proof for this 2026-06-08 event.

### Examples

- `m123-pt-0150`: at `2026-06-08 11:54:12`, site 2 feeder/lift reported both `提升机移动时上车段光幕传感器触发` and `供包机多包`; recovery button did not move the feeder or lift. Source analysis says central-control and feeder versions were mismatched and central control needed to merge `供包机发生异常时提升机上的包裹继续运行`. Local screenshot shows station 2 conveyor errors `CONVEYOR_EVENT_0X01` and `CONVEYOR_EVENT_0X10`, no target shuttle, `J42A60MN` wrong-time return, and empty-loop recovery skipped due single origin point.

- `m123-pt-0150`: local raw 2026-06-08 all-log text, feeder controller log, version/commit IDs, branch merge diff, station/shuttle state dump, and post-merge retest are not local. The downloaded `.47` log is a mismatched 2026-05-06 log and is recorded as an evidence gap.

## Feeder Light Curtain Length Undermeasure Stop Outside

Knowledge file: `docs/m123/knowledge/feeder-light-curtain-length-undermeasure-stop-outside.md`

### First Checks

1. Confirm the physical stop-position symptom before changing scheduler or shuttle logic.
   - In `m123-pt-0031`, local image `001-image-dbd465b94af6.jpg` shows a soft, wrinkled package stopped near/outside the station light curtain / outlet area.
2. Compare source-estimated physical length with package-tracking length.
   - Source text says the actual package was around `30cm`.
   - Local raw log shows `pack_num: 20` measured as `0.186613`, then `pack_id: 20` passed sensor 2 as `0.168598` and sensor 1 as `0.202229`.
3. Inspect trigger quality before blaming downstream station state.
   - The same package sequence contains `abnormal trigger, sensor_id: 3, pkt len: 0.000000`.
   - The sequence also contains `light on scan_trigger_on() failed`.
4. Treat package shape and light-curtain geometry as a likely branch.
   - Soft or wrinkled bags can shorten effective beam-blocking duration, split the trigger, or let edges pass inconsistently.
   - Sensor alignment, debounce/filtering, speed estimate, and sampling cadence can amplify this into a short measured length.
5. Check whether the undermeasured length feeds stop-distance or loading-time logic.
   - If the controller calculates stop position from a short length, the physical package can stop outside the intended light-curtain boundary.
6. Mark final root cause as blocked when the stop-time window, IO waveform, or reproduction is missing.
   - In `m123-pt-0031`, the local `sort_conveyor.log` jumps from `17:29:59.071087` to `17:40:14.029448`, so it does not contain the source-reported `17:30:35` stop moment.

### Evidence

- Case body and source screenshot showing physical stop position.
- Raw `sort_conveyor.log` lines for the same package number across sensors 3/2/1/0.
- Exact stop-time log window covering the moment the package stopped outside the light curtain.
- Light-curtain IO waveform or sampled state transitions for each sensor.
- Conveyor speed, length-calculation parameters, debounce/filter config, and sensor alignment/calibration.
- Representative video frames showing package shape and the moment it crosses each light curtain.
- Reproduction with the same package and at least one control package of known length.

### Exclusions

- Do not diagnose shuttle dispatch or stale opposite-site state unless logs show parcel already on a shuttle or station reservation/dispatch loop.
- Do not diagnose MOXA, MQTT, or robot network faults without robot disconnect, broker discovery, or ping evidence.
- Do not diagnose CAN/power-cycle recovery from later heartbeat/PDO errors outside the package stop window.
- Do not call the light curtain hardware failed from one screenshot; require repeated package-specific trigger evidence, IO waveform, or swap/calibration proof.
- Do not claim root cause from source annotations alone; match the screenshot values with raw log lines when available.

### Examples

- `m123-pt-0031`: source reports a `~30cm` package stopped outside the light curtain. Local raw log for `pack_num: 20` shows `0.186613`, then sensor 2 `0.168598`, sensor 1 `0.202229`, plus `abnormal trigger, sensor_id: 3` and `light on scan_trigger_on() failed`. Local image/video evidence shows a soft wrinkled package in the station feeder/lift area.

- `m123-pt-0031`: final mechanism is evidence-limited because the exact `17:30:35` stop-time log window, sensor IO waveform, sensor config, conveyor speed/config, and repeated reproduction result are not local.

## Feeder Startup Stale Package Cache Causes First-delivery Multi-package Alarm

Knowledge file: `docs/m123/knowledge/feeder-startup-stale-package-cache-multi-package.md`

### First Checks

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

### Evidence

- Feeder/conveyor logs from shutdown through next startup and first delivery.
- Central-control startup logs showing whether an external error / forced-clear / forced-discharge command was sent.
- Site package cache or feeder internal package-state dump before first parcel enters.
- Light-curtain input trace proving the physical sensor path was normal.
- Post-fix startup retest for at least one cold or full process restart.

### Exclusions

- Exclude real physical multi-package only after checking the feeder surface and light-curtain/sensor state at the alarm time.
- Exclude light-curtain length undermeasurement unless raw logs show short `pkt len`, `abnormal trigger`, `scan_trigger_on/off`, or stop-position evidence.
- Exclude forced-discharge helper-dispatch failure unless the recovery step fails with `等待空闲机器人前来处理` or helper robot candidate evidence.
- Exclude robot dispatch/load-stall branches unless a shuttle already has a parcel and station dispatch state is stale.

### Examples

- `m123-pt-0014`: after startup, the first normal delivery in M123 no-scan/unscanned mode easily triggered `供包机多包` even though parcel size and feeder light curtains were reported normal. The source analysis says old feeder parcel information was not cleared from the previous shutdown; the source action was for central control to send a startup external error to the feeder for forced discharge/clear.

- `m123-pt-0014`: local evidence lacks feeder logs, central-control startup command logs, raw package-cache state, light-curtain traces, and post-fix retest proof.

## Force-discharge Recovery First Parcel Scan Trigger Missing

Knowledge file: `docs/m123/knowledge/force-discharge-first-parcel-scan-trigger-missing.md`

### First Checks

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

### Evidence

- Central-control, feeder, and scanner logs from `2026-06-15 14:20:17` through `14:20:49`.
- Explicit scanner trigger command/state for the first post-recovery package and the second package.
- Scanner/camera decode logs or screenshots showing whether the first package image was captured.
- Feeder package-tracking state around forced-discharge recovery and first package entry.
- Post-fix retest showing the first package after forced discharge scans.

### Exclusions

- Exclude persistent scanner hardware failure if the immediately following package scans normally.
- Exclude bad barcode/label only after comparing first and second package barcode images and decode logs.
- Exclude startup stale package-cache multi-package unless the symptom is first delivery after startup with `供包机多包`.
- Exclude forced-discharge helper-dispatch failure when forced discharge has completed and the issue is scan trigger/decode.
- Exclude feeder length undermeasurement unless package length or light-curtain trigger logs show the package was physically mispositioned for scanning.

### Examples

- None with command-level confirmation yet.

- `m123-pt-0144`: after `14:20:17` feeder package lost and `14:20:39` forced discharge, the `14:20:47` first post-recovery package failed to scan, while the `14:20:49` second package scanned. Local video shows the UI abnormal/recovery context, package/barcode presentation, `未扫到条码`, and later scan/camera record UI; logs are still needed to confirm whether the first scanner trigger was sent.

## M123 Forced Discharge Fails When Idle Robot Is Waiting At Mini Pro Standby Point

Knowledge file: `docs/m123/knowledge/forced-discharge-idle-waiting-point-robot-dispatch.md`

### First Checks

1. Confirm the feeder abnormal and forced-discharge failure state.
   - In `m123-pt-0017`, the UI screenshot timestamp is `2026-03-18 09:52:34`.
   - The visible toast says `恢复感应输送机失败，等待空闲机器人前来处理`.
   - The exception popup says `供包机包裹超长`, with handling instruction to remove all feeder parcels before recovery.
2. Check helper-robot selection and station reachability.
   - Source analysis says Mini Pro added a waiting point / `等待位`.
   - When a second-layer robot waits at that waiting point, the previous logic for "robot not at station, ask another station robot to assist forced discharge" did not respond.
3. Separate waiting-point state from "no idle robot exists".
   - The UI message asks for an idle robot, but the source says the issue is not absence of robot; it is that the logic did not cover robots waiting at the new Mini Pro standby point.
4. Verify dispatch after code change.
   - Source resolution adds handling logic for a robot at the standby/waiting point so it can go to the station and assist forced discharge when feeder failure occurs.

### Evidence

- RCS/scheduler logs around `2026-03-18 09:52:33` to `09:52:34`, including station ID, robot candidates, waiting-point state, and task creation.
- Feeder/conveyor logs for the `供包机包裹超长` abnormal and forced-discharge recovery attempt.
- Robot state table showing whether `B0-8` or another second-layer robot was idle/waiting, at station, or locked.
- Before/after code or config change that adds waiting-point handling.
- Post-fix forced-discharge retest with a robot starting from the waiting point.

### Exclusions

- Do not diagnose the feeder motor, CAN node, or homing hardware from `供包机不回原点` until helper-robot dispatch and forced-discharge task creation are checked.
- Do not merge with package length undermeasurement unless logs show the package overlength detection itself is false; here the reusable bug is recovery helper dispatch after the abnormal.
- Do not call it no-idle-robot condition until waiting-point robots and station-assist candidates have been enumerated.
- Do not close from UI screenshots alone; scheduler/RCS logs or post-fix retest should prove the waiting-point branch.

### Examples

- `m123-pt-0017`: Mini Pro no-scan feeding hit feeder overlength, forced discharge failed, UI reported `恢复感应输送机失败，等待空闲机器人前来处理`, and the feeder did not return to origin. Source analysis says Mini Pro added a waiting point; when a second-layer robot was waiting there, older helper-dispatch logic did not respond. The fix added handling for robots at standby/waiting points so they go to the station to assist forced discharge.

- `m123-pt-0017`: local assets do not include RCS/scheduler logs, feeder/conveyor logs, exact station ID, raw robot state table, code diff, or post-fix retest proof.

## Go-to-load-point Stale Reached Event Causing Load No Item

Knowledge file: `docs/m123/knowledge/goto-load-point-stale-reached-load-no-item.md`

### First Checks

- Confirmed branch: stale or mismatched reached event was consumed during a go-to-load-point request.
  - In `m123-pt-0016`, M004R was requested to go to `HT3@3.023` at `2026-03-19T16:44:51.158+0800`.
  - Central control changed M004R status to `131` before the scheduler target response was proven accepted.
  - Dispatch trace repeatedly returned `setTargetRes:false` for M004R target `HT3@3.023`.
  - A later `target_reached_event` for M004R reported `currentTrackName: HT3`, `currentOffset: 1.6599999999999999`, event `tsp:1773909873299`.
  - Central control treated that event as `pre_arrive_load_point`, set mission, marked `true arrive`, and entered load/check-load logic.
  - M004R then reported `SHUTTLE_LOAD_FAIL` and `LOAD_NO_ITEM_DETECTED`.
- Fix branch: split the go-to-load-point state into request-in-progress and request-accepted states.
  - Source screenshot shows the corrected code using `GOTO_LOAD_POINT_REQUESTING` before `goToTarget.send(true)`.
  - It changes to `GOTO_LOAD_POINT_REQUESTED` only after `sendResult.success`.
- Correlation branch: reached events must match the active accepted target.
  - Match robot, track, requested offset, request lifecycle, and preferably request/event id or target generation.
  - Track-only matching is insufficient when the same robot remains on the same track but at a different offset.

### Evidence

- Case body with robot ID, station, reported time, and visible source analysis.
- App logs around the load-point request:
  - `goto load point`
  - `begin go to loadPoint`
  - status change into go-to-load-point state
  - `begin send check load command`
  - `LOAD_NO_ITEM_DETECTED`
- Dispatch/RCS trace around the same time:
  - `setTarget` requests with `targetIsLoadPoint:1`
  - `setTargetRes:false` / `setTargetRes:true`
  - `target_reached_event` with `currentTrackName` and `currentOffset`
- Code/config evidence showing whether the state machine distinguishes requesting from requested.
- Physical video/image only to confirm the fault window and parcel drop; do not use it alone to prove state-machine root cause.

### Exclusions

- Do not replace robot load sensors solely from `LOAD_NO_ITEM_DETECTED`; first prove the robot was actually at the requested load point when the load command was sent.
- Do not classify this as station light-curtain failure unless station logs show the parcel was incorrectly tracked before the robot command lifecycle.
- Do not merge with target-reached ack-timeout no-pickup. Ack-timeout no-pickup is a previous reached event not cleared; this branch is an old reached event being accepted as a new arrival.
- Do not treat a later `setTargetRes:true` as sufficient if an earlier stale reached event already advanced the state machine.

### Examples

- `m123-pt-0016`: M004R was requested to `HT3@3.023`; dispatch trace first returned many `setTargetRes:false` responses, then a stale `target_reached_event` for `HT3@1.66` was accepted as arrival. Central control set the mission and entered load logic, then M004R reported `SHUTTLE_LOAD_FAIL` / `LOAD_NO_ITEM_DETECTED`. Source fix split `GOTO_LOAD_POINT` into request-in-progress and request-success states.

- `m123-pt-0016`: local evidence does not include the final merged source-code diff, scheduler DB snapshot, or full robot-side motion trace proving physical offset at the exact event time. The durable lesson is the state/request correlation rule, backed by app logs, dispatch trace, and source screenshots.

## Load-end ACK Gate Blocking Lift Feed

Knowledge file: `docs/m123/knowledge/load-end-ack-gate-lift-not-feed.md`

### First Checks

- Confirmed branch: the lift/conveyor feed gate was not satisfied because the robot load-end/ACK lifecycle did not complete cleanly.
  - In `m123-pt-0134`, source analysis says lift supply requires robot arrival plus robot loading ACK response.
  - Source marks robot arrival true and robot loading ACK false for `load_cmd seq 363926`.
  - Local log screenshot shows `zigbee-hook-M003R-load-363926`, `load_cmd payload`, `END_COMMAND_EVENT` / `reply_seq:363926`, then `SHUTTLE_LOAD_FAIL`, `ACK_TIMEOUT_ERROR`, and `LOAD_NO_ITEM_DETECTED`.
  - Local physical photo shows the package still on the lift/loading module after the fault.
- Feed-permission branch: `ConveyorV2ForSite.js` / `updateIsShuttleAtSite` gates `nextAllowConveyorThrowStatus` on station parcel arrival, no current errors, selected shuttle at site, `shuttle?.isWaitForLoadEnd`, and non-force-throw state.
- Consequence branch: `LOAD_NO_ITEM_DETECTED` can be downstream of "lift never supplied the item" when the physical package is still on the module.
- Ambiguity branch: an `END_COMMAND_EVENT` with matching `reply_seq` does not by itself prove the full robot ACK/load-end lifecycle was accepted by the supply gate; verify raw command, ack timeout, and state clear timing.

### Evidence

- Case body with robot ID, station/site, reported timestamp, and source analysis of arrival versus ACK/load-end.
- Physical image/video showing whether the package remained on the lift/loading module or transferred to the robot.
- App/zigbee logs around the same `load_cmd` sequence:
  - `load_cmd payload`;
  - `seq`;
  - `reply_seq`;
  - `END_COMMAND_EVENT`;
  - `ACK_TIMEOUT_ERROR`;
  - `SHUTTLE_LOAD_FAIL`;
  - `LOAD_NO_ITEM_DETECTED`;
  - `isWaitForLoadEnd`.
- Conveyor/lift code or runtime trace showing the feed-permission gate and the selected shuttle/robot state.
- Raw robot-side logs when available, to distinguish no ACK, late ACK, mismatched ACK, or central-control state clearing.

### Exclusions

- Do not classify as optical-curtain pre-trigger unless logs show `raw 1, filtered 1` before loading or equivalent sensor pre-trigger evidence.
- Do not classify as stale go-to-load-point reached-event unless dispatch/RCS logs show wrong target offset or request lifecycle mismatch.
- Do not classify as mechanical lift jam from a package-still-on-lift photo alone; inspect command ACK, feed permission, and conveyor error state.
- Do not treat `END_COMMAND_EVENT` alone as successful supply; check timeout/error handling and whether the lift permission actually became true.

### Examples

- `m123-pt-0134`: at `2026-05-11 11:50:15`, M003R loading failed while the package stayed on the lift module. Source text says `load_cmd seq 363926` did not get the robot ACK needed for lift supply. Local screenshots show the `load_cmd` sequence, `ACK_TIMEOUT_ERROR`, `SHUTTLE_LOAD_FAIL`, `LOAD_NO_ITEM_DETECTED`, and the code gate containing `shuttle?.isWaitForLoadEnd`.

- `m123-pt-0134`: raw zigbee, conveyor, and robot-side logs are not local; exact ACK semantics and final fix must be verified from raw logs or source diff. The durable lesson is the supply gate: when the package remains on the lift, reconstruct load-end/ACK state before treating no-item as a sensor absence.

## Load Light-curtain Pre-trigger Causing No-item Detection

Knowledge file: `docs/m123/knowledge/load-light-curtain-pretrigger-forward-parcel-no-item.md`

### First Checks

- Confirmed branch: optical curtain pre-triggered before the loading state.
  - In `m123-pt-0044`, screenshot evidence shows `sort_handling ... raw 1, filtered 1` at `2026-04-02T16:27:29+0800` before `SortHandlingFSM idle -> Loading`.
  - The same screenshot shows `raw 0, filtered 0` during the load window and `SortHandlingFSM::Loading running -> fault` at `16:27:33`.
  - The UI event reports `装货时没有检测到商品` for M004L at `16:27:33`.
- Package-position branch: parcel sits too far forward on the lift/loading module.
  - Source text and monitoring screenshot show the parcel positioned forward at `16:27:29`.
  - A forward parcel can block the robot/load optical curtain before the load command starts.
- Software timing branch: load success logic waits only for an edge after load start.
  - If the optical curtain is already triggered, the expected rising edge never appears inside the load-state window.
  - The logic then sees sensors low / no valid load event and reports no item.
- Fix branch:
  - enable feeder/lift centering so the parcel is not too far forward before loading;
  - allow the load flow to succeed when the optical curtain is already triggered before load start and the occupied state is otherwise valid.

### Evidence

- UI event screenshot or logs with robot ID, time, barcode/task, and `装货时没有检测到商品`.
- Robot/load optical-curtain logs around load start:
  - state before loading;
  - `raw` / `filtered` values;
  - `SortHandlingFSM` transition into `Loading`;
  - load fault line and sensor values.
- Video or image showing package position on the lift module before robot load action.
- Feeder/lift centering configuration and whether centering was enabled at the time.
- Post-fix test with centering enabled and pre-trigger-compatible load logic.

### Exclusions

- Do not replace the load optical curtain solely from `装货时没有检测到商品` if pre-trigger timing is visible.
- Do not treat abnormal-outlet delivery as the first root cause; inspect why load success was not detected.
- Do not classify this as stale target/reached-event mismatch unless logs show wrong arrival correlation before loading.
- Do not diagnose station scan failure unless barcode/scan evidence, not load optical-curtain evidence, is the first failing signal.

### Examples

- `m123-pt-0044`: M004L reported `装货时没有检测到商品` at `2026-04-02 16:27:33`. Source and screenshots show the parcel was forward on the lift module, the load optical curtain triggered before loading began, then the load FSM faulted after no valid post-start signal. Source resolution was to enable lift-module centering and handle the pre-triggered curtain case in load logic.

- `m123-pt-0044`: raw robot/NXP logs, station logs, sensor waveform, code diff, and post-fix retest are not local. The durable rule is the pre-trigger/edge-detection diagnostic branch, backed by source text and screenshots.

## MOXA Switch Robot Link Loss

Knowledge file: `docs/m123/knowledge/moxa-switch-robot-link-loss.md`

### First Checks

- Confirmed branch: the failure is strongly correlated with the MOXA path, not the whole M123 network.
  - In `m123-pt-0149`, a newly added MOXA switch preceded robot `J42A67MN` stopping at `2026-06-10 02:13:57` with `END CMD TIMEOUT ERROR`.
  - After swapping `J42A67MN` and `KO2A11MN` positions and moving the cable back to the original TP-LINK switch, the site ran continuously for 48 hours without robot disconnect.
  - On `2026-06-16 11:16`, MOXA `qos` and `bsp` were disabled and the robot cable was moved back to MOXA; the issue reproduced at `2026-06-16 15:30:13`.
- Confirmed branch: compare a robot-path ping with a same-server control endpoint before blaming the server or global LAN.
  - Source analysis deployed a test PC `10.0.64.123` and monitored server `10.0.64.108` to PC `123` plus server `108` to lost robot `103`.
  - Screenshot OCR shows `2026-06-16 22:05:15` onward, `From 10.0.64.108 ... Destination Host Unreachable` for the robot path.
  - The same screenshot shows `64 bytes from 10.0.64.123` around `22:05:00` to `22:05:06`.
  - Another screenshot shows robot-path `Destination Host Unreachable` still present around `2026-06-17 08:30`, while PC `10.0.64.123` replies with `ttl=128`.
- Likely branch: MOXA port, VLAN, loop/guard, QoS/BSP side effect, negotiation, cable/port, or robot-side wormhole link state caused a per-robot/per-port outage.
- Blocked branch: exact root cause is not frame-level confirmed because the local evidence lacks switch config, port counters, MOXA event logs, packet captures, and robot/wormhole logs.

### Evidence

- Raw `/var/log/ping-monitor/*.log` text for `10.0.64.103` and `10.0.64.123` around `2026-06-16 22:05` through `2026-06-17 08:30`.
- MOXA switch model, firmware, running configuration, VLAN/QoS/BSP/loop-protection/STP settings, and per-port counters for the robot port.
- Physical port mapping for robot `J42A67MN`, robot/endpoint `103`, labels `M13` / `M15`, original TP-LINK port, and the test PC.
- Robot `103` / wormhole logs around first unreachable time, including link up/down, IP address, DHCP/static config, ARP table, and reset history.
- Ping/ARP/traceroute from both directions: server to robot, robot to server, server to PC, PC to server, and if possible PC to robot on the same switch segment.

### Exclusions

- Do not call this a server `108` outage if `108 -> 10.0.64.123` remains stable while `108 -> 10.0.64.103` is unreachable.
- Do not call this a whole-site network outage if only the robot path fails and the test PC path is normal.
- Do not treat disabling MOXA `qos` and `bsp` as a fix when the issue reproduces after disabling them.
- Do not close as generic robot fault until the same robot/port/cable comparison across MOXA and TP-LINK is recorded.
- Do not infer MOXA root cause from topology correlation alone; require switch config/logs/counters or packet evidence for final root cause.

### Examples

- `m123-pt-0149`: M123 added a MOXA switch. Robot `J42A67MN` stopped at `2026-06-10 02:13:57` with `END CMD TIMEOUT ERROR`, ping failed, and wormhole disconnected. After moving the network cable back to the original TP-LINK switch, 48 hours of weekend running had no robot disconnect. Moving back to MOXA after disabling `qos` and `bsp` reproduced the issue; long ping from `10.0.64.108` to robot `103` became `Destination Host Unreachable` from about `2026-06-16 22:05` through `2026-06-17 08:30`, while `10.0.64.123` test PC stayed reachable.

- `m123-pt-0149`: exact MOXA-side mechanism remains unresolved because only screenshots of ping output are local; raw logs, switch configuration, per-port counters, and robot/wormhole logs are missing.

## MQTT Broker Inflight Robot Discovery

Knowledge file: `docs/m123/knowledge/mqtt-broker-inflight-robot-discovery.md`

### First Checks

- Confirmed branch: separate IP reachability from application discovery.
  - In `m123-pt-0136`, source text says two robots cannot be found by the M123 mini-pro system, while all wormhole IP addresses can be entered/viewed in `DHCCP_SERVER`.
  - This excludes a simple "all robot network unreachable" explanation and moves the next checks to MQTT broker registration, retained/session state, and central-control discovery flow.
- Confirmed branch: the source resolution is broker-side flow control.
  - Source text states: `将调整mosquitoo max_inflight_messages 为300 重启mqtt的broker后恢复`.
  - Preserve the source typo `mosquitoo`, but treat the component as `mosquitto` / MQTT broker unless local config proves another broker.
- Confirmed branch: UI alarm list aligns with startup/reset symptoms, not with per-robot ping failure.
  - Local screenshot shows repeated entries from `2026-05-11 16:57:51` to `18:52:14`.
  - The visible abnormal text is `解除急停后启动，该问题发生。请检查机器人电源状态`; multiple handling rows show `RESET SYSTEM`.
- Likely branch: the default or previous MQTT `max_inflight_messages` setting constrained unacknowledged QoS messages during multi-robot registration/startup, causing robot discovery or state propagation failure.
- Blocked branch: exact broker mechanism is not frame-level confirmed because local evidence lacks broker config, broker logs, MQTT client IDs/topics, and before/after message metrics.

### Evidence

- Mosquitto configuration before/after changing `max_inflight_messages` to `300`.
- Broker restart log, service name, version, and timestamp matching recovery.
- MQTT broker logs around robot add/startup: client connect/disconnect, inflight queue, dropped messages, retained/session state, subscriptions, and QoS.
- Central-control discovery logs for the two missing robots: robot IDs, MAC/IP, client ID, topics, and state transition.
- DHCP/wormhole evidence proving the missing robots' IPs were reachable before broker restart.
- Before/after screenshot or API output showing the two robots reappeared after broker change.

### Exclusions

- Do not diagnose robot IP/network unreachable solely from "中控搜索不到机器人" if DHCP/wormhole IP access works.
- Do not treat repeated `RESET SYSTEM` as the root cause; it is an operational recovery action or alarm handling symptom unless logs prove reboot causality.
- Do not route to station dispatch/load-stall knowledge from `M123` alone; require station, parcel, `oppositeShuttle`, or dispatch-loop evidence.
- Do not claim `max_inflight_messages=300` as universally correct; record robot count, QoS, broker version, and message rate before turning it into a default.
- Do not close the case without broker logs or before/after discovery proof when the issue recurs.

### Examples

- `m123-pt-0136`: M123 mini-pro system could not find two robots; `DHCCP_SERVER` showed wormhole IPs were enterable. After adjusting `mosquitoo` / mosquitto `max_inflight_messages` to `300` and restarting the MQTT broker, the source says the system recovered. The local screenshot shows repeated startup/reset alarms on `2026-05-11`, including `解除急停后启动，该问题发生。请检查机器人电源状态` and `RESET SYSTEM`.

- `m123-pt-0136`: remains evidence-limited because local assets do not include MQTT config/logs, central-control discovery logs, missing robot IDs, or before/after robot list.

## M123 No-scan Same-layer Task Misses Other-site Shuttle Trigger

Knowledge file: `docs/m123/knowledge/no-scan-same-layer-task-other-site-trigger-missing.md`

### First Checks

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

### Evidence

- Scheduler/RCS logs around `2026-03-18T11:11:53.501000+0800`, including station 1 task creation, track name, sample wall ID, `M001R`, and `B3`.
- Conveyor/package-state logs proving when the parcel reached the final segment.
- Station/shuttle state table showing whether a shuttle was present at the current station when the parcel reached the final segment.
- Source or runtime logs around `tryToLetOtherSiteShuttleLeave`, including whether it was skipped, called, or called with the wrong station/track parameters.
- Code diff and post-fix retest showing that same-layer task detection after robot-arrival causes a shuttle to go pick the parcel.

### Exclusions

- Do not diagnose robot offline or startup failure if the UI shows the relevant M123 shuttles green/running and no robot-specific reboot/offline evidence exists.
- Do not merge this with `target_reached_ack_timeout_global_reached_no_pickup` unless logs show repeated `target_reached_event` resend or `ack timeout`; this case's source points to a missing other-site trigger branch.
- Do not merge this with load-sensor `LOAD_NO_ITEM_DETECTED` branches unless the shuttle actually reached the load point and failed the loading sensor check.
- Do not blame scanner/RFID solely from no-scan mode; the symptom is no-pickup deadlock after a station task is set.
- Do not close from UI screenshots alone; logs or code/retest proof should confirm the trigger condition and same-layer task detection behavior.

### Examples

- `m123-pt-0012`: M123 Mini Pro no-scan delivery deadlocked. Station 1 set a task at `2026-03-18T11:11:53.501000+0800` for `M001R` to pick toward `B3`, but `M001R` did not go. Source analysis says the old trigger only called `tryToLetOtherSiteShuttleLeave` when the package shuttle had `ARRIVED_SITE` at another station. When the parcel reached the last segment while the current station had no robot, that trigger was missed. The fix added same-layer task detection after robot arrival at the station.

- `m123-pt-0012`: local evidence lacks raw scheduler/RCS logs, conveyor package-state logs, station/shuttle DB snapshots, exact code diff, and post-fix retest logs. The source-visible analysis and images support the diagnostic branch, but exact runtime call/skip proof remains a gap.

## Recover Command ACK Success But Physical Recovery Fails

Knowledge file: `docs/m123/knowledge/recover-cmd-ack-success-no-physical-recovery.md`

### First Checks

1. Preserve the original fault before recovery.
   - UI event page shows repeated `机器人装货失败` for `M003R` at `2026-05-11 11:50:15`.
   - The report page also shows `装货时没有检测到商品` before the higher-level unknown error.
2. Confirm the recover command lifecycle.
   - Source log screenshot shows `recover_cmd payload` with `seq:363939` and `errorCodes:["LOAD_NO_ITEM_DETECTED"]`.
   - Later lines show `reply_seq:363939`, `END_COMMAND_EVENT`, `ack`, and `success/result true`.
3. Do not equate command ACK with physical recovery.
   - The same screenshot still shows `handleZigbeeErrors`, `M003R shuttle errorReturn: LOAD_NO_ITEM_DETECTED`, and `M003R check load fail`.
   - The UI later escalates to `系统检测到未知异常`.
4. Reconstruct the business state after ACK.
   - Check whether the original item/load condition was cleared, whether the robot/load FSM left the fault state, and whether queue/task state changed coherently.
   - In the screenshot, `current queue task info` and wall/grid state changes remain visible after the recover ACK window.
5. Decide the next diagnostic branch.
   - If physical item/load evidence still exists, branch to load sensor, light-curtain, or lift-feed investigation.
   - If command ACK is accepted but central-control state remains stale, branch to scheduler/central-control error-state cleanup.
   - If robot-side recovery reports success while robot FSM remains in fault, inspect robot-side recover semantics and event mapping.

### Evidence

- UI event screenshots before and after recover, including timestamps and robot ID.
- Full central-control/zigbee logs around the same `recover_cmd` sequence:
  - `recover_cmd payload`;
  - `seq` / `reply_seq`;
  - `END_COMMAND_EVENT`;
  - ACK timeout/clear lines;
  - `LOAD_NO_ITEM_DETECTED`;
  - `check load fail`;
  - queue/task state after recover.
- Robot-side recovery logs proving whether the robot cleared its load fault state.
- Physical image/video showing whether the package was present, missing, stuck, or already transferred.
- Code path for mapping robot recover ACK to UI recovery success and central-control error cleanup.

### Exclusions

- Do not classify as pure robot communication failure when `reply_seq` and success/ACK evidence exists.
- Do not classify as pure UI false popup without checking the recover command log and downstream event state.
- Do not replace load sensors solely from recovery failure; first determine whether the no-item condition was physical, pre-triggered, or a state-cleanup issue.
- Do not merge with `load_end_ack_gate_lift_not_feed` unless the package-still-on-lift and `load_cmd` feed-permission evidence exists.

### Examples

- `m123-pt-0130`: UI recovery reported success after `2026-05-11 11:50:15`, but equipment did not recover and later reported `系统检测到未知异常`. UI screenshots show repeated `机器人装货失败` and `装货时没有检测到商品`. Log screenshot shows `recover_cmd seq:363939` for `LOAD_NO_ITEM_DETECTED`, followed by `reply_seq:363939`, `END_COMMAND_EVENT`, ACK/success result, while load-failure lines persisted.

- `m123-pt-0130`: raw full logs, robot-side recovery logs, physical package state, central-control code path, and final fix are not local. The durable lesson is not to treat recover ACK success as physical/business recovery proof.

## M123 Self-test Order No Available Grid From Runtime Cache Mismatch

Knowledge file: `docs/m123/knowledge/selftest-no-available-grid-cache-mismatch.md`

### First Checks

1. Confirm the terminal error is no available grid.
   - `m123-pt-0015` UI shows `任务失败，格口不可用` and `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` at `2026-03-19 09:56:53`.
2. Capture the generated test-order query.
   - At `09:56:53.049`, the app logs `{"trackName":"HT1","sampleWallId":{"$in":["A0","B0","A1","B1"]}}`.
3. Split persistent DB from runtime cache.
   - Code screenshots show `randomCreateTestOrder` queries DB grids, then filters into `gridsInCache` through runtime cache / box binding.
   - Empty `gridsInCache` returns `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`.
4. Exclude the DB-empty branch.
   - The DB screenshot uses the same `HT1` / `A0,B0,A1,B1` query with `status:'already'`, `ban:false`, `type:'normal'` and returns five B-side grids.
5. Inspect runtime cache, WCS enable, and box binding.
   - Source analysis says the cache-empty branch can happen when WCS is not enabled or boxes are not bound.
   - Check `/api//box/usable/change`, `syncBoxesBindingRelation`, `gridBindingBoxMap count`, and WCS registration logs.

### Evidence

- Runtime grid-cache dump or added log around `gridsInCache.length` for the failed query.
- DB query result for the same `trackName`, `sampleWallId`, `status`, `ban`, and `type` values.
- WCS enable state and box-binding sync logs around the failure second.
- `/api//box/usable/change` requests immediately before the failure.
- Code diff or final fix commit for added logging or cache/sync behavior.
- Post-fix retest showing the same generated query creates a test order successfully.

### Exclusions

- Exclude persistent DB absence by running the exact query against grid records.
- Exclude physical grid-wall shortage when the DB query returns matching normal grids.
- Exclude scanner hardware unless independent scanner trigger/barcode logs explain the terminal no-grid error.
- Exclude generic WCS restart/sync failure unless logs show WCS unavailable or binding sync missing around the incident window.

### Examples

- `m123-pt-0015`: M123 Mini Pro self-test flow selected shuttle `M002L` and generated a test-order query for `HT1` / `A0,B0,A1,B1`; the app returned `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`. The DB screenshot shows matching B-side grids exist, so the reusable diagnostic branch is runtime cache / box binding / WCS sync mismatch rather than persistent grid absence.

- `m123-pt-0015`: the exact in-memory `gridsInCache` content at `09:56:53`, the final fix, and post-fix retest are not local.

## Server Status Bit Power-cycle Conveyor Reinit

Knowledge file: `docs/m123/knowledge/server-status-bit-power-cycle-conveyor-reinit.md`

### First Checks

1. Reconstruct the power-cycle timeline before treating the feeder as a standalone motor failure.
   - In `m123-pt-0141`, source text records door-lock drive-power cut at `13:04:19`, successful restart at `13:21:10`, both feeders not homing, station 2 motor error recoverable, and station 1 CAN heartbeat loss not recoverable until `9352` restart.
   - Local log `assets/m123-pt-0141/retry-source-EcmKbfXCyoJe3dxThICcP1pHnUe.log` first shows node 7 heartbeat timeout at `13:04:23.769`, followed by nodes 4/3/2/1 and 110 timeout lines in the inspected power-cut window, then six `PDO disable failed` events and `sys shutdown enter disable state` at `13:05:07`.
2. Check whether central control sent the server power-state transition.
   - Protocol screenshot `retry-image-004-VnDnbZ6KcomnEfxuExacwpbwnvh.png` defines `server status bit1` as power state: `0: 紧急停止`, `1: 良好`.
   - Inspect the original protocol image when generated image descriptions conflict. For this case the original pixels clearly show `0: 紧急停止`, `1: 良好`; a source-generated alt description reverses them and is not evidence.
   - Packet screenshot `retry-image-003-VrhDbGQVao5jV5xtIOvcsAmAnjd.png` shows sent messages `01 02 62 ...` and `01 01 62 ...` at 13:08:59-13:09:00. By the documented byte order, byte 3 is server status; `0x62` has bit1 set, so both messages still report power `良好` after the 13:04 cut.
   - This directly supports one stale-high sample. Request raw packet history before calling every transition frame-confirmed.
   - Source analysis says the missing bit1=0 transition prevented feeder-side peripheral reinitialization.
3. Separate expected power-cut CAN fallout from the recovery blocker.
   - Heartbeat timeouts during the power-loss window can be a consequence of drive-power cut.
   - A persistent unrecoverable `供包机CAN节点心跳丢失` after restart points to stale recovery state or missing reinitialization, not necessarily a broken CAN device.
4. Compare recoverable motor error versus non-recoverable heartbeat loss.
   - UI screenshot `retry-image-002-YQspbLHPGoR17bxqQ84cydaCn2b.jpg` shows `2026-06-05 13:21:10` errors: `供包机电机错误` and `供包机CAN节点心跳丢失`.
   - Source text says station 2 recovered after motor-error recovery, while station 1 heartbeat loss could not recover until `9352` restart.
5. Validate recovery by service restart and subsequent homing.
   - Local log shows `sys running enter enable state` at `2026-06-05T13:21:11`, `homing complete, target reached`, `position origin reached`, then one `SDO response error` / `can_bus_SDO_write()` at `13:21:12`.
   - Screenshot `retry-image-001-JwwVbtBiboOPyjxunsxciEDunLc.jpg` shows the upper system at `13:21:10` entering running, detecting `M123-SITE-1-CONVEYOR: receive-conveyor-error: CONVEYOR_EVENT_0X0F`, `DOOR-B open`, and clearing site package caches.
   - The local feeder log contains no standalone `9352` process/restart record; preserve that link as source-reported operational sequence rather than exact process proof.

### Evidence

- Raw central-control packet/log history proving every `server status bit1` transition before, during, and after the power cut; current screenshot proves a stale-high sample at 13:08:59.
- Exact command/process identity for `9352` and its restart log.
- CAN heartbeat or candump trace showing whether nodes resumed after `9352` restart.
- Confirmation that station 1 and station 2 run the same feeder firmware/config before comparing recovery behavior.
- Target object/index and impact of the immediate post-homing SDO write failure.
- Current-source revision `223` contains exactly four images and one log attachment; all five are acquired. The old queue `asset_count=7` was an intake overcount, not an evidence gap.

### Exclusions

- Do not diagnose a damaged motor or CAN board only from heartbeat loss during the power-cut window.
- Do not treat station 2's recoverable motor error as identical to station 1's unrecoverable heartbeat loss; compare post-recovery behavior.
- Do not claim bit1 root cause as frame-level confirmed unless raw status-write logs or protocol frames are available.
- Do not ignore the screenshot evidence: documented byte order plus `0x62` directly supports bit1=1 at the sampled post-cut time, even though raw history is absent.
- Do not use generated image alt text when it contradicts readable protocol pixels; record the conflict and use the original image as the source of truth.
- Do not equate `position origin reached` with fully clean recovery while the immediate SDO write failure remains unexplained.
- Do not route this to C134/Mantis power knowledge from the word `重启`; this is an OmniSort M123 feeder/conveyor power-state reinit case.

### Examples

- `m123-pt-0141`: source timeline and screenshots show door-lock drive-power interruption, restart at `13:21:10`, feeder motor error plus CAN heartbeat loss, and source-reported recovery after `9352` restart. Local log confirms first heartbeat timeout at 13:04:23.769, repeated nodes 7/4/3/2/1 timeouts, 13:05:07 shutdown-disable, 13:21:11 re-enable, 13:21:12 homing/origin, and an immediate SDO write failure. Protocol screenshots decode sent server-status byte `0x62` with bit1=1 at 13:08:59 after the cut.

- `m123-pt-0141`: raw bit-transition history and `9352` restart logs are missing. The stale-high sample is screenshot-confirmed, but the complete transition sequence, exact service identity, and post-restart CAN health are unresolved.

## M123 Shutdown Stuck From Same-position Destination Message-id Collision

Knowledge file: `docs/m123/knowledge/shutdown-same-position-destination-message-id-collision.md`

### First Checks

1. Confirm shutdown state.
   - In `m123-pt-0025`, the local screenshot timestamp is `2026-04-14 09:20:46`.
   - The right-side shutdown card and bottom status both show `正在关机`.
   - Source says shutdown was clicked at about `09:00`, so the UI had remained in shutdown for roughly twenty minutes.
2. Inspect pre-shutdown alarms.
   - Source says there were no errors before shutdown.
   - Do not start from hardware/power/scanner branches unless logs at the same timestamp add those alarms.
3. Reconstruct central-control destination commands.
   - Source analysis says central control sent the scheduler the same physical position as destinations with different meanings.
   - This is a semantic-correlation problem: one coordinate/location can represent different stages in the shutdown or shuttle flow.
4. Reconstruct scheduler reached responses.
   - Source analysis says the scheduler immediately returned reached and used the same message id / timestamp.
   - Verify whether the response was associated with the wrong semantic destination or treated as a duplicate of an earlier step.
5. Inspect central-control abnormal-flow handling.
   - Source analysis says central control did not handle the same-id reached response correctly.
   - The result was shutdown-flow interruption rather than a visible robot/station alarm.

### Evidence

- Central-control logs around the shutdown click time, especially destination-send, shutdown-state transition, and response-handling lines.
- Scheduler/RCS logs showing destination payloads, semantic fields, physical position, reached response, and message id / timestamp.
- Request/response payloads or TCP traces if log lines do not include correlation ids.
- Task/state DB snapshot showing pending shutdown stage, current destination, and whether a prior destination remained active.
- Code diff for the abnormal-flow fix: id generation, semantic keying, duplicate reached handling, or shutdown rollback.
- Post-fix retest showing shutdown succeeds after the same shuttle-mode precondition.

### Exclusions

- Do not classify this as scanner/RFID from the `未扫条码` UI or archive metadata unless scanner trigger/log evidence lines up with shutdown failure.
- Do not replace power or shutdown hardware unless power-control logs show shutdown command delivery failure.
- Do not route to target-reached ACK timeout unless logs show repeated `ack timeout` or repeated sends of one `target_reached_event`.
- Do not route to locked-robot shutdown unless the UI/logs show a locked robot, manual lock, or explicit shutdown barrier.
- Do not call the message-id mechanism confirmed without raw central-control/scheduler payload or log evidence.

### Examples

- `m123-pt-0025`: M123 ran shuttle mode overnight. At about `2026-04-14 09:00`, shutdown was clicked; by `09:20:46`, the UI still showed `正在关机`. Source analysis says central control sent same-position destinations with different meanings, scheduler immediately returned reached using the same message id / timestamp, and central control did not handle that abnormal flow, interrupting shutdown. Source resolution says the abnormal flow was fixed.

- `m123-pt-0025`: raw central-control logs, scheduler logs, payloads, code diff, and post-fix retest are not local. The durable lesson is the destination semantics / message-correlation branch, with the exact implementation fix still evidence-limited.

## Shuttle Load Stall And Dispatch Loop

Knowledge file: `docs/m123/knowledge/shuttle-load-stall-dispatch-loop.md`

### First Checks

- Confirmed branch: station/dispatch state must be reconstructed before blaming the robot.
  - In `m123-pt-0142`, visible image shows `11MN` with parcel at the station and `17MN` adjacent.
  - UI screenshot shows `K02A11MN` highlighted and multiple station cells in stalled states.
  - Downloaded logs contain repeated `send go to target command。target trackName：HT0，target offset: 3.023` lines and repeated references to `K02A11MN` as the opposite shuttle.
- Likely branch: service-side dispatch loop or stale opposite-site occupancy.
  - Logs around `2026-06-12T09:18:47+0800` show `K02A17MN` lifecycle from load to leave, while `oppositeShuttle: K02A11MN` stays in status `133`.
  - Repeated commands alone are not proof of robot motion failure; first inspect dispatch reservation, opposite-site state, and site parcel ownership.
- Possible branch: scanner/network side effect blocks site state cleanup.
  - The same log stream repeatedly reports `M123-SITE-1 rollerScan: Error: connect EHOSTUNREACH 10.0.64.171:9004`.
- Blocked branch: source/log time mismatch.
  - Case text says the event was around `16:30:35`, while the downloaded gzip log excerpt is around `09:18`. Treat the log as evidence for a similar failure window until the exact matching log is confirmed.

### Evidence

- Exact matching log window for the reported `16:30:35` symptom.
- Robot IDs for the physical stalled parcel: `K02A11MN` versus `K02A17MN`.
- Station state for both sides: `M123-SITE-1`, `M123-SITE-2`, `dispatchShuttleInfo`, `oppositeShuttle`, `parcelUuid`, and current floor.
- Scanner / rollerScan reachability and whether scan failure blocks mission creation or site cleanup.

### Exclusions

- Do not call it a motor or drive fault if logs show successful `set target` / `leave site` for the robot under inspection.
- Do not treat repeated `send go to target` as root cause; classify it as a symptom until reservation and site state explain why commands repeat.
- Do not merge `11MN` and `17MN` evidence: physical image, UI state, and logs may refer to different robots in the same station pair.

### Examples

- None. `m123-pt-0142` remains `needs-assets` because the exact reported time window is not yet aligned with the downloaded log.

- `m123-pt-0142`: 11MN physically carried a parcel and did not leave the station; available logs show repeated dispatch commands and scanner reachability errors, but exact root cause is not confirmed.

## M123 Shuttle Test Mode Partial Auto-run With Single-origin Empty-loop Skip

Knowledge file: `docs/m123/knowledge/shuttle-test-mode-partial-auto-run-single-origin-error.md`

### First Checks

1. Exclude robot offline, low voltage, and startup health failure first.
   - In `m123-pt-0151`, `2026-06-08T17:53:28.566` logs all seven shuttles online and `STATE_IDLE`; `offlineShuttles` is empty.
   - All seven shuttles enter `handleHomingStart` from `2026-06-08T17:53:28.619` to `17:53:28.623`.
2. Confirm homing and test-mode transition before diagnosing dispatch.
   - HT2 has `K02A11MN` and `J42A60MN`.
   - HT0 has `K02A17MN` and `J42A67MN`.
   - HT1 has `K02A19MN` and `J42A59MN`.
   - HT3 has `J42A58MN`.
   - System reaches `running` at `2026-06-08T17:53:34`.
3. Check whether mission generation is concentrated on a subset of shuttles/tracks.
   - From `17:53:34` to `18:49:34`, continuous `auto create mission` appears for `K02A11MN` 491 times and `J42A58MN` 487 times.
   - `J42A67MN` gets only 1 generated mission; `K02A17MN`, `K02A19MN`, `J42A60MN`, and `J42A59MN` do not enter continuous mission generation.
4. Inspect site/conveyor error state at first load-point arrival.
   - `M123-SITE-2-CONVEYOR` and `M123-SITE-1-CONVEYOR` set/receive `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` at `17:53:34`.
   - Non-continuous shuttles hit `dispatchingShuttleOnShuttleArrive, site has errors: ["FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS"], try empty loop`.
   - The next line is `has single origin point, skip send empty loop`, followed by `shuttle errorReturn: , data: {}`.
5. Treat the UI "robot list normal, no startup alarm" as compatible with a dispatch/test-order branch.
   - Health and homing can be successful while station error recovery/test-mode empty-loop logic prevents some shuttles from receiving new missions.

### Evidence

- Raw RCS/scheduler logs around the exact startup and first load-point arrivals.
- Per-shuttle mission-generation counts over the test window.
- Station/conveyor error lifecycle for `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS`, including whether the error is expected after force clear and when it should be destroyed.
- Configuration/source code for shuttle test-mode random order generation, `single origin point` empty-loop handling, and site error gating.
- Post-fix or workaround retest proving all expected shuttles/tracks enter continuous automatic missions.

### Exclusions

- Do not diagnose robot offline or power failure if health check shows all seven shuttles online, `STATE_IDLE`, and `offlineShuttles: []`.
- Do not diagnose homing failure if all track pairs trigger same-floor homing success before `running`.
- Do not diagnose generic network disconnect without `END CMD TIMEOUT`, ping loss, wormhole disconnect, or command timeout evidence.
- Do not merge with forced-discharge helper dispatch: this case is test-mode automatic mission generation after startup, not feeder abnormal forced discharge.
- Do not close from screenshot alone; require log counts proving which shuttles received missions and which hit the empty-loop skip.

### Examples

- `m123-pt-0151`: At `2026-06-08T17:52:18.917`, M123 was started in shuttle test mode after `reset-system-force`. At `17:53:28.566`, all seven shuttles were online and idle; all entered homing. From `17:53:34` to `18:49:34`, `K02A11MN` and `J42A58MN` dominated continuous auto mission generation, while `K02A17MN`, `K02A19MN`, `J42A60MN`, `J42A59MN`, and later `J42A67MN` hit `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` plus `has single origin point, skip send empty loop`.

- `m123-pt-0151`: local evidence lacks final fix, source/code/config diff, station error lifecycle design intent, and post-fix retest. The screenshot timestamp is `2026-06-09 08:45:28`, while the attached log evidence covers the reported `2026-06-08 17:52` startup.

## Target Reached Ack Timeout Causing Global Reached No-pickup

Knowledge file: `docs/m123/knowledge/target-reached-ack-timeout-global-reached-no-pickup.md`

### First Checks

- Confirmed branch: robot command lifecycle is stuck after target reach.
  - In `m123-pt-0030`, `M003L` reached `HT2 @ 3.023` at `2026-04-01T17:02:23.762751+0800`.
  - `M003L` generated `target_reached_event` id `1775034146716` at `17:02:26.719685`.
  - `all.log` then repeatedly reported `M003L ack timeout, dispatch event id is: 1775034146716`.
  - `instructor_server_tcp.log` kept sending the same `target_reached_event` for `M003L`, `HT2`, `3.023` through at least `17:40`.
  - `M003L.log` around the reported no-pickup window logged `[IGNORE] update_next_distance: global reached`.
- Likely mechanism: event-ack loss or ack-state mismatch leaves the robot/dispatcher in a reached-but-not-cleared state.
  - The robot is not necessarily unable to move mechanically.
  - The scheduler may not advance the pickup/load mission because the previous target-reached lifecycle is still unresolved.
- Parallel station branch: station has parcel evidence but does not by itself explain robot no-pickup.
  - Station 132 `sort_conveyor.log` showed packages becoming `ready to aboard shuttle` around `17:29:28` and `17:29:32`.
  - Station 131 also showed package tracking and `ready to aboard shuttle` around the same window.
  - `scan_trigger_on/off() failed` appears in station logs, but in this case it is not connected to the stuck `M003L` ack lifecycle.
- Recovery branch: if FSM/service restart clears the state, confirm that new target commands are accepted afterward.
  - In `m123-pt-0030`, `M003L.log` shows FSM re-entry at `17:41:30`, but local evidence does not identify the exact recovery action.

### Evidence

- Dispatch `all.log` around the first unacknowledged event.
- Robot-specific log around reach, `target_reached_event`, `handle_dispatch_event_ack confirmed`, and later target commands.
- TCP/instructor log proving repeated send or missing ack for the same event id.
- Station `sort_conveyor.log` around the reported parcel-ready time to separate station readiness from robot lifecycle.
- Scheduler task/state DB snapshot showing whether the parcel mission was waiting on the robot, station, or previous command cleanup.
- Network/TCP capture or service logs if the question is transport loss versus app-state bug.
- Recovery evidence: service restart, FSM reset, ack cleanup, command retransmission fix, or post-recovery target acceptance.

### Exclusions

- Do not replace motors, drives, DM cameras, or CAN nodes unless the same timestamp has motion/CAN/DM errors.
- Do not blame station scan/light-curtain failures solely because `scan_trigger_on/off() failed` appears; prove the scanner failure blocked mission creation or station release.
- Do not merge this with "robot loaded a parcel but does not leave station" unless logs show the robot actually picked up the parcel.
- Do not treat repeated station package readiness as proof that dispatch generated a valid new robot command.
- Do not close the case without finding where the unacknowledged event was created, whether it was confirmed, and what cleared it.

### Examples

- `m123-pt-0030`: M003L did not come to receive a station-2 parcel around `2026-04-01 17:30:35`. Logs show it had reached `HT2 @ 3.023`, generated `target_reached_event` id `1775034146716`, then the dispatcher repeatedly resent that same event and logged ack timeouts. Robot-side logs around the symptom window show `update_next_distance: global reached`, while station logs show packages were still being tracked and becoming ready to board shuttle.

- `m123-pt-0030`: local evidence does not prove whether the missing ack was due to transport loss, receiver logic, scheduler state, or a process restart. No code fix or packet capture is local.

## M123 Wormhole Reboot Homing Before Moving Timeout

Knowledge file: `docs/m123/knowledge/wormhole-reboot-homing-before-moving-timeout.md`

### First Checks

1. Start from the timeout symptom.
   - In `m123-pt-0102`, the source title reports M123 Mini drag-chain shuttle
     test-mode `END CMD TIMEOUT ERROR`.
   - The raw robot log does not contain the literal timeout string, so the
     timeout is source/UI symptom evidence, not local log text.
2. Check robot uptime continuity before diagnosing scheduler timeout.
   - Local log drops from `2026-05-03T01:58:21Z` uptime `247597` to
     `2026-05-03T02:00:29Z` uptime `25`.
   - The same post-drop window prints `*** Booting Zephyr OS build v4.0.0 ***`.
3. Inspect post-boot bring-up evidence.
   - Boot context includes `PHY 0 is down`, `eth_nxp_enet_mac: Link is down`,
     LittleFS mount, `fatfs: SDMMC disk access init ERROR!`,
     `cfg: Failed to read custom TLV or invalid magic`, CANopen initialization,
     and MQTT interface-not-ready messages before link readiness.
4. Check motion commands after reboot.
   - At uptime `88`, the controller accepts `cmd_pos 1660000mm`, transitions
     through `MovementProgress::Check -> MovementProgress::Move`, then warns
     `Please execute homing before moving`.
   - Similar warnings repeat at uptime `155`, `224`, and much later at
     `93551`.
5. Separate root cause from operational branch.
   - Confirmed operational branch: reboot cleared homing state and move
     commands were still attempted.
   - Unknown reboot trigger: no reset reason, watchdog, power, kernel, dmesg,
     or central-control dispatch log is local.

### Evidence

- OpenWrt system/kernel logs and raw uptime capture with timestamp.
- NXP reset reason, watchdog/panic reason, power/voltage history, and dmesg or
  boot reason.
- Central-control/scheduler logs around post-reboot move commands showing why
  move dispatch was allowed before homing was restored.
- Post-fix retest proving reboot detection forces re-homing or blocks move
  commands until homing is complete.

### Exclusions

- Do not route to MOXA switch robot link loss unless the case has MOXA/TP-LINK
  topology comparison, server-to-robot ping loss, and control endpoint evidence.
- Do not route to test-mode partial auto-run unless the case has
  `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS`, `has single origin point`, or
  per-shuttle mission-generation imbalance.
- Do not route to far-end boot homing status gate unless logs show homing
  success followed by `status: 10, validStatus: 20,200,220`.
- Do not treat `fatfs` or `cfg` boot errors as root cause without evidence that
  configuration/storage failure caused the reboot or blocked homing.

### Examples

- `m123-pt-0102`: M123 Mini drag-chain shuttle test mode reported
  `END CMD TIMEOUT ERROR`. Local logs prove one robot-side uptime reset and
  Zephyr boot at `2026-05-03T02:00:29Z`, followed by move commands that warn
  `Please execute homing before moving`. The reusable branch is reboot-induced
  homing-state loss plus missing post-reboot movement gate, not confirmed MOXA
  link loss or station-error dispatch imbalance.

- `m123-pt-0102`: no final source resolution, reset reason, power/watchdog
  evidence, central-control dispatch log, or post-fix retest is local. The
  case can support the diagnostic branch, but not the exact reboot trigger.
