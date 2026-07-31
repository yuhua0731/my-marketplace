# Drive-Wheel Slip During In-Place Rotation

## Scope And Evidence Boundary

Use this pattern when a differential-drive Ant/OmniFlow robot rotates late,
overshoots, or deviates and wheel slip is reported or visibly observed.

For `ant-3-test-pt-0122`, a close video directly shows wheel rotation with
little chassis response during one interval. That confirms failed traction
transfer, not its root mechanism. The case does **not** confirm whether the
cause is low surface friction, insufficient drive-wheel normal load, excessive
commanded torque, drive-side asymmetry, or a combination.

The same source reports:

- 109 runway: slight slip, negative `heading` error, and rotation short of the
  target; control tuning may recover the final angle with longer elapsed time.
- 110 runway: a depressed/subjectively slippery floor, startup and deceleration
  slip, inertia, and rotation overshoot.
- Follow-up actions: NXP update, black anti-slip strips, and raised drive-wheel
  height.

Those mechanism and remedy statements remain source claims. There is no raw
motion log, geometry/traction measurement, controlled intervention comparison,
or final numeric acceptance result.

## Symptoms

- Drive wheel rotates while body yaw/translation responds weakly.
- In-place rotation stops short, overshoots, deviates, or takes longer than
  planned.
- `heading`, cross-track, or along-track errors increase during a rotation
  phase.
- The behavior may be location-specific, direction-specific, load-specific, or
  sensitive to startup/deceleration profiles.

## First Checks

1. Confirm the observable before naming a cause.
   - Align left/right wheel speed and current/torque with body yaw/translation.
   - Wheel rotation with little body response confirms slip/traction-transfer
     failure; rotation error alone does not.
2. Split the motion into startup, steady rotation, deceleration, and settle.
   - Diagnose lag and overshoot separately.
   - A negative `heading` value must be interpreted using the exact controller
     convention; it does not identify the mechanical cause.
3. Stabilize physical contact before tuning control.
   - Inspect tire contamination, wear, hardness, damage, and diameter.
   - Measure floor profile/flatness and surface condition at the exact event
     point.
   - Measure drive-wheel height, travel, preload/contact force, chassis attitude,
     and load distribution against approved limits.
4. Run controlled A/B tests.
   - Same robot, firmware, command, load, tire, and battery at suspect and
     known-good floor points.
   - Same point with a known-good robot or approved wheel/contact setup.
   - Change only one of firmware, parameters, surface treatment, tire, or wheel
     geometry per comparison.
5. Capture a synchronized motion vector.
   - Target/actual yaw and pose; `heading`, `cross_track`, `along_track`.
   - Commanded/estimated angular velocity and controller phase.
   - Left/right wheel speed, encoder position, motor current/torque, and fault
     state.
   - Floor-code/pose-update times and video event markers.

## Fault Tree

1. Surface or tire friction is low.
   - Dust, oil, coating, wear, tire contamination/hardening, tape material, or a
     transition edge reduces transferable torque.
2. Drive-wheel normal load/contact is insufficient.
   - Floor profile, wheel height/travel, suspension/preload, chassis attitude,
     or load distribution partly unloads a drive wheel.
3. Command or control exceeds the available friction envelope.
   - Startup/deceleration acceleration, jerk, torque, or yaw gains provoke slip
     or fail to settle after it.
4. Left/right drive behavior is asymmetric.
   - Tire diameter/condition, wheel height, motor/gear/bearing drag, encoder
     feedback, or mechanical looseness differs by side.
5. Pose/reference behavior contributes to apparent error.
   - Barcode/pose timing, heading estimation, or reference transitions diverge
     from physical yaw.
6. Intervention attribution is confounded.
   - Firmware, parameters, surface strips, tire/contact, and wheel-height changes
     cannot be credited without matched one-variable A/B data.

## Likely Causes

- Surface/tire friction below the demanded traction envelope.
- Insufficient or asymmetric drive-wheel normal load/contact.
- Startup, steady-state, deceleration, or settle control exceeding available
  traction.
- Left/right tire, wheel-height, driveline, encoder, or current/torque asymmetry.
- Pose/reference timing or estimation contributing to apparent lag/overshoot.

These are fault-tree branches, not confirmed causes for the example case.

## Interpretation Rules

- Lag can result from traction loss, insufficient command/settle time, drive
  asymmetry, or pose/reference error. Do not infer mild slip solely from a
  negative heading error.
- Overshoot can result from lost braking traction, deceleration profile/gains,
  drive asymmetry, delay, or pose error. A narrative that mentions inertia is
  not synchronized proof.
- Surface strips may alter friction, thickness, transition edges, wear, and
  floor-code visibility. A photo proves placement only, not flatness or efficacy.
- Raising drive-wheel height/preload can alter load sharing, chassis attitude,
  odometry, clearance, and wear. Keep the change within approved tolerances and
  retest both rotation directions.
- Tune startup/deceleration/settle only after contact is in specification.
  Increasing torque or integral action can worsen slip and mask geometry.
- An NXP update is a comparison variable, not a cause or fix, unless exact
  version/parameter deltas and matched before/after metrics support it.

## Closure

Require repeated matched-condition tests across the suspect and known-good
floor range, both rotation directions, intended loads, tire conditions, and
battery states. Record at least:

- final yaw error and overshoot;
- settle time and total cycle time;
- wheel/body mismatch or slip ratio by motion phase;
- left/right wheel speed and current/torque;
- floor profile and drive-wheel preload/contact measurements;
- exact firmware, parameter, tire, surface, and wheel-geometry configuration.

Do not close from overview video, a route hit, a black-strip photo, or the
existence of post-update recordings.

## Evidence Needed

- Synchronized target/actual pose, yaw, wheel speed, encoder, current/torque,
  controller-phase, and event-marker data.
- Exact floor profile/flatness and surface-condition measurements at suspect
  and known-good points.
- Tire state plus drive-wheel height, travel, preload/contact force, chassis
  attitude, and load distribution.
- Exact firmware/parameter identities and a one-variable matched A/B record.
- Repeated numeric acceptance results across direction, load, tire, floor, and
  battery boundaries.

## Logs And Files To Inspect

- Motion/controller logs containing `heading`, `cross_track`, `along_track`,
  target/actual yaw, commanded/estimated angular velocity, controller phase,
  and completion/timeout state.
- Left/right encoder, wheel-speed, motor-current/torque, and drive-fault records.
- Original video covering both wheel and body references, with event times and
  explicit command/test identity.
- Original floor/contact imagery plus calibrated floor-profile, friction,
  wheel-height, preload/contact-force, tire, load, and configuration records.
- Firmware binaries/hashes, parameter exports/diffs, intervention record, and
  before/after acceptance report.

## Exclusion Checks

- Negative `heading` does not by itself prove wheel slip or low friction.
- Visible wheel spin proves traction-transfer failure, not whether friction,
  normal load, command torque, or drive mechanics caused it.
- An unscaled floor photo does not prove a depression, friction coefficient,
  wheel suspension, or treatment effectiveness.
- Do not prioritize CAN/power/reset without aligned heartbeat, voltage, reset,
  or communication evidence.
- Do not prioritize localization alone when direct wheel/body mismatch exists,
  but retain pose/reference checks until synchronized data excludes them.
- Do not treat firmware update, tape, wheel-height adjustment, or control tuning
  as successful remediation without controlled implementation and acceptance
  evidence.

## Specialist Routing

- `robot-motion`: primary owner for wheel/body consistency, motion phases,
  command/pose logs, controlled A/B design, and acceptance metrics.
- `vision-media`: confirm wheel spin, chassis response, floor point, contact
  geometry visibility, and sampling boundaries.
- `embedded-software`: capture NXP/controller identity, parameters, controller
  phase, wheel feedback, and synchronized logs.
- Add `can-bus` or `hardware` only when aligned communication, power, encoder,
  motor-current, or drive-electronics evidence opens those branches.

## Confirmed Examples

`ant-3-test-pt-0122`, Ant 3.0 `K17A28AN`: direct media confirms one
wheel-spin/body-response mismatch, which establishes failed traction transfer
during that interval.

## Unresolved Examples

For the same case, the 109 lag, 110 overshoot, floor-depression mechanism, and
all remedy attribution remain unconfirmed beyond source claims and a short
error screenshot. Diagnose traction, normal load, control demand, drive
asymmetry, and pose reference with synchronized and controlled evidence.
