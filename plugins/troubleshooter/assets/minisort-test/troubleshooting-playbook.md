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

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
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

## Head-Heavy Item Belt-Edge Containment Failure

Knowledge file: `docs/minisort-test/knowledge/conical-screw-belt-edge-baffle-gap-jam.md`

### First Checks

### 1. Item admissibility

- Record item length, width/head diameter, shaft/body diameter, mass, center of
  mass, surface, rolling tendency, aspect ratio, and initial orientation.
- Compare those values with the approved feeder and robot item envelope.
- If no envelope exists, treat direct handling as unqualified rather than
  assuming ordinary rectangular-parcel behavior.

### 2. Media-bounded motion reconstruction

- Mark first visibility, pose change, edge approach, loss of view, final
  position, and retrieval.
- Separate direct observations from operator/source descriptions of an unseen
  interval. An earlier pose change plus a later jam position does not prove the
  connecting path when the camera misses it.
- Use a fixed calibrated view when lateral drift, guide contact, or actuator
  timing is the discriminating evidence.

### 3. End-to-end containment

- Map feeder belt, transfer interface, robot belt, throw boundary, retaining
  strips, side troughs, guards, actuator/drive envelope, and drop path.
- Measure each opening against every item feature and possible orientation.
  Include belt tracking, guide/strip deflection, assembly tolerance, vibration,
  and the dynamic transfer overlap.
- A retaining strip on one machine is not continuous containment if an
  unguarded discontinuity remains at the interface.

### 4. Physical escape versus actuator/control fault

- Prioritize the physical branch when media shows orientation instability and
  an edge-gap final state.
- Open motor/CAN/software branches only for baffle non-motion, wrong command
  timing/state, mapped CAN/SDO errors, abnormal current/torque, or motion
  profiles correlated to the escape.
- Final proximity to a source-named motor does not identify that component or
  prove it failed.

### 5. Containment design maturity

- Current operational containment may be a tray/carrier.
- A direct-handling redesign requires compatible retaining strips/guides on
  every relevant machine and a safe transfer overlap.
- Review new strips/guards for pinch, snag, collision, sensor occlusion,
  service access, cleaning, jam recovery, fastener retention, and dynamic
  clearance.

### 6. Validation

- Use the original risk item class and worst orientations, including
  head-leading/head-trailing and edge-biased placement.
- Cover normal and worst permitted belt speed, acceleration/deceleration,
  transfer direction, throw destination, load, and repeated cycles.
- Acceptance requires no uncontrolled rotation, escape, gap entry, drop, jam,
  unsafe contact, or abnormal actuator state. Record cycle/sample count and
  failures.

### Evidence

- Item dimensions, mass, center of mass, surface/friction, and supported-item
  specification.
- Belt width, speed and acceleration; side-gap, guide, retaining-strip, guard,
  actuator, and transfer-interface dimensions and tolerances.
- Fixed-camera video covering the complete pose-change-to-final-contact path.
- Belt/baffle commands and states, motor current/torque, and mapped errors when
  an actuator branch remains plausible.
- Feeder/robot guide design, installation photos, inspection measurements, and
  same-item before/after test matrix.

### Exclusions

- Do not generalize one screw/bolt sample to all parcels or all conical items.
- Do not claim an unseen edge-entry path was observed.
- Do not identify an adjacent component as a motor from position alone.
- Do not start with baffle CAN/SDO tuning unless non-motion or controller
  evidence supports it.
- Do not route an OmniSort Mini feeder/robot containment issue to
  `mantis-handling` merely because it is physical handling.
- Do not accept one-sided guidance as full transfer-chain containment.
- Do not claim a tray or dual-strip design fixed the issue without same-item
  retest evidence.

### Examples

- `minisort-test-pt-0103`: current source revision `169` reports a
  head-heavy/source-defined conical screw item rotating, slipping to the belt
  edge, and causing throw failure. The original video directly shows pose
  change around `0.50-1.15 s` and a later stationary side-gap position around
  `12.6-16.2 s`; two original images show the bolt/screw geometry and final
  head/shaft relationship at the edge boundary.

- `minisort-test-pt-0103`: the camera does not show exact gap entry or
  identifiable motor contact. Geometry, motion/command logs, feeder redesign,
  dual-strip installation, tray retest, and post-change direct-delivery test
  remain absent.

## Conveyor External Error Replay Force Unload

Knowledge file: `docs/minisort-test/knowledge/conveyor-external-error-replay-force-unload.md`

### First Checks

- Observed branch: feeder/conveyor disconnect and recover context.
  - The only image directly shows `2026-06-03T11:45:51.262000+0800..11:45:55.280000+0800`, including `K16A28MN` force-unload/status and dispatch lines, `M143-SITE-1-CONVEYOR: disconnect`, `recover`, `set errorCode by server: CONVEYOR_RECONNECTED`, and a yellow door-bulb change.
  - It does not show external error `0x06`, the 13:15 reset, boot replay, popup action, non-ending force unload, pause timeout, or a fix result.
- Source-claimed branch: central reset clears an error state retained by the feeder.
  - Source says staff reset at `13:15` without handling the force-unload popup.
  - Source analysis says central control cleared the disconnect-associated `外部错误0x06`, then feeder replayed it after startup into a consumer that no longer had a matching record.
- Source-claimed branch: unmatched recovery cannot close the force-unload lifecycle.
  - Source analysis says error recovery started force unload but could not end it because the live matching disconnect record was absent.
  - Confirm with event identity, boot/session epochs, producer/consumer state, acknowledgements, and force-unload end-condition logs.
- Protocol-design branch: stale/duplicate/live event classification across independent resets.
  - Give every external error a source equipment identity, generation/event ID, boot/session epoch, active/cleared state, and acknowledgement lifecycle.
  - Duplicate delivery must be idempotent; consumer reset must not silently discard a live fault; previous-boot suppression must not hide a still-active fault.
- Candidate-fix branch: the source lists three options but proves none as deployed.
  - Default-code substitution can create an unexplained popup.
  - Automatic five-second force unload can wrongly discard startup parcels or blur abnormal-chute behavior.
  - Embedded suppression of a previous-boot event is safer only if a current live fault is still detected, reported, and recoverable.

### Evidence

- Raw central-control log around `11:45`; the screenshot is right-cropped and does not expose complete payloads.
- Central reset/boot log around `13:15`, including error-state cleanup and boot/session identity.
- Feeder embedded persistence/replay log for `外部错误0x06`.
- End-to-end event identity: equipment, generation/event ID, boot/session epoch, acknowledgement, active/cleared state, and complete payload.
- UI operation record for popup bypass and the later recovery command.
- Complete force-unload start/progress/end-condition and pause request/response logs.
- Code/config/deployment version identifying the selected candidate solution.
- Controlled regression for central-only reset, feeder-only reboot, simultaneous reboot, live reconnect, first-five-second parcel, abnormal chute, duplicate delivery, and delayed acknowledgement.

### Exclusions

- Do not route to generic M111 conveyor-recovery race only from `Mini`, `供包机`, `恢复`, and `强排`; this is a MiniSort Test stale external-error replay case.
- Do not call the cross-reboot replay/root-cause chain observed; it is source analysis without reset/boot logs.
- Do not equate `CONVEYOR_RECONNECTED` with `外部错误0x06`; the image shows only the former.
- Do not treat the vanished popup as recovery; it can indicate consumer-state cleanup.
- Do not diagnose feeder motor or belt hardware before aligning the current event generation, recovery state, and command/ACK logs.
- Do not choose central-control auto force-unload as a final fix without checking abnormal-mouth force-unload behavior, because source warns parcels delivered within 5 seconds after startup can be force-unloaded incorrectly.
- Do not choose a default-error-code popup fix as final if product behavior requires no unexplained popup after normal reboot.
- Do not suppress all previous-boot errors; prove a genuinely active fault remains visible and recoverable.
- Do not call any candidate deployed or durable without version and regression evidence.

### Examples

- `minisort-test-pt-0070`: source reports force unload after a reset boundary and analyzes it as central cleanup plus feeder replay of old `0x06`. The image independently confirms only a short `M143-SITE-1-CONVEYOR` disconnect/recover/`CONVEYOR_RECONNECTED` and dispatch context around `11:45:51..11:45:55`.

- `minisort-test-pt-0070`: exact replay, error ownership, event generation, force-unload end failure, pause-timeout linkage, selected fix, deployment, and regression remain unproven.

## Cross-Site Shuttle Dispatch Info Stale After Force Throw

Knowledge file: `docs/minisort-test/knowledge/cross-site-shuttle-dispatch-info-stale-after-force-throw.md`

### First Checks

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

### Evidence

- Raw logs around `LOAD_NO_ITEM_DETECTED`, force-throw recovery, station `clear mission`, `dispatchShuttleInfo`, and `tryToLetOtherSiteShuttleLeave`.
- Raw logs around `dispatchingShuttleOnShuttleArrive`, `oppositeSiteParcel`, `oppositeParcelDestinationInArea`, area/target inputs, `there is no mission at site`, and the first reason-coded yield/standby action after force-throw completion.
- Raw logs around `unsetDispatchShuttleInfoByTrackName`, `unsetDispatchShuttleInfo`, empty `shuttleUuid`, and `setDispatchShuttleInfo error`.
- Site/shuttle cache or DB snapshots for both stations before and after force-throw recovery.
- Authoritative repository diff, commit, review, and test for the source-attached `Object.values` to `Object.entries` correction.
- Exact application build/configuration proving whether the shown old or corrected implementation was deployed during the event and during retest.
- Retest showing the first post-recovery cross-site request immediately sends the shuttle without waiting for a later parcel, timer, or dispatch cycle.
- Video only if robot identity, station/track, and clock can be correlated with logs; use sampled physical blockage as context, not predicate proof.

### Exclusions

- Exclude scanner/barcode root cause when `add-barcode`, `lock-mission`, and destination selection succeeded for the same barcode.
- Exclude physical robot no-motion if later logs show valid `goto load point`, target command, and `arrive_site`; the issue may be delayed dispatch caused by state gating.
- Do not treat `10:06:12` as the start of no-motion in this case; it is K02A11MN's logged site-1 arrival.
- Exclude generic locked-sowing count bugs unless the primary symptom is quantity/accounting mismatch.
- Exclude dirty-grid/standby-offset mismatch unless command offsets or odom prove the robot was sent to the wrong coordinate.
- Do not rely on videos that cannot identify the robot, station, direction, and clock; sampled aisle blockage and operator narration are context, not scheduler-predicate proof.

### Examples

- `minisort-test-pt-0069`: K02A11MN reports `LOAD_NO_ITEM_DETECTED` and force-throw recovery on station 1. K02A11MN is sent to station 2 for a B3 parcel. Station 1 then scans barcode `111115`, locks mission `6895022926312073.8` to `M123-WALL-B-3` / `B3-3` and shuttle K02A11MN, but `tryToLetOtherSiteShuttleLeave` is blocked at `10:05:46.936` by stale HT3 `dispatchShuttleInfo` still containing K02A11MN. The mission carries `shuttleUuid: undefined` and `setMissionToTargetShuttle` has no target shuttle. A later station-2 dispatch cycle causes the site-1 command at `10:06:10.366` and arrival at `10:06:12.080`, delays of `23.430s` and `25.144s`.
- `minisort-test-pt-0067`: site 1 locks B3 parcel `111115` to K02A11MN, then K02 hits `LOAD_NO_ITEM_DETECTED`. Site 2 locks B0 parcel `123455` to SRW400 2.0.0, but SRW400 gets `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME` / `setMissionToTargetShuttle: no targetShuttle`. After forced-unload recovery, the callback executes with opposite parcel `1778747546760-2`, but `oppositeParcelDestinationInArea:false` and incomplete target context lead to area/no-mission wait branches and no yield action. Only new site-1 parcel `1778747611660-4` makes K02 leave, after which SRW400 receives mission `9977066343627132.2`.
- `minisort-test-pt-0068`: K02A11MN's real `LOAD_NO_ITEM_DETECTED` is at `10:04:34.981`; a force-throw starts at `10:05:18.449` and completes at `10:05:28.653`. Site 1 then calls by-track cleanup with an undefined UUID and leaves K02A11MN in HT3 dispatch info. Site 1 parcel `1778810744289-2` is blocked at `10:05:46.936`; only after a later site-2 parcel/mission cycle does K02A11MN receive the site-1 command at `10:06:10.366` and arrive at `10:06:12.081`. The attached code comparison explains the empty UUID: the old path drops the map key with `Object.values`, while the proposed path preserves it with `Object.entries`.

- `minisort-test-pt-0069`: no source diff, cache snapshot, application build, or post-fix retest is local. The source title's cleanup diagnosis remains a claim at function level, and the later video does not identify K02A11MN or HT3 state.
- `minisort-test-pt-0067`: no source diff, effective build, cache/predicate snapshot, raw dispatchSocket export, or post-fix retest is local. Full-span/dense video sampling and ASR corroborate the operator sequence and physical blockage context, but do not identify aisle robot IDs or prove HT3 predicate state.
- `minisort-test-pt-0068`: the source-attached code comparison has no repository, commit, deployed-build, or test metadata; no authoritative cache snapshot or post-fix replay is local. Full-span five-second sampling, full-clip one-second dense sampling, selected original frames, and bounded ASR corroborate the staged physical sequence and UI exception, but not the in-memory dispatch map or synchronized robot identity.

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

## Full-Box Recovery Slow Move And Effective-Parameter Ordering

Knowledge file: `docs/minisort-test/knowledge/full-box-exception-unload-delayed-move-slow-run.md`

### First Checks

1. Reconcile workflow, identity and clocks.
   - Record station/library, full-box mission, operator recovery action, robot ID, move sequence and target.
   - Align central `+0800`, profile timestamp, robot inner clock, uptime and video; do not assume an eight-hour offset without proof.
2. Quantify effective movement.
   - Use position delta and duration, then compare with `MOVE_EVENT` speed and target completion.
   - Do not compare command `speed 4` and event `0.056` numerically until units/scaling are documented.
3. Trace the command end to end.
   - `business recovery -> central command/seq -> ACK -> robot parse/queue -> state entry -> parameter update -> drive write/readback -> movement-start consumption -> effective velocity -> progress -> completion`.
   - One plausible payload and ACK do not prove robot effective state.
4. Reconstruct prior-terminate/new-move ordering.
   - Preserve preceding event 19, terminate, ACK, idle, new move call, position update, speed write, movement-start enqueue/consume and first progress sample.
   - Instrument enqueue and execution times, not only log-print order.
5. Prove or reject stopping-speed overwrite.
   - Capture effective speed before/after pre-arrival, new parameter application and movement-start.
   - Compare event-order permutations or add an A/B guard that applies parameters after movement-start without changing values.
6. Validate PDO/SDO semantics.
   - Record object/index/sub-index, source writer, units/conversion, write result, readback and subsequent writers.
   - Equal numeric values exclude only a visible value mismatch in the captured pair.
7. Check competing speed-limit branches.
   - Safety/obstacle/limit state, localization quality, current/torque limit, brake behavior, drag and mechanical constraint.
8. Close with deployed evidence.
   - Tie exact code/commit/build/firmware and deployment to repeated before/after full-box recovery.
   - Regress normal moves, pre-arrival transitions, other exception-mouth routes and unaffected robots/sites.

### Evidence

- Raw central/Zigbee, robot, motion-module, PDO/SDO and analyzer logs for the complete window with authoritative clock mapping.
- Command and event units/scaling/sign semantics; move target and effective velocity readback.
- Prior terminate, new move, callback enqueue/execution, parameter update, drive write/readback and movement-start consumption timeline.
- PDO/SDO object/index/sub-index, writer, return status, readback and subsequent overwrites.
- Safety, obstacle/limit, localization, current, torque, brake and mechanical-state telemetry.
- Exact module path, code diff/commit, firmware/build, deployment target and rollback.
- Repeated before/after full-box recovery plus normal-route regressions with calibrated speed/target acceptance.

### Exclusions

- Do not use generated alt-text year or caption `机器人速度为5`; direct pixels show approximately -0.055/-0.056.
- Do not declare central control fully correct from one truncated command screenshot.
- Do not compare command 4 and event 0.056 as the same unit without documented conversion.
- Do not treat equal PDO/SDO 4753 values as effective-state or timing proof.
- Do not treat the whiteboard as raw chronology or confirmed root cause.
- Do not quantify M004L speed from the panning video alone.
- Do not exclude safety/localization/current/torque/mechanical limiting without telemetry.
- Do not merge with full-box trigger-count CAN mapping or locked-sowing quantity branches when the symptom is physical movement speed.
- Do not call delayed parameter application a verified fix without exact deployment and post-fix acceptance.

### Examples

- `minisort-test-pt-0052` confirms a `seq 984` path with effective motion around 0.056 units/s for approximately 45.715 seconds after a prior terminate/new-move transition. It confirms the diagnostic pattern, not the source-proposed ordering root cause.

- `minisort-test-pt-0052` lacks raw complete chronology, units, effective readback, drive-object identity, code/build/deployment proof, competing-limit telemetry and post-fix regression.

## Full Box Trigger Number CAN Gateway Mapping

Knowledge file: `docs/minisort-test/knowledge/full-box-trigger-num-can-gateway-mapping.md`

### First Checks

### 1. Central UI And Request Orchestration

- Measure request count, timeout, retry interval, and whether requests are
  serialized. Per-sensor retries can accumulate into minute-scale page load.
- Preserve the first request, last retry, final result, and user-visible error.
- A transparent card is a state-loading symptom, not by itself a styling bug.

### 2. Source Configuration Schema

- Compare watcher-state rows and trigger-count rows separately.
- For every wall/bin, verify the trigger-count row has the expected function,
  `-trigger-num` Physical Location ID, and unsuffixed MQTT topic.
- Compare against the product/project schema version; do not infer the
  pre-fix row from a corrected workbook.

### 3. CAN Gateway Mapping Generation

- Regenerate mapping from the reviewed source configuration.
- Verify representative topic, node, OD index, and sub-index identities, not
  only aggregate row counts.
- Capture generation errors and the generated output from the event-aligned
  gateway version/configuration.
- Historical topic/OD rows prove only that a mapping shape once existed; they
  do not prove the current project state.

### 4. Central Import And Runtime Registration

- Reimport the matching allCan configuration only after gateway generation is
  known good.
- Verify exact request topic, response topic, correlation/hook registration,
  payload, timeout, and final response.
- `responseTopicHookQueueMap not found` is an application registration or
  mapping-state signal. It is not evidence of IP, broker, or physical network
  failure without connectivity symptoms.

### 5. Physical And Interlock Collateral

- Align wall/door identity before combining a door failure with the full-box
  branch.
- When a lock request returns `DOOR_IS_OPENED`, verify the door-state sensor,
  cart-in-position state, and actual door before replacing lock hardware.
- Urgent-stop failures observed in the same screenshot remain separate until
  a shared timestamped cause is shown.

### Evidence

- Before/after configuration rows or an exact schema diff.
- Gateway version/config identity and event-aligned mapping-generation output.
- Representative mapping identities and aggregate consistency checks.
- Raw central-control request, response, retry, and hook-registration logs.
- Final MQTT proof for both query/edit and actual full-box triggering.
- Same-condition post-fix regression after restart/reimport.

Count equality, workbook correction, successful import, or a route hit is not
runtime closure by itself.

### Exclusions

- Do not route this to workstation WLED/HLED from a stale module label.
- Do not call it frontend styling while import/query state is incomplete.
- Do not use watcher-state success as trigger-count success.
- Do not treat mixed-year or non-event-aligned gateway logs as fix proof.
- Do not classify missing response-hook registration as network outage without
  broker reachability, disconnect, latency, or packet evidence.
- Do not call `ELECTROLOCK_LOCK_FAIL` a mechanical lock fault when the same
  response says `DOOR_IS_OPENED`.
- Do not close after editing XLSX or matching table counts; require runtime
  request/response and trigger evidence.

### Examples

`minisort-test-pt-0053` showed minute-scale page loading, missing imported wall
counts, and a silent A0 edit failure. Corrected A/B-0 and A/B-3 workbooks each
contain 40 watcher rows and 40 trigger-count rows with systematic
`-trigger-num` Physical Location IDs. The source attributes the failure to the
missing suffix and missing gateway support, then reports recovery after gateway
configuration change and mapping refresh.

The observations independently confirm abnormal UI/import state, repeated
trigger-number queries, corrected target schema, missing cart response hooks,
and A/B open-door interlock responses.

For `minisort-test-pt-0053`, the remaining evidence boundaries are:

- the before-fix workbook is missing;
- the exact publish-failure line is source-reported, not available as raw log;
- the supplied gateway archive's 2026 segment is heartbeat-only, while its
  full-box mapping rows are historical 2023 data;
- gateway `V3.0.12`, mapping-count reports, and final MQTT recovery proof are
  unavailable;
- the body names C/D door failure while images identify A/B.

Therefore the configuration/mapping diagnosis is a source-supported working
conclusion, not an independently reconstructed root cause or verified durable
fix.

## MiniSort IO Address Table CAN Termination Ambiguity

Knowledge file: `docs/minisort-test/knowledge/io-address-table-can-termination-ambiguity.md`

### First Checks

1. Documentation/topology ambiguity first.
   - Termination state is omitted.
   - Same-line nodes are split across sheet names.
2. Physical topology is open.
   - Endpoint and intermediate-node roles are absent.
   - A table or photograph cannot establish actual wiring order.
3. CAN failure is a downstream possibility, not a finding.
   - Incorrect termination can cause instability, discovery, heartbeat, or SDO
     symptoms.
   - None is demonstrated here.
4. Documentation closure is open.
   - The source proposes a change but supplies no revised file or validation.

### Evidence

- Revised spreadsheet or before/after diff showing the applied change.
- Authoritative `1*9352 BUS-1` wiring/topology with endpoint roles.
- ALLCAN-4 switch-position legend for termination enabled/disabled.
- De-energized resistance measurement and, when symptoms exist, node-scan and
  CAN evidence.
- Field-debug confirmation that the revised instructions remove ambiguity.

### Exclusions

- Do not claim CAN failure without heartbeat, SDO/NMT, capture, node-scan, or
  electrical evidence.
- Do not claim which switch position is on/off from the equipment photo.
- Do not declare separate buses from `9352-1`/`9352-2` or sheet suffixes alone.
- Do not treat equipment-layout images as wiring topology.
- Do not treat the source's proposed fix as a verified published revision.
- Do not confuse the unrelated lift-resistor over-temperature IO item with CAN
  termination.

### Examples

- `minisort-test-pt-0004`: revision 253 and the recovered V01 workbook confirm
  that `BUS-1-1` and `BUS-1-2` are separately presented while their cells assign
  both to `1*9352 BUS-1`. V01 has no termination-state instruction. The source
  therefore supports documentation ambiguity, not a measured CAN fault.

- `minisort-test-pt-0004`: revised-document publication, switch-position
  semantics, physical endpoint order, electrical measurement, and field
  validation remain unavailable.

## Locked Robot Blocks System Shutdown

Knowledge file: `docs/minisort-test/knowledge/locked-robot-blocks-system-shutdown.md`

### First Checks

1. Confirm this is a shutdown workflow/state issue.
   - Correlate the operator click, UI request/response, backend request ID, and shutdown-state transition.
   - A responsive UI proves only that the frontend/session remains available; it does not prove the backend accepted shutdown.
2. Check robot lock state.
   - Identify locked robot IDs, lock owner/reason, persistence or lease/TTL, and whether the lock is manual, test-mode, reservation, or safety state.
   - Determine whether locked robots are excluded from dispatch but still counted in all-robots-stopped/parked/offline barriers.
3. Check robot state consistency.
   - Compare lock state, registration state, availability, current mission, target, and park/stop acknowledgement for each robot.
   - Treat `初始化`, offline, emergency, mission-held, and locked as separate states until logs show their relationship.
4. Check product behavior policy.
   - Verify the specified behavior: reject with a named blocker, safely release eligible locks and park, or enter a documented safe forced-shutdown path.
   - A silent wait is a product/observability defect even when the lock is a valid safety precondition.
5. Validate the fix by reproduction.
   - Cover no lock, one locked robot, multiple locks, stale lock, initializing robot, offline robot, and repeated/idempotent shutdown requests.
   - Verify terminal state or a bounded, actionable rejection; confirm locks/reservations are neither leaked nor released unsafely.

### Evidence

- Backend shutdown logs from the exact click time.
- UI/API request ID, response, retry, timeout, and operator-visible message.
- Robot lock/unlock event logs, lock owner/reason/lease, locked robot IDs, and caller.
- Robot registration, availability, mission, stop/park acknowledgement, and lock timeline.
- Shutdown state-machine or scheduler barrier logs naming every unmet precondition.
- Product requirement for shutdown behavior when robots are locked.
- Post-fix retest showing either completed shutdown or a clear actionable prompt.

### Exclusions

- Do not exclude power-control failure solely because the UI is responsive; lower its priority until logs prove shutdown reached the power-off command.
- Exclude generic robot offline branch unless the locked robot is also disconnected or heartbeat-lost.
- Exclude CAN/embedded root cause until logs show command delivery, state-machine, heartbeat, or actuator errors.
- Exclude normal shutdown delay only after checking whether the same robot remains locked/initializing across the waiting period.
- Do not remove the lock-state precondition from the diagnosis; this case is about shutdown under locked-robot state.
- Do not infer lock state from a grey `初始化` badge. The case screenshot has no lock indicator and is byte-identical to a separate registration-failure case.
- Do not promote the source title's `代码逻辑问题` or the source analysis to a confirmed code path without shutdown logs, code/diff, and a post-fix retest.

### Examples

- `minisort-test-pt-0065`: source says MiniSort Pro self-test mode locked other robots, ran for 2 minutes, then shutdown at `2026-05-06 15:29` failed. Source analysis names `M002L` and unsupported lock handling. The `16:07:55` screenshot separately shows a responsive UI and `M002L` as grey/initializing; it does not show lock state or shutdown acceptance.

- `minisort-test-pt-0065`: shutdown request/response, lock owner/event, barrier trace, exact code path, intended policy, fix, and post-fix retest are unavailable; the exact screenshot is also used by `m002-pt-0066`, whose separate registration evidence warns against equating `初始化` with lock.

## Locked-Sowing Allocation Does Not Exclude Fresh In-Transit State

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-allocation-in-transit-count-not-excluded.md`

### First Checks

1. **Snapshot freshness / TOCTOU**
   - Allocation inputs were captured when the UI showed `1/76` and reused after it changed to `2/76`.
   - Confirm-time recomputation or optimistic version validation is missing or ineffective.
2. **In-transit state membership**
   - Feeder, lift, robot, reserved, abnormal, or force-discharge states are omitted or double-counted.
   - A parcel changes owner/stage without atomic removal from the previous bucket.
3. **Count formula**
   - Total, completed, locked, reserved, abnormal, and in-transit terms use inconsistent signs or data sources.
   - Allocation and one-side-close redistribution use different formulas.
4. **Pool versus active-work semantics**
   - An in-transit parcel is correctly excluded from new allocation but incorrectly deleted from active ownership or the displayed unfinished count.
   - The denominator and numerator consume different parcel-lifecycle snapshots.
5. **Close/reopen reconciliation**
   - One-side close publishes a stale aggregate and later bin-drop callbacks do not refresh it.
   - Reopen or a second close forces a fresh calculation from a newer state/version.
6. **Split remainder**
   - The allocatable pool is correct, but odd-unit ownership for a 50%/50% split is wrong or undocumented.
7. **Validation and mutation atomicity**
   - The in-delivery warning may occur after mutation or on a separate path.
   - A rejected operation may still change persisted allocation or cache state.
8. **Cache/version propagation or UI rendering**
   - Persisted allocation may be correct while one station renders stale data.
9. **Recovery transition**
   - Force discharge or pickup-failure recovery does not reconcile parcel membership exactly once.

Investigate in that order. Do not begin with scanner or robot hardware when the evidence is a post-allocation count mismatch.

### Evidence

- Frontend request/response and backend service logs for one allocation operation.
- Modal-open and confirm snapshot/version, plus pre/post persisted readback and cache versions.
- Parcel-level feeder/lift/robot/station/destination/abnormal/force-discharge state ledger.
- Exact definitions for the locked-count numerator and denominator.
- Formula or code/config diff, deployment evidence, and synchronized post-fix regression results.
- Explicit odd-remainder policy and no-mutation-on-warning transaction proof.

### Exclusions

- Do not diagnose robot hardware failure merely because a parcel is on a robot.
- Do not diagnose scanner failure when both desks show the same SKU and the mismatch appears after allocation.
- Do not equate `1/76` or `2/76` with exact in-transit quantity until field semantics are documented.
- Do not infer transaction abort from the warning text.
- Do not accept odd rounding until the allocatable pool and remainder policy are both proved.
- Do not call the source-proposed subtraction a confirmed fix without code/config diff, deployment evidence, and a synchronized post-fix retest.
- Do not equate "exclude in-transit from allocatable" with deleting in-transit
  parcels from ownership or active-work display.
- Do not infer that persistent `0/41` is backend-only or UI-only before
  comparing ledger, DB/cache, API, and projection versions.
- Do not use the later `0/19 + 0/20 -> 0/39` result as proof that the first
  close path was correct.
- Keep WRS timeout rollback, abnormal-mouth ownership, close-site feedback ordering, dual-exception preallocation shift, and full-box slow movement on their separate routes.

### Examples

- `minisort-test-pt-0046`: the UI chronology directly shows modal-open `1/76 -> 2/76`, the in-delivery warning, post-confirm `0/37 + 0/38`, then peer `0/74` after station 1 unlocks. This confirms the visible count mismatch and one-item reconciliation pattern, not its backend cause.
- `minisort-test-pt-0047`: the reviewed recording directly shows
  `0/21 + 1/21 -> 0/21 + 2/21 -> 0/21 + 3/21`, first close to peer `0/41`,
  persistence through `30.25s`, reopen to `0/19 + 0/20`, and second close to
  peer `0/39`. It confirms the UI chronology and arithmetic contrast, not the
  source-reported physical parcel state or backend cause.

- `minisort-test-pt-0046`: snapshot freshness, field semantics, exactly-once parcel membership, formula, warning atomicity, persisted result, and source-proposed fix remain unverified.
- `minisort-test-pt-0047`: field definitions, physical parcel state, stable
  identities, first-close/reopen versions, callback outcomes, redistribution
  data source, implementation change, deployment identity, and post-fix retest
  remain unresolved.

## Locked-sowing Close-site Clear-pool Feedback Order

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-close-site-clear-pool-feedback-order.md`

### First Checks

1. Separate the three state layers.
   - Record mode-enabled, locked barcode/count assignment, and deliverable/remaining accounting independently for every site.
   - Case `0045` directly shows peer mode enabled while peer assignment disappears.
2. Reconstruct the cross-site transition.
   - Correlate close receipt, source remaining quantity, every pool clear, eligible-peer selection, feedback/merge, lock assignment, persistence, and UI publication by operation ID and generation.
3. Check global mutation order.
   - The old screenshot shape calls `clearProductBarcodePool()` and can immediately await `feedLockModelBack(barcodePool)` inside one site iteration.
   - The proposed shape clears participating pools and builds `feedBackList`, then performs feedback in a second loop.
   - Require all clears to finish before the first feedback reads shared state.
4. Check snapshot semantics.
   - Saving `const barcodePool = productBarcodePool` does not prove a value snapshot. If clear mutates the object in place, feedback may receive an emptied or stale reference.
   - Verify clone/immutability and log a pre-clear snapshot identity/hash.
5. Check target cardinality.
   - The shown feedback loop contains `break`; it processes only the first eligible entry.
   - Prove exactly one peer is a product invariant, or handle zero/one/many targets explicitly.
6. Check transaction and retry behavior.
   - Partial clear, duplicate close, concurrent close, stale generation, or retry can expose mixed station state or double-merge quantity.

### Evidence

- Frontend/backend logs for close, prompt, `clearProductBarcodePool`, `feedLockModelBack`, target selection, versions, writes, and commits.
- Before/after cache or DB snapshots for each site's pool, locked barcode/count, remaining quantity, and mode flag.
- Complete source file/function/caller and proof of value-copy or reference semantics for `barcodePool`.
- Contract for `feedLockModelBack`, `sortModelIsFromLock`, `break`, and more-than-two-site topology.
- Deployment identity tying the change to `mini-v2.2.2-6-ge18663d6` or a later build.
- Same-state post-fix replay proving inherited quantity, persistence, retry safety, and no peer assignment clear.

### Exclusions

- Do not say both mode toggles turn off; the reviewed peer remains mode-enabled while its assignment clears.
- Do not diagnose scanner/RFID when barcode assignment succeeds before the close transition.
- Do not diagnose robot dispatch without robot/task evidence.
- Keep allocation-time in-transit mismatch (`0046`), abnormal-mouth exclusion (`0048`), and dual-exception ownership shift (`0049`) on their distinct routes.
- Do not say `feedBackList` feeds all peers when the visible code contains `break`.
- Do not call the proposed change deployed or fixed without runtime and post-fix proof.

### Examples

- `minisort-test-pt-0045`: video directly shows desk 2 close followed by peer desk 1 losing `111114 / 0/5` while desk 1's locked-sowing mode remains enabled. The original code screenshot directly shows interleaved clear/feedback versus a two-phase list and a first-target `break`.

- `minisort-test-pt-0045`: source `1/2 + 2/18` scenario, backend mutation order, pool snapshot semantics, more-than-two-site behavior, exact deployed code, inherited quantity, persistence, and post-fix result remain unverified.

## Locked-Sowing Dual Exception Recovery Shifts Station Ownership

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-dual-exception-recovery-preallocation-count-shift.md`

### First Checks

1. Confirm the exact dual-recovery sequence.
   - Record both station IDs, SKU, numerator/denominator values, exception types, and popup times.
   - In `minisort-test-pt-0049`, original video shows `0/2 + 0/8`, then `1/2 + 1/8`, both popups, `0/3 + 1/8` after station 1 recovery, and `0/3 + 0/7` after station 2 recovery.
2. Test the station-ownership invariant before aggregate arithmetic.
   - Compare the ordered pair `(station1Qty, station2Qty)` and parcel-owner set after every recovery step.
   - `2 + 8 == 3 + 7` does not make the recovery correct.
3. Test for a non-commutative aggregate/peer-state read.
   - Replay both recovery orders from the same snapshot.
   - The source claims the first side is derived from total deliverable quantity minus the later side's mutable quantity while an in-transit unit remains there; treat this as a hypothesis until logs or code identify the read and writer.
4. Inspect per-side allocation snapshots and state ownership.
   - Trace pre-allocated, in-transit, grid-arrived/completed, abnormal, recoverable, and deliverable states by parcel ID and station ID.
   - Check whether recovery uses the station's own immutable/versioned snapshot or rebalances from peer live state.
5. Inspect concurrency, retries, and versions.
   - Correlate popup generation, operator action, API receipt, state version read, write/commit, cache publication, and UI refresh.
   - Check duplicate callback idempotency, stale-version rejection, partial commits, and retry reconciliation.
6. Separate UI, cache, and persistence.
   - The video proves the displayed transition, not the backend formula, persisted owner, or deployment of a fix.

### Evidence

- Frontend and backend logs with station, SKU, parcel, exception, allocation, and recovery operation IDs.
- State reads/writes with versions and commit results for both recovery orders.
- DB/cache snapshots of per-station pre-allocation, in-transit, completed, abnormal, recoverable, deliverable, and parcel owner.
- Definitions for the displayed numerator and denominator at each transition.
- Source diff and deployed build showing the actual rollback source and idempotency/version behavior.
- Post-fix video/log regression for both orders and single-side recovery.

### Exclusions

- Do not diagnose scanner hardware from `扫码失败:111112`; it does not explain a conserved-total cross-station ownership transfer.
- Do not infer backend event or commit order from popup order alone.
- Do not call `aggregate - peerCurrentQty` the confirmed implementation without logs or code.
- Do not call the source's pre-allocation proposal a verified fix without a source diff, deployed build, and post-fix regression.
- Keep `minisort-test-pt-0046` separate: it is allocation-time in-transit exclusion (`0/37` vs `0/38`), not ordered dual recovery (`0/2 + 0/8 -> 0/3 + 0/7`).
- Do not close the incident because the aggregate denominator remains 10.

### Examples

- `minisort-test-pt-0049`: revision 239 and the current source-visible MP4 were reviewed. Video directly shows the two station popups, the expected baseline `0/2 + 0/8`, the second-cycle `1/2 + 1/8`, station 1 recovery producing `0/3 + 1/8`, and station 2 recovery producing `0/3 + 0/7`. The source claims a later-side in-transit unit and proposes per-side pre-allocation rollback; neither the exact formula nor the fix is independently verified.

- `minisort-test-pt-0049`: no service logs, operation/version trace, DB/cache/parcel ledger, field definitions, source diff, deployed build identity, reverse-order regression, or post-fix retest is available.

## Locked-Sowing Full-Box Abnormal-Mouth Post-Recovery Count Excess

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-full-box-abnormal-mouth-forced-refresh-count-increase.md`

### First Checks

1. Confirm the post-event UI symptom.
   - Preserve station, SKU, locked-sowing state, popup reason, robot, wall/grid, count vector, and source timestamp.
   - A `1/60` screenshot proves the displayed post-state, not how it was produced.
2. Reconstruct the full recovery transaction.
   - Correlate full-grid detection, popup creation, operator recovery, parcel-state changes, abnormal-mouth acknowledgement, quantity reconciliation, projection refresh, commit, cache publication, and UI refresh.
   - Use station, parcel, exception, and operation IDs plus state versions.
3. Check parcel membership exactly once.
   - Separate first belt, lift, robot, abnormal mouth, completed, recoverable, locked, and total-delivery memberships.
   - Derive counters from parcel identities rather than independently incrementing projections.
4. Test premature projection and reconciliation order.
   - The source attributes the excess to forced locked-sowing refresh while another parcel is between first belt and lift.
   - Retain that as a high-value hypothesis until logs, state snapshots, or code prove the refresh and membership used.
5. Test duplicate, retry, and stale-version branches.
   - Recovery and refresh must be operation-ID idempotent.
   - Reject or reconcile stale versions and retries after partial commit.
6. Check publication-layer divergence.
   - Compare persisted ledger, service cache, API response, and browser state before calling the counter fixed.

### Evidence

- Frontend/backend logs for the popup, recovery action, parcel transition, abnormal-mouth acknowledgement, reconciliation, refresh, commit, cache publication, and UI update.
- Operation, exception, station, parcel, robot, wall/grid, and version identifiers across those events.
- DB/cache snapshots and a parcel ledger for first-belt, lift, robot, abnormal-mouth, completed, recoverable, locked, and total-delivery memberships.
- Authoritative numerator/denominator and total-delivery-count field definitions.
- Source diff, deployed build identity, and proof of any Toast behavior.
- An end-to-end post-fix retest proving station 2 remains `0/60`, aggregate totals are correct, and every parcel is counted exactly once.

### Exclusions

- Do not route to `full_box_exception_unload_delayed_move_slow_run` unless physical robot speed toward the abnormal mouth is the symptom.
- Do not route to full-box trigger-count configuration unless the failure is missing or failed trigger-number configuration.
- Do not diagnose scanner hardware from same-SKU/barcode text without scanner I/O evidence.
- Do not claim the video shows a first-belt/lift parcel, forced refresh, abnormal-mouth delivery, total-count increase, or the `0/60 -> 1/60` transition.
- Do not treat popup disappearance or a Toast as backend commit/reconciliation proof.
- Do not call refresh suppression, abnormal-mouth retrieval, and rescan a verified fix without code, deployed-build, and post-fix evidence.

### Examples

- `minisort-test-pt-0051`: the current source-visible video directly shows the full-grid-unavailable popup and the post-event count vector `0/59 + 1/60`; `1/60` remains stable after the popup disappears.

- The source expects `0/60` after abnormal-mouth recovery and attributes `1/60` to forced refresh while another parcel is between first belt and lift.
- The source proposes suppressing refresh, retrieving abnormal-mouth quantity, rescanning, and adding a Toast.
- The actual writer, formula, event order, parcel membership, total-count change, code change, deployment identity, and post-fix outcome are unknown.

## Locked-sowing Count Reconciliation Across Site Close And Abnormal State

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-start-quantity-abnormal-mouth-exclusion-missing.md`

### First Checks

1. Confirm the count semantics and transaction.
   - Define the producer and meaning of `锁定数 x/y`, including numerator `x` and denominator `y`; do not infer one from the other.
   - Bind allocation, site close, feeder drop, scan, task/device command, persistence, cache, and UI events by operation ID, parcel ID, site, barcode, order group, and generation.
2. Reconcile parcel memberships.
   - Build identity sets for candidate, per-site locked/assigned, completed, in-flight, abnormal-mouth unresolved/resolved, closed-site remainder, and eligible deliverable.
   - Require each parcel to occupy exactly one active counted membership.
3. Test the source-proposed branch.
   - Determine whether abnormal-mouth unresolved parcels were included in the eligible denominator.
   - Require authoritative parcel rows, state semantics, and the exact count query; do not use `specification = 4` as a parcel count by assumption.
4. Test competing branches.
   - Site 1's feeder parcel may have remained or transferred twice during close.
   - Allocation/close/abnormal events may have used stale versions or wrong recompute order.
   - Barcode/order-group/site/package/second-match scope may have admitted wrong rows.
   - Persistence, service cache, and browser projection may disagree.
   - The scan can be rejected by an independent business guard.
5. Separate global and local stop states.
   - Correlate service state, task state, command/acknowledgement, device telemetry, and physical movement.

### Evidence

- Correlated frontend/backend logs with operation, parcel, site, barcode, order group, generation, error code, command, and acknowledgement IDs.
- Before/after parcel ledgers and DB/cache/UI snapshots for every counted membership.
- Authoritative definitions for `锁定数`, current-wave counters, screenshot fields, `already`, and `specification`.
- Screenshot query and complete row set tied to the failing transaction.
- Code/query diff and deployed-build identity for any abnormal-mouth exclusion or close reconciliation change.
- End-to-end post-fix replay with identity-set and UI convergence.

### Exclusions

- Do not call `specification = 4` four abnormal parcels without schema and row-set proof.
- Do not claim the MOV shows the earlier `0/6` transition, task close, feeder drop, exact reject predicate, or measured physical stop.
- Do not diagnose scanner hardware solely from `扫码失败`; barcode recognition and a business failure record are visible.
- Do not treat global `正在运行` as proof of healthy task/device flow, or narration as proof of global service failure.
- Keep `0029` unrelated-barcode trash-bin query scope, `0045` peer assignment clearing, `0046` allocation-time robot in-transit count, `0049` dual-recovery ownership shift, and `0051` full-box recovery separate.
- Do not call abnormal-mouth exclusion the confirmed root cause or a verified fix without state, code, deployment, and retest evidence.

### Examples

- `minisort-test-pt-0048`: source expects site 2 `0/5` after site 1 closes with one parcel on its feeder, reports persistent `0/6`, then scan failure; video later shows `5/6` and `扫码失败:111114` while the global UI still says running.

- The source-proposed abnormal-mouth exclusion is the leading hypothesis, but in-flight duplicate ownership, stale/versioned reconciliation, identity scope, layer divergence, and an independent scan guard remain open.

## Locked-sowing Trash-bin Query Policy And Identity Scope

Knowledge file: `docs/minisort-test/knowledge/locked-sowing-trash-bin-mission-barcode-filter-missing.md`

### First Checks

1. Bind the rejection to one scan transaction.
   - Capture barcode/product/package identity, operation desk, site/side, order group, tenant, mode, request ID, and state generation.
2. Establish ownership using a negative control.
   - Current identity: zero relevant abnormal-mouth tasks.
   - Unrelated identity: one or more active tasks.
   - Obtain authoritative mission rows, not only UI totals.
3. Resolve the effective query policy.
   - Record the configured `missionCardScanQueryType` value and type.
   - Confirm the value, not its key-name literal, reaches `createMissionQuery`.
4. Inspect query construction.
   - Record helper inputs, selected branch, generated predicate, and matched row IDs.
   - Verify identity fields match the selected policy: barcode, product UUID, package/second-match key, or another documented identifier.
5. Inspect operational scope.
   - Keep identity, `orderGroupUuid`, site/side, tenant, `isTrashBin: true`, and policy-relevant active statuses such as `BUSY`/`READY` in one state generation.
6. Separate query correction from state reset.
   - Replay without mode toggle, after mode toggle, and after process restart.
7. Close with deployed evidence.
   - Require source/build/deployment identity, generated predicates and matched rows, and a cross-mode/context/concurrency regression matrix.

### Evidence

- Frontend/backend transaction logs linking the warning to one barcode/product/package identity and operation context.
- Event-time `missionCardScanQueryType` value/type and the selected `createMissionQuery` branch.
- Generated query predicate plus all matched mission rows and their identity/context/status fields.
- Complete source diff, commit, build, deployment, and effective configuration.
- Same-state post-change replay proving the current empty identity is allowed while the unrelated active identity remains blocked.
- Query-mode, context-boundary, lifecycle, concurrency, mode-toggle, and restart regressions.

### Exclusions

- Do not blame scanner recognition when the entered identity is parsed and its detail view opens.
- Do not claim direct `productBarcode` omission solely from this pattern; first verify the configured identity mode and generated predicate.
- Do not treat visible `orderGroupUuid`, `isTrashBin`, or `BUSY`/`READY` text as proof that their runtime values and generation are correct.
- Do not accept a later success after mode toggling as a fix verification.
- Do not accept `查询了所有条码` as runtime proof without query and row evidence.

### Examples

- One Mini Plus case directly contrasts another barcode with four unhandled abnormal-mouth goods against the current barcode with zero. Its code image directly contrasts a query-policy key literal with a resolved configuration value. The warning-to-current-barcode correlation, effective predicate, matched rows, deployed fix, and same-state retest remain unproven.

- The Mini Plus example has no correlated request log, event-time configuration, generated predicate, matched mission rows, complete source/build/deployment evidence, or same-state post-change matrix. Keep the mechanism bounded until those links are supplied.

## MiniSort NXP Interface And RCS Robot Identity Mismatch

Knowledge file: `docs/minisort-test/knowledge/nxp-mac-source-mismatch.md`

### First Checks

1. **Different interfaces/L2 scopes are being compared**
   - DHCP/ARP observe the outer site-LAN endpoint; direct NXP output identifies internal `eth0`.
2. **RCS stored/discovered identity differs from direct NXP**
   - D002 and D001 remain unequal after separator/case-only normalization.
3. **RCS provisioning, storage, or undocumented transformation**
   - Inspect the source record and byte-level write/read path.
4. **Physical robot, NXP board, Wormhole, or label swap**
   - Reconcile serials and live interfaces on the same physical unit.
5. **Initialization-script source/format mismatch**
   - Identify the exact interface/address required by the consumer before changing data.
6. **Stale DHCP/ARP state**
   - Relevant to the outer endpoint only; it cannot alone explain direct-NXP versus RCS mismatch.

### Evidence

- Network/interface ownership diagram for Wormhole site-side and NXP internal `eth0`.
- Raw DHCP/ARP or packet evidence if cache/on-wire identity matters.
- RCS DB/config/API records and value-generation/write path for D004, D002, and D001.
- Initialization script name, parser, exact input and downstream identity contract.
- Physical robot/board serial mapping, swap/provisioning history, correction, and repeated end-to-end retest.

### Exclusions

- Do not call `02:04:A0...` versus `02:04:9F...` formatting-only; formatting cannot change bytes.
- Do not substitute DHCP/ARP MAC for NXP `eth0` without interface/topology proof.
- Do not accept the statement that all NXP and RCS values agree: original evidence supports D004 only, not D002/D001.
- Do not confirm K02A20/K02A11 cross-use from suffix resemblance alone.
- Do not diagnose CAN from an intake label or claim repair without an end-to-end retest.

### Examples

- CS007 evidence matrix:
  - K02A17 / `.110`: DHCP=ARP `0204A0A131C8`; NXP `02049F31A1C8`; RCS D004 `02049F31A1C8`.
  - K02A20 / `.101`: DHCP=ARP `0204A0A11BB9`; NXP `02049F169969`; RCS D002 `020416169969`.
  - K02A11 / `.102`: DHCP=ARP `0204A0169969`; NXP `02049F1BA1B9`; RCS D001 `02041B1BA1B9`.
- Twelve original screenshots confirm these displayed values. DHCP/ARP and NXP are different interface scopes; D002/D001 are exact NXP/RCS mismatches.

- The interface derivation, physical board mapping, D001/D002 RCS write path, initialization-script contract, correction, and successful retest are unknown.

## Return-Box Batch Exception Aggregate Invariant Failure

Knowledge file: `docs/minisort-test/knowledge/return-box-batch-exception-aggregate-negative-remaining.md`

### First Checks

### 1. Timeline And Identity

1. Preserve return-box number, internal ID, request body, abnormal reason,
   service thread, SQL thread, operator action, and UI refresh.
2. Align timeout recovery, mission finish, start/end delivery, batch exception,
   database updates, websocket/cache refresh, and later callbacks.
3. Preserve timestamps verbatim and state the timezone assumption.

### 2. Independent Invariants

Check these separately:

- each box/detail counter is non-negative;
- box and detail sums conserve plan quantity;
- each on-the-way unit maps to a live ticket and generation;
- each abnormal unit maps to the intended detail transition;
- terminal-state/status semantics match the operation.

Total equality alone is never closure.

### 3. Aggregate Computation And Transaction

1. Capture pre-mutation box aggregate and all detail rows.
2. Determine whether code subtracts old detail sums from a stale or partially
   updated aggregate, or recomputes from committed post-transition details.
3. Inspect transaction boundaries, lock order, optimistic versions, retries,
   callback interleaving, and atomicity between box and detail updates.
4. Require source code or bound-value evidence before confirming the exact
   formula and operands.

### 4. In-Flight Ticket Ownership

1. Resolve every positive on-the-way unit to ticket, parcel, lifecycle, and
   callback generation.
2. Define whether batch exception cancels, waits for, or compensates live
   tickets before terminal counters change.
3. Prevent timeout and mission-finish callbacks from double restoring,
   decrementing, or reintroducing quantity after the batch transition.

### 5. Persistence/API/UI Isolation

Compare one revision of:

- database box and detail rows;
- API response body;
- websocket/cache state;
- UI row.

SQL templates and `200 OK` prove execution only. A frontend-only branch is
valid only when backend values remain correct.

### Evidence

unknown

### Exclusions

- Do not infer that batch handling created on-the-way `1` when logs show it
  before the request.
- Do not call on-the-way `1` stale without disproving live ticket ownership.
- Do not promote the source subtraction formula to independently confirmed
  root cause without code or bound operands.
- Do not accept total equality or `200 OK` as semantic closure.
- Do not infer reason ID `5` means 少货 from narrative context alone.
- Do not diagnose robot, CAN, feeder, or mechanical failure unless a current
  WCS/device callback is actively changing the counters.
- Do not call the attempted code modification a verified repair.

### Examples

- `minisort-test-pt-0028`: confirmed negative remaining UI state, exact batch
  request/service/SQL/response path, pre-batch on-the-way `1`, and placeholder
  SQL update order. These confirm the aggregate-invariant branch, not the exact
  formula root cause or repair.

- `minisort-test-pt-0028`: source subtraction formula, reason-ID label,
  ticket ownership, bound values, deployed change, and post-fix behavior remain
  unresolved.

## Same-SKU Multi-piece Child Abnormal Site Cache

Knowledge file: `docs/minisort-test/knowledge/same-sku-multi-piece-child-abnormal-site-cache.md`

### First Checks

1. Establish product and task identity.
   - Preserve SKU/product UUID, JOB ID, parcel ID, abnormal-task ID, and event timestamps.
2. Establish station ownership.
   - Record current site UUID, mother/child role, `packageFatherSiteUuid`, and the site whose `lockProductUuid` matches the product.
   - Do not infer role solely from operation-desk number.
3. Trace target-site computation.
   - At `updateProductPackageSortDataCacheByTrashBin`, record input `siteUuid`, `isSitePackageMultipleSortNow`, father UUID, every lock-product match, and output `targetSiteUuid`.
4. Separate lifecycle layers.
   - Determine whether the abnormal record was written under the wrong site, read with the wrong key, moved during redelivery, exposed by stale refresh, or affected by final-JOB event ordering.
5. Reconcile one revision.
   - Compare DB, API response, cache/websocket state, and both station UIs for the same abnormal-task ID.
6. Exercise boundary cases.
   - Middle versus final parcel; middle versus final JOB; quantity one versus many; mother versus child abnormal; redelivery before/after completion; rescan; unlock/relock; refresh/restart.
7. Verify closure.
   - Capture exact code/build and runtime target UUIDs, then prove one stable owner with no lost, duplicate, or cross-station abnormal task.

### Evidence

- Frontend/backend logs for scan, final JOB/parcel, abnormal create, cache write/read, redelivery, rescan, and refresh.
- Stable product/JOB/parcel/abnormal-task IDs and all relevant site UUIDs.
- DB/API/cache snapshots tied to one revision before and after redelivery.
- Full code diff, tests, deployment identity, and runtime target-site traces.
- Post-fix boundary matrix and normal-path regression.

### Exclusions

- Do not route to WRS timeout or return-box accounting without WRS counters and timeout lifecycle evidence.
- Do not route to `LockMission` / `ORDER_NOT_FOUND_IN_ORDER_GROUP` without mission-creation evidence.
- Do not diagnose scanner failure when both stations resolve SKU `111113`.
- Do not diagnose physical throw, robot, or abnormal-mouth mechanics from a data-ownership shift alone.
- Do not call wrong `targetSiteUuid` confirmed without runtime cache/API evidence.
- Do not assume `packageFatherSiteUuid` and lock-product owner are interchangeable.
- Do not call the issue UI-only until DB/API/cache state is compared.

### Examples

- `minisort-test-pt-0050`: direct UI evidence shows desk 1 at abnormal `8` through `81s`, desk 1 at `0` after redelivery at `82s`, and desk 2 at abnormal `2` from `89s` while both use SKU `111113`.
- The source-provided code image directly shows an owner-site lookup added before `productPackageBusyDataCache[targetSiteUuid]`.

- `minisort-test-pt-0050`: wrong `targetSiteUuid` is not independently confirmed because runtime UUIDs, cache/API records, complete code/deployment evidence, and post-fix retest are absent.
- It remains unresolved whether the defect was a wrong write key, wrong read key, redelivery migration, stale refresh, or event-order race.

## Same-SKU Multi-piece Popup Missing After Scan Acceptance

Knowledge file: `docs/minisort-test/knowledge/same-sku-multi-piece-popup-cache-key-product-uuid.md`

### First Checks

1. Scan acceptance and correlation
   - physical/browser input, duplicate/debounce handling, request creation, application acknowledgement, and stable event IDs.
2. Product identity resolution
   - raw/normalized barcode, SKU lookup, `productBarcode`, `productUuid`, and one-to-many barcode/product mappings.
3. Site-scoped cache contract
   - desk-to-`siteUuid` mapping, initialization, writer/read key symmetry, entry version, visibility, lifetime, and invalidation.
4. Same-SKU role and state
   - temporary quantity, mother/child or split-line role, ownership, multi-piece mode, inheritance, and concurrent update ordering.
5. Popup decision and rendering
   - `createOrderFromSiteCache`, eligibility predicate, suppression guard, exception, popup instance state, and render result.
6. Change closure
   - exact commit/build/deployment, before/after trace, and repeated regression.

### Evidence

- Correlated scan, product-resolution, site-selection, cache lookup, popup-decision, exception, and render records for both desks.
- Actual barcode/SKU/UUID values, cache writer/read keys and snapshots, exact code/build/deployment identity, and repeated post-change replay.

### Exclusions

- Apply every item in `Exclusions`; especially do not promote a UI toast to complete scanner proof or a comparison image to a deployed fix.
- Keep LockMission, abnormal-mouth ownership, quantity inheritance, lift/robot, CAN, and mechanical branches separate unless their own signatures appear.

### Examples

- Reviewed pattern evidence confirms two peer-desk application success notifications without a peer popup while desk 1's detail popup remains visible.
- Reviewed code-image evidence confirms the displayed reader-key substitution only; it does not confirm runtime causality or repair.

- No reviewed example yet includes correlated cache values, exact writer code, deployed build identity, and a successful two-station post-change replay.

## Same-SKU Split-Line Last-Parcel Lift Recovery Changes JOB Quantity

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-child-last-parcel-lift-recovery-inherits-mother-partial-quantity.md`

### First Checks

1. **Abnormal parcel marked terminal too early**
   - Recovery clears equipment state and incorrectly marks the last parcel
     delivered, removed or complete.
2. **Current JOB closes or advances prematurely**
   - A completion guard ignores the parcel's unresolved abnormal disposition.
3. **Wrong ownership/context rebound**
   - The recovered station binds to a peer JOB, next JOB, or wrong role/split
     generation before its interrupted JOB is reconciled.
4. **Stale or duplicate callback accepted**
   - A delayed recovery/final-parcel callback passes after lifecycle,
     ownership or generation changes.
5. **Non-atomic commit/publication**
   - Parcel disposition, JOB lifecycle, ownership, quantities, cache and the
     two station projections use different versions.
6. **Projection-only defect**
   - Authoritative parcel/JOB ownership is correct but one station renders
     stale or mixed-version data.
7. **Role or last-parcel attribution is wrong**
   - The operator/source label does not map cleanly to the visible panels, or
     the affected parcel was not actually the current JOB's last parcel.

### Evidence

Freeze one incident timeline before refresh or manual correction:

- `operation_id`, SKU/product identity, effective build and configuration;
- `split_generation`, cache version and projection/publication version;
- `task_id`, task lifecycle and close/advance commit time;
- `job_id`, JOB owner, expected parcel count and terminal parcel count;
- `parcel_id`, physical location and disposition
  (`pending`, `in_transfer`, `abnormal`, `delivered`, `failed`,
  `quarantined`, `reassigned`);
- `site_id`, station role and `role_epoch`;
- exception, recovery acknowledgement, final-parcel and callback/event IDs;
- quantity inputs, authoritative quantity vector, peer projection and faulted
  station projection from the same committed version.

Do not collapse equipment recovery, parcel terminalization, JOB completion and
UI refresh into one event.

### Exclusions

- Do not equate normal JOB completion with last-parcel fault recovery.
- Keep explicit old-mother close/repair/rejoin and role promotion as a separate
  branch.
- Do not choose lift-parcel double-count without stable parcel-ID overlap
  across feeder, lift and robot sets.
- Do not choose duplicate `add-barcode` without repeated requests and duplicate
  mutation.
- Do not choose LockMission/order-group miss without its lookup failure and
  mission timeline.
- Do not choose lift-route reorder/feeder metadata drift without destination
  reorder and unsynchronized order/track metadata.
- Do not diagnose scanner/RFID first when the observed boundary is lift
  recovery.
- Do not call peer-JOB inheritance proven because two visible quantities match.
- Do not call a repair verified without a diff, deployed identity and exact
  post-fix replay.

### Examples

A faulted station changed from `3/3/1` through `6/0/0` to a next-quantity `6`
prompt and then `6/6/1`, while the peer remained at current/remaining `6/6`.
This confirms the projection transition after the lift-recovery boundary.

When only that UI sequence and source statements about child role, last parcel,
task close and peer-JOB inheritance are available, backend ownership, parcel
disposition, close/advance mechanism, exact root cause and repair remain
unresolved.

## Same-SKU Split-Line Closed Mother Rejoins And New Mother Becomes Zero

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-closed-mother-repair-reopens-stale-zero-task.md`

### First Checks

1. **Closed task resurrected**
   - A recovery or popup callback changes a committed `closed` generation back
     to an active presentation.
2. **Old generation accepted**
   - A delayed callback, cache value or UI publication from the old split
     generation passes after role promotion.
3. **Partial role promotion**
   - Old-mother removal, child promotion, JOB transfer and projections are
     committed or published from different versions.
4. **Invalid rejoin admission**
   - The repaired old mother is bound to the new split without an explicit
     scan/admission and new-child role epoch.
5. **Wrong branch gate**
   - The guard for an active last-delivery exception ignores task lifecycle
     and runs for a closed-task role transition.
6. **Projection-only defect**
   - Authoritative task/role state is correct but one station renders a stale
     or mixed-version quantity projection.

### Evidence

Freeze one incident timeline before refresh or manual recovery:

- operation ID, SKU/product identity and effective build/config;
- split generation and cache/publication version;
- task ID, lifecycle (`active`, `faulted`, `close_requested`, `closed`) and
  close commit time;
- station ID, role (`mother`/`child`) and role epoch before and after promotion;
- current JOB owner and highest unstarted JOB;
- scan input, admission result and new-child binding;
- fault, recovery, final-delivery and popup callback/event IDs;
- authoritative quantity vector and each station's API/UI projection version.

Preserve close intent and close commit separately. A dismissed popup, UI
refresh, screen transition or operator statement is not proof that backend
close committed.

### Exclusions

- Do not diagnose scanner hardware first merely because the source says
  "without scanning"; prove admission and generation binding.
- Do not choose lift-parcel double-count without stable parcel-set overlap.
- Do not choose duplicate add-barcode without repeated operation requests and
  duplicate mutation.
- Do not choose LockMission/order-group miss without its lookup failure and
  mission timeline.
- Keep child last-parcel lift recovery and lift-route/feeder metadata reorder
  as separate branches.
- Do not treat popup appearance, zero fields, a route hit or source prose as
  proof of backend task resurrection.
- Do not call the repair verified without a diff, deployed identity and exact
  replay.

### Examples

- A reviewed UI sequence showed one station fault and reach a closed-system
  page, then later showed both split popups with one station at `0/0/0` and
  the peer at available `98` plus next quantity `5`. This confirms the
  divergent projection after the fault/close/recovery boundary.

- When only that UI sequence and a source statement about no-scan old-task
  reentry are available, backend mother/child roles, close commit, scan
  admission, stale callback identity, exact root cause and repair remain
  unresolved.

## Same-SKU Split-line Duplicate Add-barcode Child Quantity

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-duplicate-add-barcode-child-quantity.md`

### First Checks

1. Correlate the operation before assigning cause.
   - Align UI, request, queue, cache/DB, and response clocks.
   - Require stable scan/request/operation, site, side, split-session, job/cache-version, package, and queue-task identities where available.
   - Keep unsynchronized UI and backend captures as separate reproductions.
2. Determine whether input is one replayed operation or two business-distinct packages.
   - Check physical scanner/device events.
   - Check frontend handler invocation and request construction.
   - Check timeout retry, reconnect, proxy replay, and server duplicate admission.
   - Do not equate same site, barcode, and short interval with the same physical package.
3. Audit idempotent admission.
   - The same operation ID must create at most one state mutation and one queue job.
   - Persist accepted, in-progress, committed, and failed outcomes and replay the same terminal result.
   - Scope identity to the active split generation and package operation, not only `(siteUuid, productBarcode, time window)`.
4. Audit the mother-to-child transition.
   - Select mother state, bind child state, conserve quantity, update ownership, and advance cache versions as one transaction or compare-and-set transition.
   - A replay or stale caller must receive the stored result or an explicit stale/conflict outcome, not reach an undefined object.
   - Queue serialization does not prove that admission, all stores, projections, and responses are atomic.
5. Audit exception and response semantics.
   - Treat `Cannot set properties of undefined (setting 'isLock')` as a state-lifecycle symptom.
   - Trace object creation, version check, move/removal, rollback, exception propagation, and task completion.
   - Tie HTTP/business outcome to the committed queue result; do not report success after failed mutation.
6. Audit quantity and UI convergence.
   - Record mother available quantity, child inherited quantity, delivered, in-flight, abnormal, and committed-operation deltas.
   - Require a conservation invariant across every transition.
   - Expose operation/version identity to the UI and render only committed or explicitly pending state.
7. Close with adversarial replay tests.
   - Replay one operation at 0, 13, and 50 ms.
   - Submit two legitimate same-SKU packages with distinct operation IDs at the same intervals.
   - Cover different sites, sides, split generations, jobs, stale versions, timeout/retry, reconnect/restart, exception/rollback, and partial commit.
   - Require one mutation per operation, conserved quantity, result/status consistency, and converged UI.

### Evidence

- Raw backend trace with operation/request, queue-task, split-session, mother/child job, package, cache-version, exception, and response identities.
- Scanner/device, frontend, transport, proxy, and retry traces that distinguish duplicate origin.
- Timestamped mother/child cache and DB snapshots before, between, and after repeated admission.
- Quantity-conservation ledger for available, inherited, delivered, in-flight, abnormal, and committed-operation deltas.
- Exact source/build/deployment identity for idempotency, transaction, rollback, exception propagation, and response handling.
- Regression results for same-operation replay and distinct rapid same-SKU operations across retry, restart, stale-version, and failure paths.
- Post-change UI/backend synchronized replay and recurrence/closure record.

### Exclusions

- Do not diagnose scanner hardware from two requests alone; frontend, transport, proxy, retry, and server duplication remain open.
- Do not suppress every second same-site/same-barcode call in a short window; it may represent a legitimate next package.
- Do not infer a specific cache deletion or race from `Cannot set properties of undefined` alone.
- Do not treat queue serialization as proof of end-to-end atomicity.
- Do not treat HTTP 200 as proof of committed split state after a queue exception.
- Do not join captures from different clocks without a stable shared identity.
- Do not infer backend root cause from a transient UI value.
- Do not route to popup cache-key mismatch unless scan succeeds but the second popup does not open.
- Do not route to lift double-count unless quantity accounting counts one lift parcel in two buckets.
- Do not route to LockMission/order-group miss unless order lookup or mission evidence shows that failure.
- Do not call the intercept a verified fix without protecting legitimate scans and passing state-conservation/replay tests.

### Examples

- Reviewed field pattern: two same-site/same-barcode add-barcode requests are visible 13 ms apart; the second serialized split-transfer task throws on undefined `isLock`, yet both calls return HTTP 200. A separate UI reproduction ends with child quantity `2` while mother retains larger capacity. This confirms the duplicate-admission, state-lifecycle, response-consistency, and quantity-conservation investigation path, not scanner root cause.

- Duplicate origin, physical package identity, exact missing object, first-task commit state, relation between the two evidence windows, exact code change, deployed build, regression result, recurrence, and closure remain unknown.

## Same-SKU Split-Line Child Quantity Becomes Zero At Mother Completion

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-lift-parcel-double-count-zero-child-task.md`

### First Checks

1. **Overlapping in-transit sets**
   - One stable parcel ID appears in feeder-side and robot-side subtraction in
     the same generation.
   - Lift ownership is represented in more than one bucket.
2. **Mixed snapshots**
   - Feeder, robot, completed, mother, and child values come from different
     cache generations.
3. **Non-atomic transfer**
   - Mother completion commits before child inheritance, or one projection is
     published from an intermediate state.
4. **Identity error**
   - Barcode is used as parcel identity, duplicate records represent one
     physical parcel, or distinct same-SKU parcels are collapsed.
5. **Formula or projection error**
   - A valid state is placed on the wrong side of the quantity equation, or
     the UI renders stale/partial fields.

### Evidence

Freeze one incident snapshot before refresh or recovery:

- operation ID, split generation, cache version, SKU, mother site, child site;
- total eligible quantity and completed quantity;
- stable parcel IDs in feeder, lift, robot/shuttle, abnormal/quarantine, and
  completed states;
- mother and child JOB ownership and remaining quantities;
- source event ID, callback/retry ID, commit version, publication version, and
  UI projection version;
- effective build/config identity.

Print each set and every intersection. Aggregate counts alone cannot prove
which physical parcel was counted twice.

### Exclusions

- Scanner hardware is not the first branch when both scans were accepted and
  both stations entered the split-line flow.
- A product UUID/barcode popup-key defect normally prevents the child popup
  from opening; it does not match a popup that opened and later became zero.
- Require repeated operation evidence before choosing duplicate add-barcode.
- Require the matching order-group lookup error before choosing LockMission.
- Keep closed-mother repair/reopen role corruption, child last-parcel recovery,
  and lift-route reorder/feeder-metadata synchronization as separate branches.
- Do not call the backend cause or repair confirmed from UI video, source
  prose, a location comment, or a route hit alone.

### Examples

- A mother popup closes after completing its current JOB while a child popup,
  which previously held a non-zero inherited JOB, remains open with available,
  current, and remaining quantities all zero. This confirms the projection
  boundary and justifies ownership/cache investigation.

- If only a UI recording and a source statement about lift filtering are
  available, stable-ID overlap, active cache generation, deployed repair, and
  post-fix conservation remain unresolved. Preserve overlap, mixed-snapshot,
  non-atomic-transfer, identity, formula, and projection branches.

## Same-SKU Split-Line Route Reorder And Feeder Metadata Divergence

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-lift-route-reorder-feeder-order-track-sync.md`

### First Checks

1. **Route reordered but feeder metadata not synchronized**
   - Effective route order/destination changes while feeder shadow state keeps
     an older order number or layer.
2. **Positional identity corruption**
   - A list-index update follows the reordered position instead of the stable
     parcel/order identity.
3. **Stale in-transit station marking**
   - Ownership marking consumes feeder queue order or stale metadata rather
     than one authoritative parcel ledger.
4. **Overlapping split-cache partition**
   - Mother and child outputs contain the same parcel/order contribution, or
     their union differs from the authoritative active set.
5. **Mixed-version recomputation**
   - Route, metadata, ownership, split generation, or cache inputs come from
     different revisions.
6. **Duplicate or delayed callback**
   - Route/recovery/cache replay applies a second mutation after the current
     version has advanced.
7. **Projection-only defect**
   - Authoritative partition is correct but one or both station projections
     are stale.
8. **JOB-identity interpretation error**
   - Matching SKU or quantity is mistaken for proof that two panels refer to
     one JOB.

### Evidence

Freeze one incident timeline before refresh or manual correction:

- `operation_id`, SKU/product identity, effective build and configuration;
- `split_generation`, task/JOB lifecycle and station roles;
- stable `parcel_id`, `order_id`, parcel owner and disposition;
- original and optimized route position plus destination layer;
- feeder order-number/destination-layer metadata and its revision;
- route revision, ownership-ledger revision, cache revision, and projection
  revision;
- in-transit station-marking inputs and outputs;
- mother and child parcel/order partitions before and after recomputation;
- recovery, route-update, cache-refresh, and callback event IDs.

### Exclusions

- Do not choose lift bucket double-count without stable parcel-ID overlap
  across feeder, lift, and robot sets.
- Keep generic last-parcel close/rebind separate when no route-order or feeder
  metadata divergence exists.
- Keep explicit old-mother close/promotion/rejoin as a separate lifecycle
  branch.
- Do not choose duplicate add-barcode without repeated operation requests and
  duplicate committed mutation.
- Do not choose LockMission/order-group miss without its lookup failure and
  mission timeline.
- Do not diagnose scanner/RFID first when the boundary is post-scan route
  optimization.
- Do not call a same JOB proven from simultaneous same-SKU dialogs without
  explicit JOB IDs.
- Do not stop at a UI refresh explanation before comparing authoritative sets
  and versions.
- Do not call the synchronization remedy verified without a diff, deployed
  identity, and exact replay.

### Examples

A reviewed UI state showed simultaneous product `123455` dialogs with
available/current/remaining `146/4/36` on one station and `3/2/1` on the
other. This confirms divergent same-SKU projections only; it does not confirm
shared JOB ownership or the backend mechanism.

When a source reports destination reorder, stale feeder order/layer metadata,
overlapping station partitions, and a synchronization remedy without
incident-linked logs, state snapshots, code diff, or post-fix replay, treat
the mechanism as source-supported and operationally useful but not
independently confirmed.

## Same-SKU Split-line LockMission Order-group Miss And Nofind Fallback

Knowledge file: `docs/minisort-test/knowledge/same-sku-split-line-lockmission-order-group-miss.md`

### First Checks

1. Correlate the event.
   - Align source/UI time with raw backend logs before treating nearby evidence as one transaction.
   - Preserve request/session IDs, parcel UUID/ID/index, barcode, site, order group, mission ID, and robot/route IDs.
2. Separate transport success from business-state success.
   - HTTP `200` proves request acceptance, not that split ownership, order state, or frontend popup state committed correctly.
   - Trace request handling, commit/queue events, websocket/UI updates, and rollback/error paths separately.
3. Reconstruct the primary lookup.
   - Preserve `siteUuid`, busy/order group, query type, barcode, `needSerialNo`, second-match values, and status filters.
   - Replay each predicate against timestamped order candidates and record which predicate removes each candidate.
4. Test ownership and event ordering.
   - Compare mother-to-child job transfer with the in-flight parcel's arrival/leave and mission-query events.
   - Treat a race or stale ownership/cache state as a hypothesis until DB, queue, or code evidence proves it.
5. Follow the nofind fallback.
   - Trace the inserted row through the next query, mission creation, dispatch, acknowledgement, timeout, cleanup, and physical parcel outcome.
   - Do not stop at the first `create mission fail` when a fallback was acknowledged.
6. Inspect physical handling only after mission state is known.
   - If a valid primary/fallback mission exists, then inspect lift occupancy, route, robot assignment, pickup, and acknowledgement.
   - A static scene cannot establish parcel identity, movement, timestamp, robot non-arrival, or causality.
7. Close against the exact failing predicate.
   - Record the code/data/configuration change, deployed identity, and repeated pre/post-split, in-flight, fallback, and normal-path tests.

### Evidence

- Raw backend/frontend logs spanning the split request through the reported popup/parcel event, with stable cross-layer IDs.
- Order, order-group, mission, parcel, and split-cache snapshots before and after the primary and fallback queries.
- Per-predicate candidate counts for group, site, barcode, serial/second-match, and status filters.
- UI/websocket state proving popup closure and mother/child ownership commit timing.
- Code/build evidence for split transfer, `findValidOrder`, `matchSpecialMultiBarcode`, `createMissionByConveyFailAndSet`, and cleanup.
- Terminal state of the fallback row, resulting mission/dispatch, and timestamp-aligned parcel/robot state.
- Exact fix, deployment identity, repeated pre/post-split and in-flight tests, normal-path regression, and recurrence result.

### Exclusions

- Do not diagnose lift hardware or robot dispatch first while no valid mission/dispatch is shown; revisit after mission success.
- Do not diagnose scanner failure merely from mission failure when a barcode is present; still verify barcode/product correctness.
- Do not label the case a cache or ownership mismatch without timestamped query, DB, and transaction evidence.
- Do not treat HTTP `200` as proof of a successful split-line state transition.
- Do not conclude no recovery from the primary failure; the nofind fallback may have been acknowledged and continued.
- Do not align a screenshot and later source time without raw intervening logs.
- Do not infer parcel identity, counts, movement, robot non-arrival, or causality from a static scene.
- Do not route to popup-cache-key, duplicate add-barcode, quantity-arithmetic, full-box, or exception-mouth branches without their distinguishing evidence.
- Do not claim root cause or closure without the exact correction and post-change regression evidence.

### Examples

- `minisort-test-pt-0020`: revision `71` source claims same-SKU split-line popup closure, child-side job transfer, and an uncollected lift parcel around `14:35:20`. A direct log screenshot at `14:34:46.061~14:34:47.035` shows parcel `1774420484325-7`, barcode `111113`, site `M123-SITE-2`, order group `260325130824`, a `matchSpecialMultiBarcode` miss with `ORDER_NOT_FOUND_IN_ORDER_GROUP`, then acknowledged nofind insertion and a second query cut off before its result. This confirms the lookup/fallback diagnostic path, not the exact cause or recovery outcome.

- `minisort-test-pt-0020`: the screenshot ends about `32.965` seconds before the source event time. Raw logs, frontend trace, DB snapshots, filter rejection details, fallback terminal state, physical parcel correlation, exact correction, and post-fix retest are absent.

## Test-mode No-grid Rejection Strands Feeder Parcel Flow

Knowledge file: `docs/minisort-test/knowledge/test-mode-no-available-grid-feeder-stuck-unrecoverable.md`

### First Checks

1. Confirm the exact boundary.
   - Correlate site, parcel UUID/ID, queue event, mode, track, target shuttle,
     order operation, and timestamps.
   - Find whether no-grid occurs before intake, after intake, after shuttle
     selection, after begin-leave, or after a physical transfer.
2. Explain the no-grid candidate set.
   - At the failure version, enumerate candidate grid IDs and one rejection
     reason each.
   - Reconcile retained wave/order ownership, DB result, cache binding, and
     publication epoch.
3. Locate parcel ownership after rejection.
   - Identify the current owner, physical stage, lifecycle state, reservation,
     pending event, and feeder/lift FSM node.
   - A source statement that the parcel is on the lift is a lead, not state
     proof.
4. Audit compensation.
   - Require exactly one rollback, bounded retry, safe return, quarantine, or
     abnormal-mouth diversion.
   - A bare `errorReturn` plus failed leave handler is an incomplete terminal
     story.
5. Audit later release and recovery.
   - Grid release must wake/re-evaluate pending work or provide a reason-coded
     manual recovery.
   - Resource availability alone does not repair old parcel ownership or clear
     an error latch.
6. Keep alternatives open.
   - stale post-restart or post-release grid state;
   - retained wave/order ownership;
   - event-handler compensation gap;
   - feeder/lift FSM latch;
   - command/acknowledgement failure;
   - hardware or sensor fault;
   - unrelated indicator/MQTT warnings.

### Evidence

- Full raw logs before intake through post-release recovery, with complete
  payloads and correlated clocks.
- Failure-time and post-release candidate/grid ledgers with one rejection
  reason per stable grid ID.
- Parcel ownership/lifecycle, feeder/lift FSM, reservation, command/ACK,
  terminal-disposition, latch-generation, and readiness snapshots.
- Synchronized media proving physical parcel position and fallback outcome.
- Exact source/configuration diff, tests, build artifact, deployment/readback,
  and service restart/reload state.
- Exact pre-fix and deployed-candidate replay, including duplicate,
  reordered-event, and partial-state restart matrices.

### Exclusions

- Do not diagnose scanner hardware from `parcel scan timeout`: the same parcel
  proceeds through arrive and begin-leave.
- Do not call this "no shuttle": four free shuttles and a selected target are
  visible. Grid/layer assignment remains separate.
- Do not diagnose feeder hardware first when the software boundary records a
  no-grid return and failed test-mode leave event.
- Do not force this into the M123 retained-mission/cache branch without
  matching product context and candidate/grid/cache evidence.
- Do not treat grid release as parcel recovery.
- Do not treat over-height handling or robot force-discharge as feeder
  recovery.
- Do not claim target-layer absence from the screenshot; it is a source claim.
- Do not attribute the initiating failure to later stack-light MQTT
  `no handler found` warnings without causal evidence.
- Do not call the abnormal-mouth change fixed from `验证通过` alone.

### Examples

- `minisort-test-pt-0162`: the immediate screenshot confirms
  `M137-SITE-1`, busy order group `260612104355`, parcel UUID
  `1781242596075-1`, parcel-model ID `6025796122959872`, selected shuttle
  `K16A39MN`, track `HT2`, two no-grid returns, and the failed test-mode leave
  boundary. This example confirms event ordering, not persistent state, cause,
  implementation, or fix.

- `minisort-test-pt-0162`: the source reports a persistent feeder stop after
  grid release and an abnormal-mouth repair marked `验证通过`, but no later raw
  logs, state snapshots, physical evidence, diff, deployment identity, or
  exact replay confirms those claims.

## WINS/WRS Integration Contract Drift And Effective Route Verification

Knowledge file: `docs/minisort-test/knowledge/wins-wrs-product-barcode-route-config-drift.md`

### First Checks

- Split the incident into independent product-master and barcode transactions.
  - Bind each to environment, caller, request ID, timestamp, method, URL,
    payload, response, service log, persistence, and downstream effect.
  - Success of one contract does not validate the other.
- Establish contract provenance.
  - Record historical and current owner, version, effective date, environment,
    method/path/schema, deprecation window, and compatibility policy.
  - A stale document claim is not a runtime trace.
- Reconstruct configuration precedence.
  - Compare deployment environment, config file, secret/config service,
    target override, code default, and cached value.
  - Read back the running process's effective base URL, base path, and route.
    A screenshot of `.env` text proves file content only.
- Verify effective endpoint construction.
  - Join authoritative base URL, base path, and route with explicit slash,
    proxy/rewrite, method, headers, authentication, and content-type rules.
  - Capture the actual request URL rather than inferring it from red arrows or
    route-key names.
- Validate product-master and barcode schemas separately.
  - Preserve field casing, required fields, semantic mappings, multiplicity,
    identity/uniqueness, validation errors, response, persistence, and
    downstream consumption.
- Verify source-build-runtime identity.
  - Record config/source diff, commit, artifact, target, process start,
    restart/reload, effective-value readback, rollback, and test result.
- Protect sensitive evidence.
  - Redact credentials, tokens, and internal endpoints from reusable knowledge
    and externally shared output.

### Evidence

- Sanitized running-config readback with environment, process, artifact, and
  config revision identity.
- Product-master request: method, effective URL, headers/auth context,
  content type, body, status/response, correlation ID, WINS/WRS logs,
  persistence, and downstream result.
- Barcode/UPC request with the same complete transaction evidence.
- Versioned owner-approved schemas for both contracts, including field casing,
  required fields, validation, idempotency, and error semantics.
- Config/source diff, deployment/reload record, rollback path, and
  stale/current-route negative and positive tests.
- Updated sanitized integration document with owner, effective date,
  environments, deprecation window, and compatibility statement.

### Exclusions

- Do not classify this as scanner decode, feeder, robot, grid, same-SKU, or
  locked-sowing failure without their defining evidence.
- Do not call a pictured config file the effective running config.
- Do not treat a manual arrow as packet or causal evidence.
- Do not infer method, full URL, headers, authentication, or body from route
  values alone.
- Do not assume a historical path is invalid in every environment.
- Do not call differing endpoints a network outage without measured
  reachability or transport evidence.
- Do not call product-master success independently verified from a source
  statement alone.
- Do not call barcode/UPC fixed while its body and transaction result remain
  unconfirmed.
- Do not expose credentials or internal endpoints.

### Examples

- `minisort-test-pt-0040`: one composite image visibly contains two historical
  POST/JSON contract panes and a `.env`-style pane with separate product-master
  and barcode route values. The source attributes the failure to not using the
  latest configured address and says the product-master request became normal.
  The image does not prove loaded runtime values or an HTTP transaction.

- `minisort-test-pt-0040`: barcode request-body confirmation remains
  explicitly pending. Product-master and barcode requests/responses, running
  config, schemas, logs, config/deployment identity, compatibility policy, and
  post-change acceptance evidence are absent.

## WRS Multi-piece Timeout Rollback Cardinality And Eligible Cohort

Knowledge file: `docs/minisort-test/knowledge/wrs-multi-piece-timeout-partial-on-the-way-rollback.md`

### First Checks

1. Establish one correlated transition.
   - Preserve barcode, return-box/order ID, request/batch ID, scan quantity, parcel/ticket identities, row revision, and timestamps.
   - Align scan, increment/reservation, landing, timer scheduling/firing, rollback commit, cache/UI refresh, and screenshot.
   - Treat screenshot order and the claimed four-minute interval as source claims until logs or video confirm them.
2. Compute delta and invariants independently.
   - Record `(plan, remaining, on_the_way, recorded, abnormal)` before and after.
   - Check conservation and non-negative components separately.
   - Derive rollback delta only after excluding concurrent landing, exception, cancellation, and refresh changes.
3. Build the eligible timeout cohort.
   - Resolve every on-the-way unit to stable identity, creation time, deadline, state, owner, and callback generation.
   - At rollback commit, classify each as expired, landed, cancelled, superseded, or still live.
   - Compare rollback quantity with expired/cancelled units, not total aggregate on-the-way count.
4. Trace quantity and timer cardinality.
   - Preserve UI/request quantity through parsing, persistence record(s), timer job(s), and rollback operand.
   - Distinguish one `quantity=N` record, N unit records, a shared group timer, and repeated scans.
   - Check default quantity `1`, first-record-only handling, timer reset, serialization loss, and stale batch state.
5. Reconcile timeout with landing and retries.
   - Generation-fence timeout and successful-landing callbacks.
   - Make rollback idempotent under duplicate timers, retries, and restart.
   - Prevent late landing from consuming or restoring the same quantity twice.
6. Isolate backend and UI state.
   - Compare DB, API response, websocket/cache, and UI at one revision.
   - Do not infer backend rollback cardinality from untimestamped images alone.
7. Validate closure.
   - Capture exact change and deployed identity.
   - Test quantity `1` and `>1`, simultaneous/staggered deadlines, all/subset/none expired, boundary/late landing, duplicate timer, retry, restart, and normal landing.

### Evidence

- Original video or raw logs proving snapshot order, elapsed interval, and one request/session.
- Scan/request payload with quantity, parsed service quantity, return-box/order identity, parcel/ticket/batch IDs, and row versions.
- Per-unit or per-group creation times, timer deadlines, timeout events, landing/cancellation state, and callback generations.
- DB/API/cache/UI snapshots before and after rollback, tied to the same transaction and refresh.
- Exact contract for quantity-bearing versus per-unit records and timer-reset behavior.
- Source code/diff, tests, transaction/idempotency model, deployed build/config identity, and rollback behavior.
- Post-change all/subset/none-expired, late-landing, duplicate/retry/restart, and normal-path results.

### Exclusions

- Do not call the remaining seven units stale or expired from aggregate `7` alone.
- Do not call the one-unit delta a confirmed cardinality bug before establishing expected expired quantity.
- Do not assume the visible scan quantity `1` in the second image was the earlier multi-piece request quantity.
- Do not infer screenshot order or a four-minute interval from two untimestamped JPEGs.
- Do not diagnose scanner/RFID hardware first when counters change; still verify request quantity and accepted barcode semantics.
- Do not diagnose robot/physical delivery first without mapping remaining units to live tickets and callbacks.
- Do not call it UI-only until DB/API/cache values are compared.
- Do not route to batch-exception negative remaining unless a batch exception operation or invalid negative component is present.
- Do not accept arithmetic conservation or source code/fix wording as semantic closure.

### Examples

- `minisort-test-pt-0027`: revision `185` source claims a multi-piece timeout should restore more than one unit and says code modification resolved the issue. Two direct UI images show `upc002` vectors `50/24/8/18/0` and `50/25/7/18/0`; if ordered as the source states, the direct delta is one unit and both totals remain `50`. No timestamp, eligible cohort, timer, backend state, code, or post-change result is available.

- `minisort-test-pt-0027`: screenshot sequence/interval, original video, request quantity, record/timer cardinality, expired-versus-live units, DB/API/cache state, exact defect, deployed correction, and regression closure remain unresolved.
