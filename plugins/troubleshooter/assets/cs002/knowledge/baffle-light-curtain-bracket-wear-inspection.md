# Baffle Light-Curtain Bracket Wear Inspection

source_set: `cs002-pt-0063`
case_count: 1 CS002 baffle/light-curtain bracket endurance inspection
status: runtime rules for distinguishing visual baseline, contact evidence,
clearance loss, safety impact, and durable closure

## Symptoms

- A CS002 / OmniFlow baffle robot is reported to have light-curtain aluminum
  bracket wear or baffle fixed-bracket impact marks after extended operation.
- Still images show scuffing, polishing, transfer/debris, or colored edge lines
  around the silver light-curtain profile and black slotted/fixed bracket.
- The distribution can differ by robot and side.

## Evidence Boundary

- A source table can classify a side as `严重磨损` or `无异常`; that is a
  field claim, not a quantified wear measurement or root cause.
- Generated image alt text is not visual evidence. Reconcile robot ID, table
  side, original pixels, and captions.
- A regular orange/red inner-edge line also appears on the source-labeled
  no-abnormal `I39B71S` comparator. Color alone therefore cannot prove wear,
  impact, exposed substrate, or material transfer.
- A still can locate scuffing or polishing but cannot establish dynamic
  clearance, contact phase, force, progression, or severity without scale and
  comparison.
- `1600` accumulated hours is exposure duration. It does not prove normal
  aging, design life, acceptable wear, or a causal mechanism.

## First Response

1. Preserve original-resolution as-found images, debris, complementary marks,
   bracket datum, fastener witness positions, robot ID, side, and operating
   history before cleaning or adjustment.
2. Build a same-view comparison matrix across left/right, reported/unreported
   sides, and a known-good or source-labeled normal unit.
3. Classify each mark as regular design baseline/coating/liner,
   contamination, fresh transfer/debris, progressive surface wear, or
   structural damage.
4. Stop repeated motion if a safety sensor, cable, sharp edge, or structural
   part may be damaged; follow the approved isolation procedure.

## Fault Tree

1. **Visual baseline versus abnormal wear**
   - Do not use color alone.
   - Prioritize irregular or asymmetric polishing, directional scratches,
     localized debris, fresh transfer, complementary witness marks, depth, and
     progression relative to the comparator.
2. **Wrong contact pair**
   - Check the silver light-curtain profile, black slotted/fixed bracket,
     moving baffle, adjacent frame, fasteners, guides, and cable surfaces.
   - Require complementary marks and motion-phase alignment before naming the
     pair.
3. **Insufficient dynamic clearance**
   - Measure minimum separation through the complete motion path at normal and
     worst permitted load, speed, acceleration, runout, deflection, thermal
     state, and vibration.
4. **Why clearance changed**
   - Separate initial datum/orientation/tolerance error, fastener retention
     loss, impact/deformation, baffle runout, bracket deflection, and structural
     vibration.
   - Repeated side or fleet distribution prioritizes these checks but does not
     prove a common cause.
5. **Light-curtain functional impact**
   - After any bracket movement, separately verify optical alignment,
     protected-field coverage, obstruction response, electrical input state,
     and reset behavior.
6. **Durable closure**
   - Meet the approved measured clearance criterion over the worst-case dynamic
     envelope.
   - Run documented repeated cycles and require retained geometry plus no new
     transfer, debris, polishing, heat, noise, or alignment drift.

## Likely Causes

- Initial mounting datum, orientation, slot, spacer, or tolerance stack leaves
  insufficient dynamic clearance.
- Fastener retention loss, impact, or bracket deformation shifts an initially
  acceptable interface.
- Baffle runout, structural deflection, vibration, load, or thermal state
  closes the gap during only part of the motion.
- A nearby guide, frame, fastener, cable, or contaminant creates the marks
  while appearing to implicate the named bracket pair.

## Diagnostic Rules

- Use source-labeled normal and unreported sides as comparators, but verify that
  camera angle, part revision, cleaning state, lighting, and service history are
  comparable.
- Treat `严重磨损` and `被撞击痕迹` as source claims until scale,
  progression, complementary marks, or geometry supports severity and
  mechanism.
- Preserve as-found evidence before cleaning, deburring, tightening, or
  repositioning.
- Measure dynamic clearance; visual separation at one stop is weak evidence.
- Do not promote a field value such as `>1mm` to a universal specification
  without the approved drawing, tolerance analysis, and light-curtain
  requirement.
- A successful static adjustment localizes functional involvement but does not
  prove why clearance was lost or that the correction is durable.
- Moving a safety-sensor bracket always requires independent mechanical and
  safety-function acceptance.

## Evidence Needed

- Original-resolution same-view photos with robot ID, side, scale, part
  revision, and before/progression state.
- Full-cycle fixed-view video synchronized to direction, position, load, speed,
  and the suspected contact window.
- Complementary marks and debris/material comparison for both candidate
  surfaces.
- Minimum gap versus position, baffle runout, bracket deflection, alignment,
  thermal/vibration state, and comparison-unit measurements.
- Drawing/revision, sensor installation requirement, tolerance analysis,
  mounting datum/orientation, slot/spacer stack, fastener specification, torque,
  retention, and impact/deformation record.
- Before/after geometry, repeated-cycle count, no-new-wear inspection,
  recurrence duration, and light-curtain alignment/coverage/input/reset result.

## Logs And Files To Inspect

- Original-resolution left/right images with robot ID, side, scale, revision,
  and known-good comparator.
- Full-cycle fixed-view motion video plus position, direction, load, speed, and
  suspected contact-window timing.
- Gap-versus-position, runout, deflection, alignment, temperature, vibration,
  fastener torque/retention, and comparison-unit measurements.
- Drawings, BOM/revision, tolerance analysis, installation work instruction,
  sensor requirement, repair record, cycle report, and recurrence record.
- Light-curtain alignment, protected-field, obstruction, electrical input, and
  reset results after any mechanical adjustment.

## Exclusion Checks

- Do not diagnose light-curtain electronics from wear marks without abnormal
  power, wiring, optical alignment, input, or state evidence.
- Do not route to throwing-mechanism fracture without a crack, separation,
  pull-through, or structural joint failure.
- Do not call the orange/red line wear solely from color.
- Do not call extended runtime normal aging or root cause.
- Do not identify the baffle fixed bracket as the contact surface from source
  wording or an occluded still alone.
- Do not close after inspection or repositioning without measurement,
  retention, repeated cycles, safety-function verification, and recurrence
  evidence.

## Confirmed Examples

- `cs002-pt-0063`: current revision and all eight original images confirm a
  multi-robot, left/right inspection set around the light-curtain/bracket
  interface. Irregular scuffing or transfer is visible on reported sides, while
  the regular orange/red inner-edge line also appears on `I39B71S`, labeled
  `无异常`. The source reports `1600` hours and severity by side but contains no
  causal analysis or solution.

## Unresolved Examples

- `cs002-pt-0063`: the exact contact pair, edge material, wear depth,
  progression, dynamic gap, datum/tolerance, retention, deformation, root
  cause, repair, safety impact, cycle result, and recurrence remain unknown.

## Search Terms

`CS002挡板机器人`, `光幕铝型支架`, `光幕固定支架`, `挡板固定支架`,
`严重磨损`, `被撞击痕迹`, `橙红色边线`, `无异常对照`, `不对称抛光`,
`擦痕转移`, `磨屑`, `动态间隙`, `I39B62S`, `I39B71S`, `I39B67S`,
`I39B45S`, `light curtain bracket`, `baffle bracket`, `witness mark`,
`dynamic clearance`, `comparison unit`.

## Specialist Routing

- Start with `mechanical-structure` for contact-pair localization, mounting
  geometry, retention, dynamic envelope, tolerance, and endurance acceptance.
- Use `vision-media` for original-image observations, side/unit comparison,
  evidence boundaries, and synchronized contact-window review.
- Add `hardware` only for abnormal light-curtain power, wiring, optical
  alignment, or electrical input evidence.
- Add `embedded-software` only for abnormal safety-input interpretation, state
  handling, or reset behavior after the mechanical interface is proven safe.
