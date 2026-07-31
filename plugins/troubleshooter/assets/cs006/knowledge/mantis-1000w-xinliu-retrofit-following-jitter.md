# Mantis Dual-Climb Motor Retrofit Following Error And Jitter

## Scope

Use this branch when a Mantis dual-climb axis behaves abnormally after a motor,
encoder, drive, reducer, or control-parameter retrofit, especially when the
field report combines:

- following-error or position-deviation faults;
- left/right climb position desynchronization;
- vibration or jitter after lowering speed or acceleration;
- a claim that the reducer ratio stayed unchanged;
- code or parameter adaptation for a replacement motor.

Do not use this branch for a measured rail-power collapse, an emergency-stop
regeneration/overvoltage event, or a confirmed mechanical collision. Route
those to their dedicated branches.

## Symptoms

- Following-error or position-deviation fault after a climb motor, encoder,
  drive, reducer, or control-parameter retrofit.
- Left/right climb position desynchronization.
- Vibration or jitter that remains after speed or acceleration is reduced.
- A claim that the reducer ratio stayed unchanged while code or drive
  parameters changed.

## Evidence Boundary

- A field report can establish the requested test conditions and reported
  symptoms, but statements such as `代码适配完成`, `扭矩分析`, or `已解决`
  remain source claims until the parameter change and same-condition retest are
  attached.
- A video can establish visible travel direction, gross motion, physical
  arrangement, and visible indicator state. A handheld clip without telemetry
  cannot measure left/right position error, following-error threshold,
  vibration frequency/amplitude, motor torque, or controller state.
- A `10:1` reducer ratio proves only one kinematic component. It does not prove
  compatible encoder scaling, electronic gearing, direction, motor constants,
  drive limits, loop gains, brake behavior, inertia, or dual-axis control.
- A lower-speed run that avoids a fault but still jitters is not a repair. It
  is evidence that load demand alone does not explain the behavior and that
  loop stability, backlash/stick-slip, synchronization, feedback, or brake
  branches remain open.

## Fault Tree

1. **Test identity and chronology**
   - Record robot/project, old and new motor/drive/encoder models, firmware,
     parameter-set hash, application build, deployment target, load, direction,
     travel range, and exact speed/acceleration/jerk command.
   - Correlate the command, fault, video, parameter change, and retest on one
     clock. Do not assume an unlabeled clip is pre-fix or post-fix.
2. **End-to-end kinematic mapping**
   - Compare encoder counts per revolution, feedback direction, motor pole
     pairs, electronic-gear numerator/denominator, reducer ratio, pulley or
     sprocket diameter, units, zero offset, and physical displacement per count.
   - Verify both climb sides independently over a known physical displacement.
3. **Replacement motor and drive model**
   - Compare rated voltage/current/speed/torque, peak current/torque, torque
     constant, back-EMF constant, rotor inertia, brake voltage/torque/release
     delay, thermal limits, motor identification/autotune, and drive model.
   - Read back the values loaded by each drive; a source file or intended table
     is not the effective parameter set.
4. **Current, speed, and position loops**
   - Compare current limits, torque limits, feed-forward, gravity compensation,
     current/speed/position gains, filters, notch/resonance settings, following
     error thresholds, acceleration/deceleration, and jerk.
   - Look for saturation, oscillation, integrator wind-up, excessive gain, or
     an overly tight threshold.
5. **Dual-axis synchronization**
   - Capture synchronized demand position, actual position, velocity,
     following error, torque/current, enable state, brake state, statusword,
     error code, and controller timestamp for both sides.
   - Check master/slave or cross-coupled control, sync-offset reset, update
     period, PDO mapping, side assignment, sign, startup ordering, and what
     happens when either side limits or faults.
6. **Motion profile and gravity load**
   - Separate upward, downward, acceleration, constant-speed, deceleration,
     stop, and holding phases.
   - Compare no-load and representative load at low and target settings. A
     vertical axis can pass downward or no-load while failing upward under
     gravity.
7. **Mechanical coupling and load sharing**
   - Inspect belt/chain/rack tension, coupling, pulley/sprocket, brake release,
     guide alignment, rail friction, backlash, looseness, binding, structural
     skew, and left/right load distribution.
   - Use paired current and position evidence to separate mechanical drag from
     control oscillation.
8. **Electrical supply and feedback integrity**
   - Measure drive input/DC-link/rail voltage and current during the same
     motion; inspect motor phases, brake supply, encoder wiring, shielding,
     grounding, connectors, and noise.
   - Keep rail-power-zero secondary unless a synchronized measurement supports
     it.
9. **Software/configuration deployment**
   - Trace source change, parameter artifact, build, target, process/firmware,
     reload or reboot, and readback. Confirm left/right tables were both
     updated and not swapped or partly retained.
10. **Closure matrix**
    - Repeat upward/downward, low/target speed, low/target acceleration and
      no-load/representative-load cases.
    - Require no drive fault, bounded left/right position difference, bounded
      following error, stable holding, acceptable current/temperature,
    repeatable action time, and no regression after restart/emergency stop.

## Evidence Needed

- Old/new motor, encoder, drive, brake, reducer, pulley/sprocket, inertia,
  current/torque, pole-pair, and motor-constant specifications.
- Effective parameter readbacks from both drives, including electronic
  gearing, direction, limits, gains, filters, feed-forward, jerk, following
  threshold, and synchronization.
- Time-aligned paired target/actual/velocity/following-error/current/torque/
  statusword/error/brake traces.
- Exact build, parameter-set hash, deployment target, load, direction, travel,
  command profile, rail/DC-link measurements, and mechanical inspection.
- A synchronized video/telemetry marker and repeated target-condition closure
  matrix.

## Capture Schema

For each test, record:

```text
test_id, build_id, parameter_set_hash, drive_left_id, drive_right_id,
motor_left_model, motor_right_model, load_kg, direction, travel_mm,
command_speed_mps, command_accel_mps2, command_jerk_mps3,
left_target_position, left_actual_position, left_following_error,
left_velocity, left_current, left_torque, left_statusword, left_error,
right_target_position, right_actual_position, right_following_error,
right_velocity, right_current, right_torque, right_statusword, right_error,
rail_voltage, dc_link_voltage, brake_state, controller_timestamp,
video_timestamp, outcome
```

Preserve raw units and scaling. Do not compare left and right values until
their units, sign, clock, and sample period are confirmed.

## Logs And Files To Inspect

- Controller and drive logs around first divergence and fault reaction.
- CANopen node402/dual402 SDO/PDO captures and object-dictionary definitions.
- Both effective drive parameter exports and the old/new parameter diff.
- Motor/encoder/drive/brake data sheets and torque/load calculations.
- Motion command/configuration, firmware/application build and deployment
  record.
- Synchronized rail/DC-link/brake voltage/current measurements.
- Full-timeline original video plus timestamped paired telemetry.
- Mechanical inspection records for transmission, guides, alignment, brake,
  backlash, binding and load sharing.

## Diagnostic Rules

1. Same reducer ratio is not end-to-end control compatibility.
2. Compare old/new motor and drive specifications with both effective drive
   readbacks before tuning.
3. Verify physical displacement per encoder count and direction on each side.
4. Diagnose a following-error fault from paired demand/actual/current/status
   time series, not from the error label alone.
5. Treat left/right desynchronization as an independent safety signal even if
   one side remains within its own following-error threshold.
6. When reducing speed/acceleration leaves jitter, inspect loop stability,
   feedback mapping, brake release, backlash, stick-slip, and load sharing
   before declaring torque insufficiency.
7. Separate route commands from the values actually loaded by both drives.
8. Keep power, mechanical, feedback, drive-limit, synchronization, and
   deployment branches open until synchronized evidence excludes them.
9. Do not use handheld whole-frame motion as a vibration measurement.
10. A source claim of normal operation needs the exact change and repeated
    same-condition acceptance matrix before closure.

## Likely Causes

These are competing branches, not confirmed causes:

- incorrect encoder direction/scaling or electronic gearing;
- motor/drive/brake model or effective-parameter mismatch;
- current/speed/position loop instability, saturation, or threshold mismatch;
- left/right synchronization, side assignment, PDO timing, or startup-order
  defect;
- gravity/load, brake-release, backlash, stick-slip, alignment, binding, or
  structural skew;
- rail/DC-link, phase, encoder, connector, shielding, grounding, or noise
  problem;
- partial, swapped, stale, or undeployed parameter adaptation.

## Exclusion Checks

- Do not condemn the replacement motor from wattage or vendor name alone.
- Do not call code adaptation the cause merely because the symptom followed it.
- Do not call the issue a torque shortage without synchronized torque/current,
  load, and limit evidence.
- Do not call jitter a rail jam or mechanical binding from video alone.
- Do not inherit a rail-power-zero conclusion from another CS006 case.
- Do not interpret a green or red indicator without the device LED semantics.
- Do not infer paired motor position from a single camera view.
- Do not use clip duration as the store/retrieve action time unless the clip
  boundaries and operation semantics are proven.
- Do not accept `0.5` speed/acceleration as a final workaround when the required
  target is higher.
- Do not treat `已解决，正常运行中` as independent repair proof.

## Search Terms

`Mantis climb motor retrofit`, `1000W motor`, `心流电机`, `伟创电机`,
`代码适配`, `10:1`, `following error`, `跟随报错`, `双电机位置不同步`,
`异常抖动`, `electronic gear`, `encoder scaling`, `dual-axis sync`,
`cross-coupled control`, `brake release`, `gravity feedforward`,
`parameter-set hash`, `effective drive readback`.

## Confirmed Examples

A CS006 Mantis field report says a climb motor was changed from Weichuang to a
1000 W Xinliu motor while the reducer remained `10:1`. It reports following
error and two-motor position mismatch at `1.5 m/s` and `1.0 m/s²`, then jitter
after lowering speed and acceleration to `0.5`. A fully decodable 17.367-second
portrait clip shows one gross down/up climb sequence, but has no command,
telemetry, fault overlay, load identity, or fix marker and is filmed handheld.

## Unresolved Examples

The current source says the issue is resolved, without naming a change or
retest. Therefore the case supports the retrofit/synchronization fault tree and
evidence requirements, not a confirmed root cause or repair.

## Specialist Routing

- `mantis-handling`: climb mechanism, test conditions, load sharing, brake and
  operational acceptance.
- `embedded-software`: scaling, parameter selection, loop control, dual-axis
  synchronization, fault handling, and effective configuration.
- `can-bus`: node402/dual402 state, SDO/PDO parameter readback, statusword,
  demand/actual/current/torque and fault chronology.
- `hardware`: motor/drive/encoder/brake compatibility, power and feedback
  integrity.
- `mechanical-structure`: belts/chains/racks, couplings, guides, alignment,
  backlash, binding, and structural skew.
- `vision-media`: full-video timeline, visible-state boundary, sampling, and
  the limits of handheld motion evidence.
- `release-deployment`: source/config/artifact/target/reboot identity for the
  adaptation.
- `boost-module`: conditional only after synchronized rail/DC-link evidence
  shows an energy-path problem.
