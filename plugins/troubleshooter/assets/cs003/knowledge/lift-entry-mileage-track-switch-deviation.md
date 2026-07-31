# CS003 Lift-entry Mileage Track-switch Deviation

source_set: `cs003-pt-0094`
runtime_area: `omniflow.cs003.lift_entry_mileage_track_switch_deviation`
confidence: `high` for the repeatable boundary-state symptom; `unconfirmed` for exact root cause and fix

## Route Signals

- CS003 / OmniFlow CEnd or upper lift status `12`.
- `到达目的时里程异常偏差` or equivalent destination-mileage deviation.
- Robot track/offset changes near `HT0@488.4`, `HT1@-6.19`, or `HT1@30.5/30.63`.
- Lift entry, track switch, position map, `PLAN CANCEL`, `RECOVER PATH`, or `LIFT_HOLD_FOR_ROBOT_ERROR` context.

## Symptoms

- CEnd or upper lift reports status `12` and destination-mileage deviation.
- Robot reaches the horizontal-track endpoint but the interpreted lift-segment offset is negative, unexpectedly non-zero, or never switches before the alarm.
- The same symptom may recur after reset/homing, so first fault and reproduction must be separated by epoch.

## Confirmed Pattern

- In one event epoch, `I39B67S` is interpreted as `HT0@488.4`, changes 50 ms later to `HT1@-6.19`, and settles near `HT1@30.52/30.63`.
- CEnd status `12` appears about 52.6 seconds after the first segment switch while the robot remains near `HT1@30.52`; therefore the first discontinuity and alarm trigger are related evidence, not proven to be the same state-machine event.
- Project configuration declares `horizontalTrackLength: 488.4`, origin `HT0@261.3`, pre-start `HT1@299`, and vertical length `418.8`.
- A separate post-reset/homing epoch aligns the same robot at `HT0@261.3`, targets `HT1@299`, reaches `HT0@488.4`, and reproduces the same CEnd mileage error.
- The source says lift-internal position should be `HT1@0`; retain this as a project claim until running code/config defines the coordinate invariant.

## Fault Tree

1. **Alarm identity**
   - Confirm CEnd status `12`, exact robot ID, exact error text, and component timestamps.
2. **Event-epoch separation**
   - Split first fault, hold/recovery, reset/homing, reproduction, and UI capture into separate epochs before correlation.
3. **Coordinate lifecycle**
   - Preserve route target, last HT0 endpoint, first HT1 samples, settled offset, marker state, destination check, timeout, and alarm transition.
4. **Map and boundary conversion**
   - Compare `horizontalTrackLength`, origin, pre-start, lift boundary, sign convention, and HT0-to-HT1 conversion with the running build.
5. **Arrival validation**
   - Inspect destination frame, tolerance, timeout, and why status `12` is delayed after the first switch.
6. **Physical marker and IO**
   - Correlate lift marker, alignment, limits, light curtain, and actuator state from PLC/CAN IO rather than a single UI panel.
7. **Transport**
   - Decode device/frame ownership and compare with a known-good traversal before treating raw response percentages as causal.
8. **Closure**
   - Require exact diff, deployed build, same-path retest, timeout-window observation, and recurrence evidence.

## Diagnostic Rules

- Build an event table keyed by robot and clock. Never merge the `17:14` first transition with the `17:25` post-homing reproduction.
- For lift status `12`, inspect interpreted track/offset before replacing lift hardware.
- When HT0 equals configured horizontal-track length and the next state is negative or unexpectedly non-zero HT1, prioritize boundary conversion and destination validation.
- Treat `HT1@0` as a project-specific expectation to verify, not a universal lift invariant.
- A same-error post-homing run strengthens reproducibility but does not identify whether scheduler, map, state machine, marker, or IO is defective.
- A delayed status transition requires timeout, hold, recover, and arrival-tolerance review; coordinate discontinuity alone is not the complete trigger proof.
- Raw transport `p` values are usable only with frame semantics and a healthy baseline. Long pre-incident traces in this case also contain many `0%`, `33%`, `50%`, and `67%` summaries.
- Ignore unrelated site load warnings unless a timestamped state transition shows they changed the lift-entry path.
- `更新调度stable尝试解决问题` is an action hypothesis, not a resolution.

## Check Order

1. Capture exact alarm, robot, CEnd state, and all relevant clocks.
2. Extract the last route target and the full track/offset sequence through the alarm timeout.
3. Compare the transition with the active position map and running dispatcher conversion logic.
4. Correlate marker/PLC/CAN IO and lift-rack state over the same window.
5. Decode transport only if semantic state and physical IO do not explain the mismatch.
6. Retest the identical path after a named build change and retain both successful and failed traces.

## Evidence Needed

- Active position map and authoritative HT0/HT1 lift-entry coordinate contract.
- Full semantic trace from route target through the previous alarm-timeout window.
- Lift marker, alignment, limit, light-curtain, and actuator PLC/CAN IO over the same clock window.
- Dispatcher/state-machine source diff, build ID, and deployment receipt.
- Repeated same-path before/after runs, including recurrence counts and failed traces.

## Logs And Files To Inspect

- Scheduler mission/target and path-generation records.
- Robot semantic track/offset trace around the endpoint and segment switch.
- CEnd status, timeout, hold, recover, and arrival-validation state transitions.
- Active position-map/config export and running build metadata.
- Decoded lift PLC/CAN IO; raw hexadecimal transport only after device/frame mapping.

## Likely Causes

- Highest-priority branch: disagreement among route intent, HT0/HT1 boundary conversion, lift marker state, and destination validation.
- Secondary branch: delayed timeout or recovery logic evaluates a stale or wrong coordinate frame.
- Conditional branch: physical marker/IO mismatch, but only when same-window decoded evidence supports it.
- Exact root cause remains unconfirmed until code/config and physical evidence close one branch.

## Exclusions And Unknowns

- Status `12` alone does not prove lift hardware failure.
- Mixed raw response percentages do not prove network or CAN loss without frame mapping and a known-good comparison.
- A later UI screenshot does not redefine the first event timestamp.
- `HT1@30.5` is not universally invalid without project coordinate semantics.
- Unknown: exact scheduler/state-machine defect, valid lift-entry coordinate contract, physical marker sequence, stable diff, deployed build, and post-fix recurrence result.

## Exclusion Checks

- Do not replace lift hardware from status `12` alone.
- Do not call `HT1@30.5` invalid across projects without the active coordinate contract.
- Do not infer packet loss from raw response percentages that also occur in pre-incident baselines.
- Do not treat a proposed stable update or one normal UI frame as fix verification.

## Confirmed Examples

- `cs003-pt-0094`: one epoch shows `HT0@488.4 -> HT1@-6.19 -> HT1@30.52/30.63` before delayed status `12`; a separate post-homing epoch reproduces the same error at the HT0 endpoint.

## Unresolved Examples

- `cs003-pt-0094`: exact conversion/arrival-validation defect, physical marker sequence, stable diff, deployment, and post-fix result remain unknown.

## Acceptance Matrix

- Same robot and same path traverse the boundary repeatedly.
- Track/offset follows the active project's declared coordinate contract.
- CEnd remains normal through the previous timeout window.
- Marker/PLC/CAN IO agrees with interpreted motion state.
- Exact build/diff and deployment receipt are retained.
- Both success and failure paths remain distinguishable; no closure is claimed from UI state alone.

## Specialist Routing

- Primary: `scheduler-traffic`, `robot-motion`.
- Add `embedded-software` for boundary conversion, timeout, and arrival-validation code.
- Add `vision-media` only for UI/map corroboration.
- Add `can-bus` or hardware only when decoded same-window IO supports those branches.
