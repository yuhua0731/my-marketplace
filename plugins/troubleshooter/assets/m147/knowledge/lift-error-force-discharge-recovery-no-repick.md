# Lift Error Force-discharge Recovery No Repick

source_set: `m147-pt-0143`
case_count: 1 M147 / Mini Pro backward force-discharge recovery no-repick case
status: runtime rules for direction-specific feeder recovery and post-recovery dispatch convergence

## Symptoms

- M147 / Mini Pro is in no-scan infeed mode.
- At `09:32:10`, a parcel is sent to station 2 left-side area and
  `K24A15MN` goes to receive it.
- Parcel entry reports `提升机移动时上车段光幕传感器触发` while station 1 and
  station 2 lift modules both hold parcels.
- At `09:33:10`, after backward force-discharge and station 2 recovery,
  `K24A15MN` stops at station 1, `K24A17MN` stops at station 2, and no robot
  continues receiving.

## Source-Supported Cause

Current Feishu revision `133` says `adc2f43` fixed a Mini Pro feeder-recovery
bug: product-specific handling covered forward force-discharge but did not
cover backward force-discharge. This is a source-named cause/fix. Without the
diff, build identity, deployment record, state logs, and post-fix retest, it
does not prove the exact omitted operation or field closure.

## Fault Tree

1. Split the episode.
   - Diagnose the initial light-curtain alarm separately from the later
     backward-recovery no-repick failure.
   - Keep obstruction, IO, coordinate/package tracking, and lift-state causes
     open for the first alarm.
2. Audit recovery direction parity.
   - Compare forward and backward handler selection, guards, callbacks,
     cleanup, and terminal conditions.
   - Forward recovery success cannot prove backward recovery coverage.
3. Freeze both stations under one recovery generation.
   - Record parcels, lift states, robot states, station/site missions,
     reservations, dispatch owners, operation ID, and recovery generation.
4. Require explicit convergence.
   - Explain each robot as ready, assigned, blocked, released, or failed.
   - Recovery must yield exactly one continued receiving assignment or an
     explicit reason-coded safe block, not silent stopped robots.
5. Verify deployed closure.
   - Confirm the exact `adc2f43` change and deployed build.
   - Test forward and backward force-discharge with one and then two occupied
     stations; reject orphan/duplicate parcel, mission, reservation, and
     dispatch state.

## Diagnostic Rules

- Treat force-discharge direction as a first-class recovery input and test
  dimension.
- Product-specific recovery behavior must share an explicit terminal contract
  across forward and backward branches.
- Preserve an operation/recovery generation across feeder, lift, scheduler,
  station, and robot state; make cleanup idempotent and reject stale callbacks.
- A cleared alarm is not readiness. Receiving must resume exactly once or
  expose the active blocking reason.
- A source-named commit is a strong lead, not proof of code content,
  deployment, causality, or recurrence closure.
- Use `lift_entry_belt_coordinate_boundary` only for the first alarm when
  matching package-boundary evidence exists; it does not explain missing
  backward recovery handling.

## Evidence Needed

- RCS/scheduler and feeder/lift logs around `09:32:10` to `09:33:10`.
- Backward force-discharge operation, callback, acknowledgement, cleanup, and
  terminal-state trace.
- Parcel/task/station/lift/robot/reservation/dispatch snapshots before and
  after recovery.
- Light-curtain IO, package-tracking log, and physical parcel position for the
  first alarm.
- `adc2f43` repository, diff, build identity, deployment record, and
  forward/backward one-/two-station retest.

## Logs And Files To Inspect

- Correlate `K24A15MN`, `K24A17MN`, both station IDs, parcel/task IDs, the
  light-curtain alarm, backward force-discharge operation, recovery generation,
  callback/acknowledgement, cleanup, dispatch decision, and next receiving
  command in one timestamp window.
- Diff the forward and backward Mini Pro recovery paths around `adc2f43`,
  including product guards, branch selection, state cleanup, callback
  registration, completion publication, and redispatch.
- Preserve the exact repository, branch, commit parent, built artifact hash,
  deployed version/readback, and post-deployment test record.

## Likely Causes

- Highest-priority source-supported branch: Mini Pro special recovery handling
  existed for forward force-discharge but was absent from backward
  force-discharge.
- Possible downstream manifestations include an uncleared feeder/lift recovery
  state, parcel/station/task ownership, robot eligibility, reservation, or
  dispatch record. The case does not identify which one actually remained.
- The initial light-curtain alarm may have an independent obstruction, IO, or
  package-tracking cause and must not be merged with the recovery omission.

## Search Terms

- `adc2f43`
- `只针对向前强排做了特殊处理`
- `没有针对向后强排做处理`
- `向后强排`
- `恢复二号站点的提升模组错误`
- `没有机器人继续接包`
- `提升机移动时上车段光幕传感器触发`
- `K24A15MN`
- `K24A17MN`
- `recovery direction parity`
- `force-discharge recovery`
- `recovery generation`

## Exclusion Checks

- Do not call the whole incident a light-curtain hardware fault from alarm text.
- Do not claim stale parcel/site/shuttle ownership as the exact root without
  state traces.
- Do not blame robot hardware without command, acknowledgement, state, and
  physical-motion evidence.
- Do not claim `adc2f43` was deployed or fixed recurrence without build and
  retest evidence.
- Do not collapse this into coordinate-boundary or generic multi-site
  dispatch; the distinguishing evidence is omitted backward recovery handling.

## Confirmed Examples

- `m147-pt-0143`: the source records the exact two-minute episode above and
  names the forward-only/backward-missing Mini Pro recovery handling fixed by
  `adc2f43`.

## Unresolved Examples

- `m147-pt-0143`: exact state residue, initial alarm cause, code diff, deployed
  build, and post-fix behavior are unavailable; do not convert the
  source-named branch omission into a more specific stale-owner or closure
  claim.

## Evidence Boundary

- The source has no visible assets, raw logs, code diff, deployed build, or
  retest. The timeline and fix statement are source claims. Direction
  asymmetry is the prioritized diagnostic branch; the exact stale state and
  deployed closure remain unknown.

## Specialist Routing

- Start with `embedded-software` for feeder recovery branch selection,
  state-machine completion, and the `adc2f43` diff/build.
- Add `scheduler-traffic` for cross-station mission, reservation, dispatch,
  robot eligibility, and exactly-once redispatch.
- Add `vision-media` only when physical parcel/robot position media is
  available.
