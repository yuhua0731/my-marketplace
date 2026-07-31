# Cable Carrier Sag, Support Contact, And Wear-Pad Retrofit

product_line: OmniSort / 慧仓闪电播
scope: M145 cable-carrier dynamic envelope and support-interface diagnosis

## Symptoms

- A long cable carrier folds or sags downward near a local frame/door section.
- The carrier runs immediately above or on a stainless tray/support and produces scraping or abnormal noise during travel.
- Contact may appear only in one direction, at one fold position, or under acceleration/deceleration.
- A low-friction wear pad is proposed or installed beneath the carrier.

## Fault Tree

1. **Event and location correlation**
   - Confirm robot, coordinate/door, direction, speed/acceleration, load, clock, and exact media run.
2. **Carrier geometry**
   - Check free length, fixed/moving ends, unsupported span, fold-point travel, minimum bend radius, and endpoint reserve.
3. **Cable-pack constraints**
   - Check fill ratio, cable stiffness, torsion, routing, strain relief, separation, and internal damage.
4. **Support and installation geometry**
   - Measure tray/support height, edges, fasteners, rail alignment, deformation, local offset, and tolerance against the real dynamic envelope.
5. **Motion excitation**
   - Compare direction, speed, acceleration/deceleration, stop/start, vibration, load, and neighboring transition sections.
6. **Wear-pad retrofit**
   - Verify exact part/revision/material, coverage, orientation, tapered lead-in, edge finish, flush countersunk fastening, retention, and snag clearance.
7. **Secondary degradation**
   - Inspect carrier/cable abrasion, debris, heat, noise, pad/support wear, snag/jam, and increased drive resistance.

## Evidence Needed

- Dynamic forward/reverse video showing the carrier fold and support interface through the exact contact zone.
- Robot position, direction, speed/acceleration, load and event clock aligned to the video/audio.
- Measured free length, unsupported span, bend radius, cable fill/torsion, endpoint reserve, fold-point travel and static/dynamic clearance.
- Close-up witness marks and post-run carrier, cable, tray, pad, fastener and debris inspection.
- Drawing/BOM/revision/material certificate and installed-part photos proving part, orientation, coverage and fastening.
- Neighboring-section and known-good M145 geometry comparison.
- Before/after and endurance evidence under normal and worst permitted travel dynamics.

## Logs And Files To Inspect

- Mechanical routing and support drawings, carrier specification, cable-fill list, installed dimensions and tolerance records.
- Original-resolution video and audio; align visible contact with sound before identifying the noise source.
- Motion logs only for position/direction/speed/acceleration correlation; they do not replace physical contact evidence.
- Search terms: `拖链`, `电缆拖链`, `折叠下坠`, `不锈钢托板`, `剐蹭`, `异响`, `拖链垫板`, `UHMW-PE`, `cable carrier`, `moving fold point`, `unsupported span`, `bend radius`, `dynamic envelope`, `countersunk`, `lead-in`, `witness mark`.

## Diagnostic Rules

1. Treat this as a dynamic-envelope problem. Static clearance and handheld inspection cannot validate a moving cable carrier.
2. Map free length, mounting ends, unsupported span, fold-point travel, bend radius, cable fill/torsion, strain relief, and endpoint reserve before shortening or rerouting.
3. Compare the affected local section with neighboring sections and a known-good unit to separate carrier geometry from support/rail installation geometry.
4. A low-friction pad is a sacrificial sliding-interface mitigation. Separately prove that carrier sag, bend radius, travel reserve and snag risk are acceptable.
5. Verify an installed pad against exact drawing part/revision/material/dimensions, position, coverage and orientation. The tapered lead-in must face carrier entry and all fasteners/edges must remain flush and snag-free.
6. Synchronize contact video, audio, witness marks, clearance and motion state. An isolated sound or spectrum transient does not identify the interface.
7. Validate both directions and start/stop at normal and worst permitted dynamics, then endurance-check pad shift, fastener loosening, debris, heat, carrier/cable wear, noise and renewed contact.
8. Close only after repeated cause-directed passes and post-test inspection. A drawing, installation photo or quiet single pass is not closure.

## Likely Causes

- Excess free length or unsupported span moves the fold into the support envelope.
- Fixed/moving-end placement or insufficient travel reserve makes the fold location-specific.
- Cable fill, stiffness, torsion or strain relief forces the carrier outward/downward.
- Local tray height, protruding edge/fastener, rail offset, deformation or installation tolerance reduces clearance.
- Direction, acceleration/deceleration, vibration or load excites contact only near one section.
- Wear pad is missing, wrong, shifted, reversed, too short, poorly retained or has a snagging edge/fastener.

## Exclusion Checks

- A handheld clip without carrier travel does not prove the dynamic contact instant.
- Audio without synchronized visible contact does not identify scraping.
- A drawing proves a proposal, not manufacture, installation or successful repair.
- Installing a pad does not prove excess carrier length was the root cause or geometry is acceptable.
- Do not shorten the carrier until bend radius, cable fill, endpoint reserve and both travel limits are verified.
- Do not blame the support alone without local/neighbor and known-good comparison.
- Generated image descriptions do not override visible drawing dimensions.
- Do not assign embedded, CAN or scheduler ownership without synchronized abnormal motion-command/state evidence.

## Confirmed Examples

- A reviewed M145 source reports a long carrier sagging onto a lower stainless support near D door and proposes a black UHMW-PE pad. The drawing names `拖链垫板` part `M145-K01-120A`, shows a tapered lead-in and countersunk mounting pattern, and visibly specifies 550 mm overall length, 490 mm outer hole-center span and 30 mm end offset.

## Unresolved Examples

- Available handheld video shows the carrier immediately above/on the lower support but no robot/carrier travel or unambiguous contact. No installed pad, measurement, before/after pass or endurance evidence proves the proposed retrofit.

## Closure Criteria

1. Identify the first contact point and supported geometry branch with a synchronized dynamic pass.
2. Apply the cause-directed routing/support/pad correction and verify exact installation.
3. Pass repeated forward/reverse and start/stop runs at normal and worst permitted dynamics without snag, abnormal noise or renewed hard contact.
4. Confirm bend radius, endpoint reserve, carrier/cable freedom and acceptable dynamic clearance.
5. After endurance, find no pad movement, fastener loosening/protrusion, debris, heat, cable/carrier damage or progressive wear beyond defined limits.

## Specialist Routing

- `mechanical-structure`: carrier/support geometry, dynamic envelope, pad design/installation, fastening, wear and endurance.
- `vision-media`: synchronized contact/noise, witness marks and drawing-versus-installation comparison.
- `robot-motion`: correlate position, direction and dynamics when they modulate contact.
- Add `embedded-software` only for proven abnormal motion commands or state transitions.
