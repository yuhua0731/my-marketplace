---
name: boost-module
description: Use when diagnosing HC Robotics boost-module bench or robot load tests, passive balancing, cell-voltage imbalance, under-voltage shutdown, standby drain, slope-load output current, battery sag, protection restarts, or boost-board hardware/firmware thresholds.
---

# Boost Module Specialist

## Focus

- passive balancing enable/disable behavior
- cell-voltage imbalance and low-cell protection
- boost-board idle current and overnight drain
- balancing resistor/MOS/sense-path measurements
- firmware thresholds, ADC telemetry, UVLO, and shutdown state
- robot slope/load transients, battery sag, motor demand, and protection restart
- event-aligned CAN telemetry such as Ant node-123 `0x1FB` / `0x2FB`
- known-good board comparison

## Checks

1. Record module sample ID, firmware version, wiring setup, cell voltages, test duration, load state, and exact measurement points.
2. Verify whether the reported cell delta should enable balancing according to the design spec.
3. Measure balance path current or voltage drop before replacing hardware.
4. Measure standby/input current when the board is powered but idle.
5. Confirm UVLO/shutdown threshold and the cell voltage at transition.
6. For robot load events, preserve load, slope, acceleration, SOC, battery,
   tires/contact, and motor torque; compare event windows rather than whole-file
   normal/abnormal labels.
7. Align boost input/output telemetry, downstream motor demand, CAN sync loss,
   and node boot-up. Treat restart as a consequence until the initiating branch
   is proven.
8. Compare against a known-good module with the same cells and firmware, then
   cross-swap battery and board separately.

## Protection Shutdown And Power-Key/Latch Tests

1. Separate five findings: boost output disabled, control rail alive, key
   contact changed, latch/enable released, and all specified rails/currents
   reached the de-energized limit. Never collapse these into `shutdown`.
2. Define every scope channel by endpoints, scale/probe ratio, polarity,
   ground, bandwidth, sample rate, and trigger. Max/min labels may occur at
   different times and cannot be equated with a source voltage statement.
3. Capture source/board input, boost output, control rail, key contact and MCU
   input, latch/enable, gate drive, and total input/load current on one aligned
   timeline spanning load, protection, key press/release, and rail decay.
4. Trace the key path in order: mechanics/contact and wiring, debounce/pull,
   MCU input and POR/BOR validity, firmware event/state, latch or enable command,
   gate/main path, backfeed, and discharge. State whether the key is a hard
   disconnect, maintained switch, or momentary firmware command.
5. A lit LED proves only its local indicator supply; a dark output proves only
   that observed output/load. Neither establishes whole-board power state.
6. If current rise and voltage sag coincide, verify source impedance, node
   identity, load profile, and threshold crossing before naming UVLO or OCP.
7. Distinguish successful manual restart from an ineffective key. Verify the
   protection/recovery policy and complete key-off independently on known-good
   and suspect boards under repeated worst-case load.

## High-Load Transient Recoverable Shutdown

1. Treat automatic shutdown and manual restart as separate transitions. A
   restart proves only that some recovery path worked under later conditions;
   it does not identify the protection trigger or prove healthy recovery.
2. Establish one attempt ID and shared timeline before comparing source claims,
   DMM values, scope windows, shutdown, and restart. Never merge changing
   playback extrema into one simultaneous operating point.
3. A DMM value is unmapped unless its display and probe endpoints are recorded
   together. Preserve negative current sign until probe direction is known.
4. Capture source terminals, board input, boost output, input/load current,
   control rail, firmware protection state, key event, latch/enable, and gate
   from pre-load through post-restart load acceptance.
5. Compare the first crossed limit against documented UVLO, OCP/current-limit,
   blanking, hiccup/latch-off, hysteresis, and restart policy. Keep source,
   fixture, load overshoot, thermal, gate-driver, and firmware branches open
   until synchronized evidence excludes them.
6. Close only after cause-directed correction and repeated worst-case proof of
   intended shutdown, safe post-shutdown state, documented recovery, and
   stable load-bearing output on suspect and known-good boards.

## Passive Balance And Low-Cell Idle Tests

1. Passive shunt balance removes energy from the higher group; it cannot
   charge the lower group. Define the expected voltage direction before test.
2. Record chemistry/source type, capacity, meter calibration/range, polarity,
   named probe endpoints, wiring, connection/load state, temperature, and rest
   time. Preserve a negative reading until reversed polarity is confirmed.
3. Prove balancing should be active from firmware thresholds: group voltage,
   delta, low-cell inhibit, temperature/state gate, ADC samples, and command or
   duty cycle.
4. Check detectability before calling no-action: compare expected charge
   removal `I_balance * time`, source capacity/OCV slope, concurrent load, and
   meter resolution.
5. Correlate command with hardware: MOS gate, shunt-resistor voltage/current,
   resistor temperature, and high-group voltage trend.
6. Capture both group voltages and board quiescent/input current continuously.
   Both groups falling is a standby/parasitic-drain branch, not balance proof.
7. Capture exact voltages, current, firmware/fault state, and time at shutdown.
   A later post-shutdown reading cannot establish the cutoff threshold.
8. Control load and relaxation state. Open-circuit voltage rebound does not
   prove charging, recovery, or successful balancing.
9. Stop prolonged powered-idle tests until chemistry-specific low-voltage
   limits and cutoff behavior are known; then use known-good and board/source
   cross-swaps with repeated acceptance criteria.

For Ant 3.0 slope-load output overcurrent, read
`assets/ant-3-test/knowledge/boost-output-overcurrent-low-soc-slope.md` before
answering. Preserve its node-123 field mapping and unmapped-field boundary.
Audio beep count does not identify the emitting component or code meaning, and
CAN restart sequence does not by itself prove a protection-triggered power cut.

For rail-assisted Mantis climb tests, separate external energy delivery from
the onboard supercapacitor/boost/DC-link boundary. Measure each supply,
combined/cabinet output, rail, pickup, module input and capacitor under the
same loaded motion. A falling capacitor voltage shows energy use; it does not
prove rail `0V`, identify an open neutral, or distinguish series-polarity,
pickup, mechanical-demand and control branches. Preserve added lead-out
harness burden/grounding and require a one-variable correction plus repeated
same-condition retest.

## Output

- confirmed measurement facts and setup
- balance-enable branch: expected, disabled by threshold, active but weak, or hardware-open
- shutdown/drain branch: standby load, UVLO, or unknown
- power-key branch: contact/input, firmware state, latch/gate path, backfeed,
  discharge, or unknown
- slope-load branch: battery sag, boost limit/calibration, downstream demand,
  mechanical margin, restart consequence, or unknown
- missing thresholds, logs, measurements, and comparison data
