# M147 Troubleshooting Playbook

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

## Concave Parcel Multi-Parcel Detection

Knowledge file: `docs/m147/knowledge/concave-parcel-multi-parcel.md`

### First Checks

- Confirmed branch: product geometry can mimic multi-parcel evidence.
  - In `m147-pt-0147`, the source says a concave parcel entered station 2 lift at `15:45:25` and reported conveyor multi-parcel.
  - The source also says the upper-car light curtain triggered only once.
  - Downloaded video thumbnail shows a long carton with a concave/damaged edge profile, not an obvious second parcel.
- Likely branch: detection window or downstream sensor pair interprets the concavity as two objects.
  - Check whether multi-parcel logic uses multiple light curtains, duration gaps, height profile, or lift entry timing.
- Blocked branch: full video timeline and sensor logs.
  - Videos are downloaded, but no matching IO/sensor timestamp log is present in the case.

### Evidence

- Full IO timeline for upper-car light curtain, lift-entry light curtain, multi-parcel sensor, and conveyor speed.
- Parcel size, concavity direction, edge deformation, and orientation during entry.
- Alarm timestamp and whether the same parcel repeats the alarm under rotated orientation.
- Video frame sequence synchronized with sensor timestamps.

### Exclusions

- Exclude true two-parcel condition only if upstream and lift-entry sensor timelines both show one continuous object and video confirms one parcel.
- Exclude pure software false alarm only after checking parcel orientation and sensor timing.
- Exclude upstream light curtain as sole evidence; the multi-parcel decision may use a downstream sensor or duration heuristic.

### Examples

- None. `m147-pt-0147` remains `needs-assets` because IO logs were not present.

- `m147-pt-0147`: station 2 concave parcel caused multi-parcel alarm; source claims upper-car light curtain triggered once, but root cause needs IO timeline confirmation.

## M147 Lift-entry Belt Coordinate Boundary Causes Package-not-found And Light-curtain Alarm

Knowledge file: `docs/m147/knowledge/lift-entry-belt-coordinate-boundary.md`

### First Checks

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

### Evidence

- Raw feeder/conveyor logs around `2026-06-18 10:10:12` to `10:10:14`, not only screenshots.
- Running configuration values for upper-car segment tail coordinate, belt start/end, scan/measure points, and lift-entry handoff point.
- IO timeline for upper-car light curtain and lift-entry sensors at the same timestamp.
- Video/frame sequence showing package 7 entering the lift and whether it remains on the feeder belt.
- Post-config-change retest with `pack_num` trace showing no `package not found on belt` and no `提升机移动时上车段光幕传感器触发` alarm.

### Exclusions

- Do not diagnose light-curtain false trigger if source/video says the curtain is stably triggered by the parcel.
- Do not replace the light-curtain sensor before comparing package tail and belt-end coordinates.
- Do not route to concave-parcel multi-parcel unless evidence shows multiple detection windows or package geometry split; this case's key evidence is coordinate boundary mismatch.
- Do not route to same-floor site dispatch unless robot/site reassignment logs appear; this case is feeder/lift-entry package tracking.
- Do not close from UI popup alone; require coordinate/log evidence or a post-config-change retest.

### Examples

- `m147-pt-0145`: M147 Mini Pro site 2 parcel entered the lift at `2026-06-18 10:10:13` and UI reported `提升机移动时上车段光幕传感器触发`. Source analysis says upper-car segment tail coordinate `3.063` and belt end `3.062` are inconsistent. Local log screenshot shows `pack_num: 7, package not found on belt`, `belt_end: 3.062000`, and `package_tail: 3.062833`, supporting a coordinate-boundary mismatch rather than pure sensor false trigger.

- `m147-pt-0145`: local evidence lacks raw text logs, running config file, IO waveform/sensor timeline, video of package 7 entering the lift, exact corrected value, and post-fix retest.

## Lift Error Force-discharge Recovery No Repick

Knowledge file: `docs/m147/knowledge/lift-error-force-discharge-recovery-no-repick.md`

### First Checks

1. Preserve the initial lift-entry fault.
   - If logs show `package not found on belt`, `package_tail`, `belt_end`, or segment-tail mismatch, use `lift_entry_belt_coordinate_boundary` for the first alarm.
   - If IO logs show true light-curtain blockage, inspect parcel position, sensor state, and lift motion timing.
2. Freeze the two-site state before recovery.
   - Record station 1 parcel, station 2 parcel, lift-module states, robot IDs, site missions, shuttle dispatch records, and parcel ownership.
3. Inspect force-discharge recovery ordering.
   - Recovery should clear the failed site without corrupting the other site's active mission or robot assignment.
   - Backward force-discharge can change parcel physical state before service state catches up.
4. Inspect stopped robots.
   - `K24A15MN` at station 1 and `K24A17MN` at station 2 must each be explainable: idle, assigned, blocked, waiting for parcel, or stopped by active error.
   - If neither robot is eligible for receiving, inspect stale locks, station occupancy, shuttle dispatch info, and mission state.
5. Re-trigger or repair dispatch.
   - After recovery, the system should either resume receiving for remaining parcels or explicitly expose the blocking state.
   - Silent stopped robots with parcels still present point to stale recovery state.

### Evidence

- RCS/scheduler logs around `09:32:10` to `09:33:10`.
- Feeder/lift package-tracking logs and IO timeline for upper-car light curtain and lift movement.
- Operation log for backward force-discharge and error recovery.
- Parcel IDs, destination grids, station/site UUIDs, robot IDs, and shuttle dispatch state before and after recovery.
- UI screenshots or video showing station 1/station 2 parcels and robot positions.
- Post-fix or workaround evidence proving dispatch resumes after the recovery sequence.

### Exclusions

- Do not stop at light-curtain hardware diagnosis unless IO evidence proves the light curtain is wrong and dispatch state recovers correctly.
- Do not use only `lift_entry_belt_coordinate_boundary` when the unresolved symptom is robots stopped and no robot continues receiving after recovery.
- Do not use only `multi_site_same_floor_dispatch` unless logs show pre-recovery site-to-site reassignment is the primary failure.
- Do not blame robot hardware without command/state logs showing valid commands and failed motion.

### Examples

- `m147-pt-0143`: at `09:32:10`, M147 no-scan infeed sent a left-side parcel to station 2 and `K24A15MN` went to station 2. The parcel entering the lift triggered `提升机移动时上车段光幕传感器触发`; both station 1 and station 2 lift modules had parcels. At `09:33:10`, after backward force-discharge and station 2 lift-error recovery, `K24A15MN` moved to station 1 and stopped, `K24A17MN` stopped at station 2, and no robot continued receiving.

- `m147-pt-0143`: no local logs, screenshots, videos, parcel IDs, robot state dumps, scheduler state, fix, or retest evidence are available. Treat this as a recovery-state diagnostic pattern, not a confirmed code root cause.

## Multi-Site Same-Floor Dispatch

Knowledge file: `docs/m147/knowledge/multi-site-same-floor-dispatch.md`

### First Checks

- Confirmed branch: standby wall assumption fails on M147 multi-wall layout.
  - In `m147-pt-0146`, K24A14MN should pick site 2 parcel `1781686035666-1` at `M147-SITE-2`, but standby point selection used the first configured managed wall.
  - The case analysis states M147 has multiple walls on one side and previous logic assumed the first managed wall must be the standby wall.
  - Fix commit: `e17c711: fix: 修正添加机器人的时候选取待机点错误的问题`.
- Confirmed branch: simultaneous same-floor arrivals expose site filtering / ordering error.
  - In `m147-pt-0148`, site 2 parcel `1781768354310-21` arrived at `2026-06-18T15:39:24.170000+0800`; site 1 parcel `1781768360147-20` arrived at `15:39:27.927000+0800`.
  - K24A14MN reached site 2 at `15:39:27.958000+0800`, then `dispatchingShuttleOnShuttleArrive` reassigned it toward site 1.
  - The source analysis says the filtered candidate sites contained only site 1, and points to an incorrect `hasShuttleDispatching` judgment.
- Likely branch: parcel-arrival ranking is computed after an incorrect site filter.
  - If filtering removes the current valid site, sorting by `arriveDate` cannot recover the correct target.
- Blocked branch: raw log window mismatch.
  - Downloaded gzip logs are available, but the directly searched timestamps did not align cleanly with the source analysis window; use the source screenshots/text as the primary evidence for this distilled rule.

### Evidence

- Exact site arrival timeline: parcel UUID, `arriveDate`, `siteUuid`, `trackName`, `targetFloor`, `sampleWallId`, and assigned `shuttleUuid`.
- Robot action timeline: `pre_arrive_load_point`, `dispatchingShuttleOnShuttleArrive`, `goto load point`, `setDispatchShuttleInfo`, `hasShuttleDispatching`.
- Area configuration: managed walls, standby wall, standby point, `originPoint`, and wall order in config.
- For simultaneous arrivals, preserve both site states before any filter/sort.

### Exclusions

- Exclude robot hardware fault if robot receives and executes `goto load point` commands but is redirected by service logic.
- Exclude pure path blockage only after checking whether the path request was generated from the correct standby/site target.
- Exclude parcel sensor fault if both parcels have valid `parcel arrive`, `isArrive`, and destination records.
- Do not decide from a single site log; compare both `M147-SITE-1` and `M147-SITE-2` at the same timestamp.

### Examples

- `m147-pt-0146`: multi-wall M147 layout caused wrong standby point selection; fix removed the first-wall-as-standby limitation.
- `m147-pt-0148`: simultaneous site arrivals on HT2 made K24A14MN switch between site 2 and site 1; source analysis points to incorrect site filtering / `hasShuttleDispatching`.

- `m147-pt-0148`: exact code fix is not recorded in the source case.

## Photoelectric Height-Limit Harness Label And DIO Misconnection

Knowledge file: `docs/m147/knowledge/photoelectric-height-limit-dio-label-miswire.md`

### First Checks

1. Engineering mapping
   - Confirm project, revision, device, input function, DI/DIO address, board type, bus, and node ID from the authoritative IO table or schematic.
2. Harness and label identity
   - Record harness part/revision, both endpoint labels, pinout, label template, BOM, ECN, and supplier/assembly batch.
   - A label is an identity claim, not proof of the cable's electrical endpoint.
3. Actual socket and continuity
   - Preserve the as-found state and readable board silkscreen.
   - Trace the cable continuously or use continuity testing under safe isolation.
4. Effective runtime mapping
   - Verify software/gateway mapping when runtime configuration can differ from the engineering table.
5. Functional behavior
   - Trigger the sensor and record expected and adjacent input states before and after correction.
6. Cross-project and production containment
   - Verify each project separately, then identify affected serials, WIP/inventory, label source, supplier/assembly lots, and rework/QA scope.

### Evidence

- Project/revision-specific IO table, schematic, harness drawing/BOM, pinout, ECN, and authoritative label template.
- Clear as-found and corrected photos with cable continuity and board silkscreen visible.
- Continuity or endpoint trace identifying the sensor lead.
- Before/after live input states while triggering the sensor.
- Effective runtime IO mapping if software/gateway configuration can override the table.
- Project-specific evidence for every named project or model.
- Affected serial/batch, WIP/inventory scope, supplier/assembly records, rework instruction, and QA result.

### Exclusions

- Do not infer actual socket insertion from loose-label photos without readable silkscreen or continuity.
- Do not infer a cable's function from its label alone.
- Do not replace the sensor before mapping function, harness, socket, and live input.
- Do not change firmware or CAN wiring to compensate for an unverified physical identity mismatch.
- Do not infer runtime effect or adjacent-channel function without input-state evidence.
- Do not extend a finding to another project from a shared title or part number alone.
- Do not claim correction or safety closure without functional retest and containment.

### Examples

Case `m147-pt-0177` provides these bounded facts:

- The M147 IO table maps `限高光电传感器` to DI02 on feeder-segment ALL CAN-4, `9352 BUS-1`, 1 MHz, CAN ID 12.
- Two field photos show `DIO2` and `DIO3` labels under visible part number `M001-K51-224B`, but do not independently identify which lead is the sensor or which socket it occupies.
- The source states the height-limit signal lead should be on DIO2 but was labeled and connected as DIO3.
- The title also names M149, but no M149 table, field photo, batch, or confirmation exists.

The reusable conclusion is to trace engineering identity through the harness and actual socket before runtime diagnosis. Actual insertion, runtime effect, correction, M149 scope, and production containment remain unverified.

- `m147-pt-0177`: clear socket/cable trace, drawings and label source, DI02/DI03 trigger state, corrected state, M149 evidence, affected serial/batch, and QA containment are absent.
