# Throwing Baffle And Drive-Pulley Clearance Interference

## Symptoms

- An OmniSort lift/throwing-mechanism baffle edge sits against or extremely
  close to an active shaft, pulley/roller end, collar, or belt-drive surface.
- Rotation may produce scraping noise, paint/metal transfer, dark residue,
  debris, heat, belt tracking change, or progressive wear.
- A slotted baffle mount may allow an installation position that consumes the
  intended clearance.

## Fault Tree

1. Confirm the exact contact pair and event.
   - Preserve machine/side, cycle phase, direction, speed, load, and timestamp.
   - Mark candidate fixed and rotating surfaces; inspect transfer, scratches,
     debris, heat, and post-run witness patterns.
   - Measure rest and full-cycle clearance. Pixels can establish a near-zero
     clearance branch but cannot resolve a sub-pixel gap or exact contact.
2. Check slotted baffle installation.
   - Record orientation, bend/skew, slot position, fastener engagement,
     washers/spacers, torque, locating surfaces, and clamp marks.
   - Compare against the controlled assembly range. Verify the selected slot
     position cannot migrate under vibration.
3. Check the rotating-part envelope.
   - Measure shaft/pulley axial position, collar/fastener position, runout,
     bearing-seat alignment, belt tracking, and load-induced deflection.
   - Do not modify the baffle before excluding an out-of-position rotating
     assembly or wrong spacer stack.
4. Check design and tolerance robustness.
   - Review nominal clearance and worst-case stack across baffle bend,
     holes/slots, spacers, shaft, pulley, bearing seat, and frame.
   - Compare same-revision known-good units and affected population.
   - Every permitted assembly position must stay outside the rotating dynamic
     envelope.
5. Validate an upward slot adjustment as containment.
   - Preserve before/after position, torque, engagement, and measured
     clearance.
   - Repeat normal and worst permitted speed/load cycles; inspect contact,
     heat, debris, belt tracking, loosening, and slot migration.
6. Validate a relief-notch redesign as a permanent change.
   - Release drawing/BOM/change records with dimensions and tolerances.
   - Verify strength, guarding/reach, parcel/belt containment, edge finish,
     manufacturing repeatability, and neighboring interfaces.
   - Run prototype/endurance validation and define affected revisions,
     rollout, and recurrence checks.

## Evidence Needed

- Marked fixed/rotating contact pair and calibrated static/dynamic clearance.
- Full-cycle video aligned with speed, load, direction, and mechanism phase.
- Baffle drawing/BOM/revision, bend and slot tolerances, assembly range,
  spacer/washer stack, fastener engagement, torque, and clamp evidence.
- Shaft/pulley axial position, collar location, runout, bearing alignment, belt
  tracking, and load-deflection measurements.
- Witness marks, transfer/debris, temperature, belt/bearing inspection, and
  known-good same-revision comparison.
- Before/after slot adjustment and released notch-design validation under
  repeated normal and worst permitted cycles.

## Logs And Files To Inspect

- Images/video: `抛物机构挡板`, `主动轮轴`, `剐蹭`, `长孔`, `避让缺口`,
  `witness mark`, `dynamic clearance`, `slot position`.
- Mechanical records: baffle, shaft, pulley/roller, bearing seat, frame,
  spacer/washer stack, drawing/BOM/ECR, tolerance analysis, torque sheet.
- Measurements: `axial position`, `runout`, `bearing alignment`, `belt
  tracking`, `temperature`, `clearance`.
- Motion/control logs are secondary and only needed when synchronized speed,
  load, command, or cycle-state evidence changes the interference.

## Likely Causes

- Baffle sits too low or migrates within a slotted adjustment range.
- Nominal design relief or worst-case tolerance margin is insufficient.
- Baffle is bent, skewed, reversed, or assembled with the wrong spacer stack.
- Shaft/pulley/collar is axially displaced, has excessive runout, or is shifted
  by bearing-seat misalignment or belt load.
- Dynamic deflection or vibration consumes a marginal static gap.

Treat these as branches until measurements allocate the lost clearance.

## Exclusion Checks

- Do not equate visual overlap with a calibrated contact measurement or exact
  part identity; pixels may hide a sub-pixel gap.
- Keep a source statement such as `设计时未做合理避让` separate from proof that
  excludes assembly position, runout, bearing alignment, and tolerance stack.
- Do not call upward slot movement a completed fix without torque, engagement,
  full-cycle clearance, and migration/endurance evidence.
- Do not cut a relief notch before checking rotating-part position and before
  validating strength, guarding, containment, edge, and revision control.
- Do not merge this interface with drag-chain/support scraping or lift-belt
  coefficient/parcel-transfer logic.
- Do not assign embedded, CAN, or scheduler root cause without synchronized
  abnormal command/state evidence.
- Audio alone cannot localize a scrape source.

## Confirmed Examples

- None. No reviewed case currently includes calibrated contact measurements
  plus independently verified root cause and durable repair.

## Unresolved Examples

- `m145-pt-0158`: two close-ups and a 5.502-second operating clip show a
  rotating pulley/belt interface with the baffle edge at visually near-zero
  clearance. The source attributes this to missing design relief and proposes
  upward slot adjustment followed by a relief notch. Exact contact identity,
  clearance, slot/shaft/tolerance contribution, implementation, and post-fix
  endurance remain unproven.

## Specialist Routing

- Start with `mechanical-structure` for clearance, slots, fasteners, shaft/
  pulley geometry, bearings, tolerances, and design-change validation.
- Add `vision-media` for original images, full-cycle video, witness marks, and
  before/after evidence.
- Add `robot-motion` only when contact varies with synchronized speed, load,
  position, direction, vibration, or cycle phase.
- Add `embedded-software` only when command/state evidence shows an abnormal
  physical cycle.
