# Minisort Test Troubleshooting Playbook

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

## Baffle Motor Gear-Ratio Acc/Dec SDO Range Error

Knowledge file: `docs/minisort-test/knowledge/baffle-motor-gear-ratio-accdec-sdo-range.md`

### First Checks

- Highest priority: requested `0x6083/0x6084` values exceed the accepted range because ratio/unit/template conversion is wrong.
- Plausible but unproven: software continues after a failed write and uses stale/default motion-profile values.
- Open: baffle-down command, state-machine gating, target, or lower-limit feedback is missing or late.
- Lower priority: physical obstruction, linkage, sensor, or motor load after valid profile writes are proved.
- Lower priority: generic CAN transport failure; an object-specific SDO abort is node-level protocol exchange, not heartbeat loss or timeout.
- Unsupported from a version table alone: firmware-commit regression.

### Evidence

- Raw SDO request/response bytes or full NXP/CAN log for `0x6083` and `0x6084`, including requested values and object limits.
- Motor-specific unit/scaling formula, `1:18` ratio conversion, and post-write readback before and after the fix.
- Synchronized baffle-down command, controlword/statusword, target, lower-limit input, timeout, current/torque, and video timeline.
- Fix diff/deployment record and controlled repeated throw test with exact count and recurrence result.

### Exclusions

- Do not replace the motor before profile writes, ratio conversion, and readback are checked.
- Do not classify as a confirmed mechanical jam without obstruction or current/torque evidence after valid profile writes.
- Do not classify an object-specific `0x06090031` abort as generic CAN loss.
- Do not blame a firmware commit solely because one robot's commit differs.
- Do not confuse baffle non-descent with conical-object belt-edge drift/jam; that branch requires object-geometry and capture-point evidence.
- Do not present later configuration logs as synchronized failure telemetry.

### Examples

- `minisort-test-pt-0100`: source reports `D004` baffle non-descent around `09:52:43` at roughly 5% probability. The 16.28-second video shows robot translation without a visible downward baffle stroke. A later screenshot shows node `3` rejecting `0x6083/0x6084` with decimal `101253169` / `0x06090031`. Source diagnosis says a `1:18` baffle motor received acceleration/deceleration scaling from a `1:1` throw-motor template. Source reports 50+ parcels without recurrence after changing the configuration. Exact values, readback, synchronized command/state logs, and controlled retest records remain missing.

- `minisort-test-pt-0100`: exact requested/accepted values, successful readback, failure-time command/state trace, and logged long-run retest remain unavailable; the source diagnosis is consistent and likely, not independently reconstructed end to end.

## Conical Screw Belt Edge Baffle Gap Jam

Knowledge file: `docs/minisort-test/knowledge/conical-screw-belt-edge-baffle-gap-jam.md`

### First Checks

- Confirmed branch: the problematic object geometry is head-heavy and directionally unstable.
  - Source text says the screw is `头重脚轻（锥形物品）`.
  - Source text says it easily rotates in place while the robot is running.
  - Photo `001-image-1266516026a2.jpg` shows a long screw on the belt with the head on one end and a narrow threaded shaft.
- Confirmed branch: the failure position is the belt edge / baffle-side boundary.
  - Source text says the object easily slides out to the belt edge during throw-off and gets stuck on the baffle motor.
  - Photo `002-image-2ac66d64435b.jpg` shows the screw head at the right-side belt edge near the metal baffle/guard gap.
- Evidence-backed branch: this is a physical handling and media-inspection pattern, not a CANopen parameter failure.
  - No source text mentions `CO_SDOClientDownload`, `6083`, `6084`, motor ratio, or baffle non-descent.
  - The failure is object pose/geometry entering a mechanical boundary during throw-off.
- Blocked branch: full motion sequence and final remediation.
  - The local video is available, but without `ffmpeg/ffprobe` only a QuickLook representative frame was extracted.
  - The representative frame shows the MiniSort baffle/throwing scene, but not the exact jam instant.
  - Source `Analysis`, `Resolution`, and `Actions Taken` are empty or `unknown`.

### Evidence

- Full frame sequence from before rotation, edge drift, throw-off, and jam.
- Belt width, side-guide/baffle gap size, baffle motor protrusion, and object dimensions/weight distribution.
- Test matrix for cylindrical, boxed, spherical, long, head-heavy, and conical items.
- Before/after evidence for any guide rail, side guard, baffle cover, belt speed, throw timing, or item-orientation fix.
- Whether the failure repeats only for screws/conical objects or for all small long objects.

### Exclusions

- Do not route this to `baffle_motor_gear_ratio_accdec_sdo_range` unless logs show SDO aborts on `6083`/`6084` or the baffle does not descend.
- Do not diagnose scheduler or WRS quantity logic; the symptom is physical object trajectory/jam.
- Do not blame generic belt speed without visual proof of lateral drift, rotation, or a gap capture point.
- Do not claim a fix without a post-fix run using the same screw/conical item class.

### Examples

- `minisort-test-pt-0103`: during Mini drag-chain baffle robot receive/throw testing with screws, the screw was head-heavy and rotated in place while the robot ran. During throw-off it slid toward the belt edge and got stuck near the baffle motor, causing throw failure. Photos show the screw geometry and the screw head positioned at the belt edge near the metal baffle/guard gap.

- `minisort-test-pt-0103`: full video frame sequence, exact jam timestamp, gap dimensions, item dimensions, fix choice, and post-fix retest are not local.

## Conveyor External Error Replay Force Unload

Knowledge file: `docs/minisort-test/knowledge/conveyor-external-error-replay-force-unload.md`

### First Checks

- Confirmed branch: feeder disconnect/reconnect creates an external error at central control.
  - In `minisort-test-pt-0070`, source analysis says the feeder disconnected at about `11:45`.
  - The screenshot shows `2026-06-03T11:45:55.280000+0800 ERROR: M143-SITE-1-CONVEYOR: disconnect`.
  - The same screenshot shows `M143-SITE-1-CONVEYOR: recover` and `set errorCode by server: CONVEYOR RECONNECTED`.
  - Source analysis calls this external error `外部错误0x06` for `供包机断连`.
- Confirmed branch: reset clears central-control error state but the feeder can replay the old external error after the next startup.
  - Source text says test staff reset the system at `13:15` without clicking the force-unload popup.
  - After reset, central control no longer has the `供包机断连` / `外部错误0x06` error-code record.
  - On startup, the feeder sends the same `外部错误0x06` back to central control.
- Confirmed branch: recovery/force-unload cannot close cleanly when the error code is no longer known by central control.
  - Source analysis says the operator clicked error recovery and force unload started.
  - Because central control had no matching `供包机断连` error code, the force-unload state could not end and the robot continued force-unloading.
- Design branch: the preferred durable fix is embedded-side suppression of old external errors across startup.
  - Source lists three options and states that embedded modification makes the old startup-sent external error stop being pushed after the next boot.
  - This produces normal operation: no force unload, no popup, and if an external error happens during operation, feeder disconnect/reconnect can recover automatically without force unload.

### Evidence

- Raw central-control log around `2026-06-03T11:45:47` to `11:45:55`, including complete `errorCode`, popup, recover, and force-unload lines.
- Feeder/embedded log proving whether `外部错误0x06` was persisted and resent after reboot.
- System reset log around `13:15`, including central-control error-state cleanup.
- UI operation record: whether the force-unload popup was ignored, dismissed, or recovered before reset.
- Post-fix retest for all three candidate solutions, especially embedded suppression of startup replay.

### Exclusions

- Do not route to generic M111 conveyor-recovery race only from `Mini`, `供包机`, `恢复`, and `强排`; this is a MiniSort Test stale external-error replay case.
- Do not diagnose feeder motor or belt hardware if logs show disconnect/recover and error-code replay explains the force-unload state.
- Do not treat the vanished popup as recovery; the source says the popup disappeared after system reset while the stale external error still came back.
- Do not choose central-control auto force-unload as a final fix without checking abnormal-mouth force-unload behavior, because source warns parcels delivered within 5 seconds after startup can be force-unloaded incorrectly.
- Do not choose a default-error-code popup fix as final if product behavior requires no unexplained popup after normal reboot.

### Examples

- `minisort-test-pt-0070`: after feeder parameter changes and feeder reboot, test staff reset the system without clicking the force-unload popup. Later, the feeder replayed `外部错误0x06` for `供包机断连`; central control had already cleared that error-code record, so recovery/force unload could not finish and the robot continued force-unloading. Screenshot evidence shows `M143-SITE-1-CONVEYOR: disconnect`, `recover`, `set errorCode by server: CONVEYOR RECONNECTED`, and dispatch error-return lines around `2026-06-03T11:45:55`.

- `minisort-test-pt-0070`: raw logs, embedded retained-error storage, central-control reset cleanup logs, and post-fix retest artifacts are not local.

## Cross-Site Shuttle Dispatch Info Stale After Force Throw

Knowledge file: `docs/minisort-test/knowledge/cross-site-shuttle-dispatch-info-stale-after-force-throw.md`

### First Checks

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

### Evidence

- Raw logs around `LOAD_NO_ITEM_DETECTED`, force-throw recovery, station `clear mission`, `dispatchShuttleInfo`, and `tryToLetOtherSiteShuttleLeave`.
- Raw logs around `dispatchingShuttleOnShuttleArrive`, `oppositeSiteParcel`, `there is no mission at site`, and `dispatchShuttleToSiteOrStandby` immediately after force-throw completion.
- Raw logs around `unsetDispatchShuttleInfoByTrackName`, `unsetDispatchShuttleInfo`, empty `shuttleUuid`, and `setDispatchShuttleInfo error`.
- Site/shuttle cache or DB snapshots for both stations before and after force-throw recovery.
- Source diff for the dispatch-info cleanup or validation path.
- Retest showing the first post-recovery cross-site request immediately sends the shuttle without waiting for a later dispatch cycle.
- Video only if robot identity and station/track can be correlated with logs.

### Exclusions

- Exclude scanner/barcode root cause when `add-barcode`, `lock-mission`, and destination selection succeeded for the same barcode.
- Exclude physical robot no-motion if later logs show valid `goto load point`, target command, and `arrive_site`; the issue may be delayed dispatch caused by state gating.
- Exclude generic locked-sowing count bugs unless the primary symptom is quantity/accounting mismatch.
- Exclude dirty-grid/standby-offset mismatch unless command offsets or odom prove the robot was sent to the wrong coordinate.
- Do not rely on videos that cannot identify the robot or station; use them only as context.

### Examples

- `minisort-test-pt-0069`: K02A11MN reports `LOAD_NO_ITEM_DETECTED` and force-throw recovery on station 1. K02A11MN is sent to station 2 for a B3 parcel. Station 1 then scans barcode `111115`, locks mission `6895022926312073.8` to `M123-WALL-B-3` / `B3-3` and shuttle K02A11MN, but `tryToLetOtherSiteShuttleLeave` is blocked by stale HT3 `dispatchShuttleInfo` still containing K02A11MN. `setMissionToTargetShuttle` has no target shuttle. K02A11MN later comes back to station 1 only after another station-2 dispatch cycle.
- `minisort-test-pt-0067`: site 1 locks B3 parcel `111115` to K02A11MN, then K02A11MN hits `LOAD_NO_ITEM_DETECTED`. Site 2 locks B0 parcel `123455` to SRW400 2.0.0, but SRW400 gets `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME` / `setMissionToTargetShuttle: no targetShuttle`. After operator runs `TRIGGER_CONVEYOR_LIFT_FORCE_THROW`, K02A11MN changes `81 -> 30`, site 1 clears mission/barcode state, and `dispatchingShuttleOnShuttleArrive` still sees opposite parcel `1778747546760-2`, but K02A11MN logs `there is no mission at site, wait for setting mission`. SRW400 receives mission `9977066343627132.2` only after another site-1 parcel makes K02A11MN leave.
- `minisort-test-pt-0068`: after K02A11MN force-throw recovery, site 1 logs empty-UUID dispatch cleanup while K02A11MN remains in HT3 dispatch info. K02A11MN serves a site-2 B3 parcel, then site 1 has parcel `1778810744289-2` for B3/HT3. `setDispatchShuttleInfo error ... hasShuttleDispatching` fires because K02A11MN is already recorded as dispatching on HT3, and K02A11MN reaches site 1 only at `10:06:12.080`.

- `minisort-test-pt-0069`: no source diff, cache snapshot, or post-fix retest is local. The video does not identify K02A11MN or HT3 state.
- `minisort-test-pt-0067`: no source diff, cache snapshot, or post-fix retest is local. The video metadata and thumbnail only prove station/conveyor context; they do not identify robot names or HT3 state.
- `minisort-test-pt-0068`: no source diff, cache snapshot, or post-fix retest is local. The video thumbnail confirms K02A11MN load-no-item UI context but not station dispatch-cache state.

## Dirty Grid/Shuttle Standby Offset Causing Position Mismatch

Knowledge file: `docs/minisort-test/knowledge/dirty-grid-shuttle-standby-offset-mismatch.md`

### First Checks

1. Start from scheduler command evidence before blaming robot localization.
   - If `setTarget`, `robot_move_command`, `target_reached_event`, and `odom_report_event` agree on the same offset, the robot likely executed the scheduler-commanded coordinate.
   - If command and odom disagree, route to robot-motion/embedded before database cleanup.
2. Compare the commanded standby/load offset with the expected station coordinate.
   - Check station/site, layer, wall, grid/display name, track, and offset together.
   - A valid-looking offset can still belong to a stale grid row from another system.
3. Inspect database grid records for dirty or stale `systemId`.
   - A stale row such as `systemId=M111` can make MiniSort/M123 logic use an offset like `3.117` when the station standby point should be `3.783`.
4. Do not stop after deleting dirty grid rows.
   - Robot standby points can already be materialized in the `shuttle` table when the robot is added.
   - If the `shuttle` standby point still carries the stale offset, re-add/regenerate the robot after grid cleanup.
5. Separate follow-up emergency-handling faults from the original coordinate mismatch.
   - Missing central-control emergency handling after a version merge can block retest, but it is not evidence for the initial map-vs-physical mismatch unless it occurs in the same timeline.
   - Route `handleEmergencyRecover` / `receiveUnloadAction` / `.includes` failures to `emergency-recover-receive-unload-action-missing.md`.

### Evidence

- RCS/dispatch logs around `setTarget`, `robot_move_command`, `target_reached_event`, and `odom_report_event`.
- Expected station standby/load coordinates from the source-of-truth configuration or database.
- Database query results for `grid` and `shuttle` rows by `systemId`, display name, offset, track, station, wall, and robot.
- UI overview screenshot plus physical photo/video showing the map-vs-physical mismatch.
- Post-remediation evidence showing the corrected offset and a successful pickup/retest.

### Exclusions

- If the commanded offset matches the expected station coordinate but physical position is wrong, investigate robot localization, track calibration, encoder/odom, and map geometry.
- If command delivery or ACK is missing, check network/embedded state before database records.
- If only UI screenshots are available, classify database root cause as provisional until raw logs or DB query screenshots/text support it.
- If emergency-stop handling appears after database changes, treat it as a separate branch unless it explains the original timestamped mismatch.

### Examples

- `minisort-test-pt-0064`: During MiniSort Pro no-scan feed testing on `2026-04-30`, the second-layer robot overview position differed from physical position and the second layer could not receive a parcel. UI overview at `2026-04-30 14:24:02` showed robots online/no obvious alarm.
  - Source analysis says parcel `1777529274621-1` should be picked from `M123-SITE-1` and sent to `M123-WALL-B-3-3-1 (B3-11)`.
  - `2026-04-30T14:07:57.335000+0800`: `setTarget` sent `M002L` to `HT1`, offset `3.117`, as an empty standby move.
  - `2026-04-30T14:07:57.341000+0800`: `robot_move_command` for `M002L` used position `3.117`, speed `4`, acc `3.5`, dec `3.5`.
  - `2026-04-30T14:07:57.725000+0800`: `target_reached_event` reported `M002L` at `currentOffset: 3.117`.
  - `2026-04-30T14:07:57.726000+0800`: `odom_report_event` reported `currentPosition/currentOffset: 3.117`.
  - Raw application log identifies the selected standby object as `M111-WALL-A-0-3-1` / `A0-11`, directly tying the wrong coordinate to cross-system stale data.
  - `2026-04-30T14:08:57.257000+0800`: station-1 conveyor logged `system-stalled` for parcel `1777529274621-1` after M002L reached the wrong standby point.
  - Local DB screenshots show M111 B0-10 and related B0 rows at `3.117`, while M123 wall/column queries show the corresponding station coordinate `3.783`.
  - Deleting dirty `grid` rows did not fully fix the case because `shuttle` standby-point data generated when adding the robot still held the stale coordinate; re-adding the robot was required.

- `minisort-test-pt-0064`: Original DB query screenshots are local, but raw exports, before/after rows, deletion transaction, and shuttle-table/re-add records are not.
- `minisort-test-pt-0064`: Later raw logs twice show `STATE_EMERGENCY` -> `STATE_IDLE` -> `handleEmergencyRecover recover success` -> `.includes` TypeError at `shuttle.js:6707:75`. The source attributes this to omitted code during the `sort-mini-v1.0.0` to `sort-mini-v2.0.0` upgrade, but the diff and final retest are not local.

## Emergency Recovery Fails On Missing Receive-Unload Action

Knowledge file: `docs/minisort-test/knowledge/emergency-recover-receive-unload-action-missing.md`

### First Checks

1. Separate robot recovery from application continuation.
   - If the robot remains in `STATE_EMERGENCY`, inspect safety inputs, firmware state, and recovery-command response.
   - If status becomes `STATE_IDLE` and `recover success` appears, robot-side recovery succeeded; inspect the next central-control statement.
2. Identify the exact undefined `.includes` receiver in the deployed artifact.
   - Inspect deployed `shuttle.js` around the stack line and log the receiver name/type before invoking `.includes`.
   - Source screenshot makes `targetStatus.receiveUnloadAction` the strongest candidate, but the line-number mismatch prevents treating it as independently confirmed deployed code.
3. Validate target-state data shape and compatibility.
   - Check `targetStatus`, `receiveUnloadAction`, `receiveCheckLoadAction`, defaults, enum/status lookup, robot record, and version migration.
   - Treat absent, null, scalar, and stale-version values separately; guard or default only after finding why the data is missing.
4. Audit the version-merge path.
   - Compare v1.0.0, v2.0.0, the deployed version, and the online patch for `handleEmergencyRecover`, target-status schema, defaults, and tests.
5. Verify the business workflow.
   - Exercise emergency enter/recover for legacy and newly added robot records; require no unhandled rejection, resumed dispatch, and successful parcel flow.

### Evidence

- Raw central-control logs from `STATE_EMERGENCY` through `STATE_IDLE`, recovery success, and the first exception.
- Exact deployed `shuttle.js` and source map/version around the stack line.
- Runtime dump of `targetStatus`, `receiveUnloadAction`, `receiveCheckLoadAction`, and `status` at failure.
- Robot/target-state records before and after migration or robot re-add.
- Version manifest, merge diff, online patch, deployment record, and automated regression test.
- Post-fix emergency-recovery and parcel-flow retest.

### Exclusions

- Do not diagnose robot firmware or emergency hardware as the primary continuation failure when the robot returns `STATE_IDLE` before JavaScript throws.
- Do not merge this branch with dirty grid/standby-coordinate mismatch; it occurs in a later retest.
- Do not retain the earlier `revisionLoadableStatuses` label: current original code evidence does not show that field at the failing branch.
- Do not call the source-reported online edit complete without a post-fix emergency/recovery and parcel-flow retest.

### Examples

- `minisort-test-pt-0064` reproduces twice:
  - `2026-04-30T15:10:32.819+0800` emergency starts; `15:10:56.411` recovery succeeds; `15:10:56.485` `.includes` TypeError occurs at deployed `shuttle.js:6707:75`.
  - `2026-04-30T16:07:56.244+0800` emergency starts; `16:08:19.832` recovery succeeds; `16:08:19.836` the identical stack recurs.
- The source says code was omitted during the v1.0.0-to-v2.0.0 upgrade and edited online. No local diff, deployment proof, or retest confirms that mechanism or fix.

- `minisort-test-pt-0064` lacks exact deployed source alignment, runtime target-state values, merge/patch diff, deployment proof, and post-fix business-flow retest.

## Full-box Exception Unload Delayed Move Slow Run

Knowledge file: `docs/minisort-test/knowledge/full-box-exception-unload-delayed-move-slow-run.md`

### First Checks

1. Confirm the business precondition.
   - Locked sowing mode is enabled on both stations.
   - The robot is handling a full-box recovery path and moving to the exception mouth after check-complete/recover.
2. Compare central-control command parameters with robot movement events.
   - In `minisort-test-pt-0052`, the command screenshot at `2026-03-31T14:28:42.675+0800` shows `position: 2.42`, `speed: 4`, `acc: 3.2`, `dec: 3.2`.
   - If the command speed is normal but the robot still moves slowly, route to robot-side move timing/state-machine evidence before blaming central-control command generation.
3. Inspect move lifecycle timing.
   - The robot log screenshot shows pre-arrival/motion event, `MovementProgress::Move -> terminate`, and `Move::Exit -> terminate` around `14:28:42`.
   - The same screenshot shows a new move starts immediately after `MainController::Idle -> Move`, `cmd_pos 2420000mm`, `seq 984`, and `target: 2420mm`.
   - The slow-run block continues until about `14:29:28` before motion event termination.
4. Inspect PDO/SDO profile velocity timing.
   - Local screenshot shows `pdo profile velocity: 4753` at `2026-03-31 06:28:42.678017850`.
   - It then shows `sdo profile velocity: 4753` at `2026-03-31 06:28:42.719484899`.
   - The source analysis says the SDO speed write occurs after PDO speed setting and uses the same value, so the issue is not a wrong speed number but when move parameters take effect.
5. Check delayed `move` parameter application.
   - Source resolution says all delayed-call move parameters should take effect after the movement-start event.
   - If a delayed move call updates parameters before the movement start event is fully handled, the robot may enter a move state with stale or transitional speed behavior.

### Evidence

- Raw robot log text around `2026-03-31 14:28:42~14:29:28` for `M004L`.
- Central-control dispatch log proving the exception-mouth move command, target, speed, acc, dec, and seq.
- Full robot state-machine log around pre-arrival, terminate, ACK, new move start, movement progress, and final terminate.
- Motor PDO/SDO write log with exact object/index if available, not only screenshot text.
- The whiteboard attached to the source document; it is referenced but not present locally.
- Code diff or firmware version showing the delayed move parameter application fix.
- Post-fix retest video/log proving exception-mouth movement speed is normal after full-box recovery.

### Exclusions

- Do not blame central-control command generation if `move_cmd payload` already contains normal `speed`, `acc`, and `dec`.
- Do not treat the SDO write as a wrong-value branch when PDO and SDO profile velocity values are identical.
- Do not route to generic full-box sensor mapping unless the symptom is trigger-count UI/MQTT/CAN gateway mapping failure.
- Do not route to locked-sowing count logic when the main symptom is robot physical movement speed toward the exception mouth.
- Do not close the case without post-fix movement logs or video showing normal exception-mouth speed.

### Examples

- `minisort-test-pt-0052`: in production locked-sowing mode, after a full grid is recovered, robot `M004L` moves toward the exception mouth with abnormal speed around `14:28:42~14:29:28`. The command screenshot shows normal `position: 2.42`, `speed: 4`, `acc: 3.2`, `dec: 3.2`; robot logs show slow movement after movement start/terminate transitions; PDO and SDO profile velocity are both `4753`. Source resolution says delayed-call move parameters should take effect after the movement-start event.

- `minisort-test-pt-0052`: raw logs, source whiteboard, code diff, firmware version, and post-fix retest proof are not local.

## Full Box Trigger Number CAN Gateway Mapping

Knowledge file: `docs/minisort-test/knowledge/full-box-trigger-num-can-gateway-mapping.md`

### First Checks

- Confirmed branch: full-box trigger count needs a separate gateway mapping from full-box sensor state.
  - In `minisort-test-pt-0053`, source analysis says the configuration table's `Physical Location ID` needs a `-trigger-num` suffix for the grid/bin number.
  - The downloaded corrected tables contain rows such as `WALL-A-0-1-trigger-num` and `WALL-A-3-1-trigger-num`.
  - These rows use function code `FullBoxTriggersNumber` and MQTT topics such as `/FullBoxTriggersNumber/WALL-A-0-1`.
- Confirmed branch: CAN gateway must generate matching ODTM/mapping records.
  - Source analysis says CAN gateway lacked the corresponding configuration, causing mapping generation failure.
  - `odtm.log` shows later generated rows such as `add_odtm:1-node11-8464-0,/FullBoxTriggersNumber/WALL-A-0-1`.
  - `all.log` shows mapping records such as topic `/FullBoxTriggersNumber/WALL-A-0-1`, `node_id: 11`, `od_index: 0x2110`, `od_sub_index: 0x00`.
- Confirmed branch: the initial UI symptom matches repeated query/publish retry behavior.
  - Source text says opening the trigger window at `19:00:20` took about `8-15` minutes and did not show wall trigger counts.
  - Source text says changing `A0` trigger count at `19:06:01` spun until about `19:15:47`, failed, and had no popup.
  - OCR from screenshot `003-image-8f0b3b2268ac.png` shows repeated `hardwares-mgr: queryFullWatcherTriggersNumber result` from `2026-03-25 19:06` through `19:15`.
- Confirmed branch: after partial update, mapping consistency matters across central control and CAN gateway.
  - Source follow-up says CAN gateway was updated to `V3.0.12`, configuration table was reuploaded, and mapping/relationship table counts matched.
  - Then central control reimported the allcan table, but full-box triggering had no MQTT report and C/D door locking failed.
  - OCR from screenshots shows `responseTopicHookQueueMap not found` for `/CartInPositionStatus/WALL-A-0`, `/CartLockStatus/WALL-A-0`, `/CartInPositionStatus/WALL-B-0`, `/CartLockStatus/WALL-B-0`, `/CartInPositionStatus/WALL-B-3`, and `/CartLockStatus/WALL-B-3`.
  - OCR also shows `DOOR_IS_OPENED` / `ELECTROLOCK_LOCK_FAIL` for `M123-DOOR-A` and `M123-DOOR-B`.
- Resolution branch: after modifying CAN gateway configuration, door locking recovered; after refreshing mapping configuration, full-box triggering recovered.

### Evidence

- Before-fix configuration table showing missing `-trigger-num` rows or missing `FullBoxTriggersNumber` function-code rows.
- CAN gateway version and config diff around update to `V3.0.12`.
- Raw central-control log lines for `PUBLISH_FAIL_MAX_RETRY_TIMES_EXCEEDED` and the full request/response payload for editing the trigger count.
- Raw CAN gateway mapping generation logs before and after the fix.
- Mapping table and relationship table row counts before/after refresh.
- Final MQTT evidence showing `/FullBoxTriggersNumber/...` is published when full-box trigger count changes or full-box sensors trigger.

### Exclusions

- Do not diagnose this as only UI frontend slowness if logs show repeated `queryFullWatcherTriggersNumber` or `PUBLISH_FAIL_MAX_RETRY_TIMES_EXCEEDED`.
- Do not treat full-box sensor status topics `/FullWatcherForBox/...` as sufficient; trigger-count setting needs `/FullBoxTriggersNumber/...`.
- Do not edit only central-control data if CAN gateway `ODTM` / mapping rows are missing.
- Do not treat door-lock failure as mechanical lock failure until `/CartInPositionStatus`, `/CartLockStatus`, `/DoorLock`, and `/DoorStateSensor` response mappings are verified.
- Do not trust CAN gateway log timestamps blindly when logs include default or stale dates; correlate by topic, node, OD, and source document timeline.

### Examples

- `minisort-test-pt-0053`: Mini Plus full-box sensor trigger configuration opened slowly, did not display seed-wall trigger counts, and changing `A0` trigger count to `2` failed after a long spinner. Source analysis says `Physical Location ID` needed `-trigger-num`; CAN gateway lacked configuration, causing mapping generation failure. Corrected tables include `WALL-A-0-1-trigger-num` / `WALL-A-3-1-trigger-num` with function `FullBoxTriggersNumber`; log bundle later shows `/FullBoxTriggersNumber/WALL-A-0-1` mapped to `node_id 11`, `od_index 0x2110`. After CAN gateway config changes and mapping refresh, door locking and full-box trigger recovered.

- `minisort-test-pt-0053`: before-fix table, raw `PUBLISH_FAIL_MAX_RETRY_TIMES_EXCEEDED` line, complete central-control request payload, and post-fix MQTT trigger proof are not local.

## MiniSort IO Address Table CAN Termination Ambiguity

Knowledge file: `docs/minisort-test/knowledge/io-address-table-can-termination-ambiguity.md`

### First Checks

1. Treat as documentation/topology ambiguity first.
   - `minisort-test-pt-0004`: M131 debugging could not determine ALLCAN-4 terminal-resistor switch state from the manual or IO address table.
   - Source says `1-1` and `1-2` are the same CAN bus but were separated, causing misunderstanding.
2. CAN hardware risk is downstream.
   - Wrong termination instructions can create later CAN instability or node-discovery confusion.
   - This case has no runtime CAN logs, heartbeat loss, or SDO error evidence.
3. Resolution pattern.
   - Add clear ALLCAN-4 terminal-resistor on/off instructions to the IO definition table.
   - Put same-CAN-line node configuration descriptions in the same sheet.

### Evidence

- Editable `M131_IO地址变量表_V01.xlsx` and updated version diff.
- Physical CAN topology diagram for `9352-1` / `9352-2`.
- ALLCAN-4 DIP switch mapping: switch position, termination on/off, and node role.
- Review checklist proving same-bus nodes are grouped or explicitly cross-referenced.
- Field-debug confirmation that the revised table removes the ambiguity.

### Exclusions

- Do not route to runtime CAN failure without CAN captures, heartbeat loss, SDO aborts, or node scan errors.
- Do not route to generic Mini/M123 scheduler issues from the word `迷你播`.
- Do not treat a screenshot as sufficient documentation proof; use the actual spreadsheet for final validation.
- Do not let sheet naming imply separate buses when the nodes are on one physical CAN line.

### Examples

- `minisort-test-pt-0004`: M131 debugging found that both the debugging manual and IO address table failed to clarify ALLCAN-4 terminal-resistor DIP state. The IO table also split `1#9352 BUS-1-1` and `1#9352 BUS-1-2` into separate tabs despite being the same CAN line. Resolution was to add ALLCAN-4 terminal-resistor on/off instructions and place same-CAN-line node configuration in the same sheet.

- `minisort-test-pt-0004`: missing actual `.xlsx`, before/after diff, topology diagram, and field validation after documentation update.

## Locked Robot Blocks System Shutdown

Knowledge file: `docs/minisort-test/knowledge/locked-robot-blocks-system-shutdown.md`

### First Checks

1. Confirm this is a shutdown workflow/state issue.
   - If UI is responsive and drive/controller indicators are still visible, do not start with hardware power failure.
   - Find the backend shutdown request and first blocking step.
2. Check robot lock state.
   - Identify locked robot IDs and whether they are expected to move to shutdown/parking position.
   - Determine whether locked robots are excluded from dispatch but still counted in shutdown barriers.
3. Check robot state consistency.
   - A robot that is locked and initializing/idle may be unable to accept park/shutdown commands.
   - Compare locked robot state with other running robots at the same timestamp.
4. Check product behavior policy.
   - MiniSort Pro should either reject shutdown with a clear prompt, safely unlock/park, or force-stop after safe-state checks.
   - Silent hanging means the lock state is not handled as a first-class shutdown precondition.
5. Validate the fix by reproduction.
   - Lock the same class of robot, request shutdown, and verify terminal state or explicit prompt.

### Evidence

- Backend shutdown logs from the exact click time.
- Robot lock/unlock event logs, locked robot IDs, and caller.
- Robot state timeline for locked and unlocked robots.
- Shutdown state-machine or scheduler barrier logs.
- Product requirement for shutdown behavior when robots are locked.
- Post-fix retest showing either completed shutdown or a clear actionable prompt.

### Exclusions

- Exclude power-hardware failure when the UI is responsive and normal system indicators are visible.
- Exclude generic robot offline branch unless the locked robot is also disconnected or heartbeat-lost.
- Exclude CAN/embedded root cause until logs show command delivery, state-machine, heartbeat, or actuator errors.
- Exclude normal shutdown delay only after checking whether the same robot remains locked/initializing across the waiting period.
- Do not remove the lock-state precondition from the diagnosis; this case is about shutdown under locked-robot state.

### Examples

- `minisort-test-pt-0065`: MiniSort Pro self-test mode locked other robots, ran for 2 minutes, then shutdown at `2026-05-06 15:29` failed. Source analysis says `M002L` was locked and Mini Pro did not yet support this robot-lock scenario well. Screenshot at `2026-05-06 16:07:55` shows `M002L` grey/initializing while the rest of the visible robots are running.

- `minisort-test-pt-0065`: shutdown backend logs, lock event logs, exact blocking state-machine step, and post-fix retest are not local.

## Locked-Sowing Allocation Does Not Exclude In-Transit Quantity

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-allocation-in-transit-count-not-excluded.md`

### First Checks

- Confirmed branch: locked-sowing allocation/accounting problem.
  - Case `minisort-test-pt-0046` source says both stations are in locked-sowing mode and station 1 performs 50%/50% allocation while station 2 has a parcel on a robot.
  - Video frames show the allocation dialog and final quantities.
  - Case `minisort-test-pt-0047` source says station 2 fed three parcels, with one completed, one on the feeder/lift path, and one on a robot; station 1 then closes.
  - Video frames show locked-sowing SKU `111113`, station 1 supply status `0/48`, and station 2 locked quantity around `0/41`.
- Confirmed branch: in-transit precondition.
  - Source operation says a parcel is on a robot and has not reached the target grid.
  - For `minisort-test-pt-0047`, source explicitly names both robot-side and lift-module-side in-transit quantities.
  - Video frame shows toast: `另一侧站点上有包裹正在投递，请在投递完后再执行这个操作`.
- Confirmed branch: quantity includes an item that should be excluded.
  - Expected station 2 quantity is `0/37`; actual is `0/38`.
  - For station-close recalculation, expected station 2 display is `2/41`; actual remains `0/41` even after the two remaining parcels drop.
  - Source resolution says locked-sowing calculation should remove in-transit quantity.
- Likely branch: allocation used total/remaining quantity without subtracting robot-on-way or lift-module quantity before splitting.
- Blocked branch: exact formula and data source.
  - No logs, DB/cache snapshots, source diff, or post-fix retest are local.

### Evidence

- Allocation request/response logs and frontend state before/after confirmation.
- DB/cache snapshots for total quantity, locked quantity, in-transit/on-robot quantity, lift-module quantity, and station allocation values.
- Source code diff for locked-sowing allocation formula.
- Post-fix retest covering robot in-transit quantity and lift in-transit quantity.

### Exclusions

- Do not diagnose scanner failure when the issue is a post-allocation count mismatch.
- Do not route to WRS return-box timeout rollback unless the evidence is WRS return-box detail counters.
- Do not route to abnormal-mouth cache ownership unless the symptom is abnormal parcel display or redelivery data moving to the wrong side.
- Do not route to close-site clear-pool feedback ordering unless the peer station closes/unlocks; in this branch the issue is quantity display after in-transit exclusion, not feedback order.
- Do not accept `37 + 38` as a harmless rounding result until in-transit quantity is explicitly subtracted and the allocation formula is reviewed.
- Do not accept `0/41` as correct after station close when source says two unfinished parcels should still display as `2/41`.
- Exclude this branch only after proving no robot/lift/on-the-way quantity existed at allocation time.

### Examples

- `minisort-test-pt-0046`: station 2 starts feeding and has a parcel on a robot. Station 1 confirms 50%/50% allocation. Expected `0/37` and `0/37`, actual station 2 shows `0/38`. Source analysis says locked-sowing did not calculate in-transit quantity; fix is to remove in-transit quantity from the calculation.
- `minisort-test-pt-0047`: station 2 feeds three parcels, one completed, one on feeder/lift path, and one on a robot; station 1 closes. Expected station 2 display is `2/41`, actual remains `0/41` after the remaining parcels drop. Source analysis says robot and lift-module in-transit quantities were not removed, same as `minisort-test-pt-0046`.

- `minisort-test-pt-0046`: no raw logs, DB/cache snapshots, source diff, or post-fix retest is local.
- `minisort-test-pt-0047`: no raw logs, DB/cache snapshots, source diff, or post-fix retest is local; video frames confirm UI state but not the calculation data source.

## Locked-sowing Close-site Clear-pool Feedback Order

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-close-site-clear-pool-feedback-order.md`

### First Checks

1. Confirm the two-station locked-sowing precondition.
   - Both stations should be in same-SKU locked-sowing mode before closing one side.
   - Preserve both stations' locked/unlocked toggles and current supply counts.
2. Check the close-task transition.
   - Source scenario: station 1 delivered `1/2`, station 2 delivered `2/18`, then the task was closed after an exception.
   - Expected behavior is remaining quantity inheritance, not closing the peer station.
3. Inspect product barcode pool cleanup and feedback order.
   - Source resolution says to first loop through both stations and execute `clearProductBarcodePool`, then execute `feedLockModelBack`.
   - Code screenshot shows old logic clearing a station barcode pool and immediately calling `feedLockModelBack(barcodePool)` inside the same site loop.
   - Code screenshot shows the corrected shape: collect `{ conveyor, barcodePool }` in `feedBackList`, finish clearing all station `productBarcodePool` values, then loop `feedBackList` and call `conveyor.feedLockModelBack(barcodePool)`.
4. Fault branch.
   - Interleaving clear and feedback creates order-dependent data dependency between station barcode pools.
   - The first station feedback can run while another station's pool or locked state is not yet normalized, so the peer side is closed/unlocked instead of inheriting the remaining quantity.
5. Fix branch.
   - Make cleanup two-phase: clear all station barcode pools first, then perform locked-mode feedback/merge.
   - Regression-test one-side close with the peer station still locked, verifying the peer receives inherited quantity and remains locked as intended.

### Evidence

- Raw frontend/backend logs for the station close, exception handling, barcode-pool clear, and feedback calls.
- Cache/DB snapshots for both stations' `productBarcodePool`, locked barcode, locked quantity, remaining quantity, and station locked-mode flags before and after close.
- Source diff proving `clearProductBarcodePool` is completed for all stations before `feedLockModelBack`.
- Post-fix retest showing one station can close while the other station stays locked and receives inherited remaining quantity.
- Exact source code file path/function name is not local; the local code screenshot and source markdown visible alt text are the available evidence.

### Exclusions

- Do not route to trash-bin mission barcode filtering unless the symptom is a scan blocked by abnormal-mouth tasks for another barcode.
- Do not route to locked-sowing allocation/in-transit count mismatch unless the symptom is a quantity split mismatch during allocation.
- Do not route to dual-exception preallocation count shift unless both stations enter exception handling and final counts shift while both remain active.
- Do not accept a one-station close as successful until the peer station's locked mode and inherited remaining quantity are checked after feedback.

### Examples

- `minisort-test-pt-0045`: source says station 1 delivered `1/2`, station 2 delivered `2/18`, then one side closed after an exception. Expected remaining quantity inheritance on the other station, but the other side also closed/unlocked. Source analysis says the code should clear all station barcode pools before running `feedLockModelBack`.

- `minisort-test-pt-0045`: no raw logs, cache snapshots, exact source file path/function name, automated regression, source diff, or post-fix retest video is local.

## Locked-Sowing Dual Exception Recovery Shifts Preallocated Count

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-dual-exception-recovery-preallocation-count-shift.md`

### First Checks

1. Confirm the locked-sowing dual-station recovery precondition.
   - Case `minisort-test-pt-0049` source says both stations are in locked-sowing mode.
   - Video `frame-080.0s.jpg` shows both stations with exception popups.
2. Confirm this is post-exception recovery, not initial allocation.
   - Source says single-side exception recovery updates normally.
   - Source says the problem appears when both feeders trigger exceptions and are processed sequentially.
3. Compare station ownership before and after recovery.
   - Video `frame-095.0s.jpg` shows station 1 `0/2`, station 2 `0/8`.
   - Video `frame-145.0s.jpg` shows station 1 `0/3`, station 2 `0/7`.
4. Preserve semantic counters, not just total arithmetic.
   - Source says both sides' summed delivery quantity is accurate.
   - The defect is that the first processed side becomes total delivery quantity minus the later side's quantity while the later side still has an in-transit unit.
5. Check pre-allocation handling.
   - Source resolution says both sides should get a pre-allocated quantity when the allocation API is called.
   - A parcel reaching the grid should deduct pre-allocated quantity automatically.
   - Exception recovery should roll deliverable quantity directly back to pre-allocated quantity.

### Evidence

- Frontend/backend logs for both exception popups, recovery clicks, allocation API calls, and station cache refresh.
- Cache/DB snapshots for total quantity, pre-allocated quantity, in-transit quantity, abnormal quantity, completed quantity, `siteUuid`, and locked-sowing flags.
- Source diff showing pre-allocation storage and rollback behavior.
- Post-fix retest proving dual exception recovery preserves `0/2` and `0/8` while still deducting pre-allocation after grid delivery.

### Exclusions

- Do not route this to scanner failure just because station 2 has `扫码失败:111112`; the primary symptom is locked-count ownership shift.
- Do not route to `locked_sowing_allocation_in_transit_count_not_excluded` unless the symptom is allocation-time `0/37` vs `0/38` while another side has an in-transit parcel.
- Do not route to WRS return-box timeout or batch exception branches unless evidence includes WRS return-box detail counters.
- Do not call the case fixed by total arithmetic equality; station-specific ownership is the invariant.
- Exclude this branch only after proving no dual exception recovery happened or after logs show each side restored from its own pre-allocation.

### Examples

- `minisort-test-pt-0049`: two Mini Plus locked-sowing stations both enter exception handling. The source expects `0/2` and `0/8`; after processing station 1 first and station 2 second, final video evidence shows `0/3` and `0/7`, with `锁定条码可投递数量发生变化`. Source analysis says the first side is calculated from total delivery quantity minus the later side's quantity because an in-transit unit remains on the later side. Resolution is to maintain per-side pre-allocation and roll recovery back to that value.

- `minisort-test-pt-0049`: no raw logs, DB/cache snapshots, source diff, automated regression test, or post-fix retest is local.

## Locked-Sowing Full-Box Abnormal-Mouth Forced Refresh Increases Count

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-full-box-abnormal-mouth-forced-refresh-count-increase.md`

### First Checks

1. Confirm the locked-sowing full-grid precondition.
   - Case `minisort-test-pt-0051` source says both stations are in locked-sowing mode.
   - Source says station 2's target grid is full.
2. Confirm the count symptom, not robot speed.
   - Expected station counts are `0/59` and `0/60`.
   - Video frames show station 1 `0/59` and station 2 `1/60`.
   - There is no local evidence that the robot moved slowly; this is not the `0052` motion-speed branch.
3. Inspect abnormal-mouth delivery and refresh timing.
   - Source says the parcel is delivered to the abnormal mouth after full-grid handling.
   - Source analysis says if a parcel has just passed the first feeder belt but has not reached the lift module, forced locked-sowing refresh causes data abnormality and increases total delivery count.
4. Preserve intermediate physical/software state.
   - Track feeder first-belt, lift-module, robot, abnormal-mouth, and station locked-count state separately.
   - Do not collapse them into a single deliverable count during recovery.
5. Apply the resolution rule.
   - Do not force-refresh locked-sowing quantity in this state.
   - After abnormal-mouth delivery completes, prompt the operator and recover by retrieving abnormal-mouth quantity and rescanning.

### Evidence

- Frontend/backend logs for full-grid popup, error handling click, abnormal-mouth delivery, locked-sowing refresh, and Toast.
- Cache/DB snapshots for station locked quantity, total delivery quantity, feeder first-belt state, lift-module state, robot state, abnormal-mouth quantity, and `siteUuid`.
- Source diff showing forced-refresh suppression and Toast behavior.
- Post-fix retest showing station 2 remains `0/60` until abnormal-mouth quantity is intentionally retrieved/rescanned.

### Exclusions

- Do not route to `full_box_exception_unload_delayed_move_slow_run` unless the symptom is robot speed toward the abnormal mouth.
- Do not route to full-box trigger-number CAN gateway mapping unless the failure is missing/failed trigger-count configuration.
- Do not diagnose scanner hardware when the visible issue is locked-count semantics after abnormal-mouth handling.
- Do not accept UI Toast as the root cause; it is an operator guard after the counter-refresh rule is fixed.
- Exclude this branch only after proving no forced refresh occurred or no parcel was in the first-belt-to-lift intermediate state.

### Examples

- `minisort-test-pt-0051`: station 2 full-grid handling sends a parcel to the abnormal mouth. Expected locked count stays `0/60`, but video evidence shows station 2 at `1/60`. Source analysis says forced refresh while a feeder parcel has passed the first belt but has not reached the lift module makes data abnormal and increases total delivery count. Resolution is to avoid forced refresh and prompt the operator after abnormal-mouth delivery.

- `minisort-test-pt-0051`: local video does not show the full transition from pre-error `0/60` through full-grid handling; raw logs, DB/cache snapshots, source diff, and post-fix retest are not local.

## Locked-sowing Start Quantity Abnormal-mouth Exclusion Missing

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-start-quantity-abnormal-mouth-exclusion-missing.md`

### First Checks

1. Confirm locked-sowing allocation context.
   - Both stations are in locked-sowing mode.
   - The station allocation is 50%/50%.
   - One station is closed while a parcel is already on the feeder.
2. Compare expected versus actual station quantity.
   - Expected inherited quantity after close is `0/5`.
   - Actual station 2 quantity is `0/6`.
   - A one-unit excess can be a symptom of abnormal-mouth quantity not being excluded from the allocatable pool.
3. Inspect abnormal-mouth / split-line unhandled parcels.
   - Source analysis says 4 delivery quantities in split-line delivery were unhandled abnormal-mouth goods.
   - Local DB/filter screenshot shows `status = already`, `siteUuid = M123-SITE-2`, `orderGroupUuid = 260326170336`, `productBarcode = 111114`, and `specification = 4`.
4. Fault branch.
   - Locked-sowing start/allocation uses total delivery quantity without subtracting abnormal-mouth unhandled quantity.
   - Later scan/delivery fails because the UI/locked quantity includes parcels that are not eligible for normal delivery.
5. Fix branch.
   - Before enabling locked sowing or calculating allocatable quantity, query delivery quantity after removing abnormal-mouth unhandled quantity.
   - Regression-test allocation/close with abnormal-mouth unhandled parcels present and verify station 2 shows `0/5`, not `0/6`.

### Evidence

- Raw frontend/backend logs for allocation, station close, feeder parcel drop, station 2 second delivery, scan failure, and system stop.
- DB/cache snapshots for locked quantity, abnormal-mouth unhandled quantity, split-line abnormal parcels, station allocation, and feeder in-transit parcel.
- Source diff proving locked-sowing start/allocation now subtracts abnormal-mouth unhandled quantity.
- Post-fix retest showing station 2 displays `0/5` and continues delivery without scan failure.
- Local video does not clearly show the failure toast/system-stop moment; the failure sequence is from source text.

### Exclusions

- Do not route to trash-bin mission barcode filtering unless scan is blocked by another barcode's abnormal-mouth task warning.
- Do not route to clear-pool feedback order unless one-side close makes the peer station close/unlock instead of staying active.
- Do not route to allocation in-transit count mismatch unless the excess is caused by in-transit parcels rather than abnormal-mouth unhandled quantity.
- Do not call the station count correct until abnormal-mouth unhandled quantity is explicitly subtracted.

### Examples

- `minisort-test-pt-0048`: after 50%/50% locked-sowing allocation and closing station 1 with one parcel on the feeder, expected station 2 `0/5` became `0/6`; source says 4 split-line parcels were abnormal-mouth unhandled and resolution is to subtract abnormal-mouth quantity before enabling locked sowing.

- `minisort-test-pt-0048`: no raw logs, DB/cache snapshots, source diff, automated regression, or post-fix retest video is local; local MOV only clearly supports the UI count/scan-record context, not the full stop sequence.

## Locked-sowing Trash-bin Mission Barcode Filter Missing

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-trash-bin-mission-barcode-filter-missing.md`

### First Checks

1. Confirm the blocked scan barcode.
   - The scan under diagnosis is `111116`.
   - The failure message is about unhandled multi-piece abnormal-mouth tasks.
2. Check whether the abnormal-mouth task belongs to another barcode.
   - Local screenshot shows barcode `111112` with 4 unhandled abnormal-mouth goods.
   - Video frame at `2026-04-02 15:16:39` shows barcode `111116` with abnormal-mouth unhandled goods `0`.
3. Inspect `countTrashBinMission` query scope.
   - Source visible analysis says the code was written wrong and queried all barcodes.
   - Source image alt identifies `countTrashBinMission` using `missionModel.count` and `missionModel.createMissionQuery(..., productBarcode, orderGroupUuid, isTrashBin: true, status in BUSY/READY)`.
4. Fault branch.
   - The abnormal-mouth mission count is not scoped tightly enough to the currently scanned `productBarcode`.
   - A pending abnormal-mouth task for `111112` incorrectly blocks locked-sowing scan of `111116`.
5. Fix branch.
   - Count trash-bin missions only for the current scanned barcode/order group/site context.
   - Do not use a global "any barcode has abnormal-mouth task" check to reject a different barcode.

### Evidence

- Raw frontend/backend logs for the `111116` scan and the rejection message.
- DB rows for trash-bin missions, including `productBarcode`, `orderGroupUuid`, `siteUuid`, `isTrashBin`, and status.
- Source diff proving `countTrashBinMission` now filters by current scanned barcode and order context.
- Post-fix retest proving `111116` can scan while `111112` still has unhandled abnormal-mouth goods.
- Original code screenshot for the `countTrashBinMission` diff is not local; only visible source alt text is local in the case markdown.

### Exclusions

- Do not route to duplicate `add-barcode` unless logs show near-duplicate scan requests.
- Do not route to locked-sowing allocation/in-transit count mismatch unless quantities are off after allocation.
- Do not route to child abnormal-site cache unless abnormal-mouth ownership moves to the wrong side after redelivery/rescan.
- Do not treat a global abnormal-mouth task warning as valid until current `productBarcode` is matched against the trash-bin mission records.

### Examples

- `minisort-test-pt-0029`: scan barcode `111116` was blocked by a message saying multi-piece abnormal-mouth tasks were unhandled, although source/video evidence shows `111116` has no abnormal-mouth goods and `111112` has unhandled abnormal-mouth goods. Source analysis says the code queried all barcodes.

- `minisort-test-pt-0029`: no raw logs, DB mission rows, original code screenshot file, source diff, automated regression test, or post-fix retest log is local.

## MiniSort NXP MAC Source Mismatch During Robot Initialization

Knowledge file: `docs/minisort-test/knowledge/nxp-mac-source-mismatch.md`

### First Checks

1. Separate representation mismatch from true identity mismatch.
   - DHCP/ARP values may appear as colon-separated MACs such as `02:04:a0:a1:31:c8`.
   - NXP/RCS values may appear as `02:04:9F:31:A1:C8` or compact forms such as `02049F31A1C8`.
   - Determine whether the difference is formatting, byte conversion, locally administered address derivation, or a real robot mismatch.
2. Validate physical robot identity.
   - For each robot, record physical label, expected IP, live DHCP lease, live `arp -a`, direct NXP `net iface`, and RCS-discovered address.
   - If two robots appear crossed, verify from direct terminal on each physical robot before changing bindings.
3. Check stale cache/lease branch.
   - DHCP leases and ARP cache can lag behind robot swaps or IP reuse.
   - Clear DHCP/ARP cache or renew leases before treating mismatch as permanent identity fault.
4. Check initialization-script source-of-truth.
   - Use the MAC/address format consumed by the initialization script and downstream RCS/robot discovery path.
   - Document the accepted source and conversion rule so field teams do not mix DHCP, ARP, NXP, and RCS values.

### Evidence

- Original screenshots or raw exports for DHCP lease table, `arp -a`, NXP `net iface`, and RCS scan discovery.
- Exact initialization script name, expected MAC format, and command input.
- Physical robot label/serial verification for `K02A17MN`, `K02A20MN`, and `K02A11MN`.
- Timestamp-aligned DHCP and ARP cache state after lease renewal or cache flush.
- Final correction or retest showing the initialization command targets the intended robot.

### Exclusions

- Do not diagnose CAN failure without CAN communication evidence; this is address/identity mapping.
- Do not route to Ant/C134 power or network from incidental `重启` text in screenshot descriptions.
- Do not rely on one source alone when DHCP/ARP, NXP, and RCS disagree.
- Do not update bindings until physical robot identity and live `net iface` / RCS scan agree.
- Do not treat embedded image alt text as final proof; request/download the original screenshots or exports for final closure.

### Examples

- `minisort-test-pt-0097`: during CS007 `K02A17MN` baffle robot debugging, an initialization script needed NXP MAC. The source compares DHCP Server, NXP `net iface`, RCS scan discovery, and industrial PC `arp -a`. Visible text shows address differences such as `02:04:a0:a1:31:c8` versus `02:04:9F:31:A1:C8` / `02049F31A1C8`, and notes possible cross-use between `K02A20MN` and `K02A11MN`.

- `minisort-test-pt-0097`: original screenshots, raw exports, script details, conversion rule, final root cause, and retest are missing.

## Return Box Batch Exception Aggregate Negative Remaining

Knowledge file: `docs/minisort-test/knowledge/return-box-batch-exception-aggregate-negative-remaining.md`

### First Checks

- Confirmed branch: the failure happens in WRS return-box batch exception handling.
  - `wrs.log` shows `2026-04-14 17:38:16.018` `POST /api/return-boxes/batch-exception-handling`.
  - Request body is `{"ids":[5],"abnormalReasonId":5}`.
  - `ReturnBoxService` logs `批量异常处理开始，异常原因: 5, 退货箱ID列表: [5]`.
  - Response is `200 (OK)` at `17:38:16.186`.
- Confirmed branch: the UI symptom is aggregate counter corruption, not a robot/device fault.
  - The screenshot shows return box `0414142813`, status `等待投递`, period `week16`, plan `200`, remaining `-1`, on-the-way `1`, recorded `136`, abnormal `64`.
  - The source analysis says after setting all remaining quantities to abnormal, final return-box remaining quantity should be `0`.
- Confirmed branch from source analysis: batch exception subtracts detail remaining sum from the current box remaining value.
  - Source formula: new return-box remaining = current return-box remaining - sum of remaining quantities in all details.
  - When detail remaining sum is greater than current box remaining, the aggregate becomes negative.
  - This operation is only for exception setting, so the aggregate remaining should be forced/recomputed to `0`.
- Evidence-backed branch: SQL updates occur in the same transaction window, but bound values are not visible.
  - `wrs-sql.log` around `17:38:16` shows many inserts into `return_box_sorting_details`.
  - It then updates `return_boxes` with `abnormal_quantity`, `on_the_way_quantity`, `recorded_quantity`, and `remaining_delivery_quantity`.
  - It also updates `return_box_details` with `abnormal_quantity`, `on_the_way_quantity`, `recorded_quantity`, and `remaining_delivery_quantity`.
  - The SQL log uses `?` placeholders, so it proves update paths, not exact written values.

### Evidence

- Bound SQL values or database snapshots before and after `POST /api/return-boxes/batch-exception-handling`.
- Source code diff for the aggregate formula and final fix.
- Unit/integration test covering detail residual sum greater than current box remaining.
- Post-fix UI screenshot or API response proving remaining and on-the-way counters are non-negative and semantically terminal.

### Exclusions

- Do not diagnose robot delivery failure when the primary evidence is WRS aggregate counter state after a successful batch exception API call.
- Do not route to full-box trigger/CAN gateway mapping unless the symptom is trigger-count UI, MQTT mapping, or full-box sensor configuration.
- Do not route to exception-mouth slow-run or locked-sowing movement timing; this case is WRS data accounting.
- Do not accept total count equality as sufficient; check non-negative counters and operation semantics.
- Do not claim the exact DB values were proven by `wrs-sql.log` unless bound parameters or DB snapshots are available.

### Examples

- `minisort-test-pt-0028`: M111 WRS return box `0414142813` had residual undelivered quantity. Batch exception handling with abnormal reason `5` succeeded at `2026-04-14 17:38:16`, then the UI showed remaining `-1` and on-the-way `1`. Source analysis identifies a formula bug: subtracting sum of detail remaining quantities from current box remaining can go negative; for this exception operation, box remaining should be `0`.

- `minisort-test-pt-0028`: SQL log does not show bound values; no code diff, DB before/after snapshot, automated test, or post-fix screenshot is local.

## Same-SKU Multi-piece Child Abnormal Site Cache

Knowledge file: `docs/minisort-test/knowledge/same-sku-multi-piece-child-abnormal-site-cache.md`

### First Checks

1. Confirm same-SKU multi-piece mother/child mode.
   - Both stations have multi-piece delivery enabled.
   - The same SKU, observed as `111113` in local video frames, is scanned on both sides.
   - One side is the mother side and the later scanning side is the child side.
2. Confirm abnormal-mouth ownership symptom.
   - Child-side abnormal parcels should roll up to the mother-side abnormal mouth.
   - The failure appears on the last JOB's last parcel, which is a boundary condition for cache refresh and redelivery.
3. Inspect redelivery and rescan behavior.
   - If mother-side redelivery followed by child-side same-SKU scan causes abnormal data to appear under child side, suspect wrong cache target site.
4. Inspect `updateProductPackageSortDataCacheByTrashBin`.
   - Local code screenshot shows the fix around `targetSiteUuid`.
   - The function initializes `targetSiteUuid = siteUuid`.
   - If the current site is already `multipleSortModel.isSitePackageMultipleSortNow`, it uses `multipleSortModel.packageFatherSiteUuid`.
   - Otherwise, the fix scans `sitesInstance.instances` for `site.lockProductUuid === productUuid` and sets `targetSiteUuid = site.uuid`.
5. Confirm cache write/read target.
   - Abnormal data is read or updated through `productPackageBusyDataCache[targetSiteUuid]`.
   - A wrong `targetSiteUuid` explains why data appears under the child side instead of the mother/locked product side.

### Evidence

- Frontend/backend logs for abnormal-mouth refresh, redelivery, and same-SKU rescan.
- DB/cache snapshots for `productPackageBusyDataCache`, site UUIDs, `lockProductUuid`, and abnormal parcel records.
- Full source diff and tests for `updateProductPackageSortDataCacheByTrashBin`.
- Post-fix retest covering child-side last JOB last abnormal parcel and mother-side abnormal-mouth display.

### Exclusions

- Do not route to WRS timeout rollback or return-box batch exception unless evidence includes WRS return-box counters such as `剩余投递数量` / `在途中数量`.
- Do not route to same-SKU `LockMission` / `ORDER_NOT_FOUND_IN_ORDER_GROUP` unless logs show mission creation failure.
- Do not diagnose scanner failure when both stations scan and display the same SKU.
- Do not diagnose robot or mechanical abnormal-mouth motion first when the evidence is cache/UI ownership and the source fix targets `targetSiteUuid`.

### Examples

- `minisort-test-pt-0050`: in Mini Plus same-SKU multi-piece mode, operation desk 1 is mother side and operation desk 2 is child side. The child-side last JOB's last abnormal parcel is expected under the mother-side abnormal mouth, but after redelivery/rescan the abnormal data appears under the child-side abnormal mouth. Source analysis says code error, and the local screenshot identifies the fix in `updateProductPackageSortDataCacheByTrashBin` target-site resolution.

- `minisort-test-pt-0050`: no raw logs, DB/cache snapshots, full source diff, exact site UUID values, or post-fix retest records are local.

## Same-SKU Multi-piece Popup Cache Key Uses Product UUID

Knowledge file: `docs/minisort-test/knowledge/same-sku-multi-piece-popup-cache-key-product-uuid.md`

### First Checks

- Confirmed branch: scanner input succeeded, but popup/business context did not resolve.
  - Case `minisort-test-pt-0018` video frames show operation desk 1 with `当前分类sku详情`, SKU `111113`, temporary maximum delivery quantity `3`, and remaining delivery counts.
  - Operation desk 2 shows the same SKU in the scan/input path and scan-success notification, but no corresponding popup.
- Confirmed branch: cache key mismatch.
  - Source analysis says this is a code bug.
  - Source resolution changes cache lookup from `productPackageDataCache[siteUuid][productBarcode]` to `productPackageDataCache[siteUuid][productUuid]`.
- Likely branch: barcode-keyed lookup misses the product package cache entry when the same SKU must be shared/resolved by product UUID across stations.
  - The second station's scan succeeds, so the failure is after barcode acquisition.
  - The missing popup is consistent with a cache miss or wrong identity key in the same-SKU multi-piece state.
- Blocked branch: exact event sequence.
  - No raw frontend/backend logs, cache snapshots, source diff file, or post-fix retest are local.

### Evidence

- Frontend/backend logs for station 1 scan, temporary delivery quantity setting, station 2 scan, and popup decision.
- Cache snapshots for `productPackageDataCache`, `siteUuid`, `productBarcode`, and `productUuid` before and after both scans.
- Full source diff and regression test for same-SKU two-station multi-piece popup opening.
- Post-fix retest video proving station 2 opens the popup after station 1 sets the temporary quantity.

### Exclusions

- Do not diagnose scanner hardware when the UI reports scan success.
- Do not route to `ORDER_NOT_FOUND_IN_ORDER_GROUP` / LockMission unless logs show mission creation failure.
- Do not route to abnormal-mouth cache ownership unless the symptom is abnormal-mouth display or redelivery data moving to the wrong side.
- Do not diagnose robot dispatch, lift, or mechanical flow before checking the popup/cache path; this case fails before delivery dispatch matters.
- Exclude cache-key mismatch only after proving `productPackageDataCache` is read and written with the same identity key and station 2 still fails.

### Examples

- `minisort-test-pt-0018`: station 1 scans SKU `111113`, opens the multi-piece popup, and sets temporary quantity. Station 2 scans the same SKU but only gets scan success and no popup. Source fix changes `productPackageDataCache[siteUuid][productBarcode]` to `[productUuid]`.

- `minisort-test-pt-0018`: no raw logs, cache snapshot, original source diff image, automated regression test, or post-fix retest is local.

## Same-SKU Split-line Child Last Parcel Lift Recovery Inherits Mother Partial Quantity

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-child-last-parcel-lift-recovery-inherits-mother-partial-quantity.md`

### First Checks

1. Confirm same-SKU split-line and child-side last-parcel trigger.
   - In `minisort-test-pt-0023`, source steps explicitly say the child side faults while delivering the current JOB's last parcel.
   - Local frames show both stations in same-SKU UI for SKU `111116`.
2. Confirm lift-module recovery boundary.
   - The triggering abnormal state is lift-module failure/recovery, not a normal scan retry or mother-side close.
   - The interrupted parcel should remain associated with the child-side current JOB until recovery resolves it.
3. Inspect task close.
   - Actual source result says the current task is closed.
   - A close at this point can detach the child side from its interrupted JOB before the abnormal last parcel is reconciled.
4. Inspect inherited mother quantity.
   - Source says the child inherits part of the mother-side current JOB quantity.
   - Frame 25.0s shows a next-delivery quantity prompt for `6` while the peer station still shows current/remaining `6/6`, supporting a quantity inheritance symptom.
5. Separate nearby same-SKU branches.
   - This is not the mother-closed repair stale-task branch unless the mother explicitly closed and repaired.
   - This is not the lift-parcel double-count branch unless logs/source show lift parcel counted in both feeder and robot in-transit buckets.

### Evidence

- Frontend/backend logs for lift exception, exception recovery, task close, task inheritance, and quantity recalculation.
- Lift-module controller logs for the abnormal last parcel.
- Cache/DB snapshots for child current JOB id, mother current JOB id, abnormal parcel id, closed task id, and inherited quantity source.
- Source analysis or code diff showing the recovery branch.
- Post-fix retest proving child resumes its interrupted JOB and does not inherit mother partial quantity.

### Exclusions

- Do not route to closed-mother stale task unless source/logs show the mother side closed the task, repaired, and directly re-entered an old task without scanning.
- Do not route to lift-module double-count unless source/logs show lift-module parcels are counted in both feeder-side and robot-side in-transit buckets.
- Do not route to duplicate `add-barcode` unless repeated scan API calls occur within milliseconds.
- Do not route to LockMission/order-group missing unless logs show `ORDER_NOT_FOUND_IN_ORDER_GROUP` or mission creation failure.
- Do not diagnose scanner/RFID first when the trigger is lift-module abnormal recovery at the child current JOB last parcel.

### Examples

- `minisort-test-pt-0023`: source says child side faults on the current JOB's last parcel due to lift-module failure. Expected behavior is mother side continues sorting and child side resumes the abnormal last-parcel JOB after recovery. Actual behavior is current task closure and inheritance of part of the mother current JOB quantity. Local video frames show same-SKU UI for SKU `111116` and a recovery-time quantity prompt consistent with the inherited quantity symptom.

- `minisort-test-pt-0023`: local evidence lacks backend/frontend logs, lift-module controller logs, DB/cache snapshots, source analysis, code diff, automated regression, and post-fix retest. Root cause remains likely rather than confirmed.

## Same-SKU Split-line Closed Mother Repair Reopens Stale Zero Task

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-closed-mother-repair-reopens-stale-zero-task.md`

### First Checks

1. Confirm same-SKU split-line role state.
   - In `minisort-test-pt-0022`, source steps explicitly involve mother and child sides sorting concurrently.
   - Local video frames show operation desks 1 and 2 in same-SKU multi-piece popup/fault flows.
2. Confirm mother-side close before repair.
   - Source says the mother side closes the task after fault.
   - This should remove that station from the active mother role for the closed split-line task.
3. Confirm intended role switch.
   - Child side should finish the current JOB, then stop next JOB because mother had a fault and close the split-line window.
   - Child side then becomes the new mother and can perform JOB `4`.
   - Original mother should become the new child only after scanning the same SKU and inheriting the highest not-started JOB.
4. Inspect stale task reopen.
   - Actual behavior is that the repaired original mother directly enters the previously closed split-line task without scanning.
   - Source says this leads to new mother data becoming `0`.
5. Distinguish the conflicting flow.
   - Source analysis says this scene collided with a separate flow: when both sides are delivering and one side reaches the "one more delivery can complete" timing, the last delivery completion with exception needs to reopen the delivery popup.
   - That branch is valid only for still-active task ownership; it must not be reused for a closed-mother role-switch recovery.

### Evidence

- Frontend/backend logs for close-task, repair, scan, popup reopen, and role-switch events.
- Cache/DB snapshots for active mother site, child site, closed task id, active split-line task id, popup cache, and current JOB ownership.
- Code diff for branch separation between last-delivery abnormal popup reopen and closed-mother role-switch recovery.
- Post-fix retest proving the repaired original mother must scan and becomes a child rather than reopening the closed task.
- UI video or logs showing the new mother data remains nonzero after role switch.

### Exclusions

- Do not route to lift-module double-count unless source/logs show lift parcels duplicated in feeder and robot in-transit quantity.
- Do not route to duplicate `add-barcode` unless repeated scan API calls appear within milliseconds.
- Do not route to LockMission/order-group missing unless logs show `ORDER_NOT_FOUND_IN_ORDER_GROUP` or mission creation failure.
- Do not diagnose scanner/RFID hardware when the repaired station enters a closed task without a scan; this is a state/role ownership bug.
- Do not treat a popup reopening as automatically correct; first prove the task was still active and owned by that station.

### Examples

- `minisort-test-pt-0022`: mother and child sides sort same-SKU tasks. After mother side faults and closes the task, child side scans the SKU. Expected role switch makes the child the new mother and the original mother a new child after scanning. Actual behavior is that the repaired original mother enters the previously closed split-line task without scanning, causing the new mother data to become `0`. Source analysis says this incorrectly reused the last-delivery abnormal popup-reopen flow.

- `minisort-test-pt-0022`: local evidence lacks raw logs, cache/DB snapshots, code diff, automated regression, and post-fix retest. Video frames support the UI flow but do not prove backend role/cache state by themselves.

## Same-SKU Split-line Duplicate Add-barcode Child Quantity

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-duplicate-add-barcode-child-quantity.md`

### First Checks

1. Confirm same-SKU split-line business state.
   - Both stations are in production / multi-piece delivery mode.
   - Mother side and child side are operating the same product barcode.
   - The symptom is inherited child job quantity, not missing popup or mission creation failure.
2. Inspect duplicate scan input.
   - Local log screenshot shows `POST /api/site/conveyor/add-barcode HTTP/1.1` from `10.0.64.141`.
   - The same `productBarcode: 111112` and `siteUuid: M123-SITE-2` appear twice at `2026-03-26T14:18:00.595000+0800` and `2026-03-26T14:18:00.608000+0800`.
   - The interval is about `0.013s`, matching the source analysis that the scanner likely sent two interface calls.
3. Inspect split cache queue.
   - The screenshot shows `push event to queue: split-father-site-cache-to-son-site-cache-queue`.
   - The queue task info remains on the same split cache transfer queue after the duplicate add-barcode requests.
   - A following error appears on that queue with `TypeError: Cannot set properties of undefined`.
4. Inspect UI quantity result.
   - Video frames show operation desk 1 still has JOB quantity/remaining capacity while operation desk 2 inherits only `可投递量(2)`.
   - This points to a duplicate scan / repeated cache transfer corrupting or shrinking the child-side inherited quantity.
5. Fix branch.
   - Source resolution says to intercept the second request.
   - Treat duplicate `add-barcode` calls inside a very short idempotency window as scanner/input dedupe, before pushing another split cache transfer.

### Evidence

- Raw backend logs around `2026-03-26 14:18:00.590~14:18:00.720`, not only the screenshot.
- Scanner/device logs proving whether the duplicate request was hardware repeat, debounce failure, or client retry.
- DB/cache snapshots for mother/child job quantities before the two `add-barcode` requests and after queue processing.
- Source diff for the duplicate-request intercept/idempotency check.
- Post-fix retest proving only the first scan is accepted and child-side inherited quantity matches the intended mother-side remaining maximum.

### Exclusions

- Do not route to same-SKU popup cache-key mismatch unless station 2 scan succeeds but no popup opens.
- Do not route to `ORDER_NOT_FOUND_IN_ORDER_GROUP` / LockMission unless mission creation or order lookup fails.
- Do not route to locked-sowing allocation branches unless the mode is locked sowing rather than split-line/multi-piece delivery.
- Do not diagnose scanner hardware alone; the durable rule is backend idempotency/debounce around duplicate `add-barcode` requests.
- Do not accept final UI quantities without timestamp-aligned request and queue evidence.

### Examples

- `minisort-test-pt-0021`: child side automatically selected JOB `2` while mother side still had JOB `5`. Log screenshot shows two `add-barcode` requests for `111112` / `M123-SITE-2` 13 ms apart and split-cache queue processing; source resolution says to intercept the second request.

- `minisort-test-pt-0021`: no raw backend logs, scanner logs, DB/cache snapshots, source diff, automated idempotency test, or post-fix retest is local.

## Same-SKU Split-line Lift-module Parcel Double-count Makes Child Task Zero

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-lift-parcel-double-count-zero-child-task.md`

### First Checks

1. Confirm same-SKU split-line state.
   - In `minisort-test-pt-0019`, station 1 is the mother side and station 2 is the child side.
   - Source steps use SKU `111111` with JOB quantities `4`, `3`, and `1`.
   - Local video frames show both operation desks in `当前分拣sku详情` popups for `111111`.
2. Confirm the boundary sequence.
   - Mother side delivers JOB `4` twice.
   - Child side scans the same SKU and inherits JOB `3`.
   - Child completes JOB `3` and inherits JOB `1`.
   - Mother side then completes JOB `4`.
3. Inspect split-line quantity formula.
   - Source formula: `可投递量 = 总量 - 已完成量 - 在途量`.
   - Source formula: `在途量 = 供包机上 + 机器人上数量`.
4. Inspect lift-module parcel ownership.
   - Source JSON shows a `111111` parcel on the lift module with `siteUuid: M123-SITE-1`, `trackName: HT2`, destination `M123-WALL-B-0-2-2`, and shuttle `M003L`.
   - Source analysis says the lift-module parcel is equivalent to a robot-side in-transit parcel.
   - The feeder-side quantity already includes lift-module parcels.
5. Identify double count.
   - If the same lift-module parcel is counted in feeder quantity and robot/in-transit quantity, one physical parcel is deducted twice.
   - The child-side inherited JOB can therefore display as `0` even though it should continue.

### Evidence

- Raw backend logs for split-line cache calculation around the mother-side JOB completion and child-side popup refresh.
- DB/cache snapshots showing total quantity, completed quantity, feeder-side quantity, lift-module quantity, robot/shuttle quantity, and child inherited JOB.
- Query/code path defining whether feeder-side quantity includes lift-module parcels.
- Source diff proving lift-module parcels are filtered from the duplicated bucket.
- Post-fix retest where the same sequence leaves child-side JOB `1` deliverable instead of `0`.

### Exclusions

- Do not route to same-SKU popup cache-key mismatch unless station 2 scan succeeds but the popup never opens.
- Do not route to duplicate `add-barcode` unless logs show repeated scan/add-barcode calls within milliseconds.
- Do not route to LockMission/order-group missing unless the popup closes and logs show `ORDER_NOT_FOUND_IN_ORDER_GROUP`.
- Do not route to locked-sowing allocation branches; this is split-line/multi-piece delivery, not locked sowing.
- Do not diagnose scanner hardware when the source formula and JSON point to cache arithmetic and lift-module ownership.

### Examples

- `minisort-test-pt-0019`: mother side operates SKU `111111` with JOB `4`; child side inherits JOB `3` and then JOB `1`. After mother side completes JOB `4`, child-side JOB `1` data displays as `0`. Source JSON shows a same-SKU parcel on the lift module, and source analysis says lift-module quantity was counted both in feeder-side and robot-side in-transit buckets. Resolution is to filter lift-module parcels during split-line cache calculation.

- `minisort-test-pt-0019`: local evidence lacks raw backend logs, cache/DB snapshots, code diff, automated regression, and post-fix retest. Video frames support the UI split-line count context; formula/root-cause proof comes from source analysis.

## Same-SKU Split-line Lift Route Reorder Feeder Order Track Sync

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-lift-route-reorder-feeder-order-track-sync.md`

### First Checks

1. Confirm same-SKU split-line and lift-route trigger.
   - In `minisort-test-pt-0024`, the abnormal parcel had already gone through the lift module to the robot before the lift fault.
   - Source analysis says split-line efficiency optimization changed the parcel's possible destination track/layer.
2. Confirm feeder metadata synchronization.
   - After route order changes on the lift side, the feeder-side parcel order number and destination track/layer must be updated together.
   - Source resolution explicitly requires synchronizing the feeder parcel order number and target track/layer after step 4.
3. Inspect cache recalculation.
   - Later split-line cache recalculation stamps in-transit parcels with station ownership.
   - If feeder-side metadata still has the old order/layer sequence, cache redistribution can split the same order across both stations.
4. Compare expected and actual split.
   - Source expected distribution after recalculation: left `4[A,A,A]`, right `1[C]`.
   - Source abnormal distribution: left `4[A,A],2[A]`, right `2[A],1[C]`.
5. Separate nearby lift branches.
   - This is route/order metadata synchronization, not lift parcel double-count.
   - This is also different from child last-parcel recovery inheriting mother quantity without source-level order/layer analysis.

### Evidence

- Backend/frontend logs for route reorder, feeder parcel metadata update, split-line cache recalculation, and in-transit station marking.
- Lift-module/controller logs for parcel handoff to robot and the exception timing.
- DB/cache snapshots for feeder parcel order number, destination track/layer, order id, station marker, and split-line cache before/after recalculation.
- Code diff proving feeder-side order number and track/layer are synchronized after lift route reorder.
- Post-fix retest with the same split specification proving both sides no longer display the same JOB.

### Exclusions

- Do not route to lift parcel double-count unless the evidence says lift-module parcels are counted in both feeder-side and robot-side in-transit quantity.
- Do not route to child last-parcel lift recovery inheritance unless source lacks the route-order/track-layer synchronization analysis and mainly shows child task close/inherits mother quantity.
- Do not route to closed-mother repair stale task unless the mother side closed, repaired, and re-entered a previous task without scanning.
- Do not diagnose scanner/RFID first when the source analysis names route order and destination layer synchronization.
- Do not treat both-side JOB display as a generic UI refresh issue until feeder metadata and cache recalculation are checked.

### Examples

- `minisort-test-pt-0024`: source analysis says split efficiency optimization changed parcel delivery order after the parcel reached the lift module, but the feeder-side parcel order number and destination track/layer were not updated. Cache recalculation then incorrectly redistributed the order, causing both child and mother sides to display the same JOB. Screenshot shows both operation desks on SKU `123455` with inconsistent quantities.

- `minisort-test-pt-0024`: local evidence lacks raw logs, cache/DB snapshots, controller logs, source diff, and post-fix retest. Source text provides the analysis and resolution, while screenshot only confirms the visible UI symptom.

## Same-SKU Split-line LockMission Misses Order Group

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-lockmission-order-group-miss.md`

### First Checks

1. Confirm the business precondition.
   - Same SKU split-line or multi-piece delivery is active on both stations.
   - Mother side and child side share or transfer job ownership.
   - There is an in-flight parcel on the conveyor or lift when the popup closes.
2. Inspect order split and manual confirmation.
   - Local log screenshot shows `begin send orderSplitMsg data`.
   - It also shows `POST /api/order/manual-confirm-sort-specification HTTP/1.1` returning `200`.
3. Inspect parcel and mission lock flow.
   - The screenshot shows `parcel arrive`, `OnParcelArriveEvent`, and `parcel begin leave` for `M123-SITE-2-CONVEYOR`.
   - Mission creation enters `matchSpecialMultiBarcode` for barcode `111113`.
   - Logs show `mission-model: lock mission` and `product.productBarcodeList`.
4. Compare the current busy order group with the order query.
   - The screenshot shows `busyOrderGroup: 260325130824` and `siteUuid: M123-SITE-2`.
   - The failing query is filtered by `orderGroupUuid: 260325130824`, barcode `111113`, `needSerialNo`, and match fields.
5. Confirm the failure signature.
   - Logs show `order-model: errorReturn ORDER_NOT_FOUND_IN_ORDER_GROUP`.
   - Logs show `mission-model: create mission fail ... code: "ORDER_NOT_FOUND_IN_ORDER_GROUP"`.
   - Logs show conveyor-side `create mission fail` for barcode `111113`.

### Evidence

- Raw central-control logs around `2026-03-25 14:34:46~14:35:20`, not only screenshots.
- Order/order-group/mission DB snapshots before and after `orderSplitMsg`.
- UI state or frontend logs showing why the split-line popup closed.
- Source code for `matchSpecialMultiBarcode`, `lock mission`, `findValidOrder`, and split-line cache transfer.
- Post-fix retest proving the child side receives the intended jobs while the in-flight lift parcel still creates or recovers a mission.

### Exclusions

- Do not diagnose lift hardware first when logs show `ORDER_NOT_FOUND_IN_ORDER_GROUP` in mission creation.
- Do not diagnose scanner failure if the barcode is present in the mission query and order lookup.
- Do not route to full-box or exception-mouth branches unless the symptom includes full-box recovery or exception-mouth movement.
- Do not close from `Lockmission 失败` alone; require order group, barcode, site, and mission query context.
- Do not ignore the physical parcel on the lift; software ownership recovery must still clear or missionize that parcel.

### Examples

- `minisort-test-pt-0020`: in Mini Plus same-SKU split-line mode, the mother-side popup closed during delivery, the child side received all jobs, and a parcel remained on the lift with no robot pickup. Local log screenshot shows order split confirmation, then `LockMission` / `matchSpecialMultiBarcode` fails with `ORDER_NOT_FOUND_IN_ORDER_GROUP` for barcode `111113` under `busyOrderGroup: 260325130824`.

- `minisort-test-pt-0020`: no raw logs, DB snapshots, frontend state trace, source code diff, exact fix, or post-fix retest is local.

## Test-mode No Available Grid Feeder Stuck Unrecoverable

Knowledge file: `docs/minisort-test/knowledge/test-mode-no-available-grid-feeder-stuck-unrecoverable.md`

### First Checks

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

### Evidence

- Full backend/frontend logs around 2026-06-12 13:36:38 to 13:36:40 and subsequent wave close/recovery.
- DB/cache snapshots for grid occupation, wave task ownership, released grids, parcel UUID, lift target layer, and feeder/conveyor error state.
- Source diff for the test-mode abnormal-mouth fallback.
- Post-fix retest showing no-available-grid parcels go to abnormal mouth and feeder/conveyor recovers.
- Video/UI record of feeder stop and recovery behavior.

### Exclusions

- Do not route to M123 self-test grid cache mismatch unless DB/cache evidence shows grids exist but runtime cache cannot find them.
- Do not stop at "grid unavailable" after grids are released; inspect the already-started parcel flow and whether it reached a terminal state.
- Do not diagnose feeder hardware first when logs show `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` plus `onParcelBeginLeaveEvent in test mode fail`.
- Do not treat over-height recovery as proof of recovery; verify feeder/conveyor state and original parcel UUID.
- Exclude this branch only after proving no parcel was on the feeder/lift path when order creation failed.

### Examples

- `minisort-test-pt-0162`: source sequence restarts into report/no-scan mode while wave tasks occupy grids. Feeding reports grid unavailable; after closing the wave, feeder/conveyor remains stopped. Log screenshot shows `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` and `onParcelBeginLeaveEvent in test mode fail`. Source analysis says the parcel on the lift module did not complete the full feed flow; resolution is to send such parcels to abnormal mouth in test mode.

- `minisort-test-pt-0162`: no full log bundle, DB/cache snapshot, source diff, video, or post-fix artifact is local. Source says verification passed, but local proof is limited to visible text plus log screenshot.

## WINS/WRS Product And Barcode Route Configuration Drift

Knowledge file: `docs/minisort-test/knowledge/wins-wrs-product-barcode-route-config-drift.md`

### First Checks

- Confirmed branch: stale interface documentation.
  - `minisort-test-pt-0040` source says old product master and barcode/UPC sync addresses and request content became invalid.
  - The screenshot shows old paths `/databus/api/publish/tjqcs/syncMatBasicInfo` and `/databus/api/publish/tjqcs/synMatAliasCode`.
- Confirmed branch: active route keys are in WINS/WRS config.
  - The screenshot shows `WINS_URL=http://10.66.140.244:10021` and `WINS_ROUTES_BASE_PATH=/`.
  - Product master route is `WINS_ROUTES_SYNC_PRODUCT_BASIC_INFO=syncCommodityMessageFromWins`.
  - Barcode route is `WINS_ROUTES_SYNC_PRODUCT_BARCODES=syncCommodityBarcodeMessage`.
- Confirmed branch: product master endpoint can be restored from current config.
  - Source resolution says querying the config file's latest address made product master request normal.
- Blocked branch: barcode/UPC payload schema.
  - Source explicitly says barcode information request-body content still needs confirmation.

### Evidence

- Current deployed `.env` or config source for WRS/WINS integration.
- Product master and barcode/UPC HTTP method, path, body, response status, and response body.
- Backend logs for both sync routes.
- Version/deployment record showing when route names or request schemas changed.
- Updated external interface document or WINS owner confirmation for barcode/UPC payload.

### Exclusions

- Do not diagnose robot, feeder, scanner, grid, same-SKU, or locked-sowing logic when the evidence is only WINS/WRS interface configuration drift.
- Do not call barcode/UPC sync fixed after only product master sync succeeds.
- Do not compare old path names alone; resolve the effective endpoint from `WINS_URL`, `WINS_ROUTES_BASE_PATH`, and the route key.
- Do not publish internal IP/port values outside internal troubleshooting material.

### Examples

- `minisort-test-pt-0040`: Mini WRS product master sync and barcode UPC sync failed because old document addresses/request content changed. Screenshot links old product master `/databus/api/publish/tjqcs/syncMatBasicInfo` and barcode `/databus/api/publish/tjqcs/synMatAliasCode` to current WINS route config. Product master now routes through `syncCommodityMessageFromWins`, barcode through `syncCommodityBarcodeMessage`; source says product master request is normal after checking config, while barcode request body remains pending confirmation.

- `minisort-test-pt-0040`: no raw HTTP logs, request/response bodies, code diff, deployment record, or confirmed barcode/UPC payload schema is local.

## WRS Multi-piece Timeout Partially Rolls Back On-the-way Count

Knowledge file: `docs/minisort-test/knowledge/wrs-multi-piece-timeout-partial-on-the-way-rollback.md`

### First Checks

1. Confirm the WRS counter symptom.
   - The return-box detail table has `计划数量`, `剩余投递数量`, `在途中数量`, `已录入数量`, and `异常数量`.
   - Local screenshot `001-image-ef36aba9f353.jpg` shows `upc002`: plan `50`, remaining `24`, on-the-way `8`, recorded `18`, abnormal `0`.
   - Local screenshot `002-image-df0be4be6102.jpg` shows `upc002`: plan `50`, remaining `25`, on-the-way `7`, recorded `18`, abnormal `0`.
2. Distinguish timeout rollback from exception handling.
   - Source text says if a parcel does not fall into the box, after 4 minutes the on-the-way quantity should be added back to remaining delivery quantity.
   - This is not a batch exception flow and does not show negative remaining.
3. Inspect multi-piece rollback cardinality.
   - Expected rollback should match the timed-out in-transit quantity for the scan/batch.
   - Actual rollback only changes by 1 despite multi-piece in-transit quantity being 8 before rollback.
4. Check whether timeout logic is item-based while the UI/business operation is multi-piece.
   - A single timer/job may decrement only one `on_the_way_quantity` even when the scan or delivery operation reserved multiple units.
   - The code fix is not local, but source says the issue was resolved by code change.

### Evidence

- Raw WRS logs around scan success, on-the-way increment, 4-minute timeout, and rollback.
- API/DB snapshots before and after timeout for return-box detail rows.
- Source code diff for the timeout rollback fix.
- Whether multi-piece scan creates one logical parcel record with quantity > 1 or several parcel records.
- Post-fix retest showing all in-transit quantity returns to remaining quantity when parcels do not land in the box.

### Exclusions

- Do not route to WRS batch exception negative remaining unless the flow includes shortage/exception handling or `remaining=-1`.
- Do not diagnose scanner/RFID hardware first when UI counters already show successful scan and on-the-way increments.
- Do not diagnose robot dispatch first unless logs prove a valid still-live physical delivery for the remaining in-transit quantity.
- Do not accept total count equality as proof; verify the semantic state of `在途中数量` after timeout.

### Examples

- `minisort-test-pt-0027`: WRS return-box detail row `upc002` has plan `50`. Before timeout rollback it shows remaining `24`, on-the-way `8`, recorded `18`, abnormal `0`; after the timeout path it shows remaining `25`, on-the-way `7`, recorded `18`, abnormal `0`. Source says multi-piece delivery did not add all on-the-way quantity back to remaining, and the issue was resolved by code change.

- `minisort-test-pt-0027`: local evidence lacks raw logs, DB/API snapshots, source diff, exact quantity model, and post-fix retest proof.
