# M111 Reported Position And Receive-slot Mismatch

## Symptoms

- Mini / M111 recovery reports `没有空闲机器人` after startup forced
  discharge or feeder abnormal recovery.
- The source or operator says a robot's reported position does not match the
  expected station or receive slot.
- An overview may draw the involved robot away from the location the operator
  expects, while upstream light-curtain or parcel-length alarms are also
  present.

## Fault Tree

1. Reproduce the candidate-selection result.
   - Record the recovery request, station, receive slot, robot candidates, and
     one rejection reason per candidate.
   - `没有空闲机器人` means no candidate passed the current eligibility
     filters; it does not prove that no robot is physically idle.
2. Reconcile position sources at one timestamp.
   - Keep physical pose, robot-reported pose, scheduler-normalized pose,
     overview rendering, and station receive-slot mapping as separate records.
   - Preserve coordinate frame, layer, map/config revision, producer timestamp,
     receive timestamp, and freshness for each record.
3. Check non-position eligibility gates.
   - Inspect online/heartbeat, emergency/fault, homed state, payload, current
     task, lock, reservation, station occupancy, capability, direction, layer,
     reachability, and battery constraints.
   - A robot can look idle in an overview while being correctly excluded by
     another gate.
4. Check station and handoff ownership.
   - Identify the expected receive-slot ID and its occupancy, reservation,
     parcel/task owner, and pending handoff state.
   - Do not infer the expected slot from a screenshot or robot proximity.
5. Audit forced-discharge cleanup.
   - Compare task, robot, slot, station, and parcel ownership immediately before
     forced discharge, at its terminal event, and at the recovery query.
   - Treat stale cleanup as a hypothesis until a retained state and its
     rejection effect are logged.
6. Separate UI projection and physical localization.
   - An overview screenshot proves only what that UI rendered at its displayed
     time. It does not prove physical pose, localization correctness, scheduler
     authority, or refresh freshness.
7. Keep feeder alarms on a separate branch.
   - Light-curtain and overlength alarms may trigger recovery, but they do not
     explain the no-candidate result unless the eligibility trace links them.

## Evidence Needed

- Recovery operation/audit record with station, receive slot, request ID, and
  exact `没有空闲机器人` result.
- Full candidate list and reason-coded rejection for every robot.
- Robot telemetry and localization reports with coordinate frame and producer
  timestamps.
- Scheduler robot state, task/lock/reservation records, station occupancy, and
  receive-slot assignment using stable IDs.
- Overview payload/refresh metadata and the map or station-topology revision.
- Physical video or fixed reference confirming robot pose at the same event.
- Forced-discharge start/terminal records and ownership-release transitions.
- Feeder/light-curtain logs only to establish the upstream trigger and its
  lifecycle.

## Logs And Files To Inspect

- Search scheduler/RCS logs for `没有空闲机器人`, `candidate`,
  `eligible`, `reject reason`, `idle`, `lock`, `reservation`,
  `occupy`, `station`, `receive slot`, robot ID, task ID, and operation
  ID.
- Search robot/localization telemetry for reported pose, map/layer, quality,
  heartbeat age, and last accepted position update.
- Search station and handoff state for expected slot, parcel owner, pending
  transaction, force-discharge terminal state, and release commit.
- Search UI/gateway logs for overview payload version, producer timestamp,
  receive timestamp, cache age, and refresh result.
- Search feeder logs for `安全光栅`, `包裹超长`, `overlength`,
  `light curtain`, and recovery operation ID; correlate rather than merge
  these alarms with robot eligibility.

## Likely Causes

These are candidate mechanisms, not confirmed causes:

- robot-reported pose, scheduler-normalized pose, UI projection, and station
  topology use different timestamps, coordinate frames, layers, or revisions;
- expected receive-slot assignment or station occupancy is stale or wrong;
- forced-discharge cleanup retained task, robot, parcel, slot, or reservation
  ownership;
- the robot is excluded by a non-position eligibility gate;
- localization or physical pose differs from the reported position;
- UI projection is stale while scheduler state is current, or vice versa.

## Exclusion Checks

- Do not treat `没有空闲机器人` as proof that all robots are physically busy;
  require the candidate list and rejection reasons.
- Do not call a receive-slot mismatch from overview geometry alone; require an
  expected slot ID and authoritative position records.
- Do not assign meaning to an orange band, color, or icon without the UI
  legend/state mapping for that revision.
- Do not use generated image alt text as pixel evidence; inspect the original.
- Do not call forced-discharge cleanup the cause merely because it preceded the
  symptom.
- Do not call localization, scheduler, station configuration, or robot hardware
  the root cause without the corresponding state or telemetry.
- Do not tune light-curtain or parcel-length thresholds to solve a no-candidate
  result unless logs show the same state drives eligibility.

## Confirmed Examples

- `m111-pt-0036`: the current source revision states that M111 started at
  `15:16:53`, D002 joined startup forced discharge at `15:24:09`, and later
  feeder recovery reported `没有空闲机器人`; it also claims the overview showed
  a robot not at the station.
  - The original `M111-SITE-1` screenshot at
    `2026-04-09 16:33:54` visibly draws D002 with an orange top strip in the
    far-right horizontal lane between the A2-11 and B2-15 rows. D001 and D004
    appear in other lanes.
  - The screenshot does not label D002's expected receive slot, show physical
    pose, or expose scheduler eligibility. It contains D001, D002, and D004,
    not the D005 claimed by generated alt text.

## Unresolved Examples

- `m111-pt-0036` has no scheduler candidate trace, expected-slot mapping,
  robot telemetry, operation log, feeder log, stable task/parcel IDs, physical
  confirmation, analysis, root cause, fix, or retest.
- Use this case as a source-of-truth reconciliation and candidate-rejection
  diagnostic pattern. Do not present position mismatch, stale reservation,
  forced-discharge cleanup, localization, or feeder state as its confirmed
  root cause.

## Specialist Routing

- `scheduler-traffic`: candidate eligibility, reason-coded rejection, task,
  lock, reservation, station occupancy, receive-slot ownership, and
  forced-discharge cleanup.
- `robot-motion`: physical/reported/localized position, coordinate frames,
  layers, map revisions, and station-entry geometry.
- `vision-media`: original overview pixels, timestamp, visible labels, legend
  limits, and physical-media comparison.
- `embedded-software`: feeder recovery state, position publication,
  state-propagation timing, and producer/consumer freshness.
