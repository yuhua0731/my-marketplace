# Single-Parcel Multi-Parcel Alarm: Geometry, Sensor Edges, And Belt-Speed Chain

## Symptoms

- OmniSort / M147 reports `供包机多包` while video shows one physical parcel entering the lift module.
- Source text says the upper-car light curtain triggered once, but raw IO is absent.
- The parcel is visibly deformed/concave; geometry is context, not a confirmed cause.

## Evidence Boundary From m147-pt-0147

- Direct video confirms one visible parcel and the exact `2026-06-16 15:45:25` multi-parcel popup. A second video confirms one long carton with a dipped/deformed top profile.
- Visible indicator color changes do not identify a sensor channel or edge sequence.
- Current M147 revision 83 claims the cause matches M145's minimum-parcel case.
- Linked M145 evidence directly reads `35.525` and `48.795 m/min`, a ratio of `0.7280` or about 27.2% lower, and source/chat material claims equal coefficients, close reducer ratios, a `φ38 -> φ30` lift-roller change, and a coefficient remedy.
- No M147-specific command, coefficient, effective readback, speed measurement, roller identity, sensor timeline, repair, or retest exists. The M145 mechanism is therefore a high-priority M147 branch, not a confirmed M147 root cause.

## Fault Tree

1. Correlate one event.
   - Align station, timestamp, package ID, camera creation time, popup, raw controller/package logs, configuration revision, and recovery action.
2. Establish physical item count.
   - Review complete camera coverage for a true second item, overlap, unseen item, one physical item, and stale tracked-item state.
3. Trace the sensor and alarm chain.
   - Identify upstream, lift-entry, and multi-parcel channels; capture raw edges, polarity, mapping, debounce/window, blind zones, contamination/alignment/wiring, and the exact alarm predicate.
   - A lamp color is not a named IO edge.
4. Trace transport speed and length estimation.
   - Follow `command/duration -> coefficient -> effective config -> motor RPM -> reducer -> roller/effective radius -> belt speed -> parcel displacement -> measured length/sensor window -> alarm decision`.
   - Distinguish belt stop, parcel stop, slip, sensor termination, and state-machine termination.
5. Test parcel geometry as a variable.
   - Record calibrated dimensions, mass, support, concavity depth/profile, surface, skew, orientation, human contact, and approved envelope.
   - Repeat the same parcel in controlled orientations and compare normal/minimum known-good parcels.
6. Inspect package state and duplicate logic.
   - Check package identity, occupancy lifecycle, state transitions, timeouts, stale cache, and duplicate/multi-parcel decision inputs.
7. Prove or reject the cited M145 mechanism locally.
   - Verify M147 mechanical revision, roller/reducer identity, command, effective coefficient/readback, aligned physical speeds, residual slip/load, and measured parcel displacement.
8. Validate the correction.
   - Record exact change and deployed identity; repeat deformed, rotated, normal, and minimum parcels while checking sensor edges, length, speed, transfer, overshoot/slip, and recurrence.

## Diagnostic Rules

- One visible parcel plus a multi-parcel alarm confirms a count/state contradiction, not a sensor, geometry, or software root cause.
- The popup proves alarm occurrence and operator recovery instruction only; removing parcels or clearing UI state is not a repair.
- Treat the source's single-light-curtain statement as a claim until the named raw IO edge trace is available.
- Treat concavity/deformation as an A/B test dimension, not a cause inferred from appearance.
- Preserve linked M145 values as M145 evidence only: `35.525/48.795 = 0.7280`, about 27.2% lower. Do not transfer that ratio, `φ38 -> φ30`, or a coefficient change to M147 without local proof.
- Equal command or nominal coefficient does not imply equal belt surface speed after configuration precedence, reducer, roller, belt, load, or slip effects.
- Require parameter source, units/formula, precedence, hardware-revision mapping, apply/reload, and runtime readback before changing scaling.
- Close only with a cause-directed change and repeated same/rotated/deformed/normal parcel tests that include sensor, length, speed, transfer, and regression evidence.

## Evidence Needed

- Raw feeder/lift/controller and package-tracking logs around `15:45:25`, package ID, alarm predicate, and complete pre/post state sequence.
- Named sensor map and raw edge timeline for upstream, lift-entry, and multi-parcel channels; polarity, debounce/window, mapping, and synchronized video.
- Calibrated parcel dimensions, mass, support, concavity profile, orientation, approved envelope, repeatability, rotated A/B, and known-good comparisons.
- M147 command/duration, coefficient names/values/units/formulas, config source/precedence/revision, apply/reload and effective readback.
- M147 motor RPM/current, reducer assignment, roller drawing/diameter/revision, repeated belt speed, slip/load/tension, parcel displacement, and measured length.
- Exact correction, deployed build/config/mechanical identity, repeated post-fix tests, side effects, affected scope, and recurrence result.

## Logs And Files To Inspect

- Feeder/lift state-machine, package tracking, sensor IO, alarm evaluation, motor/drive telemetry, parameter loading/readback, length calculation, and recovery logs.
- Search: `15:45:25`, `供包机多包`, `上车段光幕`, `提升模组`, `multi parcel`, `sensor edge`, `debounce`, `package id`, `package tracking`, `belt speed`, `parcel length`, `effective config`, `coefficient`, `roller diameter`, `35.525`, `48.795`, `0.728`, `φ38`, `φ30`.

## Likely Causes

- High-priority but unconfirmed: M147 effective speed/configuration/mechanical chain differs from the model used for parcel displacement, length, or detection, as suggested by the cited M145 case.
- Sensor-channel mapping, edge/debounce/window, alignment, contamination, wiring, or decision-input mismatch.
- Package geometry/orientation interacts with sensing, support, slip, or length estimation.
- Stale/duplicate package identity or controller-state lifecycle reports multiple occupancy for one physical item.
- A true second or unseen parcel remains possible only where camera coverage or state evidence is incomplete.

## Exclusion Checks

- Do not call concavity the root cause from the title and visible profile.
- Do not infer one clean light-curtain pulse from an indicator color; require named raw IO.
- Do not confirm M145's roller/coefficient mechanism on M147 from the citation alone.
- Do not copy the M145 ratio or coefficient remedy without M147 hardware/configuration/speed evidence and acceptance limits.
- Do not replace sensors before separating physical occupancy, channel mapping, transport, and package-state branches.
- Do not route first to scheduler/site dispatch unless physical/sensor/transport evidence is valid and stale service-side duplicate state or post-recovery assignment remains.
- Do not declare a true two-parcel event when reviewed media shows one item; retain unseen/stale-item uncertainty instead.
- Do not treat parcel removal, UI recovery, a proposed change, or one successful run as verified closure.

## Confirmed Examples

- `m147-pt-0147` confirms one visible deformed parcel and an exact station-2 `供包机多包` alarm at `2026-06-16 15:45:25`. It confirms the count/state contradiction and the need to separate item count, sensor edges, transport/length modeling, geometry, and package state.

## Unresolved Examples

- `m147-pt-0147` lacks raw IO/logs, calibrated parcel geometry, M147 command/configuration/mechanical/speed evidence, exact correction, and retest. Revision 83's M145 same-cause statement remains a cross-case hypothesis.

## Specialist Routing

- `embedded-software`: alarm predicate, sensor mapping/edges, package state, speed/length logic, effective configuration, drive state, and parameter loading.
- `mechanical-structure`: parcel envelope/orientation, roller/reducer/belt identity, effective diameter, support/transfer geometry, tension/slip/load, and mechanical validation.
- `vision-media`: physical item count, parcel profile, transfer sequence, indicator limitations, calibrated A/B capture, and post-fix visual acceptance.
- Add `scheduler-traffic` only for a remaining service-side duplicate state or post-recovery assignment symptom.
