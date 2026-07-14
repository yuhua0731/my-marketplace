# Lift Module Dust Cover Drop With Noise After Endurance

source_set: `problem-tracking-unknown-pt-0091`
case_count: 1 lift-module mechanical cover displacement/noise case
status: runtime routing rules for endurance-run lift-module noise with visible stainless dust-cover drop

## Symptoms

- Large-version lift module has run under `8KG` load for about `163` cumulative hours.
- Sound changed from the initial state and became louder.
- Stainless dust cover dropped by about `2-3mm`.
- Available image shows the lower cover edge below a red reference line, with red arrows and green highlight marking the displacement.

## Fault Tree

1. Treat visible cover displacement as the first branch.
   - A dropped cover can reduce clearance to the moving carriage, belt, roller, side guide, or adjacent frame.
   - Look for rub marks, polished edges, metallic dust, and sound that appears at the same travel position.
2. Inspect cover retention and mounting.
   - Check fastener torque, slotted-hole movement, bracket deformation, side-guide alignment, and whether the cover can be restored to nominal height.
   - Mark screw/witness positions before and after another endurance run.
3. Separate endurance/load deformation from assembly looseness.
   - Compare no-load and `8KG` loaded motion.
   - Compare cold startup and warmed-up operation after continuous running.
   - Check whether the cover drops gradually, suddenly, or only under vibration.
4. Keep motor/electrical diagnosis secondary.
   - Without driver alarms, current/torque data, audio, or motor-only isolation, visual mechanical displacement is stronger evidence than an electrical fault.
5. Keep product identity open.
   - Source product line and project are unknown.
   - Do not route to Mini/M111 or M145 unless later evidence names that product or shows those case-specific mechanisms.

## Evidence Needed

- Audio or running video before and after the sound change, ideally with load/no-load comparison.
- Ruler/feeler-gauge measurement of the cover drop at left, middle, and right positions.
- Close-up photos of cover screws, slots, brackets, side guides, lower cover edge, belt/roller path, and possible rub marks.
- Lift-module current/torque/speed, driver alarms, CAN/controller logs, and vibration trend around the noisy state.
- Teardown or A/B test result: reposition/retighten cover, then rerun under `8KG` load and compare noise.
- Product/project confirmation for the large-version lift module.

## Logs And Files To Inspect

- `cases/needs-assets/problem-tracking-unknown/0091-VLRUw4SsUiH4JDkP5iIc8PTAnKf-2026-05-25-大版提升模组异响-不锈钢防尘盖板下移问题.md`
- `assets/problem-tracking-unknown-pt-0091/001-image-d005545db2ef.jpg`
  - JPEG, `1150 x 1318`.
  - Shows annotated stainless dust-cover displacement but not the moving assembly or sound source.
- Search terms: `大版提升模组`, `负载8KG`, `累计运行163小时`, `不锈钢盖板下降`, `防尘盖板`, `下降2～3mm`, `更吵`, `钣金干涉`, `盖板松动`, `rub mark`, `clearance`, `fastener`, `bracket`.

## Likely Causes

- Dust cover slipped downward after vibration/endurance because fasteners or slotted mounts lost retention.
- Bracket or sheet-metal deformation reduced running clearance after load/endurance exposure.
- Cover edge, side guide, belt/roller, or lift carriage contact created the louder changed sound.
- Motor/electrical abnormality remains possible but is not the first branch from current evidence.

## Exclusion Checks

- Do not confirm root cause from the annotated image alone; it proves visual displacement, not the sound source.
- Do not diagnose lift motor, driver, CAN, or encoder first without aligned current, alarm, log, or motor-only isolation evidence.
- Do not merge with `omnisort.m111.lift_belt_motor_noise_red_blink_no_load` unless `M111`, Xinliu motor red blinking, belt removal, or motor-only squeak evidence appears.
- Do not merge with `omnisort.m145.throwing_baffle_drive_shaft_scrape` unless throwing mechanism, baffle, drive shaft/roller, or visible scrape marks are present.
- Do not ignore missing audio/video/logs; keep them as evidence gaps when answering.

## Confirmed Examples

- None. `problem-tracking-unknown-pt-0091` confirms a reusable symptom pattern and first-pass mechanical inspection order, but not final root cause.

## Unresolved Examples

- `problem-tracking-unknown-pt-0091`: large-version lift module ran `163h` under `8KG`; sound became louder/changed and stainless dust cover dropped `2-3mm`. Local image supports the displacement annotation. Missing audio/running video, baseline measurement, close-up inspection, logs/current/torque, teardown, final fix, and retest.

## Specialist Routing

- Start with `vision-media` for image/video confirmation of cover position, rub marks, and clearance.
- Add `robot-motion` or handling/mechanical review for lift-module travel, loaded deflection, guide alignment, and endurance vibration.
- Add `embedded-software` only if driver alarms, current/torque logs, speed commands, or motor-only isolation point away from mechanical interference.
- Add `can-bus` only if CAN/drive communication faults are present in the same time window.
