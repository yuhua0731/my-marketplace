# Boost Module Protection Shutdown And Power-Key Latch Failure

status: bounded independent boost-module diagnosis; current example confirms a load transient and ineffective visible key action but not the protection cause or failed circuit

## Symptoms

- An independent boost-module 1.1 bench sample is reported to enter protection
  during an instantaneous high-power load, then ignore the power key or remain
  visibly energized.
- Bench media may show a wired mushroom-style switch being operated while a
  board indicator remains lit.
- Scope media may show a current pulse coincident with voltage sag, followed by
  either recovery or a lower post-pulse voltage state.

## Fault Tree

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

## Evidence Needed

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

## Logs And Files To Inspect

- Full-span original bench video showing the key mechanics, board indicator,
  test fixture, load/source connections, and any meter or load-state display.
- Full-span scope video and raw waveform/CSV with named channels, scales,
  trigger, sample rate, timestamps, and button/protection markers.
- Schematic, test procedure, firmware/configuration, threshold tables,
  event/ADC logs, wiring diagram, and known-good comparison record.

## Likely Causes

- Designed or miscalibrated UVLO/overcurrent protection followed by an
  unhandled or latched recovery state.
- MCU/control-rail brownout that prevents key sampling while a hardware latch
  remains energized.
- Button contact/wiring/debounce/input defect, firmware key-event/state-machine
  defect, or latch/enable/gate hardware defect.
- Auxiliary/test-fixture backfeed or an incomplete discharge path that keeps
  logic, an indicator, or output energy present after key-off.
- Misidentified measurement node or test-state interpretation.

## Diagnostic Rules

- Record `boost output disabled`, `control alive`, `key accepted`, `latch
  released`, and `fully de-energized` as separate findings.
- A lit indicator proves only that its local supply path can illuminate it; it
  does not prove the boost stage or load is active. A dark load likewise does
  not prove control/latch power is off.
- Pair every key attempt with switch-contact voltage, MCU input, control rail,
  latch/enable, gate drive, input/output voltage, and input/load current.
- Scope max/min labels can span different times. Use the raw aligned trace to
  identify the protection transition and post-pulse state.
- If voltage sags while current rises, first verify source impedance, node
  identity, load profile, and threshold crossing before naming UVLO or OCP.
- If the key contact changes but the MCU input does not, localize to wiring or
  input conditioning; if MCU input changes but latch command does not, localize
  to firmware/state logic; if command changes but rails stay up, localize to
  latch/gate/main path, backfeed, or discharge.
- Route successful manual restart after a protection event to the recoverable
  shutdown branch. Route an ineffective key or persistent latch/control power
  to this branch.
- Closure requires a cause-directed fix and repeated proof of both intended
  protection behavior and full key-off under the same worst-case load.

## Exclusion Checks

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

## Confirmed Examples

- None. Available media confirms bench key operation, persistent visible board
  indication, and current/voltage transients, but not the failed component,
  threshold, state transition, or complete power path.

## Unresolved Examples

- A boost-module 1.1 sample is reported to protect during a 400 W transient and
  then ignore key-off. Full bench and scope videos show the switch operation,
  persistent indicator, and a current-correlated voltage sag/lower post-pulse
  state. Missing channel mapping, synchronized key/rail capture, schematic,
  thresholds, firmware state, backfeed checks, and retest keep root cause open.

## Specialist Routing

- `boost-module`: protection thresholds, load/source behavior, recovery policy,
  and board-to-board comparison.
- `hardware`: key wiring, conditioning, latch/enable/gate path, control rails,
  discharge, and backfeed.
- `embedded-software`: ADC/protection state, POR/BOR, key event, reset reason,
  and state-machine recovery when firmware participates.
- `vision-media`: key mechanics, indicator state, test wiring, scope transition,
  and synchronization limitations.
- `can-bus`: only when mapped module telemetry exists.
