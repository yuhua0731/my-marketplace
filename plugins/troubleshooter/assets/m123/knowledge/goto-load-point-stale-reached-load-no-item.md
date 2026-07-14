# Go-to-load-point Stale Reached Event Causing Load No Item

## Symptoms

- M123 / Mini Pro reports robot loading failure around a station or lift-module handoff.
- Field description may say the robot did not actually arrive, but the lift module fed the parcel out and the parcel dropped.
- Robot later reports `LOAD_NO_ITEM_DETECTED`, `SHUTTLE_LOAD_FAIL`, or repeated check-load failures.
- Logs show go-to-load-point commands followed by a `target_reached_event` whose offset does not match the newly requested load point.

## Fault Tree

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

## Evidence Needed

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

## Logs And Files To Inspect

- App or generic logs: search robot name, `goto load point`, `begin go to loadPoint`, `status change`, `pre_arrive_load_point`, `begin_load`, `finish_load`, `begin send check load command`, `LOAD_NO_ITEM_DETECTED`.
- DispatchSocket/RCS trace: search `setTarget`, `setTargetRes`, `targetIsLoadPoint`, `target_reached_event`, robot name, target track, and target offset.
- Code: inspect the state transition around `toLoadPoint`, `goToTarget.send(true)`, target-reached handler, and load-point arrival handler.

## Diagnostic Rules

- If a load failure follows a "robot did not come" report, inspect target-request lifecycle before diagnosing load sensors.
- If `setTargetRes=false` appears before a reached event, do not trust the reached event unless it is correlated to the later accepted request.
- If requested offset and reached-event offset differ, treat the event as stale or mismatched until proven otherwise.
- Do not send load commands from a generic `GOTO_LOAD_POINT` state that was entered before scheduler response success.
- Use separate states such as `GOTO_LOAD_POINT_REQUESTING` and `GOTO_LOAD_POINT_REQUESTED`, or use a request token/target generation gate.
- Confirm the fix by showing that stale reached events during the requesting state are ignored and load/check-load starts only after target success plus matched arrival.

## Likely Causes

- State machine enters go-to-load-point / load-arrival handling before scheduler target response success.
- Previous `target_reached_event` remains in the dispatch stream and is not correlated against the active requested offset.
- Arrival handler matches robot and track but not request generation, target offset, or request-accepted state.
- Load/check-load command is triggered from a false arrival, so the robot reports no item even though the physical root cause is upstream state correlation.

## Exclusion Checks

- Do not replace robot load sensors solely from `LOAD_NO_ITEM_DETECTED`; first prove the robot was actually at the requested load point when the load command was sent.
- Do not classify this as station light-curtain failure unless station logs show the parcel was incorrectly tracked before the robot command lifecycle.
- Do not merge with target-reached ack-timeout no-pickup. Ack-timeout no-pickup is a previous reached event not cleared; this branch is an old reached event being accepted as a new arrival.
- Do not treat a later `setTargetRes:true` as sufficient if an earlier stale reached event already advanced the state machine.

## Confirmed Examples

- `m123-pt-0016`: M004R was requested to `HT3@3.023`; dispatch trace first returned many `setTargetRes:false` responses, then a stale `target_reached_event` for `HT3@1.66` was accepted as arrival. Central control set the mission and entered load logic, then M004R reported `SHUTTLE_LOAD_FAIL` / `LOAD_NO_ITEM_DETECTED`. Source fix split `GOTO_LOAD_POINT` into request-in-progress and request-success states.

## Unresolved Examples

- `m123-pt-0016`: local evidence does not include the final merged source-code diff, scheduler DB snapshot, or full robot-side motion trace proving physical offset at the exact event time. The durable lesson is the state/request correlation rule, backed by app logs, dispatch trace, and source screenshots.

## Specialist Routing

- Start with `scheduler-traffic` for mission assignment, target request lifecycle, and event correlation.
- Add `embedded-software` for state-machine implementation and load-command timing.
- Add `vision-media` only to confirm the physical parcel drop / robot not present window.
