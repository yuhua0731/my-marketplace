# Baffle And Light-Curtain Bracket Clearance Wear

status: runtime diagnostic rules for wear debris at a lifting baffle and adjacent light-curtain bracket

## Symptoms

- A lifting/lowering baffle passes close to a light-curtain or safety-sensor bracket.
- Powder, wear debris, polishing, scratches, or witness marks appear near that moving interface.
- The symptom follows motion, while no electrical sensor, motor, CAN, or software evidence yet explains it.

## Evidence Boundary

- Powder near a moving interface is a wear indicator. It does not by itself identify the debris material, generating surface, exact contact pair, or contact phase.
- An oblique, unscaled video can prioritize a mechanical-clearance branch but cannot establish a millimetre gap.
- A field action such as leaving `>1mm` is case-specific until an approved drawing, tolerance analysis, and light-curtain requirement establish the real acceptance limit.
- Repositioning the bracket is an action, not proof of durable closure. Closure needs post-adjustment mechanical and safety-function evidence.

## First Response

1. Stop repeated operation if rubbing could damage a safety sensor or create a pinch/cut hazard.
2. Before cleaning or adjustment, preserve the debris field, polished/scratched edges, bracket datum, fastener witness positions, motion direction, and as-found gap.
3. Identify the suspected moving and stationary surfaces. Do not infer a named light-curtain model or debris source from location alone.
4. Synchronize visible or audible events with baffle direction, position, load, speed, and the exact motion phase.

## Likely Causes

- Bracket datum, orientation, slot, spacer, or assembly position leaves insufficient dynamic clearance.
- Fastener loosening, impact, bracket deformation, or vibration shifts an initially acceptable interface.
- Baffle runout, wobble, load deflection, tolerance stack, or thermal growth closes the gap during only part of travel.
- A nearby guide, cover, cable, fastener, or contaminant generates the debris while appearing to implicate the light-curtain bracket.
- The mechanical correction changes light-curtain alignment or protected coverage and creates a separate safety-function defect.

## Fault Tree

1. **Wrong contact pair or debris source**
   - Compare debris color/material with each candidate surface.
   - Map complementary witness marks on both sides and check whether marks align in the same motion phase.
   - Check nearby guides, covers, cable paths, fasteners, and contamination before assigning bracket-to-baffle contact.
2. **Insufficient dynamic clearance**
   - Measure minimum separation through the complete lift/lower path, not one static stop.
   - Include normal and worst permitted load, speed, acceleration, baffle wobble, bracket deflection, tolerance stack, thermal state, and vibration.
3. **Mounting or retention error**
   - Check bracket datum, orientation, slots/spacers, fastener torque/retention, deformation, impact marks, and comparison-unit geometry.
   - Separate initial misinstallation from later loosening, displacement, deformation, or design/tolerance insufficiency.
4. **Light-curtain functional impact**
   - After any bracket movement, verify optical alignment, protected-field coverage, obstruction response, electrical input state, and reset behavior under the approved safety procedure.
   - Open hardware or embedded-software branches only when signal, supply, alignment, input, or state evidence is abnormal.
5. **Durable closure**
   - Meet the approved measured clearance criterion over the worst-case dynamic envelope.
   - Run documented repeated cycles and require no new debris, witness marks, heat, noise, deflection, loosening, or alignment drift.
   - Record the light-curtain safety-function result separately from the no-contact mechanical result.

## Diagnostic Rules

- Preserve as-found wear evidence before cleaning, deburring, repositioning, or tightening.
- Treat powder as a branch trigger, not automatic proof of the named contact pair.
- Measure dynamic clearance with a scale, feeler gauge, fixture, or other approved method; visual clearance alone is weak evidence.
- Use the approved drawing and tolerance stack for the acceptance target. Do not promote a single field value such as `1mm` into a universal specification.
- A successful static adjustment does not exclude contact elsewhere in travel or under load and vibration.
- Moving a safety-sensor bracket always requires independent alignment, coverage, input-state, and safety-response validation.
- Close the case only after repeated worst-case motion produces no new wear and the bracket remains retained and aligned.

## Evidence Needed

- Original-resolution as-found photos/video with motion direction and a scale or known reference dimension.
- Complementary wear marks, debris location/material, and the exact suspected contact surfaces.
- Minimum gap measurements by position over full travel, including worst permitted load and speed.
- Bracket drawing/revision, sensor model and installation requirement, tolerance analysis, datum/orientation, slots/spacers, fastener specification, torque, and witness marks.
- Baffle runout/wobble, bracket deflection, vibration, thermal state, and comparison-unit measurements.
- Before/after bracket position and clearance, repeated-cycle count, no-new-debris inspection, and recurrence duration.
- Light-curtain optical alignment, protected coverage, obstruction response, electrical input trace, and approved safety acceptance.

## Logs And Files To Inspect

- Original motion video and full-resolution stills covering the complete lift/lower path, with timestamps, direction, load, speed, and a scale.
- Bracket and baffle drawings, revision/BOM, tolerance analysis, assembly work instruction, sensor model/manual, fastener and torque records.
- Measured gap-versus-position table, runout/deflection data, comparison-unit measurements, and before/after geometry.
- Light-curtain alignment/coverage record, obstruction test, electrical input trace, safety-controller or embedded-state log, and reset result.
- Repeated-cycle test record with cycle count, operating envelope, recurrence duration, and no-new-debris/witness-mark inspection.

## Exclusion Checks

- Do not diagnose light-curtain electronics from powder alone; require signal, alignment, supply, wiring, or input-state evidence.
- Do not diagnose motor, drive, CAN, or state-machine faults without command, current, encoder, alarm, communication, timing, or state evidence.
- Do not claim the exact contact line or gap from an occluded or unscaled view.
- Do not call initial misinstallation the sole cause until looseness, deformation, tolerance, deflection, impact, and vibration are checked.
- Do not treat bracket repositioning or one clean cycle as durable closure.

## Confirmed Examples

- A field packet can directly show pale debris at a baffle/bracket interface and a moving baffle passing very close to the region. That evidence confirms a mechanical-wear triage pattern, while the source separately reports bracket repositioning and a `>1mm` field action.

## Unresolved Examples

- An oblique close-up with occlusion and no scale does not resolve the exact contact line, debris material, true dynamic gap, approved clearance, cause of lost clearance, light-curtain alignment, or post-adjustment durability.

## Search Terms

`挡板升降`, `升降挡板`, `光幕支架`, `安全光幕`, `基恩士光幕`, `磨损`, `磨屑`, `粉末`, `擦痕`, `见证痕`, `动态间隙`, `全行程`, `安装位置`, `支架松动`, `挡板摆动`, `dynamic clearance`, `wear debris`, `witness mark`, `light curtain alignment`, `tolerance stack`.

## Specialist Routing

- Start with `mechanical-structure` for contact-pair localization, dynamic envelope, bracket geometry, retention, tolerance, and endurance acceptance.
- Use `vision-media` to separate direct observations from occluded or unscaled media claims and to synchronize motion with the suspected contact window.
- Add `hardware` only for abnormal light-curtain power, wiring, optical alignment, or input-electrical evidence.
- Add `embedded-software` only for abnormal safety-input interpretation, state handling, or reset behavior after the mechanical interface is proven safe.
