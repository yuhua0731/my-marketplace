# Passive Balance No-Action, Low-Cell Drain, And Idle Shutdown

source_set: `boost-module-pt-0096`
status: runtime diagnosis for independent boost-module passive-balance bench tests

## Symptoms

- Two battery/cell groups have a visible voltage delta but no observable convergence during powered idle.
- Both groups may fall during overnight idle while the lower group approaches an unsafe or unspecified low-voltage region.
- The board may self-shut down, followed by later unloaded voltage rebound.

## Fault Tree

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

## Evidence Needed

- Battery/source chemistry, capacity, internal resistance, health, and OCV relation.
- Firmware version and balance-enable, delta, low-cell, temperature, and UVLO thresholds.
- Synchronized per-group voltage, ADC, balance command, MOS gate, shunt current/voltage drop, resistor temperature, board current, and cutoff state.
- Named probe endpoints, wiring diagram, meter calibration, and automated or repeatable measurement setup.
- Known-good module comparison and independent board/source cross-swap.
- Repeated post-fix test with safe low-voltage limits and explicit acceptance criteria.

## Logs And Files To Inspect

- Search fields: per-group ADC voltage, balance enable/duty, low-cell inhibit, UVLO/fault code, MOS command, board current, reset/shutdown marker, and firmware version.
- Search bench terms: `passive balancing`, `bleed current`, `balance resistor`, `standby current`, `quiescent drain`, `low-cell cutoff`, `open-circuit rebound`, and `I_balance * time`.
- For meter videos, preserve polarity, exact probe endpoints, stable-contact windows, connection/load state, and whether board indicators prove the claimed state.

## Likely Causes

- Balancing is intentionally inhibited by low-cell, temperature, voltage, delta, or operating-state gates.
- The shunt is active but its expected effect is below test-duration or meter detectability.
- Resistor, MOS, gate drive, sense path, or wiring does not carry commanded balance current.
- Board control/sense loads discharge one or both groups faster than balancing changes their delta.
- UVLO, fault latch, firmware state, thermal protection, or source collapse causes shutdown.
- Source internal resistance, load sag, temperature, and open-circuit rebound distort endpoint comparison.

## Exclusion Checks

- Do not call hardware failure from a short endpoint-only no-change test without enable and current evidence.
- Do not attribute a rising low-group voltage to passive shunt balancing.
- Do not call self-shutdown correct UVLO behavior without transition voltage and state evidence.
- Do not infer balance or standby current from sparse voltage delta without capacity, OCV, load, and elapsed-time data.
- Do not treat post-shutdown voltage rebound as recovery or balancing proof.
- Do not continue prolonged powered-idle tests until chemistry-specific low-voltage limits and cutoff behavior are known.
- Do not route an independent boost-module bench packet to Ant or C134 robot branches.

## Confirmed Examples

- `boost-module-pt-0096`: current-source videos support endpoint magnitudes near `2.1/2.5 V` before and after a reported half-hour powered idle, then about `1.8/2.3 V` after reported overnight shutdown. The connected half-hour video shows `-2.1 V` from reversed probe polarity. The videos do not supply continuous telemetry or visible shutdown proof. Later table values rise from `1.87/2.34 V` to `2.07/2.39 V`, but connection/load/charge/rest conditions are absent, so rebound or recovery cannot be assigned.

## Unresolved Examples

- `boost-module-pt-0096`: expected balancing state, actual shunt current, standby-drain path, cutoff cause/threshold, source chemistry/capacity, later measurement conditions, and post-fix result remain unknown.

## Specialist Routing

- `boost-module`: own test safety, passive-balance direction/detectability, current-path proof, standby drain, cutoff capture, relaxation control, and known-good cross-swap.
- `embedded-software`: own ADC, enable/inhibit logic, duty cycle, fault state, UVLO reason, and firmware thresholds.
- `vision-media`: verify meter polarity, endpoints, stable-contact windows, wiring, board state visibility, and sampling limitations.
- `can-bus`: inspect balance/voltage/fault telemetry only when this independent module exposes it.
