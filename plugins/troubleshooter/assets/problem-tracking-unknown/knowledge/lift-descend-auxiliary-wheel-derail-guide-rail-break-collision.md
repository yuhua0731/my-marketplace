# Lift Wheel And Guide Containment Failure With Secondary Collision Risk

source_set: `problem-tracking-unknown-pt-0093`
case_count: 1 CS002 dual-motor lift case
status: runtime rules for source-reported auxiliary-wheel derailment, guide damage, and secondary robot collision; initiating sequence, root cause, repair, and closure remain unconfirmed

## Symptoms

- Source context: `2026-05-29 22:02:05`, `CS002` dual-motor test library operation.
- Source claims a descending-end layer-board auxiliary wheel derailed, directly broke a guide rail and damaged nearby structure, then a moving robot struck the failed layer board and shutdown followed.
- Current JPEG and complete 11.767-second MOV show only post-incident wheel/guide/carriage-like geometry. They do not record wheel departure, rail fracture, robot impact, or shutdown.
- The source analysis and solution sections are empty.

## Evidence Boundary

- JPEG: directly shows paired dark rollers on metal arms, a longitudinal guide/contact structure with visible scuffing, fasteners, and a person holding a separate narrow metal strip with a reddish-brown edge.
- The held strip is not identified by labels, as-found mapping, dimensions, or fracture evidence. Do not call it the broken guide rail or classify corrosion/fatigue/impact from appearance.
- MOV: all 353 frames were decoded. It shows guide/roller structure, toothed belt/rack, indicator lights, a black carriage/layer-board-like assembly, and a yellow roller while a hand grips/gestures near the assembly.
- The MOV has no powered travel, derailment, fracture transition, visible robot, collision, or shutdown state. One audio track contains no transcribable speech in two recognition passes.

## Fault Tree

1. Preserve and identify the failed object.
   - Isolate lift, robot, stored energy, and falling/collision zones before handling or cycling.
   - Preserve wheel, guide, separate pieces, orientation, fasteners, debris, witness marks, fracture surfaces, and robot marks.
   - Identify the exact wheel, guide/lip, support, bracket, axle, bearing, fastener, or layer-board feature before assigning cause.
2. Test wheel-escape-first.
   - Measure engagement depth, flange/lip overlap, side/vertical clearance, bearing and axle play, bracket compliance, rail gap, and full-stroke minimum capture.
   - Check misalignment, obstruction, asymmetric load, lateral force, and worn/damaged contact surfaces.
3. Test guide-failure-first.
   - Inspect guide/support/fastener loosening, deformation, fracture, hole elongation, preload, assembly stack, material/process condition, and prior repair.
   - Map fresh versus old surface condition, material transfer, scrape direction, bent geometry, and wheel damage.
4. Test dual-motor skew and load path.
   - Correlate left/right motor command, position/encoder, following error, current/torque, speed, alarm, limit, CAN state, layer-board skew, load, and stroke position.
   - Measure frame squareness, rail parallelism, layer-board flatness, and dual-side height throughout travel.
5. Resolve collision order and escalation.
   - The source places robot impact after mechanical failure, but synchronized marks/logs are required to exclude collision-first or collision-amplified damage.
   - Independently verify how a lift structural fault inhibits robot-zone occupancy, reservation, commands, and motion.
6. Keep fracture mode open.
   - Overload, fatigue, installation stress, corrosion, material defect, and secondary impact remain unresolved without preserved macro/micro evidence and load history.

## Diagnostic Rules

- `failed object first`: a separately held piece or damaged area is not identified by appearance alone.
- `capture margin`: measure wheel/guide overlap and clearance over the complete stroke on both sides, under unloaded and loaded geometry, against approved tolerances and known-good units.
- `sequence discrimination`: use fracture/witness/transfer/scrape/bend evidence plus synchronized logs to distinguish wheel-first, guide-first, and collision-first/amplified branches.
- `dual-drive correlation`: a dual-motor lift requires left/right command, position, current, torque, following-error, and skew evidence before accepting or excluding synchronization-induced lateral load.
- `secondary containment`: robot interlock/occupancy failure can worsen damage without being the initiating mechanical cause; diagnose it as a separate barrier.
- `media boundary`: post-incident handheld media defines inspection targets, not incident sequence, dimensions, fracture mode, or powered motion.
- `repair acceptance`: validate both directions over full stroke at no-load, rated, asymmetric, and worst-permitted load with measured capture margin, skew, currents, vibration/noise, fastener retention, repeated cycles, and robot-zone inhibit.

## Evidence Needed

- As-found close-ups of both wheel/guide interfaces, bearings, axles, brackets, rail lips/ends/supports, fasteners, separate pieces, fracture surfaces, debris, material transfer, scrape direction, and robot marks before cleanup.
- Drawing/BOM/revision, dimensions, tolerances, rail straightness/parallelism, wheel engagement, side/vertical clearance, bearing play, bracket deformation, frame squareness, layer-board flatness, dual-side height/skew, and fastener torque.
- Load and context: payload distribution, obstruction/debris, direction, speed, acceleration, stroke position, temperature, endurance cycles, assembly/maintenance history, supplier/lot, prior adjustment, and known-good comparison.
- Synchronized lift traces around `2026-05-29 22:02:05`: both motor commands, position/encoder, speed, current/torque, following error, alarms, limits, interlocks, safety stop, and CAN state.
- Robot/RMS/scheduler traces: robot ID, pose/path, command, occupancy/reservation, lift-safe state, collision/bumper event, stop reason, and inhibit timing.
- Repair record and controlled full-stroke/load/endurance plus robot-zone interlock retest.

## Logs And Files To Inspect

- Current issue packet, original JPEG, and complete MOV/audio for source wording and media boundaries.
- Lift controller/driver logs, dual-motor encoder/current/torque traces, safety/limit/interlock history, and CAN capture.
- Robot/RMS/scheduler command, pose, occupancy, reservation, collision, stop, and inhibit logs aligned to the same clock.
- Mechanical drawing/BOM/revision, assembly/torque records, maintenance history, teardown images, measurements, failed-part preservation record, repair record, and retest report.
- Search terms: `CS002`, `双电机测试库`, `下降端提升机`, `层板辅助轮脱轨`, `导向轨道断裂`, `故障层板`, `机器人撞击`, `wheel guide capture`, `engagement margin`, `dual motor skew`, `following error`, `zone inhibit`.

## Likely Causes

- Open source-aligned branch: wheel/guide capture margin was lost through geometry, play, deformation, alignment, load, or obstruction, allowing wheel escape and subsequent damage.
- Open reverse-order branch: guide/support/fastener failure reduced capture before wheel departure.
- Open dual-drive/load-path branch: left/right skew, frame/layer-board distortion, or asymmetric load created lateral overload.
- Open collision branch: robot impact may have amplified damage; synchronized evidence is required before excluding it as an initiator.
- Exact cause and fracture mode are unknown; these branches are investigation priorities, not confirmed diagnoses.

## Exclusion Checks

- Do not call the held strip the broken guide rail or classify fracture/corrosion/fatigue from the JPEG alone.
- Do not claim the MOV shows derailment, rail break, powered lift motion, a robot, collision, or shutdown.
- Do not infer dimensional engagement, alignment, or clearance from oblique media without a fixed datum and measurements.
- Do not route first to scheduler, localization, robot path, motor, encoder, CAN, or firmware without evidence that precedes mechanical containment loss.
- Do not accept the source's event order as independently confirmed.
- Do not merge with `problem-tracking-unknown-pt-0091`, which concerns cover displacement/noise after endurance.
- Do not call the case repaired or resolved without a documented correction and controlled retest.

## Confirmed Examples

- `problem-tracking-unknown-pt-0093`: current media confirms a post-incident wheel/guide/carriage-like inspection context and a separate held metal strip; it does not confirm the initiating sequence or root cause.

## Unresolved Examples

- `problem-tracking-unknown-pt-0093`: source reports auxiliary-wheel derailment, guide/structure damage, robot collision, and shutdown in CS002. Missing as-found identity/fracture mapping, measurements, synchronized lift/robot traces, repair, and retest keep all causal branches unresolved.

## Specialist Routing

- Start with `mechanical-structure` for failed-object identity, wheel/guide capture, fracture/load path, dual-side geometry, preservation, and repair acceptance.
- Add `vision-media` for direct-versus-source-claim boundaries and calibrated before/after documentation.
- Add `scheduler-traffic` and `robot-motion` only for the secondary robot-zone occupancy, interlock, path, collision, and stop branch.
- Add `embedded-software` and `can-bus` only when synchronized motor/encoder/sensor/alarm/CAN evidence exists.
