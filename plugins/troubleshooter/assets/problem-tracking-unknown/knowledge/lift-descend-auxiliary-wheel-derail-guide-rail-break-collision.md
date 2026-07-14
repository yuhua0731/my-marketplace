# Lift Descend Auxiliary Wheel Derail With Guide Rail Break And Collision

source_set: `problem-tracking-unknown-pt-0093`
case_count: 1 OmniFlow lift-module mechanical derail/collision case
status: runtime routing rules for descending-end lift shelf auxiliary-wheel derailment, guide-rail break, and robot secondary collision

## Symptoms

- In `CS002` dual-motor test library, at `2026-05-29 22:02:05`, the lift descending-end shelf/layer-board auxiliary wheel derailed during operation.
- Source text says the derailment directly broke the guide rail and damaged surrounding mechanical structures.
- A robot collided with the failed shelf/layer board during operation and the system stopped.
- Local image/video show post-incident lift descending-end mechanism, chain/toothed-belt path, guide/rail area, auxiliary wheel/bracket area, and a removed metal guide/rail-like part.

## Fault Tree

1. Treat the auxiliary-wheel/guide-rail constraint as the first branch.
   - The source explicitly names `层板辅助轮脱轨` and `导向轨道断裂`; start from physical containment before scheduler or robot-motion branches.
   - Inspect whether the auxiliary wheel is captured in the guide channel across the full descending-end travel.
   - Check wheel bearing free play, axle retention, bracket deformation, rail lip damage, rail gap, and bolt-row looseness.
2. Separate primary derailment from secondary collision damage.
   - The guide rail may have fractured because the wheel escaped first, or it may have loosened/fractured first and then allowed derailment.
   - Compare fracture surfaces, fresh scrape marks, bent brackets, wheel-edge gouges, and robot impact marks.
   - Do not treat every damaged part as root cause; mark likely primary/secondary order.
3. Check alignment and load path.
   - Inspect layer-board straightness, lift frame squareness, rail parallelism, chain/toothed-belt synchronization, shelf support clearance, and loaded/no-load travel.
   - Reproduce only after mechanical isolation and guarding; a failed guide path can create repeat collision risk.
4. Add robot/scheduler branch only after the mechanical failure path is bounded.
   - The robot collision is operationally important, but current evidence says the layer board had already failed.
   - Review robot command, occupancy, interlock, E-stop, and position logs to determine whether the robot should have been prevented from entering the failed area.
5. Keep root cause open without aligned logs and measurements.
   - Current local media is post-incident and does not show the derailment moment.
   - Do not conclude wheel wear, rail loose fasteners, assembly misalignment, overload, or control timing without measurements/logs.

## Evidence Needed

- Close-up photos of both auxiliary wheels, wheel bearings, axles, brackets, rail lips, rail ends, bolt rows, fracture surfaces, and impact/scrape marks.
- Measurement of guide rail straightness, rail gap, wheel-to-rail engagement, bracket deformation, fastener torque, frame squareness, and layer-board flatness.
- Lift controller/driver logs around `2026-05-29 22:02:05`: position, speed, encoder, current/torque, alarms, E-stop, and any limit/interlock state.
- Robot/RMS/scheduler logs for the collision window: robot ID, command, path, occupancy/interlock state, collision/safety-stop event, and stop reason.
- Maintenance and assembly history: prior adjustments, rail replacement, fastener witness marks, endurance/load test context, and known tolerance changes.
- Controlled post-repair retest showing the auxiliary wheel stays captured under loaded and unloaded descending-end travel.

## Logs And Files To Inspect

- `cases/needs-assets/problem-tracking-unknown/0093-HkwUwqGEVi4OoPkM2BRc9JCZn7e-2026-06-03-测试库下降端提升机层板辅助轮脱轨.md`
- `assets/problem-tracking-unknown-pt-0093/001-image-284e029db11e.jpg`
  - JPEG, `1080 x 1440`.
  - Shows the lift descending-end mechanism, chain/toothed-belt area, guide/rail region, wheel/bracket components, and a hand holding a metal guide/rail-like piece.
- `assets/problem-tracking-unknown-pt-0093/002-source-DwHNbyJrHoZDT7xyXBMcpnoynhb.MOV`
  - QuickTime/H.264, `11.767s`, `540 x 960`.
  - Inspected frames at `0s`, `2s`, `4s`, `6s`, `8s`, and `11.6s`.
  - Frames show a post-incident close/wide view of the descending-end guide path, auxiliary wheel/bracket area, bolt row, chain/toothed-belt path, and nearby robot body; they do not show the derailment moment.
- Search terms: `problem-tracking-unknown-pt-0093`, `CS002`, `双电机测试库`, `下降端提升机`, `层板辅助轮脱轨`, `导向轨道断裂`, `故障层板`, `机器人撞击`, `辅助轮`, `导向轨`, `guide rail`, `auxiliary wheel`, `derail`, `collision`.

## Likely Causes

- Auxiliary wheel escaped the guide rail because rail/wheel engagement, bracket alignment, bearing/axle retention, or rail lip integrity was insufficient.
- Guide rail or fasteners loosened/deformed/fractured first, reducing capture and allowing the layer-board auxiliary wheel to leave the guide path.
- Lift frame, layer-board, chain/toothed-belt synchronization, or loaded travel alignment drifted enough to overload the wheel/rail constraint.
- The robot collision likely amplified damage after the layer board failed, but current evidence does not prove whether robot scheduling/interlock behavior was a root cause or only a consequence.

## Exclusion Checks

- Do not route first to scheduler traffic only because a robot collided; source names a mechanical derailment and guide-rail break before the robot impact.
- Do not diagnose robot localization/path planning as root cause without robot/RMS logs proving the robot entered a healthy lift area incorrectly.
- Do not diagnose motor, encoder, CAN, or lift software first unless current/torque/position/alarm logs align with the mechanical event.
- Do not merge with the dust-cover-drop/noise branch; this case involves auxiliary-wheel derailment and guide-rail break, not only cover displacement/noise.
- Do not call root cause confirmed from post-incident images/video alone; they prove damage context and inspection targets, not the initiating failure.

## Confirmed Examples

- None. `problem-tracking-unknown-pt-0093` confirms a reusable fault-localization pattern and inspection order, but not a final initiating root cause.

## Unresolved Examples

- `problem-tracking-unknown-pt-0093`: `CS002` dual-motor test library reported descending-end lift shelf auxiliary-wheel derailment, guide-rail break, surrounding mechanical damage, and robot collision/stop. Local image and video support the post-incident mechanical area and guide/wheel inspection targets. Missing derailment-moment video, lift/robot logs, measurements, teardown findings, repair action, and retest keep root cause unresolved.

## Specialist Routing

- Start with `vision-media` for image/video confirmation of the guide path, wheel/bracket position, rail break, scrape marks, and collision context.
- Add `robot-motion` or handling/mechanical review for lift travel, layer-board alignment, wheel/rail engagement, frame squareness, and loaded/no-load movement.
- Add `scheduler-traffic` only for the secondary collision/interlock branch: robot path, occupancy, stop reason, and whether robot entry should have been blocked after the mechanical failure.
- Add `embedded-software` and `can-bus` only if lift drive logs, current/torque, encoder state, limit sensors, or CAN alarms align with the derailment window.
