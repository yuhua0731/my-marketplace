# Boost Module Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Boost Module High-Load Transient Recoverable Shutdown

Knowledge file: `docs/boost-module/knowledge/high-load-transient-protection-restartable.md`

### First Checks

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

### Evidence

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

### Exclusions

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

### Examples

- None with a confirmed root cause and post-fix retest. The confirmed reusable
  pattern is limited to separating shutdown, post-shutdown rail state, restart
  acceptance, output restoration, and load-bearing recovery.

- A high-load bench event may show current-correlated voltage change and a
  later reported manual restart while channel endpoints, exact threshold,
  source/load conditions, and restart proof remain missing. Keep the trigger
  and recovery cause unresolved and apply the evidence plan above.

## Passive Balance No-Action, Low-Cell Drain, And Idle Shutdown

Knowledge file: `docs/boost-module/knowledge/passive-balance-no-action-low-cell-drain.md`

### First Checks

1. Establish measurement context.
   - Record chemistry/source type, capacity, meter model/calibration/range, sign, probe endpoints, wiring, board power, load, and rest time.
   - A negative reading can be reversed probe polarity; preserve sign and endpoints before comparing magnitude.
2. Decide whether balancing should be enabled.
   - Obtain balance-enable voltage/delta thresholds, low-cell inhibit, thermal/state gates, firmware version, and sampled ADC values.
   - A large delta does not override a low-cell safety inhibit unless the specification says so.
3. Determine whether expected change is detectable.
   - Passive shunt balancing removes energy from the higher group; it does not charge the lower group.
   - Compare `I_balance * test_time`, source capacity/OCV slope, concurrent load, and meter resolution before interpreting a short no-change test.
4. Prove command and hardware path together.
   - Correlate balance command/duty cycle with MOS gate, resistor voltage drop/current, temperature, and high-group voltage trend.
   - Command on plus no path current points toward hardware/wiring; command off points toward threshold/state logic.
5. Separate balancing from standby/parasitic drain.
   - Continuously capture both group voltages and board input/quiescent current.
   - Both groups falling, especially with a widening delta, requires control/sense-load and tap-asymmetry analysis.
6. Capture the shutdown transition.
   - Log exact group voltages, pack/board current, firmware state, fault reason, and time at cutoff.
   - A later post-shutdown reading cannot establish the cutoff threshold.
7. Control relaxation and source behavior.
   - Record connected/disconnected, loaded/unloaded, charging state, temperature, and elapsed rest.
   - Open-circuit rebound is not proof of charging, recovery, or successful balancing.

### Evidence

- Battery/source chemistry, capacity, internal resistance, health, and OCV relation.
- Firmware version and balance-enable, delta, low-cell, temperature, and UVLO thresholds.
- Synchronized per-group voltage, ADC, balance command, MOS gate, shunt current/voltage drop, resistor temperature, board current, and cutoff state.
- Named probe endpoints, wiring diagram, meter calibration, and automated or repeatable measurement setup.
- Known-good module comparison and independent board/source cross-swap.
- Repeated post-fix test with safe low-voltage limits and explicit acceptance criteria.

### Exclusions

- Do not call hardware failure from a short endpoint-only no-change test without enable and current evidence.
- Do not attribute a rising low-group voltage to passive shunt balancing.
- Do not call self-shutdown correct UVLO behavior without transition voltage and state evidence.
- Do not infer balance or standby current from sparse voltage delta without capacity, OCV, load, and elapsed-time data.
- Do not treat post-shutdown voltage rebound as recovery or balancing proof.
- Do not continue prolonged powered-idle tests until chemistry-specific low-voltage limits and cutoff behavior are known.
- Do not route an independent boost-module bench packet to Ant or C134 robot branches.

### Examples

- `boost-module-pt-0096`: current-source videos support endpoint magnitudes near `2.1/2.5 V` before and after a reported half-hour powered idle, then about `1.8/2.3 V` after reported overnight shutdown. The connected half-hour video shows `-2.1 V` from reversed probe polarity. The videos do not supply continuous telemetry or visible shutdown proof. Later table values rise from `1.87/2.34 V` to `2.07/2.39 V`, but connection/load/charge/rest conditions are absent, so rebound or recovery cannot be assigned.

- `boost-module-pt-0096`: expected balancing state, actual shunt current, standby-drain path, cutoff cause/threshold, source chemistry/capacity, later measurement conditions, and post-fix result remain unknown.

## Boost Module Protection Shutdown And Power-Key Latch Failure

Knowledge file: `docs/boost-module/knowledge/protection-shutdown-power-key-latch-fail.md`

### First Checks

1. Define four separate states instead of calling all of them `shutdown`.
   - Load transient: input, output, and current during the pulse.
   - Protection action: boost switching/output may stop while control power
     remains alive.
   - Key-off processing: switch contact, MCU input, firmware event, and
     latch/enable command respond or fail independently.
   - De-energized state: input current, control rail, gate drive, output, and
     stored charge reach their specified off limits.
2. Establish channel and node identity.
   - Name probe endpoints, channel scale/probe ratio, polarity, ground,
     bandwidth, sample rate, and trigger.
   - A source voltage statement and a scope minimum are not the same node or
     event until wiring and timestamps prove that relationship.
3. Classify the protection branch.
   - UVLO or source sag, overcurrent/current limit, short-circuit, thermal,
     gate-driver fault, firmware threshold, or test-fixture/load transient.
   - A current pulse with voltage sag proves correlation, not which threshold
     initiated protection.
4. Trace the key-to-power path.
   - Mechanical contact and wiring, debounce/pull network, MCU key input,
     firmware state/interrupt, latch/enable transistor or MOSFET, gate drive,
     main current path, and discharge path.
   - Determine whether the key is a hard disconnect, maintained switch,
     momentary firmware command, or emergency-stop-style test input.
5. Check brownout and backfeed.
   - A control rail in an invalid logic region can leave a hardware latch on
     while the MCU no longer samples the key correctly.
   - Scope, programmer, load, auxiliary supply, or fixture wiring can backfeed
     enough power to keep logic or an indicator alive.
6. Verify recovery and closure separately.
   - Compare the same firmware, wiring, source voltage, load profile, and
     temperature against a known-good board.
   - Prove both the intended protection threshold/recovery policy and the
     complete key-off sequence under repeated worst-case conditions.

### Evidence

- One synchronized capture spanning pre-load, load pulse, protection,
  key press/release, latch response, and post-key rail decay.
- Named measurements for source/battery terminal, board input, boost output,
  control/MCU rail, key contact and MCU input, latch/enable, gate drive, and
  total input/load current.
- Schematic, BOM/revision, switch type, test wiring, UVLO/overcurrent/thermal
  thresholds, blanking/hiccup/latch-off policy, POR/BOR limits, discharge path,
  and backfeed paths.
- Firmware version, ADC samples, protection/fault state, button event, reset
  reason, and state-machine transition logs when firmware participates.
- Raw waveform export or original scope capture with channel mapping; screen
  maxima/minima alone cannot establish same-time values or transition order.
- Known-good and cross-swap comparison plus repeated repair/recovery and
  power-off acceptance results.

### Exclusions

- Do not equate a reported `4.6V` with a displayed `24.8V` minimum without
  proving channel/node mapping, probe ratio, and aligned time.
- Do not infer a defective switch, MCU firmware, latch MOSFET, backfeed path,
  UVLO, or OCP from the videos alone.
- Do not use an indicator LED as a named rail or full-power state without a
  schematic or measured endpoint.
- Do not infer a protection trigger from a current pulse and voltage sag unless
  the exact shutdown transition and threshold are captured.
- Do not merge this independent bench branch with passive balance, Ant/C134
  robot power, or CAN unless their specific evidence is present.

### Examples

- None. Available media confirms bench key operation, persistent visible board
  indication, and current/voltage transients, but not the failed component,
  threshold, state transition, or complete power path.

- A boost-module 1.1 sample is reported to protect during a 400 W transient and
  then ignore key-off. Full bench and scope videos show the switch operation,
  persistent indicator, and a current-correlated voltage sag/lower post-pulse
  state. Missing channel mapping, synchronized key/rail capture, schematic,
  thresholds, firmware state, backfeed checks, and retest keep root cause open.
