# Ant 3.0 Bumper Bracket Fastener Fracture

status: bounded mechanical-structure diagnosis; current example has unresolved fracture mode and root cause

## Symptoms

- Ant 3.0 bumper-bracket screw or bolt is reported broken, missing, recessed,
  or abnormal.
- An overview photo may show a counterbore without the normal screw head and a
  dark recessed remnant, plus red witness marks on adjacent fasteners.
- Treat the report as a source claim until the failed object and fracture
  surface are preserved and identified.

## Fault Tree

1. Identify the failed object.
   - Screw head or shank fracture, removed/loose fastener, pulled or rotating
     insert/standoff, damaged thread, cracked boss/bracket, or design feature.
   - Record the exact location and preserve the joint before disassembly.
2. Separate fracture mechanisms.
   - Single impact overload: fresh bumper/contact marks, local deformation, and
     a matching event history.
   - Fatigue/vibration: progressive macro features, repeated load history,
     clamp loss, fretting, or repeat failure at the same location.
   - Installation torsion or preload error: fracture location near the head or
     first engaged thread, excessive/low torque, cross-threading, bottoming,
     inadequate engagement, wrong stack, or tightening-sequence error.
   - Material/environment: wrong property class, coating/heat-treatment issue,
     corrosion, or hydrogen embrittlement; require part/lot and fracture or
     laboratory evidence.
3. Inspect the joint and load path.
   - Check screw specification, washer/spacer stack, threadlocker, engagement,
     counterbore, insert, bracket flatness, alignment, clearance, adjacent
     fasteners, contact marks, prying, shear, and over-constraint.
   - Red witness paint proves only a visible mark unless an as-built or
     before/after reference demonstrates movement. It does not prove torque.
4. Correlate operational context.
   - Review collision, bumper trigger, emergency stop, transport/drop,
     vibration, load, and task history around the earliest confirmed failure.
   - Logs can prioritize a load branch but cannot determine fracture mode.
5. Evaluate fleet risk and closure.
   - Inspect the same location across the same BOM, supplier, assembly lot, and
     serial range; repeated same-location failure raises design/process risk.
   - A replacement screw is not closure. Verify the corrected joint under the
     original impact/vibration/load path and reinspect movement, cracks,
     loosening, alignment, and torque evidence.

## Evidence Needed

- In-situ location map and scaled macro photos of the failed joint, then both
  fracture halves or recessed remnant without cleaning or grinding.
- Exact screw/bolt part number, dimensions, property class, coating, thread
  engagement, washer/spacer stack, threadlocker, and bracket/insert drawing.
- Approved torque and tightening sequence, calibrated-tool record, assembly
  traceability, and genuine before/after witness-mark comparison.
- Collision/bumper/transport/drop/vibration/task history and physical contact
  or deformation evidence in the same window.
- Same-position known-good and same-lot inspection results.
- Repair details and repeated controlled load/impact/vibration/motion retest
  with measurable acceptance criteria.

## Logs And Files To Inspect

- Original-resolution in-situ and removed-part images with scale, location, and
  preserved fracture surfaces.
- Fastener/insert/bracket drawings, BOM and lot records, work instructions,
  torque standards, tool calibration, and assembly traceability.
- Bumper, collision, emergency-stop, transport/drop, vibration, load, and task
  records around the earliest confirmed physical failure.
- Known-good and same-lot inspection records plus controlled repair/retest data.

## Likely Causes

- Single impact overload, fatigue or vibration after clamp loss, installation
  torsion/preload error, inadequate engagement or bottoming, alignment and load
  path error, material/environment defect, or insufficient design margin.
- These are branches to discriminate, not confirmed causes for the current
  unresolved example.

## Diagnostic Rules

- Preserve and identify the failed object before naming overload, fatigue,
  torque, material, or design as root cause.
- A dark recessed object in one oblique overview does not by itself distinguish
  broken shank, removed fastener, insert, plug, or design feature.
- Use fracture surface, remnant location, joint geometry, process records, and
  event/load history together; no single one of these proves the mechanism.
- If adjacent joints are loose or verified witness marks moved, prioritize
  clamp loss, preload/process, alignment, and vibration while retaining impact
  and downstream-damage alternatives.
- If impact marks and a time-aligned event exist, prioritize overload but still
  inspect whether preload, geometry, or material reduced margin.
- If the same location repeats across units, contain the affected population
  and investigate shared design, BOM, supplier, and assembly process.
- Close only after cause-directed correction and a controlled same-load retest;
  replacement alone is a restoration action, not root-cause proof.

## Exclusion Checks

- Do not route primarily to CAN, ALLCAN, boost, camera, power, or firmware
  without aligned electrical/software symptoms.
- Do not infer collision or fatigue from a single overview photo.
- Do not infer applied torque or fastener movement from red paint alone.
- Do not classify fracture mode from a blurred or unscaled recessed surface.
- Do not turn manufacture date, document date, or photo EXIF time into failure
  time without a source statement or aligned event record.
- Do not clear fleet risk from one repaired unit without same-position sampling.

## Confirmed Examples

- None. The current reviewed evidence does not confirm the failed object,
  fracture mode, root cause, corrective attribution, or fleet extent.

## Unresolved Examples

- An Ant 3.0 bumper-bracket record reports a fixed-screw fracture. Identity and
  bracket overview images localize one abnormal recessed fastening point, but
  absent remnants, fracture close-ups, joint/process specifications, aligned
  event history, comparison units, and retest keep every causal branch open.

## Specialist Routing

- `mechanical-structure`: joint identity, fracture mode, preload/process,
  alignment/load path, material/design, containment, and structural retest.
- `vision-media`: original-resolution joint/fracture images, scale, deformation,
  contact path, and before/after witness marks.
- `robot-motion`: collision, bumper-contact, travel, and task context when those
  records exist.
- `embedded-software`: event timing only when bumper, emergency-stop, reset, or
  motion logs align with the physical event.
