# Load-end ACK Gate Blocking Lift Feed

## Symptoms

- M123 / Mini Pro reports robot loading failure, but the physical package remains on the lift/loading module and was not supplied to the robot.
- Source text or logs mention a `load_cmd` sequence whose robot ACK/load-end response is missing, timed out, or mismatched.
- Robot-side or central-control logs later report `SHUTTLE_LOAD_FAIL`, `ACK_TIMEOUT_ERROR`, or `LOAD_NO_ITEM_DETECTED`.
- Code or runtime state shows lift/conveyor feed permission depends on `isWaitForLoadEnd` or an equivalent robot load-end gate.

## Fault Tree

- Confirmed branch: the lift/conveyor feed gate was not satisfied because the robot load-end/ACK lifecycle did not complete cleanly.
  - In `m123-pt-0134`, source analysis says lift supply requires robot arrival plus robot loading ACK response.
  - Source marks robot arrival true and robot loading ACK false for `load_cmd seq 363926`.
  - Local log screenshot shows `zigbee-hook-M003R-load-363926`, `load_cmd payload`, `END_COMMAND_EVENT` / `reply_seq:363926`, then `SHUTTLE_LOAD_FAIL`, `ACK_TIMEOUT_ERROR`, and `LOAD_NO_ITEM_DETECTED`.
  - Local physical photo shows the package still on the lift/loading module after the fault.
- Feed-permission branch: `ConveyorV2ForSite.js` / `updateIsShuttleAtSite` gates `nextAllowConveyorThrowStatus` on station parcel arrival, no current errors, selected shuttle at site, `shuttle?.isWaitForLoadEnd`, and non-force-throw state.
- Consequence branch: `LOAD_NO_ITEM_DETECTED` can be downstream of "lift never supplied the item" when the physical package is still on the module.
- Ambiguity branch: an `END_COMMAND_EVENT` with matching `reply_seq` does not by itself prove the full robot ACK/load-end lifecycle was accepted by the supply gate; verify raw command, ack timeout, and state clear timing.

## Evidence Needed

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

## Logs And Files To Inspect

- App/zigbee logs: search robot ID plus `load_cmd`, `zigbee-hook-<robot>-load`, `seq`, `reply_seq`, `END_COMMAND_EVENT`, `ACK_TIMEOUT_ERROR`, `SHUTTLE_LOAD_FAIL`, `LOAD_NO_ITEM_DETECTED`.
- Conveyor/lift logs: search station/site, parcel arrival, `allowConveyorThrow`, `nextAllowConveyorThrowStatus`, `isShuttleAtSite`, `isWaitForLoadEnd`, `isForceThrow`, and current error list.
- Code: inspect `ConveyorV2ForSite.js`, especially `updateIsShuttleAtSite`, selected `shuttle`, parcel destination, and feed permission conditions.
- Media: inspect whether the package remained on the lift, dropped, or was actually received by the robot.

## Diagnostic Rules

- If the package remains on the lift module, do not start by replacing robot load sensors from `LOAD_NO_ITEM_DETECTED`; first prove the lift was allowed to feed.
- If logs contain `ACK_TIMEOUT_ERROR` or a failed load-end lifecycle for the active `load_cmd` sequence, treat `LOAD_NO_ITEM_DETECTED` as a downstream symptom until feed permission is reconstructed.
- Match ACK/load-end events by robot ID, load sequence, timestamp, and state transition. A matching `reply_seq` in one event is not enough if timeout/error handling already cleared the active wait state.
- Check whether `isWaitForLoadEnd` or equivalent state was false, stale, or cleared before the feed gate evaluated.
- Separate this branch from light-curtain pre-trigger: require raw/filter optical-curtain evidence before using the pre-trigger rule.
- Separate this branch from stale reached-event: require mismatched `target_reached_event` / offset evidence before using the target-correlation rule.

## Likely Causes

- Robot load ACK/load-end response was missing, late, or not accepted by central-control state.
- The active load sequence timed out and cleared `isWaitForLoadEnd` before the lift feed gate was allowed to open.
- Central-control feed permission required `isWaitForLoadEnd`, but the robot command lifecycle and conveyor state were not synchronized.
- Error handling turned a supply-gate failure into a robot no-item error, masking the upstream no-feed condition.

## Exclusion Checks

- Do not classify as optical-curtain pre-trigger unless logs show `raw 1, filtered 1` before loading or equivalent sensor pre-trigger evidence.
- Do not classify as stale go-to-load-point reached-event unless dispatch/RCS logs show wrong target offset or request lifecycle mismatch.
- Do not classify as mechanical lift jam from a package-still-on-lift photo alone; inspect command ACK, feed permission, and conveyor error state.
- Do not treat `END_COMMAND_EVENT` alone as successful supply; check timeout/error handling and whether the lift permission actually became true.

## Confirmed Examples

- `m123-pt-0134`: at `2026-05-11 11:50:15`, M003R loading failed while the package stayed on the lift module. Source text says `load_cmd seq 363926` did not get the robot ACK needed for lift supply. Local screenshots show the `load_cmd` sequence, `ACK_TIMEOUT_ERROR`, `SHUTTLE_LOAD_FAIL`, `LOAD_NO_ITEM_DETECTED`, and the code gate containing `shuttle?.isWaitForLoadEnd`.

## Unresolved Examples

- `m123-pt-0134`: raw zigbee, conveyor, and robot-side logs are not local; exact ACK semantics and final fix must be verified from raw logs or source diff. The durable lesson is the supply gate: when the package remains on the lift, reconstruct load-end/ACK state before treating no-item as a sensor absence.

## Specialist Routing

- Start with `scheduler-traffic` for station/lift feed permission, shuttle selection, and mission/load state.
- Add `embedded-software` for load command ACK, timeout, and robot-side load-end handling.
- Add `vision-media` to confirm the package remained on the lift module.
