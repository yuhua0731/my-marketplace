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
  - The request produced 43 target responses: 42 `setTargetRes:false` and one `setTargetRes:true`.
  - Event `tsp:1773909873299` was generated for the prior standby target `HT3@1.66` at `16:44:33.299`, 17.859 seconds before the new request, and was sent 36 times before that request.
  - The same event arrived again at `16:44:51.434`, after the one successful target response, with `currentTrackName: HT3` and `currentOffset: 1.6599999999999999`; its age was 18.135 seconds.
  - Central control treated that event as `pre_arrive_load_point`, set mission, marked `true arrive`, and entered load/check-load logic.
  - M004R then reported `SHUTTLE_LOAD_FAIL` and `LOAD_NO_ITEM_DETECTED`.
- Fix branch: split the go-to-load-point state into request-in-progress and request-accepted states.
  - Source screenshot shows the corrected code using `GOTO_LOAD_POINT_REQUESTING` before `goToTarget.send(true)`.
  - It changes to `GOTO_LOAD_POINT_REQUESTED` only after `sendResult.success`.
  - This split is necessary but not sufficient: the consumed stale event arrived after the successful response, so the requested state must still validate target offset and request generation.
- Correlation branch: reached events must match the active accepted target.
  - Match robot, track, requested offset, request lifecycle, and preferably request/event id or target generation.
  - Track-only matching is insufficient when the same robot remains on the same track but at a different offset.
- Event cleanup branch: independently trace reached-event ACK and pending-state cleanup.
  - Event `1773909873299` was sent 141 times in the available trace, received one recorded ACK, and was sent 104 more times after that ACK.
  - This may keep stale events available, but it is not by itself proof of why central control accepted the event as the active arrival.
- Positive-control branch: an operationally successful load does not prove event correlation is correct.
  - The same M004R control at `16:44:25.781` requested `HT3@3.023` but consumed an older reached event for `HT3@2.42` at `16:44:26.015` and still completed loading.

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
  - `target_reached_event` with event ID/time, `currentTrackName`, `currentOffset`, resend count, ACK, and pending-state cleanup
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
- Use separate states such as `GOTO_LOAD_POINT_REQUESTING` and `GOTO_LOAD_POINT_REQUESTED`, and still require a request token/target generation plus track/offset match in the requested state.
- Confirm the fix by injecting an old reached event both before and after target acceptance and proving it is ignored; load/check-load may start only after target success plus a matched arrival.
- A successful physical load is not a sufficient regression result because the positive-control window also consumed a stale reached event.
- Trace post-ACK retransmission as a separate sender cleanup/correlation problem; do not use it as a substitute for proving the false-arrival acceptance path.

## Likely Causes

- State machine enters go-to-load-point / load-arrival handling before scheduler target response success.
- Previous `target_reached_event` remains in the dispatch stream and is not correlated against the active requested offset.
- Arrival handler matches robot and track but not request generation, target offset, or request-accepted state.
- Load/check-load command is triggered from a false arrival, so the robot reports no item even though the physical root cause is upstream state correlation.

## Exclusion Checks

- Do not replace robot load sensors solely from `LOAD_NO_ITEM_DETECTED`; first prove the robot was actually at the requested load point when the load command was sent.
- Do not classify this as station light-curtain failure unless station logs show the parcel was incorrectly tracked before the robot command lifecycle.
- Do not merge with target-reached ack-timeout no-pickup. Ack-timeout no-pickup is a previous reached event not cleared; this branch is an old reached event being accepted as a new arrival.
- Do not treat `setTargetRes:true` as sufficient: a stale reached event may arrive afterward and still be accepted unless request generation and target offset are checked.

## Confirmed Examples

- `m123-pt-0016`: M004R was requested to `HT3@3.023`; 43 responses contained 42 failures and one success, then an 18.135-second-old `target_reached_event` for `HT3@1.66` was accepted as arrival. Central control entered load logic while odometry was still near `HT3@1.66`, then M004R reported `SHUTTLE_LOAD_FAIL` / `LOAD_NO_ITEM_DETECTED`. The source fix split requesting from requested state, but complete protection also requires target-generation and offset correlation.

## Unresolved Examples

- `m123-pt-0016`: local evidence does not include the final merged source-code diff, deployed build, post-fix stale-event injection test, scheduler pending-event state, or a synchronized robot-side trace. The 141 sends and 104 post-ACK sends prove a cleanup anomaly in the available trace, not its internal cause or final duration.

## Specialist Routing

- Start with `scheduler-traffic` for mission assignment, target request lifecycle, and event correlation.
- Add `embedded-software` for state-machine implementation and load-command timing.
- Add `vision-media` only to confirm the physical parcel drop / robot not present window.
