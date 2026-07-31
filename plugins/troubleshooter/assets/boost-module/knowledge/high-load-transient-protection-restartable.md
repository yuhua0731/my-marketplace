# Boost Module High-Load Transient Recoverable Shutdown

status: runtime diagnostic knowledge for independent boost-module load tests
scope: automatic output shutdown during a transient load followed by a reportedly successful manual restart

## Symptoms

Use this branch when a boost module shuts down during a fast/high-power load
step and can later be manually powered on again. Treat these as separate states:

1. source and board input during the load step;
2. boost output and load response;
3. protection trigger and post-shutdown rail state;
4. key/restart command acceptance;
5. latch/enable and gate response;
6. output restoration and post-restart load acceptance.

Successful manual restart distinguishes this branch from an ineffective-key or
stuck-latch symptom. It does not prove the shutdown was designed, identify the
trigger, or prove that recovery occurred under the same source and load state.

## Fault Tree

1. **Measurement or event mismatch**
   - Source statement, DMM display, scope playback, shutdown, and restart may
     refer to different nodes, timestamps, or attempts.
   - Screen-recorded scope playback and changing accumulated extrema are not a
     raw synchronized waveform.
2. **Source or fixture collapse**
   - source impedance, low state of charge, wiring/connector drop, fixture
     burden, ground coupling, or load overshoot/rise time;
3. **Protection trigger**
   - UVLO, OCP/current limit, short-circuit, thermal, gate-driver, firmware
     threshold/blanking, hiccup, or latch-off;
4. **Post-protection state**
   - boost output disabled while control remains valid, control brownout/reset,
     or an unmapped channel incorrectly interpreted as output shutdown;
5. **Restart path**
   - source recovery or load removal, key/contact and MCU input, firmware
     recovery state, latch/enable, gate/main path, and output soft-start;
6. **Policy or acceptance mismatch**
   - intended protection/recovery policy differs from the observed threshold,
     hysteresis, timing, repetition, or load-bearing recovery.

## Diagnostic Rules

1. Establish one event identity before comparing any value. Name attempt ID,
   timestamp, source/load state, and every instrument endpoint.
2. Preserve voltage/current polarity and sign until probe orientation is
   mapped. A negative current extreme is not reverse current by itself.
3. Do not combine maxima/minima from different playback windows or accumulated
   measurements into one simultaneous operating point.
4. A DMM value without the display and probe endpoints visible together is an
   unmapped value, even when it matches a source statement.
5. Treat shutdown and restart as two independent proofs. Record the exact key
   action, source/load condition, control rail, firmware event, latch/enable,
   gate, output restoration, and current after restart.
6. Manual restart proves only that some restart path worked under later
   conditions. It does not distinguish UVLO from OCP, firmware, source,
   fixture, or hardware causes.
7. Localize the first crossed limit on a synchronized timeline. Compare source
   terminals, board input, output, currents, control rail, enable/latch, gate,
   load command, and firmware protection state against the documented UVLO,
   OCP, blanking, hiccup/latch-off, hysteresis, and restart specifications.
8. Compare suspect and known-good boards under identical source, wiring,
   firmware, temperature, load profile, instrumentation, and restart
   procedure; cross-swap one variable at a time.

## Evidence Needed

- Capture pre-load, load rise, first threshold crossing, output action,
  post-shutdown rails, key press/release, latch/gate response, output soft-start,
  and post-restart load on one shared timebase.
- Record board/revision, firmware, source chemistry/state, source impedance,
  wiring, fixture, load power/rise/overshoot, temperature, sample rate,
  bandwidth, trigger, grounds, polarity, and probe ratios.
- Log raw ADC values, fault bits, reset reason, protection state, recovery
  timer/hysteresis, button event, and state-machine transition.
- Repeat at nominal and worst-case source/load conditions and retain aligned raw
  waveforms rather than only screenshots or playback videos.

## Logs And Files To Inspect

- Raw synchronized voltage/current waveforms with channel-map and probe setup.
- DMM photos/video frames that show the reading and both named endpoints at the
  same time.
- Firmware ADC, fault-bit, reset-reason, button-event, protection-state, and
  recovery-timer logs for the same attempt.
- Source/load configuration, wiring/fixture record, thermal data, and
  known-good comparison results.
- Search terms: `transient shutdown`, `manual restart`, `restartable`, `UVLO`,
  `OCP`, `current limit`, `blanking`, `hiccup`, `latch-off`, `hysteresis`,
  `output restoration`, `post-restart load`.

## Likely Causes

- source or board-input collapse from impedance, state of charge, wiring, or
  fixture burden;
- load overshoot/rise time crossing intended or misconfigured UVLO/OCP/current
  limit, blanking, hiccup, or latch-off thresholds;
- control brownout/reset or firmware protection/recovery-policy mismatch;
- gate-driver, main-path, thermal, or output hardware behavior;
- instrumentation, current-sign, channel-node, or playback-window
  misinterpretation.

These are branches to test, not confirmed causes.

## Exclusion Checks

- Do not equate a source-reported low voltage with a DMM or scope channel until
  endpoints and time are aligned.
- Do not infer UVLO, OCP, short circuit, thermal protection, firmware fault,
  gate-driver fault, source fault, or fixture fault from current-correlated
  voltage change alone.
- Do not call a restart healthy unless output restoration, post-restart load,
  rail/current limits, and repeatability are proven.
- Do not route to the power-key/latch-failure branch unless the key is
  ineffective or mapped rails remain latched on.
- Do not merge with passive balance, robot-power, or CAN branches without their
  specific evidence.

## Confirmed Examples

- None with a confirmed root cause and post-fix retest. The confirmed reusable
  pattern is limited to separating shutdown, post-shutdown rail state, restart
  acceptance, output restoration, and load-bearing recovery.

## Unresolved Examples

- A high-load bench event may show current-correlated voltage change and a
  later reported manual restart while channel endpoints, exact threshold,
  source/load conditions, and restart proof remain missing. Keep the trigger
  and recovery cause unresolved and apply the evidence plan above.

## Closure Criteria

1. Reproduce the failure with mapped synchronized measurements and identify the
   first threshold/state transition that departs from specification.
2. Apply a cause-directed correction rather than a restart-only workaround.
3. Repeatedly prove intended protection timing and safe post-shutdown rail and
   current states at worst-case source/load conditions.
4. Repeatedly prove the documented manual-recovery sequence, complete output
   restoration, and stable post-restart load acceptance.
5. Confirm the same acceptance criteria against a known-good board and retain
   before/after waveforms, logs, configuration, and test conditions.

## Specialist Routing

- `boost-module`: source/load/protection thresholds, output state, recovery,
  hysteresis, and known-good comparison.
- `hardware`: wiring, source impedance, current path, latch/enable, gate driver,
  fixture, instrumentation, and thermal behavior.
- `embedded-software`: ADC/fault telemetry, reset reason, protection timing,
  restart policy, button event, and state machine.
- `vision-media`: scope playback boundaries, channel labels, DMM endpoints,
  probe placement, and visible restart/load sequence.
- `can-bus`: only when mapped board telemetry is available for the same event.
