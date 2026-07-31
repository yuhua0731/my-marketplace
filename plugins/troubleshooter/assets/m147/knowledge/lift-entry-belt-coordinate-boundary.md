# M147 Lift-entry Belt Coordinate Boundary And Package Ownership Divergence

source_set: `m147-pt-0145`
case_count: 1 M147 Mini Pro lift-entry case
status: runtime knowledge for a real/stable entry-light-curtain obstruction concurrent with package tracking rejecting the parcel at the configured belt-end boundary; exact correction remains unverified

## Symptoms

- M147 / Mini Pro in no-scan feeding mode sends a parcel toward site 2.
- UI reports `提升机移动时上车段光幕传感器触发` while the parcel enters the lift module.
- Field text says the upper-car light curtain is stably triggered by the parcel rather than falsely triggered.
- The same event window repeatedly reports `package_tracing.c:130 pack_num: 7, package not found on belt`.
- Logged values show `belt_end: 3.062000` and `package_tail: 3.062833`; source analysis separately reports upper-car segment tail `3.063` versus belt end `3.062`.

## Fault Tree

1. Correlate the event before assigning cause.
   - Align popup time, package ID, package-tracing failures, coordinate values, and loading-controller states.
2. Separate real parcel occupancy from false light-curtain input.
   - A physically present parcel can keep the curtain active while software tracking has already lost belt ownership.
   - A false input has no corroborating object and requires IO-edge, alignment, contamination, or wiring checks.
3. Inspect package ownership at the belt boundary.
   - Compare `package_tail` with `belt_start` and `belt_end` in the same timestamp window.
   - Record the signed delta. Here, `3.062833 - 3.062000 = 0.000833` coordinate units.
4. Reconcile effective coordinate configuration.
   - Compare segment head/tail, belt start/end, measurement/calibration points, package-length/offset inputs, lift handoff boundary, units, configuration revision, and runtime readback.
5. Inspect boundary semantics and handoff ordering.
   - Check inclusive/exclusive comparison, precision, rounding, tolerance, and ownership transfer across `LOADING_IDLE`, `LOADING_LIFT_MOVE`, and `LOADING_PACKAGE_INTO`.
6. Check parcel motion and geometry.
   - Verify incomplete discharge, slip, skew, measured length, tracking offset, physical retention, or a parcel held at the curtain.
7. Close with an identified correction and retest.
   - Repeat normal and near-end parcels through the same site and prove ownership persists until handoff completes.

## Diagnostic Rules

- The alarm text alone does not distinguish a real obstruction from a false sensor trigger; establish physical occupancy first.
- If a real/stable curtain trigger coincides with repeated `package not found on belt`, prioritize package-boundary and handoff consistency before replacing the sensor.
- Compare all coordinate values in one event window and preserve exact precision. Do not round values before evaluating a boundary failure.
- Do not call `0.000833` millimetres. It is `0.000833` coordinate units until the effective configuration proves the unit; if the unit is metres, it corresponds to about 0.833 mm.
- A source or offline configuration value is not the effective value. Capture configuration revision, application/reload result, and runtime readback.
- Near a boundary, inspect comparison semantics, numeric precision, tolerance, package length/offset computation, and state-transition order.
- Treat no-scan mode as context unless a mode comparison or mode-specific code/log path proves causality.
- The popup instruction to remove all feeder parcels is operational recovery, not root-cause correction.
- Close only with the exact change plus repeated normal and near-boundary parcels showing no package loss, stable ownership through lift handoff, and no alarm recurrence.

## Evidence Needed

- Raw feeder/lift logs around the event, including configuration loading and complete pre/post state transitions.
- Effective running coordinates, units, configuration revision, write/apply/reload result, and readback for segment, belt, measurement, and handoff boundaries.
- Source/build identity or instrumentation showing inclusive/exclusive comparison, precision, rounding, and tolerance.
- Upper-car light-curtain IO waveform or timestamped input-edge trace.
- Video or frame sequence showing parcel position, geometry, discharge, and curtain occupancy.
- Exact corrected value and a post-change normal/near-boundary retest.

## Logs And Files To Inspect

- Alarm: `提升机移动时上车段光幕传感器触发`.
- Package trace: `package_tracing.c:130`, `pack_num`, `package not found on belt`.
- Coordinates: `belt_start`, `belt_end`, `package_length`, `package_tail`, segment head/tail, measurement points, handoff boundary, units, tolerance.
- Derived position: `centered_tail_position`, `center_offset_in_m`, `package_to_waiting_distance`, motor position.
- States: `LOADING_IDLE`, `LOADING_LIFT_MOVE`, `LOADING_PACKAGE_INTO` and adjacent entry/exit transitions.
- Physical/IO: upper-car light curtain, entry/exit sensors, parcel occupancy, belt motion, slip, skew, incomplete discharge.

## Likely Causes

- Effective segment/belt/handoff boundaries are inconsistent, so a physically present parcel is outside the software belt interval.
- Package-tail computation, precision, comparison semantics, or state-transition ordering rejects a near-end parcel prematurely.
- Parcel slip, skew, length/offset error, or incomplete discharge moves the tracked tail beyond the configured boundary.
- Sensor hardware is secondary when physical occupancy is real and coordinate evidence is present; it becomes primary only when the input contradicts the object state.

## Exclusion Checks

- Do not diagnose a pure light-curtain false trigger when the parcel is independently shown to occupy the curtain; without IO evidence, keep hardware truth bounded rather than calling it proven.
- Do not replace or realign the sensor before comparing package tail, belt end, segment boundary, and effective runtime configuration.
- Do not choose `3.063`, `3.062`, or a software tolerance as the repair without configuration semantics and a retest.
- Do not make no-scan mode causal from one incident.
- Do not route to concave/multiple-parcel handling without geometry or multi-object evidence.
- Do not route to scheduler/site-dispatch recovery unless the unresolved symptom occurs after recovery as robot assignment or no-repick behavior.
- Do not treat parcel removal and UI recovery as proof of root-cause elimination.

## Confirmed Examples

- `m147-pt-0145`: the UI records the lift-moving upper-car light-curtain alarm at `2026-06-18 10:10:13`; source text says the curtain was stably occupied; the same event window repeatedly reports package 7 not found on belt and shows `package_tail: 3.062833` beyond `belt_end: 3.062000`. This confirms the reusable physical-occupancy/software-ownership divergence and prioritizes coordinate-boundary diagnosis.

## Unresolved Examples

- `m147-pt-0145`: exact coordinate units, effective configuration, comparison semantics, light-curtain IO, physical parcel sequence, corrected field/value, and post-fix retest are absent. Coordinate mismatch is strongly supported, but the exact root cause and fix are not confirmed.

## Specialist Routing

- Start with `embedded-software` for package tracking, effective configuration, numeric boundary semantics, and lift-entry state transitions.
- Add `vision-media` for popup/log screenshots and physical parcel/light-curtain evidence.
- Add `scheduler-traffic` only when the remaining symptom is post-recovery robot assignment, site dispatch, or no-repick behavior.
