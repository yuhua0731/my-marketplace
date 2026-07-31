# Lift Module Cover-Shift Claim And Noise After Endurance

source_set: `problem-tracking-unknown-pt-0091`
case_count: 1 unresolved lift-module endurance/noise and annotated-cover case
status: evidence-gated runtime guidance; load/runtime/noise/drop are source claims, and the static annotated image proves only the marked physical region

## Symptoms

- Source reports a large-version lift module operated under `8KG` load for `163h`.
- Source reports louder/different sound and a stainless cover moving downward by `2-3mm`.
- Current source has no analysis or solution.
- The source-visible image shows a stainless-colored central surface, flanking structures, a red horizontal annotation and two arrows, with green illumination below.
- The unscaled image has no before datum and the annotation obscures the critical edge; it cannot independently measure displacement or prove contact/noise causation.
- Product line and project remain unknown.

## Fault Tree

1. Preserve the reported pair without assuming causation.
   - Cover shift and sound change are co-reported after endurance.
   - They may share one mechanical cause, or be independent/secondary symptoms.
2. Inspect retention first.
   - Loose or under-torqued fastener, slotted-mount slip, insufficient clamp, missing retention, or adjacent-joint movement.
   - Preserve fasteners, slots, witness marks, debris, and as-found geometry before adjustment.
3. Measure structural geometry.
   - Bracket/sheet deformation, tolerance stack, thermal growth, or load-induced deflection may change position or dynamic clearance.
   - Compare fixed-datum left/middle/right values across unloaded/`8KG`, cold/warm, and static/moving states.
4. Test cover contact.
   - Inspect carriage, belt, roller, guide, frame, cable, and cover edges through the complete travel envelope.
   - Require repeatable position-aligned contact, polishing, debris, vibration, or sound evidence.
5. Keep an independent-noise branch open.
   - Bearing, roller, belt tracking/tension, guide, carriage, or another moving interface can create the changed sound without cover contact.
6. Open drive/control branches only from aligned evidence.
   - Motor, drive, encoder, command, or CAN branches require synchronized current, torque, speed, alarm, state, or trace evidence.

## Diagnostic Rules

- Do not retighten or reposition before preserving the as-found cover, joints, slots, witness marks, mating surfaces, debris, and suspected contact points.
- Never derive `2-3mm` from an annotated unscaled photo. Measure from a fixed machine datum with a ruler/feeler gauge at left, middle, and right.
- Map minimum clearance and skew through complete controlled travel under unloaded and `8KG`, cold and warm, static and moving conditions.
- Record full-travel audio/video with position, direction, speed, load, temperature, cycle count, current/torque, and vibration; correlate peaks to mechanism position.
- Isolate cover retention/clearance from bearing, roller, belt, guide, carriage, motor, drive, and communication branches.
- After preserving evidence, restore approved alignment/retention and torque, then repeat identical conditions. A sound change supports functional involvement but does not identify the failure mechanism.
- Compare only known-good units with the same BOM/revision, assembly lot, nominal dimensions, fastener stack, and endurance history.
- If a cover is loose, can fall, or can enter the moving envelope, stop loaded endurance operation and use the approved isolation/repair procedure before controlled retest.

## Evidence Needed

- Full-travel audio/video before and after the sound change, with position, direction, speed, load, temperature, and repeatability.
- Fixed-datum left/middle/right cover position and minimum-clearance measurements under unloaded/`8KG`, cold/warm, static/moving states.
- As-found close-ups of fasteners, slots, brackets, witness marks, lower edge, guides, belt/roller/carriage path, polishing, debris, and deformation.
- Assembly drawing, nominal datum/tolerance, BOM/revision, torque standard, calibrated tool record, maintenance history, and same-revision known-good comparison.
- Synchronized current, torque, speed, vibration, driver alarm, controller, encoder, and CAN evidence if a drive/control branch is suspected.
- Teardown result, corrective action, controlled A/B, loaded endurance rerun, and measurable post-repair acceptance evidence.
- Product line and project identity.

## Logs And Files To Inspect

- Lift position, direction, speed command/feedback, load, cycle count, temperature, current, torque, vibration, driver alarms, controller state, encoder state, and CAN trace in one clock domain.
- Audio/video event windows aligned to travel position and suspected contact.
- Assembly/maintenance records, torque and tool records, drawing/BOM/revision, and before/after measurement table.
- Search terms: `大版提升模组`, `负载8KG`, `累计运行163小时`, `不锈钢防尘盖板下移`, `下降2～3mm`, `盖板松动`, `动态间隙`, `钣金干涉`, `擦痕`, `轴承`, `滚轮`, `皮带跑偏`, `振动`, `as-found`, `fixed datum`, `feeler gauge`.

## Likely Causes To Test

- Cover retention loss or slotted-mount slip after vibration/endurance.
- Bracket/sheet deformation, tolerance stack, thermal growth, or load deflection.
- Cover/mount contact with a moving lift interface.
- Independent bearing, roller, belt, guide, or carriage noise.
- Drive/control abnormality only if synchronized telemetry supports it.

These are test branches, not confirmed causes.

## Exclusion Checks

- A red line, arrows, alt text, or unscaled oblique photo is not an independent displacement measurement.
- Co-occurrence does not prove the cover caused the noise.
- Improvement after retightening/repositioning does not distinguish vibration loosening, torque-process failure, deformation, or design weakness.
- Do not diagnose motor, driver, encoder, CAN, or software first without synchronized evidence.
- Do not merge with M111 lift-belt motor/no-load red-blink, M145 throwing-baffle scrape, Mantis gear/rack wear, or lift auxiliary-wheel derail/guide-rail break branches without their discriminating anchors.
- Do not assign an official product line from `大版`.

## Confirmed Examples

- None. The current image confirms only an annotated inspection region and visible scene geometry, not a measured cover shift or sound source.

## Unresolved Examples

- `problem-tracking-unknown-pt-0091`: source reports `8KG/163h`, changed/louder sound, and `2-3mm` stainless-cover drop. One fully reviewed annotated JPEG lacks scale, baseline, joint/contact detail, and motion/audio. No diagnosis, fix, or retest exists.

## Specialist Routing

- Start with `mechanical-structure` for as-found retention, joint/load path, geometry, dynamic clearance, endurance, and controlled repair/retest.
- Add `vision-media` for annotation boundaries, calibrated before/after imaging, and position-synchronized audio/video.
- Add `robot-motion` only for measured lift travel/load/speed/position coupling.
- Add `embedded-software` or `can-bus` only when synchronized drive/controller evidence makes those branches relevant.
