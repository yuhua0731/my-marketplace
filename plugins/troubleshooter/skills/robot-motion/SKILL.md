---
name: robot-motion
description: Use when mobile-robot diagnosis involves DM code loss, angle-too-large, path deviation, runout, short-move planning, camera offset, collision sequence, wheel slip/traction, floor-code or floor-condition defects, or station entry/exit motion.
---

# Robot Motion Specialist

## Focus

- DM read/no-read sequence
- angle-too-large and orientation tolerance
- command geometry and expected/future state
- route deviation and collision order
- short-distance/high-speed braking feasibility
- camera offset and drive calibration
- floor-code contamination or route-segment defects
- wheel/body motion consistency, tire-floor traction, and drive-wheel contact load

## Checks

- Determine whether localization failed before physical collision.
- For `DM LOST`, align the last valid barcode update, GVSP/GVCP/heartbeat
  failures, distance without update, fallback braking endpoint, requested
  target, and future-state result. A fallback trajectory's
  `Trajectory_completed` does not mean the requested MOVE succeeded.
- Compare actual start pose, target pose, distance, velocity, acceleration, and tolerance.
- Bind homing validity to controller and drive reset epochs. After either
  dependent epoch changes, require a current-epoch homing command, sensor
  sequence, and completion receipt before motion; returning to `Idle` or
  re-enabling a drive does not restore the position reference.
- For short moves, compute whether braking distance is feasible.
- For lift or actuator direction, define the named operation and expected
  output first, then record shaft direction from one fixed viewing end and map
  motor/gear/belt/screw/coupling parity to the measured mechanism direction.
  Use approved restrained or no-load jogs with limits and E-stop ready; do not
  infer a wrong sign from shaft rotation without command and output references.
- For a migrated mobile robot, normalize destination expected direction,
  current persisted/runtime direction, command direction, localization
  heading and observed chassis motion in one named coordinate frame. Keep
  walking direction separate from receiving/throwing orientation and from
  motor polarity.
- Missing, stale, unreadable, ambiguous or mismatched direction is a
  pre-motion barrier, not a commissioning warning. Verify central-control
  set/readback and robot-side expected/current mismatch stop independently,
  then use an approved isolated low-speed test before shared traffic.
- If multiple robots fail at one coordinate, prioritize route/floor-code/access geometry.
- If one robot fails after hardware replacement, inspect motor/camera/calibration before route.
- Use video only to establish physical sequence unless logs confirm root cause.
- Keep robot-local terminal generation, upstream status visibility, and
  physical contact as separate timestamps; a source narrative may collapse
  them when MQTT is stale.
- For a reported-position/receive-slot mismatch, keep physical pose,
  robot-reported pose, scheduler-normalized pose, overview rendering, and
  expected station slot separate. Preserve timestamp, freshness, coordinate
  frame, layer, and map/config revision; screenshot proximity cannot prove the
  expected slot or a localization fault.
- For registration outside a track bound, preserve raw position, datum and
  orientation transform, units, serialized rounding and the effective bound as
  separate values. Do not clamp a coordinate or extend a track merely to pass
  registration. If an emergency-state position changes without a correlated
  move/home command, keep manual/external movement, drift and reporting-change
  branches open until video or actuator telemetry resolves them.
- When a wheel visibly rotates with little chassis response, record confirmed
  traction-transfer failure without silently choosing low friction over low
  normal load, excessive command torque, or drive-side mechanics.
- Segment wheel slip by startup, steady motion, deceleration, and settle. Align
  left/right wheel speed and current/torque with body yaw/translation, target
  pose, controller phase, and video.
- Measure tire state, floor profile, drive-wheel height/travel/preload/contact
  force, chassis attitude, and load distribution before increasing torque or
  integral action.
- Isolate location and robot effects with matched known-good-point and
  known-good-unit tests. Change only one of firmware, parameters, surface,
  tire, or wheel geometry per comparison.
- Close wheel-slip work with repeated quantitative yaw/position, settle-time,
  cycle-time, and wheel/body mismatch evidence under bounded load, tire,
  floor, and battery conditions.

## Output

- motion timeline
- command geometry evidence
- likely/excluded branches
- missing NXP/CAN/video evidence
- traction/contact measurements and controlled A/B evidence
