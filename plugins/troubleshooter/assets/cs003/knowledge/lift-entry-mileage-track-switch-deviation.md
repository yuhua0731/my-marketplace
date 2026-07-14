# CS003 Lift-entry Mileage Track-switch Deviation

source_set: `cs003-pt-0094`
case_count: 1 CS003 OmniFlow lift-entry mileage deviation case
status: runtime routing rules for CS003 CEnd lift status 12 where a robot crosses from `HT0@488.4` to an abnormal `HT1` offset and the lift stops with destination-mileage deviation

## Symptoms

- CS003 self-test mode reports lift error after a robot enters the lift.
- Sort Control System popup says `上升端提升机状态为：12 详细信息：I39B67S 到达目的时里程异常偏差，停止运行!`.
- The involved robot is `I39B67S`.
- The abnormal trace is `HT0@488.4 -> HT1@-6.19 -> HT1@30.52/30.63`.
- Source discussion says expected lift-internal coordinate should be `HT1@0`.

## Fault Tree

1. Confirm this is CEnd lift status `12` with destination-mileage deviation.
   - UI screenshot and all-log both report `I39B67S 到达目的时里程异常偏差，停止运行!`.
2. Inspect the robot trace around the lift-entry timestamp.
   - `17:14:11.116`: `HT0@488.4`.
   - `17:14:11.166`: `HT1@-6.19`.
   - `17:14:12.072`: `HT1@30.63`.
   - `17:15:03`: `HT1@30.52` with CEnd status `12`.
3. Correlate with dispatch target and site.
   - The target was `HT0@147.1`, grid `CS003-WALL-A-1-3-2`, after leaving `CS003-SITE-1`.
   - The position map has `horizontalTrackLength: 488.4`, site `HT0@339.8`, and vertical track length `418.8`.
4. Prioritize map/boundary conversion and scheduler path interpretation.
   - A track switch at the horizontal endpoint with negative/non-zero lift offset is stronger evidence than a generic lift hardware fault.
5. Verify fix by retesting the same path and proving the lift-entry coordinate stays near `HT1@0` and CEnd status remains normal.

## Diagnostic Rules

- For CS003 `提升机状态 12` / `到达目的时里程异常偏差`, search the shuttle trace before opening hardware branches.
- Treat `HT0@488.4` as the horizontal-track boundary when `positionMap.horizontalTrackLength` is `488.4`.
- Treat `HT1@-6.19`, `HT1@30.52`, or `HT1@30.63` immediately after lift entry as abnormal unless the project map explicitly defines those offsets as valid.
- Preserve mission target, grid, site, and position map in the same evidence set; the fault is a route/position interpretation issue.
- Do not close on "update dispatcher stable" without a post-update run showing the boundary coordinate and CEnd status.
- If logs show `LIFT_HOLD_FOR_ROBOT_ERROR` after `PLAN CANCEL AT HT0 @ 488.4`, route to scheduler/traffic plus robot-motion before lift hardware replacement.

## Evidence Needed

- Raw position-map export or diff for CS003 before/after the stable dispatcher update.
- Dispatcher source diff or release note proving the lift-entry coordinate conversion change.
- Post-fix retest trace for `I39B67S` or the same path showing `HT0@488.4 -> HT1@0` and no CEnd status 12.
- Lift PLC/CAN IO timeline at `17:14:11` to `17:15:04` to exclude secondary sensor or actuator effects.
- Any calibration record for lift marker, track boundary, and site `CS003-SITE-1`.

## Logs And Files To Inspect

- Case body: `cases/accepted/cs003/0094-AmehwCTYXi4fRgkbZ7ccILwZnKf-2026-06-08-CS003开机提升机报错.md`.
- Images:
  - `assets/cs003-pt-0094/001-image-e67fa7d1047b.jpg`: UI popup at `2026-06-08 17:26:07`.
  - `assets/cs003-pt-0094/002-image-5fcb37b5717b.jpg`: map location near lift at `2026-06-08 17:26:37`.
  - `assets/cs003-pt-0094/003-image-5bd43cfb1895.png`: tmux evidence for plan cancel/recover path/lift error.
  - `assets/cs003-pt-0094/004-image-3261b1b82b66.png`: JSON view with `CEnd.status:"12"`.
  - `assets/cs003-pt-0094/005-image-2d5ef4d0fa63.png`: combined tmux evidence for `HT0@488.4`, `HT1@-6.19`, `HT1@30.518`.
- Logs:
  - `assets/cs003-pt-0094/007-source-XTaXbaZw7o4HoLxrvBAcWsf1nHF.log`: shuttle trace lines `163421`, `163423`, `163459`, `165481`, `179183`.
  - `assets/cs003-pt-0094/006-source-AACGbrVcIobWjExaiNbcXvIXnOg.log`: UI/debug log lines `28427`, `28461`, `32511`.
  - `assets/cs003-pt-0094/008-source-JKG0bfPIHobcoixShJGcVJJ4nMd.gz`: all-log lines `5190`, `31331`, `31335`, `31670`, `31671`.
- Search terms: `cs003-pt-0094`, `I39B67S`, `CS003-LIFT-CEnd`, `到达目的时里程异常偏差`, `status":"12`, `HT0`, `HT1`, `488.4`, `-6.19`, `30.518`, `30.63`, `LIFT_HOLD_FOR_ROBOT_ERROR`, `PLAN CANCEL`, `RECOVER PATH`, `horizontalTrackLength`, `target offset: 147.1`.

## Likely Causes

- The robot is interpreted at the horizontal track endpoint (`HT0@488.4`) and then mapped into the lift segment with a negative or large non-zero offset.
- The lift-entry marker or position-map boundary conversion causes CEnd to judge the robot as not reaching the expected destination mileage.
- The scheduler path still targets `HT0@147.1`, so the lift crossing is an intermediate boundary; the fault likely sits in scheduler route/position conversion or dispatcher stable logic.

## Exclusion Checks

- Do not replace lift hardware from status `12` alone; confirm the robot track/offset first.
- Do not route to generic sensor/light-curtain faults unless same-window IO evidence precedes the coordinate mismatch.
- Do not route to CAN or embedded power faults unless there are same-window motor, CANopen, reboot, or voltage alarms.
- Do not treat the later `17:25:31` `HT0` display as the root timestamp without checking the `17:14:11` trace.
- Do not rely on the UI screenshot alone; pair it with raw shuttle/debug log lines.

## Confirmed Examples

- `cs003-pt-0094`: CS003 self-test mode, robot `I39B67S`, CEnd lift status `12`. The raw trace shows `HT0@488.4` at `17:14:11.116`, then `HT1@-6.19` at `17:14:11.166`, then `HT1@30.63` at `17:14:12.072`; UI/debug state later shows `HT1@30.518750000000011` with `CEnd.status:"12"` and the destination-mileage deviation error.

## Unresolved Examples

- `cs003-pt-0094`: missing stable dispatcher diff, position-map diff, post-fix retest, and lift PLC/CAN IO timeline.

## Specialist Routing

- Start with `scheduler-traffic` for mission target, path generation, position-map, and dispatcher stable behavior.
- Add `robot-motion` for track/offset trace interpretation and boundary crossing.
- Add `embedded-software` if the dispatcher or lift-rack state machine implementation needs code-level review.
- Add `vision-media` only to confirm UI state and map/lift location from screenshots.

