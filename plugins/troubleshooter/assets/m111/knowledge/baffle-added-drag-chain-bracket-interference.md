# Baffle Added Drag Chain Bracket Interference

## Symptoms

- M111 or Mini drag-chain robot receives an added baffle, guard, cover, or retrofit mechanism.
- After the modification, the drag-chain mounting hole or bracket fastener access is blocked.
- The drag chain cannot be installed or fixed normally.
- The original bracket geometry does not match the added baffle mechanism.
- The conflict may be direct part overlap, blocked fastener/tool access, assembly-order incompatibility, or cable-route/serviceability loss.

## Fault Tree

1. Establish a change-linked mechanical interface failure.
   - In `m111-pt-0058`, installability fails after adding the baffle: the drag-chain mounting/fastener area is directly beneath the new plate.
   - Start with the changed physical interface, not software, CAN, scheduler, or actuator-state branches.
2. Classify the conflict precisely.
   - Separate direct part collision, covered hole, blocked fastener head, missing tool path, impossible assembly sequence, cable pinch, and lost maintenance access.
   - The recovered initial image and full video show severe access restriction around the old black bracket; they do not provide calibrated dimensions.
3. Reconstruct the retrofit delta from controlled geometry.
   - Compare old/new baffle and bracket revisions, mounting datums, hole coordinates, tolerance stack, fastener/tool envelope, cable path, and moving envelope.
   - Do not infer dimensions, material grade, or universal compatibility from photographs.
4. Verify that the redesign controls the failed interface.
   - The source-labeled comparison image shows a larger unpainted formed-metal bracket with a different cutout/hole pattern versus the compact original black bracket.
   - Require drawing/part identity and show how the new offset, cutout, or mounting pattern restores access and load path.
5. Validate static assembly.
   - Confirm all fasteners can be inserted, tooled, torqued, inspected, and later serviced; verify chain attachment, cable routing, strain relief, bend radius, and no pinch.
   - The final image proves the new bracket and drag chain are installed, but not torque, dimensional clearance, or motion durability.
6. Validate dynamic and variant coverage.
   - Run the complete robot/baffle travel envelope under representative cable/load conditions; inspect minimum clearance, fold point, scraping/witness marks, fastener loosening, and repeated cycles.
   - Repeat for every robot side, baffle revision, drag-chain route, and production variant covered by the change.
7. Close the change-control loop.
   - Record bracket part/revision, CAD/BOM/ECO, affected serial range, installation instructions, acceptance measurements, and before/after evidence.
   - Source follow-up says replacement solved this instance; static media does not prove fleet-wide or endurance closure.

## Evidence Needed

- Before image/video showing the blocked mounting hole and the interfering baffle component.
- After image/video showing the new bracket installed and the drag chain fixed.
- CAD or drawing overlay for old bracket, new bracket, baffle component, mounting hole, cable route, and fastener access.
- Bracket part number, revision, and BOM/change notice.
- Measured static clearance, fastener/tool path, tightening torque, and service-removal access.
- Full robot/baffle travel video and minimum dynamic-clearance measurement after replacement.
- Cable bend-radius and pinch/scrape inspection after repeated movement.
- Variant/side applicability matrix and repeated-cycle acceptance record.

## Logs And Files To Inspect

- Case body: `cases/accepted/m111/0058-KIwZwvGuciEp3NkJ5XOcPgFonIh-2026-03-30-M111机器人加装挡板后干涉问题.md`.
- Local image: `assets/m111-pt-0058/001-image-125a4ca25d1d.png`.
- Local image: `assets/m111-pt-0058/002-image-5310d42b0f2d.jpg`.
- Local video: `assets/m111-pt-0058/003-source-J2Leb1NC4ovqXZx2u5FcQXQln5f.mp4`.
- Recovered initial image: `assets/m111-pt-0058/004-image-d0682d2b07cb.png`.
- Search terms: `拖链固定孔位`, `挡板部件遮挡`, `无法正常安装固定`, `原拖链支架`, `新拖链支架`, `支架不匹配`, `干涉`, `加装挡板`.

## Likely Causes

- Retrofit geometry blocks the original bracket's mounting feature, fastener, tool path, or installation sequence.
- The original bracket lacks the offset/cutout/hole pattern needed after the baffle changes the local envelope.
- Cable/drag-chain routing and service access require a revised support interface after the retrofit.

## Exclusion Checks

- Do not diagnose CAN, firmware, scheduler, or workstation logic from a blocked mounting hole.
- Do not classify this as baffle actuator behavior unless logs or motion evidence show actuator state failure after mechanical installation succeeds.
- Do not equate a source `已解决` statement or static installed image with torque, full-travel, endurance, or fleet-wide validation.
- Do not infer exact material, dimensions, tolerance, or load capacity from photographs.
- Do not generalize the new bracket to all M111 variants without checking baffle revision, robot side, hole pattern, and drag-chain route.

## Confirmed Examples

- `m111-pt-0058`: current-source image/video show the old bracket's mounting/fastener area directly under the added plate with restricted access. The comparison image shows materially different old/new geometry, and the final image shows static installation. Source says the redesigned replacement solved this instance.

## Unresolved Examples

- `m111-pt-0058`: the initial image is now recovered, but CAD/dimensions, part/BOM/ECO identity, torque/tool clearance, full-motion clearance, endurance, and variant coverage remain absent.

## Specialist Routing

- Start with `mechanical-structure` for mounting-interface geometry, tolerance stack, fastener/tool access, load path, BOM, and change control.
- Add `vision-media` for the physical interference, old/new geometry, cable route, and static post-fix state.
- Add `robot-motion` for full-travel clearance, scrape/pinch risk, moving envelope, and repeated-cycle validation.
- Add `embedded-software` only if mechanical clearance is good but actuator/sensor state still fails during movement.
