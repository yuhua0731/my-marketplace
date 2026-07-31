# Shuttle Registration Offset Outside Track Bounds

source_set: `m002-pt-0066`
case_count: 1 OmniSort Mini Pro startup case
status: runtime rule for per-robot registration boundary rejection

## Symptoms

- One shuttle remains `初始化` while peer shuttles are registered or working.
- The robot is discovered and can report voltage, health, home completion and
  status, so initialization is not equivalent to offline or unpowered.
- `registerRobot` returns `registerRes:false`, `success:"0"` and
  `register offset out of track bounds`.
- A global service may report startup success even though the required robot
  remains outside valid per-robot statuses.

## Confirmed Discriminator

The captured M002L/HT1 sequence contains eight paired registration episodes:

- Seven failures report raw `robot_position_in_m=5.415999889373779`, send
  rounded offset `5.42`, and are rejected against `track_len=5.403`.
- Raw position is already about 13.0 mm outside the reported bound. Rounding
  adds about 4.0 mm and makes the request 17 mm over, but does not create the
  original violation.
- Same-track M002R registers successfully in every paired episode at offsets
  from `0.23` to `2.42`; broad HT1 transport and dispatcher outage are lower
  priority.
- After M002L reports `3.013999939`, the request rounds to `3.01`, returns
  `registerRes:true`, and per-robot status changes `10 -> 220`.

The later success proves the bounds guard accepts an in-range coordinate. It
does not prove why the coordinate changed or that a map/config repair occurred.

## Fault Tree

1. Identity and effective configuration
   - robot, track, layer, side, site/project, map/config hash and consumer build
2. Discovery, power and transport
   - RF discovery, voltage, health/status/home command lifecycle, CAN/network
3. Raw position source
   - physical placement, DM/tooth decoding, zero datum and calibration
4. Coordinate conversion
   - track assignment, side/orientation transform, units, normalization and
     rounding
5. Bounds guard
   - effective track length, inclusive/exclusive comparison, request/response
   correlation and failure projection
6. Track/map consistency
   - physical safe extent, tooth/wall/grid endpoint, stale or wrong project
   configuration
7. Recovery validity
   - physical/manual/external movement, reset/home, re-registration, target
     acceptance, real motion and recurrence

## Evidence Needed

- Event-time tooth/wall/grid map, HT1 endpoint and effective source of
  `track_len`, with map/config hash and consumer build.
- Raw position provenance: physical datum, DM/tooth decode, side/orientation
  transform, calibration and boundary comparison implementation.
- Synchronized robot status, registration request/response and per-robot state
  for the affected robot and a same-track peer.
- Video, command audit and actuator/position telemetry when the coordinate
  changes without a matching move or home command.
- Before/after configuration identity plus repeated cold-start, target and
  motion results before calling a later registration a repair.

## Logs And Files To Inspect

- Robot raw status/query logs containing `robot_position_in_m`.
- Dispatcher registration request/response logs containing `registerRobot`,
  `registerRes`, serialized offset and `track_len`.
- Per-robot status transitions and global startup/readiness events.
- Effective track/map/config files and deployment/version records.
- Reset, emergency, home, move and target-command timelines, plus synchronized
  video or actuator telemetry for unexplained position changes.

## Likely Causes

- The robot is physically or logically reported beyond the safe track extent.
- Wrong zero datum, side/orientation transform, calibration or track assignment.
- Stale/wrong project map or disagreement between physical/tooth endpoint and
  effective `track_len`.
- Robot-side position reporting changes across reset/home or external/manual
  movement. Rounding can increase the margin but is not the primary cause when
  the raw coordinate is already outside bounds.

## Diagnostic Procedure

1. Join the exact robot's raw status/query position to its `registerRobot`
   request and response by timestamp/request ID.
2. Record these separately:
   - raw device position;
   - transformed coordinate and track assignment;
   - rounded/serialized request offset;
   - event-time track bound;
   - comparison result and per-robot status.
3. Calculate raw and rounded margins. A raw out-of-range value is not a
   rounding-only defect.
4. Compare a same-track peer in the same startup. Peer success narrows the
   fault toward robot-specific position/conversion, not the whole track.
5. Verify whether global startup ignores a failed per-robot registration. Use
   per-robot `registerRes` and valid status as the availability gate.
6. Reconcile physical safe extent, map endpoint, zero datum, orientation,
   calibration and effective `track_len` before changing any bound.
7. If position changes without a matching move/home command, preserve manual
   movement, external command source, mechanical drift and coordinate-reporting
   branches. Obtain synchronized video and actuator/position telemetry.

## Safety Rules

- Treat bounds rejection as a fail-closed geometry guard. Do not clamp the
  offset or increase track length solely to make registration pass.
- The safe fix is consistency among physical reachable geometry, raw position,
  coordinate datum/transform, map endpoint and configured track length.
- A reboot that happens to move/re-report the robot inside bounds is recovery,
  not proof of root-cause correction.
- A source statement such as `齿图还是不对` requires the event-time map,
  exact faulty entry, before/after diff, deployed hash and raw retest.

## Exclusion Checks

- UI `初始化` is a downstream state, not a root cause.
- Discovery, voltage and successful status/home commands exclude broad
  absence only; they do not validate coordinate semantics.
- Same-track peer success excludes broad track/dispatcher failure in the
  observed window, not a robot-specific map or physical issue.
- A later `registerRes:true` proves only that the later request is accepted.
- Runtime names that resemble another project/site are evidence to reconcile,
  not automatic proof of configuration leakage.
- An unrelated peer homing error may trigger a reset but is not the initiating
  cause of earlier registration failures.

## Recovery Acceptance

- Capture the exact map/config/build identity before and after correction.
- On repeated cold starts, prove raw position is physically plausible and
  inside the correct bound before serialization.
- Require correlated `registerRes:true`, required per-robot status, target
  acceptance and actual motion for the affected robot.
- Include boundary tests just inside, exactly at and just outside both track
  ends; test both sides/orientations and rounding thresholds.
- Confirm an out-of-range request still fails closed and emits raw,
  transformed, rounded and bound values.
- Repeat beyond the prior recurrence window and verify no stale-map or
  uncommanded-position dependency.

## Search Terms

- `registerRobot`
- `registerRes:false`
- `registerRes:true`
- `register offset out of track bounds`
- `robot_position_in_m`
- `track_len`
- `handleQueryStatus`
- `align origin successfully`
- `status change to :220, prev status: 10`
- `system booting success`
- `STATE_EMERGENCY`
- `reset-system-force`
- `齿图`
- `初始化`

## Confirmed Examples

- M002L repeatedly reports 5.415999889 m and is rejected at serialized 5.42
  against HT1 length 5.403 while M002R succeeds. Later M002L reports 3.014,
  registers as 3.01 and leaves status 10. The coordinate-change source,
  effective map, exact repair and sustained recovery remain unknown.

## Unresolved Examples

- The exact map entry and authoritative source of HT1 length 5.403 were not
  supplied, so the field claim `齿图还是不对` remains unconfirmed.
- M002L changes from 5.416 m to 3.014 m while in emergency state without a
  captured move/home command; physical/manual/external movement and reporting
  change remain unresolved.
- A later accepted registration and status 220 do not establish sustained
  repair because no affected-robot target/motion or recurrence-free restart is
  present, and an unrelated M004R homing fault interrupts system recovery.

## Specialist Routing

- `scheduler-traffic`: register request/response, effective track config,
  global/per-robot startup gates and availability projection
- `robot-motion`: physical coordinate, tooth/DM map, zero datum, orientation,
  safe endpoint and uncommanded position change
- `embedded-software`: raw status producer, serialization/rounding,
  reset/home lifecycle and build identity
- `vision-media`: robot/site identity, physical position, operator/manual
  movement and UI-state evidence boundaries
