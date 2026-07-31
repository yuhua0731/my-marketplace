# Climbing Gear-Rack Periodic Wear Noise

## Symptoms

- Mantis climbing produces regular `哐哐哐` / `哐当哐当` impacts after repeated
  travel or endurance operation.
- Noise may appear only after hours of cycling, disappear briefly after a
  multi-part repair, and recur after further operation.
- Affected height, direction, load, speed, acceleration, and dwell/retry count
  are more diagnostic than the word "noise" alone.

## Fault Tree

1. **Rack/gear engagement wear**
   - Map impact positions by rack height and direction.
   - Repeated separated heights suggest sectional rack wear.
   - A once-per-gear-revolution pattern suggests one damaged gear sector.
2. **Repeated stop/restart or reversal at PD/PT positions**
   - A stall/dwell followed by repeated acceleration/deceleration can concentrate
     tooth load and initiate gear-profile damage.
   - Confirm with command, reservation, position, velocity, acceleration, and
     retry traces; a source conclusion without those traces remains a hypothesis.
3. **Wear propagation**
   - Damaged gear teeth can accelerate rack damage at recurring engagement
     positions; increasing backlash/profile deformation then creates impacts.
4. **Support/alignment contributors**
   - Bearing-seat fit, guide-wheel play, shaft/keyway cracks, rack straightness,
     gear installation, and left/right alignment can change mesh and load sharing.
5. **Duty/material/design margin**
   - Record load, speed, acceleration, cycle count, duration, gear/rack material,
     and design margin. An all-plastic PA66/MC901 pair can be a wear contributor,
     but material names alone do not prove the complete cause.
6. **Motor, thermal, and control branches**
   - Use cold-start and motor A/B tests to limit scope precisely.
   - Use decoded motor/CAN/current evidence only when aligned to the noise position.

## Evidence Needed

- Position-indexed impact map by height, direction, load, cycle, and gear revolution.
- Original-resolution gear/rack, bearing-seat, guide-wheel, shaft, and alignment inspection.
- Backlash, tooth-profile loss, rack straightness, bearing fit, guide-wheel play,
  shaft crack, and left/right mesh measurements.
- PD/PT command, reservation, dwell, retry, position, velocity, acceleration,
  and current traces aligned to the physical event.
- Comparable full-duration audio/video before and after repair.
- Full-height same-duty endurance and post-test wear measurements.

## Logs And Files To Inspect

- RCS/RMS/SAS task, reservation, and PD/PT dwell/retry timelines.
- NXP motion-state logs with target, actual position/velocity, acceleration, and fault state.
- CAN capture plus the project PDO/object dictionary for position, velocity,
  torque/current, statusword, and EMCY.
- Original video/audio with rack-height and direction markers.
- Maintenance measurements, part identities, material certificates, and before/after photos.

## Diagnostic Sequence

1. Mark every impact by rack height, travel direction, load, and cycle number.
2. Inspect gear teeth and rack teeth at each marked height; measure backlash,
   profile loss, rack straightness, and left/right mesh.
3. Measure bearing-seat fit, guide-wheel play, shaft/keyway cracks, and alignment.
4. Compare impact periodicity with gear rotation and rack position.
5. Read PD/PT dwell and retry history; count stop/restart/reversal cycles and
   align acceleration/current peaks with position.
6. Preserve each A/B test's exact boundary:
   - cold recurrence: heat is not a necessary trigger;
   - another motor with unchanged symptom: motor model is not primary;
   - rack-section replacement with local recovery: active fault is localized to
     that engagement section;
   - temporary silence after several replacements: experiment passed briefly,
     not endurance closure.
7. Retest full travel under equal-or-harder load, speed, acceleration, and
   duration; inspect wear/backlash again after the run.

## Likely Causes

- Gear-profile damage propagating into sectional rack wear, increasing backlash
  and producing periodic tooth impacts.
- Repeated stop/restart or reversal at PD/PT positions concentrating tooth load,
  when confirmed by aligned command and motion traces.
- Bearing-seat looseness, guide-wheel play, shaft/keyway damage, rack
  straightness, or alignment changing mesh/load sharing.
- Duty, load, acceleration, material pairing, and insufficient design margin
  accelerating the wear chain.

## Media And Audio Review

- Decode the complete audio track and record duration, sample rate, window size,
  motion intervals, and peak intervals.
- Sample video across the complete duration and include the suspected impact
  windows, rack position, direction, and visible load.
- A waveform peak is not automatically a clunk. Require an audible/annotated
  event, calibrated vibration/acoustic threshold, or repeatable position match.
- Compare before/after recordings under the same camera distance, load, speed,
  and route; otherwise report the limitation.

## CAN And Motion Evidence Boundary

- Continuous SYNC/heartbeat and no CANopen EMCY can exclude a broad bus outage
  during the capture; they do not decode torque, position, PD dwell, or retries.
- Require the project PDO/object dictionary and time alignment before using CAN
  payloads to confirm a control-initiated wear chain.
- Do not let an attached CAN CSV override direct mechanical localization when it
  has no aligned communication loss or decoded fault.

## Exclusion Checks

- Do not close after a short quiet retest when the original symptom required
  hours to emerge; match or exceed the original endurance latency.
- Do not call bearing, guide-wheel, or shaft replacement a root-cause fix if the
  noise recurs afterward.
- Do not call temperature the cause when the first cold movement reproduces it;
  temperature may still change severity.
- Do not blame a motor model when a controlled motor substitution preserves the
  symptom; control/torque transients remain separate branches.
- Do not call PA66/MC901 the sole root cause without part identity, measurements,
  controlled material comparison, and same-duty endurance.
- Do not infer a CAN fault from raw traffic alone.
- Do not treat a local rack-section recovery as full-height closure.

## Closure Gate

- Full-height travel under the same or higher load, speed, and acceleration.
- Duration at least matches the original symptom latency.
- No position-indexed impact above the agreed acoustic/vibration threshold.
- Post-test backlash, tooth profile, rack straightness, shaft, bearing-seat, and
  guide-wheel measurements remain within limits.
- PD/PT command and retry traces show no unexplained repetitive reversals.
- Changed parts/materials and before/after measurements are recorded.

## Confirmed Examples

- `mantis-test-pt-0118`, CS006 No.3: empty-load 24h at 1.5m/s and 1m/s²
  developed regular climb clunks. Rack/gear wear was visible. Replacing bearings,
  guide wheels, and a visibly cracked left spline shaft produced only temporary
  silence; noise recurred the next day and on the first cold climb. WECON motor
  substitution did not remove it. Replacing the ground-to-3m rack section
  restored normal sound in that section. The source concludes PD-position
  stalling/repeated acceleration initiated gear wear, which propagated to
  periodic rack wear; load, acceleration, and insufficient design margin were
  underlying contributors. The initiation chain still needs aligned PD/motion
  traces and measured wear, and long-duration full-height closure remains open.

## Unresolved Examples

- `mantis-test-pt-0118`: no aligned PD/motion trace proves the initiating
  stop/restart chain; no measured wear/backlash trend or controlled material
  comparison exists; the URL-preview target is opaque; no same-duty full-height
  24h or seven-day post-rack-replacement result closes endurance.

## Specialist Routing

- `mantis-handling`: rack/gear, shaft, bearing, guide-wheel, load, and alignment.
- `vision-media`: position-indexed visual/audio comparison and wear inspection.
- `scheduler-traffic`: PD dwell, reservation, retry, stop/restart, and reversal sequence.
- `can-bus`: decoded PDO/current/status evidence and communication exclusions.
