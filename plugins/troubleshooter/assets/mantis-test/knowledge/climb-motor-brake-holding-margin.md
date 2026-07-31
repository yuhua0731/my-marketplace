# Mantis Climb Motor Brake Holding Margin

## Symptoms

- A Mantis climb/spider assembly descends after emergency stop, moves under
  manual pressure after power-off, or becomes left/right unlevel under load.
- One physical side or motor number may descend more than the other.
- Increasing motor rated power may leave the brake-holding symptom unchanged.

## First Split: Dynamic Stop Versus Static Hold

1. Treat emergency-stop descent and power-off backdrive as different tests.
   - Emergency stop includes servo deceleration or quick stop, STO/enable
     removal, brake-command timing, coil decay, contactor behavior, and the
     interval before the brake reaches holding state.
   - Power-off manual movement removes software hold torque and prioritizes the
     electromagnetic brake, reducer backdrive, coupling, mechanism geometry,
     and load-sharing chain.
2. Reproduce and measure both states. A static holding weakness does not prove
   that emergency-stop sequencing is correct, and a good dynamic stop does not
   prove adequate power-off holding margin.

## Torque And Margin Model

1. Do not substitute motor watts or rated running torque for brake holding
   torque. Obtain the exact brake model's holding-torque specification,
   tolerance, voltage/current, engagement time, air-gap limits, and installed
   measurements.
2. For a first-order check:
   - required output torque comes from actual vertical load and mechanism
     geometry, including pitch/drum radius and unequal side sharing;
   - available output holding torque is approximately brake holding torque
     multiplied by reducer ratio and reverse/holding efficiency;
   - include brake tolerance, mechanism loss, dynamic allowance, wear, and the
     required safety factor.
3. Do not invent unknown geometry or assume forward reducer efficiency equals
   reverse/backdrive efficiency. Validate the calculation with a calibrated
   static hold test.

## Fault Tree

1. **Brake specification or margin**
   - Wrong brake model, insufficient holding torque, production tolerance, or
     an upgrade that raises motor power without raising brake torque.
2. **Brake hardware condition**
   - Air gap, spring force, friction wear/contamination, installation,
     release clearance, temperature, or side-to-side unit variation.
3. **Brake electrical application**
   - Low/wrong coil voltage, voltage not removed cleanly, contactor/relay or
     wiring issue, residual current, polarity, or delayed engagement.
4. **Reducer and output mechanism**
   - Backdrivability, reverse efficiency, backlash, coupling/key/shaft,
     pitch radius, guide alignment, or load geometry.
5. **Dual-side load sharing**
   - Physical-side/motor mapping error, unequal preload, platform skew, or one
     brake/reducer carrying more load.
6. **Emergency-stop sequence**
   - Servo torque disappears before brake engagement, stop ramp is inadequate,
     or brake control differs from the power-off state.
7. **Test-record inconsistency**
   - Load, side, height, direction, force, dwell, and pass threshold differ
     between prose, table, video, or retest.

## Ordered Checks

1. Record exact device, motor number to physical-side mapping, motor/brake and
   reducer part numbers, load, height, direction, temperature, power state,
   emergency-stop state, and prior changes.
2. Measure both sides independently under the same load using calibrated
   displacement-over-time and applied force or torque. Keep a fixed reference
   and scale in video.
3. Measure brake coil voltage and current at the brake. Align drive enable/STO,
   emergency-stop input, zero-speed or actual velocity, brake command,
   contactor state, and mechanical engagement.
4. Inspect brake air gap, friction surfaces, spring/release mechanism,
   installation, wear, contamination, and temperature against the exact
   vendor limits.
5. Calculate required and available holding torque with reducer ratio,
   reverse efficiency, geometry, side sharing, tolerance, and safety factor.
6. Swap one variable at a time: left/right brake or motor, reducer, coil supply,
   or load path. Preserve the same test condition and before/after data.
7. If a higher-wattage motor still slips, compare its brake part number and
   holding specification before changing control tuning or increasing power
   again.

## Specification Interpretation

- A motor drawing may list rated torque, peak torque, and holding-brake torque
  as different values. Preserve the label; do not copy a `3.2Nm` rated-torque
  value into the brake field.
- `mantis-test-pt-0120` provides this concrete contrast:
  - Weichuang `V7E-L08G-1R030-R2Y`: 1000W/48V, rated torque `3.18N.m`, brake
    voltage `24V`, brake current `0.354A`, and brake torque `3.8N.m`.
  - Hangzhou Weiguang `WB80ST`: 1000W/DC48V, rated torque `3.2N.m`, brake
    holding torque `3.2Nm`, `24Vdc +/-10%`, disengagement `40ms`, engagement
    `60ms`, and `1.7 degrees` backlash.
  - FlowServo `FCMT48P80B1000W_VH`: 1000W/48V, rated torque `3.2Nm`, built-in
    brake and `BRKP/BRKN` interface, but the reviewed three-page document does
    not state brake holding torque.
- A source placing multiple PDFs beside a vendor claim does not prove their
  model/BOM relationship. Verify the installed label and authoritative BOM.

## Evidence Boundaries From mantis-test-pt-0120

- The source says both sides descend after emergency stop and motor 2 is more
  obvious, but its table records only Mantis 2.6 left-side slip at `35kg` and
  no slip at lower loads. Do not derive a threshold until this conflict is
  reconciled.
- The video supports manual-pressure movement relative to the fixed frame, but
  camera motion and missing force/scale prevent a displacement or holding-force
  measurement.
- The source's `96%` rated-load statement has no local calculation.
- The current source says `1200W电机抱闸力依然不够`. This excludes
  motor wattage alone as a sufficient correction, but does not identify the
  failed brake, reducer, electrical, or mechanical branch.

## Evidence Needed

- Per-side calibrated force and displacement-over-time at fixed load, height,
  direction, dwell, power state, and emergency-stop state.
- Installed motor, brake, reducer, and wiring part numbers plus authoritative
  BOM mapping.
- Brake coil voltage/current, contactor state, command timing, actual velocity,
  air gap, friction condition, and engagement/release measurements.
- Reducer reverse efficiency, load geometry, side sharing, tolerance, and
  safety-factor calculation.
- Controlled one-variable swaps and same-condition 1000W/1200W retests.

## Logs And Files To Inspect

- Drive/CAN/NXP timeline around emergency stop, STO/enable removal, zero speed,
  brake command, and any motor/brake status.
- Motor/brake and reducer datasheets, installed labels, BOM, wiring diagram,
  contactor/relay specification, and load-margin calculation.
- Fixed-reference video or position trend for both sides during emergency stop
  and power-off hold.
- Search terms: `爬升电机抱闸`, `急停下坠`, `断电手压`, `抱闸力矩`,
  `保持制动力矩`, `抱闸吸合时间`, `减速器反驱`, `1200W抱闸力不足`.

## Likely Causes

- Insufficient specified or delivered brake holding torque after accounting for
  tolerance, reducer reverse efficiency, load geometry, and safety factor.
- Brake air-gap/friction/spring/installation differences or one-side load-share
  imbalance.
- Brake coil supply, contactor, residual voltage, or engagement timing that
  prevents the installed brake from reaching its specified holding state.
- Reducer backdrivability, coupling, geometry, or alignment that raises required
  holding torque.

## Confirmed Examples

- `mantis-test-pt-0120`: manual-pressure video shows relative downward movement;
  Weichuang documentation distinguishes `3.18N.m` rated torque from `3.8N.m`
  brake torque; the FlowServo document's `3.2Nm` is rated torque, while a
  separate WB80ST drawing specifies `3.2Nm` brake torque. Current source
  revision 435 says the 1200W motor's brake force remained insufficient.

## Unresolved Examples

- `mantis-test-pt-0120`: prose/table load results conflict; motor 2 is not mapped
  to physical side; the WB80ST/FlowServo relationship, installed measurements,
  margin calculation, and 1200W model/test details remain unknown.

## Exclusion Checks

- Do not diagnose software/CAN first when power-off manual pressure reproduces
  movement, but keep emergency-stop sequencing open until logs and electrical
  timing are checked.
- Do not call a brake defective from nominal load comparison alone; verify the
  installed unit, coil application, reducer, geometry, and load share.
- Do not map motor number to left/right from prose without wiring/mechanical
  mapping.
- Do not treat an unscaled handheld video as dimensional evidence.
- Do not accept a source load-rate percentage without calculation inputs.
- Do not accept a motor-power upgrade as closure unless its brake specification
  and same-condition retests meet the documented safety factor.

## Closure

- Repeated worst-case loaded emergency stops meet the displacement and
  levelness limits at representative heights and directions.
- Repeated power-off holds meet the time, drift, and externally applied-force
  limits on both sides.
- Installed brake coil voltage/current, engagement timing, air gap, and part
  numbers are documented.
- Required versus available holding torque and safety factor are documented
  with actual reducer/geometry/load-sharing inputs.
- The corrected component or parameter is isolated by a controlled change,
  and no contradictory test record remains unresolved.

## Specialist Routing

- `mantis-handling`: mechanism geometry, side mapping, load sharing, reducer,
  platform levelness, and controlled load tests.
- `hardware`: brake specification, coil supply, contactor/wiring, air gap,
  friction condition, holding-torque calculation, and component swaps.
- `embedded-software`: emergency-stop, STO/enable, zero-speed, and brake-command
  timing when logs or traces are available.
- `vision-media`: fixed-reference displacement evidence and side/action timing.
