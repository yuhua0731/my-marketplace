# Mantis Climb Overtorque With Missing Rail Power

## Symptoms

- A loaded Mantis/spider upward climb emergency-brakes or stops with repeated `NODE402 OVERTORQUE`, `following error` and fault reaction.
- Capacitor/DC-link voltage declines while motor current rises or fluctuates.
- Descent may pass while upward loaded motion fails; these directions are not equivalent power tests.
- A field source may report cabinet neutral, series-supply polarity or rail-power wiring defects, but preserve those as source claims until endpoint measurements and as-found wiring evidence exist.

## Fault Tree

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

## Check Order

1. Preserve load, direction, speed, acceleration, full travel, exact height, pickup position, wiring and instrumentation before changing anything.
2. De-energize and lock out. Verify each supply independently, intended series topology and polarity, neutral/reference, grounding, continuity and absence of backfeed.
3. Measure voltage and current at each boundary: each supply, combined output, cabinet output, rail, pickup, module input and capacitor/DC link.
4. Repeat those measurements during the actual upward loaded profile; a static pass does not exclude loaded collapse or intermittent pickup contact.
5. Synchronize raw waveform, NXP/drive log, motor target/actual position, current/torque and motion height to one clock.
6. If the energy path remains stable, inspect mechanical drag/alignment and dual-motor synchronization before replacing hardware.
7. Change one safe variable at a time and repeat the same full-height loaded climb.

## Evidence Boundaries

- A capacitor voltage drop proves energy is being drawn from the measured node; it does not prove external rail input is `0V` or identify where supply is lost.
- A cropped log screen can establish visible event order, not the complete initiating sequence or CAN semantics.
- `OVERTORQUE` and following error are drive symptoms. They do not independently distinguish supply loss, excessive mechanical demand, feedback mismatch or motor/drive failure.
- Descent success does not clear upward-load supply margin because gravity and regeneration change the energy flow.
- Corrective adjustment followed by no reported recurrence is strong operational evidence, but it does not attribute neutral versus polarity/topology or prove durable closure without same-condition telemetry.
- Source text `6600m` conflicts with the explicit `0-6600mm` motion parameter; preserve the discrepancy and use the explicit parameter only.

## Evidence Needed

- Raw NXP/drive log around overtorque, following error and fault reaction.
- Raw waveform export with channel/probe endpoints, calibration, trigger, absolute timestamp and synchronized event marker.
- Cabinet neutral/reference and series-supply topology/polarity photos before and after correction.
- De-energized continuity/polarity records and staged static/loaded measurements at every energy-path boundary.
- Load proof, motion height, pickup/contact condition, mechanical drag/alignment and both motors' target/actual/current/torque.
- Capacitor/boost/DC-link model, state, limits and added lead-out harness schematic/burden.
- One-variable correction record and repeated same-condition loaded upward-climb results.

## Logs And Files To Inspect

- NXP/drive log: search `NODE402 OVERTORQUE`, `dual402 following error`, `FaultReaction`, motor ID, target/actual and recovery state.
- Electrical records: individual 29 V outputs, combined output, neutral/reference, rail, pickup, module input, capacitor/DC link and ground potential.
- Mechanical records: load, height, direction, guide/rail drag, skew and pickup contact.
- Search terms: `CS006-001`, `35kg`, `1.5m/s`, `1.0m/ss`, `导轨供电`, `零线未连接`, `串联29v`, `正负极连接方向相反`, `实际供电为0v`, `电容引出线束`.

## Likely Causes

- Cabinet neutral/reference not connected.
- Incorrect polarity or topology in combined 29 V supplies.
- Rail/pickup/module-input discontinuity or loaded voltage collapse.
- Supercapacitor/boost/DC-link unable to sustain the upward load without rail input.
- Mechanical drag or dual-motor mismatch as competing branches when rail power is stable.

## Exclusion Checks

- Do not replace motor, drive or controller before verifying the full external and onboard energy path under load.
- Do not infer rail `0V` from capacitor sag; measure named endpoints.
- Do not call a cabinet neutral or series-polarity defect independently confirmed from field prose alone.
- Do not classify CAN as root cause from fault-state text without raw bus evidence.
- Do not use descent success as an equivalent upward-climb acceptance test.
- Do not ignore or blame an added measurement harness without a controlled comparison.
- Do not claim durable closure from an unspecified adjustment and no-recurrence statement.

## Confirmed Examples

- `cs006-pt-0001`: current-source revision 327 reports a 35 kg CS006-001 upward test at maximum `1.5m/s`, acceleration `1.0m/ss` and explicit `0-6600mm` range. The original log image shows repeated `NODE402 OVERTORQUE`, a `dual402 id:2 following error` at `2026-04-03T04:12:56Z`, and `FaultReaction`. The scope image shows voltage cursors at `56.20V` and `42.20V` across `2.960s` with a changing current trace. The source reports an unconnected cabinet neutral and opposite polarity orientation of two series 29 V supplies, says actual rail power was `0V`, and reports no abnormality after adjustment. The exact wiring, endpoint measurement, correction attribution and repeated retest remain unverified.

## Unresolved Examples

- `cs006-pt-0001`: no raw log/waveform, probe endpoints, cabinet/rail/pickup wiring originals, staged voltage/current measurements, exact correction split, mechanical/dual-motor evidence or same-condition repeated closure record is available.

## Specialist Routing

- `hardware`: cabinet neutral/reference, series-source topology/polarity, grounding, staged rail/pickup/input measurements and electrical safety.
- `mantis-handling`: loaded climb, guide/rail drag, skew, pickup contact and full-height retest.
- `boost-module`: supercapacitor, boost/DC-link state, voltage/current capture and energy-path boundary.
- `embedded-software`: NXP/drive event order, targets/actuals, current/torque and fault-state transition.
- `vision-media`: original log, setup, wiring and waveform images.
- `can-bus`: only when raw bus/drive frames and an object dictionary exist.
