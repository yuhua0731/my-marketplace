# Cs006 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Mantis Dual-Climb Motor Retrofit Following Error And Jitter

Knowledge file: `docs/cs006/knowledge/mantis-1000w-xinliu-retrofit-following-jitter.md`

### First Checks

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

### Evidence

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

### Exclusions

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

### Examples

A CS006 Mantis field report says a climb motor was changed from Weichuang to a
1000 W Xinliu motor while the reducer remained `10:1`. It reports following
error and two-motor position mismatch at `1.5 m/s` and `1.0 m/s²`, then jitter
after lowering speed and acceleration to `0.5`. A fully decodable 17.367-second
portrait clip shows one gross down/up climb sequence, but has no command,
telemetry, fault overlay, load identity, or fix marker and is filmed handheld.

The current source says the issue is resolved, without naming a change or
retest. Therefore the case supports the retrofit/synchronization fault tree and
evidence requirements, not a confirmed root cause or repair.

## Mantis Climb Overtorque With Missing Rail Power

Knowledge file: `docs/cs006/knowledge/mantis-climb-overtorque-rail-power-zero.md`

### First Checks

1. External energy path unavailable.
   - Cabinet neutral/reference conductor open or misconnected.
   - Series supplies have wrong topology, polarity orientation, reference or grounding.
   - Cabinet output, rail conductor, pickup/contact, cable or module input is open/high resistance.
   - Static voltage is present but collapses during loaded upward motion.
2. Onboard energy path cannot cover the demand.
   - Supercapacitor state, connection, boost/DC-link path or protection is insufficient when rail input is absent or low.
3. Mechanical demand is excessive.
   - Load, rail/guide friction, skew, binding, interference or pickup contact raises motor torque.
4. Dual-motor control or feedback diverges.
   - Following error can be a consequence of energy/torque loss or a primary synchronization/feedback issue.
5. Instrumentation changes the test.
   - Added lead-out harness, probe reference, burden or grounding changes the setup or misrepresents the measured boundary.
6. CAN/communication.
   - Keep secondary unless raw bus/drive evidence precedes the energy, torque or motion symptom.

### Evidence

- Raw NXP/drive log around overtorque, following error and fault reaction.
- Raw waveform export with channel/probe endpoints, calibration, trigger, absolute timestamp and synchronized event marker.
- Cabinet neutral/reference and series-supply topology/polarity photos before and after correction.
- De-energized continuity/polarity records and staged static/loaded measurements at every energy-path boundary.
- Load proof, motion height, pickup/contact condition, mechanical drag/alignment and both motors' target/actual/current/torque.
- Capacitor/boost/DC-link model, state, limits and added lead-out harness schematic/burden.
- One-variable correction record and repeated same-condition loaded upward-climb results.

### Exclusions

- Do not replace motor, drive or controller before verifying the full external and onboard energy path under load.
- Do not infer rail `0V` from capacitor sag; measure named endpoints.
- Do not call a cabinet neutral or series-polarity defect independently confirmed from field prose alone.
- Do not classify CAN as root cause from fault-state text without raw bus evidence.
- Do not use descent success as an equivalent upward-climb acceptance test.
- Do not ignore or blame an added measurement harness without a controlled comparison.
- Do not claim durable closure from an unspecified adjustment and no-recurrence statement.

### Examples

- `cs006-pt-0001`: current-source revision 327 reports a 35 kg CS006-001 upward test at maximum `1.5m/s`, acceleration `1.0m/ss` and explicit `0-6600mm` range. The original log image shows repeated `NODE402 OVERTORQUE`, a `dual402 id:2 following error` at `2026-04-03T04:12:56Z`, and `FaultReaction`. The scope image shows voltage cursors at `56.20V` and `42.20V` across `2.960s` with a changing current trace. The source reports an unconnected cabinet neutral and opposite polarity orientation of two series 29 V supplies, says actual rail power was `0V`, and reports no abnormality after adjustment. The exact wiring, endpoint measurement, correction attribution and repeated retest remain unverified.

- `cs006-pt-0001`: no raw log/waveform, probe endpoints, cabinet/rail/pickup wiring originals, staged voltage/current measurements, exact correction split, mechanical/dual-motor evidence or same-condition repeated closure record is available.
