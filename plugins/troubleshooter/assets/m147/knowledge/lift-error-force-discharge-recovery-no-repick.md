# Lift Error Force-discharge Recovery No Repick

source_set: `m147-pt-0143`
case_count: 1 M147 / Mini Pro force-discharge recovery no-repick case
status: runtime routing rules for M147 no-scan lift-entry error recovery where robots stop and no robot continues receiving parcels

## Symptoms

- M147 / Mini Pro in no-scan infeed mode.
- A parcel is sent to station 2 left-side area and `K24A15MN` goes to station 2 to receive it.
- While the parcel enters the lift module, the alarm is `提升机移动时上车段光幕传感器触发`.
- Station 1 and station 2 lift modules both have parcels.
- After backward force-discharge and recovery of station 2's lift-module error, `K24A15MN` moves to station 1 and stops; `K24A17MN` stops at station 2.
- No robot continues receiving parcels.

## Fault Tree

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

## Evidence Needed

- RCS/scheduler logs around `09:32:10` to `09:33:10`.
- Feeder/lift package-tracking logs and IO timeline for upper-car light curtain and lift movement.
- Operation log for backward force-discharge and error recovery.
- Parcel IDs, destination grids, station/site UUIDs, robot IDs, and shuttle dispatch state before and after recovery.
- UI screenshots or video showing station 1/station 2 parcels and robot positions.
- Post-fix or workaround evidence proving dispatch resumes after the recovery sequence.

## Logs And Files To Inspect

- Search RCS/scheduler logs for `K24A15MN`, `K24A17MN`, `M147-SITE-1`, `M147-SITE-2`, `dispatchingShuttleOnShuttleArrive`, `setDispatchShuttleInfo`, `unsetDispatchShuttleInfo`, `hasShuttleDispatching`, `goto load point`, `pre_arrive_load_point`, `recover`, `force discharge`, `强排`.
- Search feeder/lift logs for `提升机移动时上车段光幕传感器触发`, `上车段光幕`, `LOADING_LIFT_MOVE`, `LOADING_PACKAGE_INTO`, `package not found on belt`, `package_tail`, `belt_end`, and lift-module recovery events.
- Compare station occupancy, parcel state, robot state, and site mission state before and after recovery.

## Likely Causes

- Lift-entry error recovery cleared the alarm but left parcel/site/shuttle ownership stale.
- Backward force-discharge changed physical parcel state while scheduler state still referenced the previous robot/site.
- Two-site simultaneous parcel occupancy exposed missing cleanup or missing redispatch after recovery.
- The first lift-entry alarm may share the coordinate-boundary root with `m147-pt-0145`, but the no-repick symptom needs separate recovery-state diagnosis.

## Exclusion Checks

- Do not stop at light-curtain hardware diagnosis unless IO evidence proves the light curtain is wrong and dispatch state recovers correctly.
- Do not use only `lift_entry_belt_coordinate_boundary` when the unresolved symptom is robots stopped and no robot continues receiving after recovery.
- Do not use only `multi_site_same_floor_dispatch` unless logs show pre-recovery site-to-site reassignment is the primary failure.
- Do not blame robot hardware without command/state logs showing valid commands and failed motion.

## Confirmed Examples

- `m147-pt-0143`: at `09:32:10`, M147 no-scan infeed sent a left-side parcel to station 2 and `K24A15MN` went to station 2. The parcel entering the lift triggered `提升机移动时上车段光幕传感器触发`; both station 1 and station 2 lift modules had parcels. At `09:33:10`, after backward force-discharge and station 2 lift-error recovery, `K24A15MN` moved to station 1 and stopped, `K24A17MN` stopped at station 2, and no robot continued receiving.

## Unresolved Examples

- `m147-pt-0143`: no local logs, screenshots, videos, parcel IDs, robot state dumps, scheduler state, fix, or retest evidence are available. Treat this as a recovery-state diagnostic pattern, not a confirmed code root cause.

## Specialist Routing

- Start with `scheduler-traffic` for site mission, shuttle dispatch, robot eligibility, and redispatch after recovery.
- Add `embedded-software` for lift-module state, light-curtain IO, and package-tracking state.
- Add `vision-media` for station/parcel/robot physical positions if screenshots or video exist.
- Add handling specialist only if physical lift/parcel jam evidence appears.
