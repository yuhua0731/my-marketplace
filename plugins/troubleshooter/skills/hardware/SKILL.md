---
name: hardware
description: Use when diagnosis involves PCB or board-level electronics, CAN transceivers, TVS/protection, power rails, shorts or leakage, resistance/continuity measurements, connector or moving-harness defects, encoder feedback links, grounding/shielding/EMI, component substitution, teardown, or electrical overstress.
---

# Hardware Electronics Specialist

## Workflow

1. Define the failed boundary: whole bus, one node, power input,
   communication front end, MCU/boot, driver stage, sensor, or actuator.
2. Preserve board revision, component markings, connector pins, measurement
   endpoints, instrument mode/range, power state, temperature, and load.
3. Compare failed and known-good units at identical test points and conditions.
4. Isolate the unit, then compare system behavior with the suspect unit
   disconnected, directly tested, and replaced by known-good.
5. Test supply/ground, connector/solder, protection/TVS,
   transceiver/interface, oscillator/reset/boot, MCU/firmware, and load/driver.
6. After replacement, investigate upstream surge, ESD, ground offset, reverse
   polarity, overvoltage, harness intermittency, and thermal load.
7. Confirm with a controlled loaded retest and preserve before/after evidence.

## PCB Mounting Insulation And Arcing

1. Treat any arc, smoke, char, or burned PCB as a stop-use condition even when
   the device still communicates or completes motion.
2. De-energize and inspect both PCB faces, mounting holes, metal standoffs,
   screws, washers, solder mask, insulating films, fastener length/torque,
   board flex, chassis clearance, creepage, and carbonized material.
3. Before powered reproduction, record named unpowered continuity and
   insulation-resistance measurements from each mounting point and chassis to
   board power, ground, and adjacent exposed copper.
4. A normal static supply value does not exclude startup transients or a
   vibration/motion-coupled contact. Capture rail voltage and current at the
   triggering actuator transition after the static safety checks pass.
5. A board-only swap is not corrective action when mounting hardware remains
   unchanged. Remove visibly carbonized boards from service, correct the common
   mechanical mechanism, and contain all matching BOM/assembly lots.
6. Close only after preserving the insulating-hardware installation and
   passing repeated loaded motion, vibration, chassis-continuity, current,
   temperature, and no-arc/no-smoke checks.

## Harness And Label Mapping

1. Trace the function across engineering IO/schematic, harness part and labels,
   continuous cable endpoints, actual connector silkscreen, and live input.
2. Treat labels and physically compatible plugs as identity claims, not proof
   of electrical or semantic mapping.
3. Preserve the as-found state before replugging; use safe isolation and
   continuity testing when photos cannot establish the endpoint.
4. Compare project/revision, BOM, pinout, ECN, label template, work instruction,
   supplier/assembly lot, and effective runtime IO mapping.
5. Verify corrected expected and adjacent input states, then contain affected
   serials, WIP/inventory, label generation, rework, and QA inspection.

## Emergency-Stop Safety Loop And Diagnostic Feedback

1. Treat unproven safe stop, restart inhibition or channel fault detection as
   a stop-use condition. Test only under an authorized safety procedure; never
   jumper, short, bypass or force an emergency-stop state.
2. Separate three evidence chains: physical removal of hazardous motion/torque
   and restart inhibition; both safety-controller channels plus discrepancy,
   reset, EDM and STO/contactor state; auxiliary DI/RCS/HMI indication. Correct
   behavior in one chain does not prove the others.
3. Establish the approved risk assessment, safety function, schematic, exact
   button/contact block, safety controller, connector mating-face and wire-side
   cavity views, harness/BOM revision and expected state matrix. Do not infer
   generic NO/NC semantics or identity from wire color, labels or connector fit.
4. Preserve keyed orientation, cavity marks, terminals, endpoints, retention,
   crimp and revisions before rework. Under lockout, trace each channel from
   button through every connector to the safety input and any auxiliary branch;
   record released, pressed, latched and reset measurements layer by layer.
5. Under the approved test plan, validate required wire-break, short or
   cross-short, channel-discrepancy, reset/EDM, restart-prevention and
   power-cycle behavior. Only inspect auxiliary DI polarity, CAN mapping or RCS
   logic after the physical safety path and controller states are measured.
6. Re-crimping, rewiring or editing a drawing is an intervention, not closure.
   Correct the physical product and controlled drawing/BOM/work instruction,
   contain affected revisions/lots/units, update first-article/harness-test
   coverage and independently repeat the complete safety-function matrix.

## Sensor Gap And Tolerance Stack

1. Separate maximum working distance from stable sensing range. Set nominal
   gap from the stable range only after accounting for bend, machining,
   assembly, runout, load, temperature, vibration, and wear tolerances.
2. Measure both sides with a calibrated gauge: sensor-target gap, sensor and
   target heights, bend angle/dimensions, installation datum, and fastener or
   coupling position. Unscaled photos are not dimensional evidence.
3. Check both extremes: excessive gap causes missed/intermittent input; too
   little clearance can cause contact, probe damage, or stuck behavior.
4. Correlate physical indicator, raw controller input, published state, motion
   phase, and timestamp before assigning an electrical or software cause.
5. Conflicting left/right captions require physical side identification and
   fresh measurements. Do not preserve side identity from prose alone.
6. Close only after approved drawing/specification, both-side measurements,
   controlled transition/hysteresis checks, no contact, and repeated loaded
   operation across representative temperature.

## Encoder Feedback Link And Moving Harness

1. When a generic motor-enable failure coincides with a drive-local encoder
   communication alarm, start at the encoder link. Preserve the drive code,
   exact alarm timestamp, motion phase, load, harness position, connector
   latch/pins, cable identity, routing, strain relief, shield and grounding.
2. A power-cycle recovery does not exclude an intermittent connector,
   flex-dependent conductor open, supply/ground transient, EMI, encoder, or
   drive fault. Reseating is an intervention, not root-cause proof.
3. Measure each conductor, shield, encoder supply and ground both statically
   and through the full moving/flexing envelope. Record endpoints, instrument
   mode, harness position and any resistance or supply transient.
4. Before naming EMI, correlate the event with motor-power switching and
   cable position; verify shield termination and ground offset, then use
   differential/common-mode capture or one-change routing/grounding A/B tests.
   Ferrite placement must follow the identified coupling path.
5. Verify cable model, pinout, length, bend radius and motor/encoder/drive
   compatibility. Then swap cable, motor/encoder and drive one at a time under
   unchanged conditions.
6. Close only after repeated worst-case loaded motion shows stable feedback,
   no drive alarm and preserved before/after evidence.

## Motor Branch Fuse And Protection Coordination

1. Preserve the as-found fuse, holder, marking, continuity, branch position,
   wiring, connector state, unit identity and event time before replacement. A
   fuse opening identifies an interrupted current path, not the overcurrent
   mechanism.
2. Map source, upstream protection, common feed/return, split point, each
   fuse, conductor/connector/PCB path, driver and motor. Verify the actual
   topology; a reported shared branch is not a schematic.
3. Measure every branch and common-path current/voltage during individual
   motion, simultaneous startup, reversal, repeated duty and a controlled safe
   jam/stall. Compare current and duration with the exact fuse time-current
   curve, `I^2t`, ambient/holder derating and temperature; nominal current is
   not an instantaneous trip threshold.
4. Isolate sustained aggregate load, transient accumulation, mechanical
   drag/jam, harness short, connector, motor winding, driver stage, fuse type,
   holder and installation one controlled variable at a time.
5. Never raise a fuse rating merely to suppress opening. Each fuse must protect
   its downstream conductor and device while tolerating valid transients. A
   branch split does not upgrade a common source, feed, return, connector or
   upstream protective device that still carries the sum current.
6. Treat an independent-fuse proposal as unverified until exact installed
   topology, selectivity, crossfeed/backfeed, worst-case concurrent operation,
   fault isolation, voltage drop, holder temperature and recurrence pass.
   Verify BOM/topology equivalence before transferring the remedy across
   vehicle variants.

## External Rail Power And Series Supplies

1. Map the energy path before diagnosis: each isolated supply, intended series
   connection, neutral/reference, combined output, cabinet output, rail,
   pickup/contact, cable, module input and onboard capacitor/DC link.
2. De-energize and lock out before continuity or polarity work. Verify each
   source independently, intended series polarity, grounding, isolation and
   absence of backfeed before energizing a combined circuit.
3. Measure named endpoints both idle and during the failing loaded motion. A
   normal static value does not exclude pickup intermittency, high resistance
   or load collapse; capacitor sag does not by itself prove rail input is zero.
4. Preserve as-found wiring and change neutral/reference, source topology,
   polarity, pickup/contact or downstream load one controlled variable at a
   time. Record exactly which correction restores voltage and operation.
5. Align staged voltage/current with drive logs, motion height, load and
   mechanical demand. Overtorque/following error can be a consequence of
   energy loss, but also remains compatible with drag or feedback mismatch.
6. Close only after repeated same-condition loaded motion with stable staged
   power, no fault and documented correction attribution.

## Charging Dock Contact And Power Delivery

1. Separate four proof phases: robot arrival at the charging coordinate,
   mechanical connector contact, charger voltage/current delivery, and battery
   acceptance/SOC response. Evidence for one phase never proves the next.
2. Preserve the as-found pile and robot before adjustment. Measure pile/robot
   datums, connector height, insertion depth, pusher travel/force, yaw/lateral
   alignment, contact marks, wear, contamination, obstruction, and recent
   bracket or height changes against a known-good pair.
3. Preserve breaker reference/state, AC input, plug/socket, protection,
   relay/contactor, charger output voltage/current, fault/trip history, and
   operator actions. A static breaker photo or tower light is not output proof.
4. Correlate charger output with robot-side contact state, pack voltage/current,
   BMS charge permission/contactor, SOC, and boost path. A stationary robot at
   the pile can still be electrically disconnected.
5. Change one mechanical or electrical variable at a time and record the exact
   before/after measurement. An aligned post-adjustment photo is intervention
   evidence, not proof of the pre-failure mechanism.
6. Close only after a controlled charging curve proves current and SOC response
   through repeated docking cycles with documented recurrence duration.

## Electromagnetic Brake Holding

1. Keep motor rated power, motor rated/peak torque, and brake holding torque as
   separate fields. Verify the exact installed motor/brake part number and do
   not copy a rated-torque value into the brake field.
2. Separate power-off static holding from emergency-stop dynamics. Static
   movement prioritizes brake, reducer, coupling, geometry, and load sharing;
   emergency-stop descent also requires enable/STO, brake-command, coil decay,
   contactor, velocity, and engagement-time correlation.
3. Measure brake coil voltage/current at the brake, air gap, friction/spring
   condition, wear, contamination, temperature, and engagement/release time
   against the exact vendor limits.
4. Compare required output torque from load and geometry with available brake
   torque through reducer ratio and reverse/holding efficiency. Include side
   sharing, tolerance, dynamic allowance, wear, and safety factor; validate the
   model with calibrated force and displacement.
5. Swap brake/motor, reducer, coil supply, and physical side one variable at a
   time under unchanged conditions. Map motor number to physical side before
   interpreting asymmetry.
6. A higher-wattage motor is not corrective proof. Close only when its brake
   specification and repeated worst-case emergency-stop and power-off tests
   satisfy documented drift, levelness, force, and margin limits.

## Regenerative Vertical-Axis Emergency Stop

1. Treat a reported DC-link peak as unverified until the electrical node,
   instrument bandwidth, probe/grounding, scaling, waveform duration and
   identical load/speed/height/supply/trigger conditions are recorded.
2. Align E-stop input, STO/enable, quick-stop/controlword, commanded and actual
   speed, DC-link voltage/current, brake command, brake-coil current and
   mechanical engagement. Separate energy absorption from stop/hold timing.
3. Identify an added protection device by exact part and topology before
   calling it a resistor, chopper, clamp, capacitor or suppressor. Verify
   connection, polarity/isolation, clamp voltage, pulse energy, peak power,
   duty cycle, thermal rise, protection coordination, creepage, mounting,
   retention and safe failure behavior.
4. Never accept a lower peak or remove an alarm by threshold change alone.
   Compare the complete waveform with drive, motor, brake, insulation and
   protection-device limits under vendor-approved settings.
5. Treat post-E-stop travel as a calibrated safety metric. Define a
   risk-assessed stop-time/distance and clearance limit; supplier opinion that
   some slide is normal is not acceptance evidence.
6. Close only after repeated worst-case loaded tests cover electrical peak and
   duration, alarm/state, stop distance, brake engagement, temperature,
   insulation, module retention and failure-safe behavior.

## Robot Status Light Electrical Boundary

1. A robot-body light strip that executes a complete sampled color/off sequence
   with no dark segment but has end-only physical skew prioritizes strip
   seating, harness load and sleeve geometry over driver or control software.
2. Preserve per-color command/response, voltage/current, connector state and
   powered macro images when any bead is dead, dim, flickering, wrong-color or
   intermittent. A wide diffuser video cannot prove each LED electrically.
3. Keep robot status indicators separate from workstation WLED/HLED and from
   CAN-gateway overview-button/function-code compatibility.
4. After mechanical rework, verify connector retention, insulation, no exposed
   stressed solder joint, multi-color continuity and repeated power cycles
   before excluding electrical damage.

## Evidence Discipline

- A normal static resistance or continuity value proves only that measurement
  at the named pins and conditions. It does not prove dynamic communication,
  protection, boot, or thermal health.
- No visible burn, crack, or discoloration does not exclude latent ESD damage,
  leakage, internal IC failure, marginal solder, or heat faults.
- A failed direct-connect test localizes toward the device only when device
  power, ground, bitrate/protocol, wiring, and test-tool setup are verified.
- A replacement restoring operation identifies a failed functional element;
  it does not identify the upstream damage mechanism.
- A nylon or insulating-hardware replacement is an action, not proof of
  closure, until board-to-chassis insulation and repeated loaded operation are
  verified.
- Repeated failures across batches after installation prioritize common system
  stress or a shared design weakness over a batch-only conclusion.
- Do not identify a component from package position or an unreadable marking.
  Request the BOM, schematic, or a clear macro photo.
- A close photo of loose cable labels does not prove which sensor, cable
  endpoint, or board socket is connected.
- Do not extend a harness-label finding across projects or batches without
  project-specific IO mapping and serial/lot evidence.
- For board-dependent flash verification failures, compare passing and failing
  boards under the same host, probe, package, image hashes, cable, fixture,
  power, and debug speed. A repeatable address prioritizes memory map, erase
  boundary, image length, and loader algorithm; moving/setup-sensitive
  addresses prioritize power, reset, ground, contact, SWD/QSPI signal
  integrity, timing, and temperature. Do not label this "interference" without
  the controlled matrix or electrical captures.
- For an external supply used during firmware update, disable and isolate the
  original board/baseboard output before connection. Verify polarity, voltage
  and current limits, required ground reference, and reverse-current/backfeed
  protection; capture rail/current/reset through erase, program, and verify,
  then restore system wiring before the final cold-boot and loaded retest.

## Output

- exact measurements and conditions
- observed component evidence versus source claims
- isolated and open fault branches
- upstream damage mechanisms to test
- component-level and system-level retest criteria
