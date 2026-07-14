# Baffle Light-Curtain Bracket Wear Inspection

source_set: `cs002-pt-0063`
case_count: 1 CS002 long-runtime baffle/light-curtain bracket wear inspection case
status: runtime routing rules for CS002 baffle robot light-curtain aluminum bracket wear and baffle fixed-bracket impact marks after long operation

## Symptoms

- CS002 / OmniFlow baffle robots have accumulated about `1600` operating hours.
- Light-curtain aluminum brackets show severe wear marks on one or both sides.
- Baffle fixed bracket may show impact marks.
- Multiple robot IDs are involved, including `I39B62S`, `I39B67S`, and `I39B45S`; `I39B71S` is comparison/uncertain because source note says no abnormality despite visible image descriptions.

## Fault Tree

1. Confirm wear location.
   - Distinguish light-curtain aluminum bracket, baffle fixed bracket, throwing mechanism fixed holes, and unrelated shell scratches.
   - In `cs002-pt-0063`, source table names light-curtain aluminum bracket wear and baffle fixed-bracket impact marks.
2. Compare side and robot distribution.
   - `I39B62S`: left/right light-curtain bracket wear plus baffle fixed bracket impact marks.
   - `I39B67S`: right light-curtain bracket severe wear.
   - `I39B45S`: left light-curtain bracket severe wear.
   - Side-specific repetition points to clearance/tolerance or travel-path contact.
3. Inspect contact path.
   - Check baffle travel, bracket location, light-curtain mounting, fasteners, deformation, powder, rub direction, and witness marks.
   - Measure static and dynamic clearance across the full motion path.
4. Relate to fatigue-fracture branch.
   - If wear progresses to fastener looseness or bracket/fold cracking, use `throwing-mechanism-fastener-fatigue-fracture`.
   - If this remains wear without fracture, treat it as maintenance/inspection and clearance correction.
5. Verify correction.
   - Adjust bracket or add clearance/protection, recheck light-curtain alignment/safety function, then run repeated cycles and inspect for fresh wear.

## Evidence Needed

- Original close-up images for every robot/side, not only alt text.
- Clearance measurements between light-curtain bracket, baffle fixed bracket, moving baffle, and nearby robot body.
- Full-cycle video showing baffle motion and possible contact path.
- Bracket drawing/installation standard, torque record, fastener condition, and any bracket deformation measurement.
- Post-adjustment cycle test with no new wear or powder.

## Logs And Files To Inspect

- Case body: `cases/needs-assets/cs002/0063-X76VwNdx4igsikkGJF4crVw2n0f-2026-04-29-CS002挡板机器人挡板支架及光幕固定支架磨损情况.md`.
- Missing original image assets listed in the case body asset requests:
  - `img_v3_02117_1bf9049b-1f4e-4dff-97b5-a8740f18b87g.jpg`
  - `img_v3_02117_75c3c4b5-918e-4e91-986b-3a2885a107fg.jpg`
  - `img_v3_02117_7f5ce271-17c9-4665-b7ef-556968dc441g.jpg`
  - `img_v3_02117_80138f22-795f-4d6e-b495-66d4ca30771g.jpg`
  - `img_v3_02117_a18ec4fb-cbff-45fb-af40-dc0357e3e61g.jpg`
  - `img_v3_02117_ab39ef7f-477b-416a-8310-cc2739fea1dg.jpg`
  - `img_v3_02117_ad93d9b1-b538-4cfc-b598-e537aafe2beg.jpg`
  - `img_v3_02117_c56e4f6b-383f-40da-990e-cdeee4c2e7cg.jpg`
- Search terms: `CS002挡板机器人`, `设备累计运行1600小时`, `光幕铝型支架`, `挡板固定支架`, `严重磨损`, `被撞击痕迹`, `I39B62S`, `I39B67S`, `I39B45S`.

## Likely Causes

- Insufficient clearance between light-curtain bracket / baffle bracket and moving baffle or adjacent body structure.
- Bracket or fastener looseness/deformation after long operation.
- Vibration or repeated small contact from baffle motion or robot travel path.
- Installation tolerance stack-up causing side-specific contact.

## Exclusion Checks

- Do not diagnose light-curtain electronics unless signal or alignment faults are present.
- Do not treat wear as normal aging without original photos and clearance measurements.
- Do not route directly to throwing-mechanism fracture unless source/photos show fixed-hole fracture, folded sheet-metal cracks, or loosened fasteners causing structural failure.
- Do not close the issue from visual replacement alone; revalidate dynamic clearance and light-curtain safety function after bracket adjustment.

## Confirmed Examples

- `cs002-pt-0063`: source table records CS002 baffle robot long-run bracket wear after about 1600 hours. `I39B62S` has left/right light-curtain aluminum bracket wear and baffle fixed bracket impact marks; `I39B67S` has right light-curtain bracket severe wear; `I39B45S` has left light-curtain bracket severe wear. Original images are not local, so the training evidence is limited to visible source text and image alt descriptions.

## Unresolved Examples

- `cs002-pt-0063`: original images, clearance measurements, full-cycle video, bracket drawing, repair action, and retest evidence are missing locally. `I39B71S` should remain uncertain because image alt text mentions wear but the source table note says no abnormality.

## Specialist Routing

- Start with `vision-media` for photo inspection of wear marks, impact marks, powder, rub direction, and side distribution.
- Add `mantis-handling` / mechanical handling review for baffle bracket, light-curtain bracket, clearance, fasteners, and bracket adjustment.
- Add `embedded-software` only after mechanical clearance is corrected and a light-curtain signal/alignment issue remains.
