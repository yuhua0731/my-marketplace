# M145 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Gateway Function-Code Schema Drift Hides Feeder Controls

Knowledge file: `docs/m145/knowledge/can-gateway-function-code-compatibility-stop-button-display.md`

### First Checks

1. Versioned function-code compatibility
   - Compare gateway firmware and config-schema versions.
   - A legacy name may remain syntactically valid but no longer bind to a recognized control semantic.
2. Effective configuration
   - Prove the running process loaded the intended file, hash, and schema.
   - Preserve parse, validation, filtering, cache, and binding output across restart.
3. Control metadata pipeline
   - Trace schema support -> config validation -> gateway/service metadata binding -> topic or payload publication -> frontend filtering -> rendered control.
4. Relationship-to-IO mapping
   - Reconcile node, channel, function, topic, and physical DI semantics.
   - Do not equate a relationship channel string with a DI number without the gateway's index definition.
5. CAN/physical input
   - Inspect heartbeat, frames, node input state, and wiring only when direct evidence indicates a transport/IO fault or after metadata branches are excluded.

### Evidence

- Gateway firmware before/after version and supported function-code schema.
- Raw relationship configuration before and after correction.
- Exact corrected function-code names and topics.
- Loader/gateway/frontend parse, validation, binding, filtering, and cache logs.
- Effective runtime config path, hash, and schema version after restart.
- Post-fix overview plus repeated restart/regression result.
- Live gateway IO state and CAN evidence only if controls remain missing after metadata validation.

### Exclusions

- Exclude total frontend outage when the rest of the overview and controls render.
- Do not infer corrected codes from legacy names or human-readable descriptions.
- Do not map channel strings directly to DI addresses without the schema/index definition.
- Do not treat file presence, upload success, or restart as runtime acceptance.
- Do not claim durable repair from a source statement alone; require post-fix artifacts and regression.
- Do not blame CAN electrical state or wiring without heartbeat, frame, live-input, or communication evidence.

### Examples

Case `m145-pt-0157` provides these bounded facts:

- The overview renders general status and controls while source-marked feeder stop/pause controls are absent.
- Legacy relationship rows show CAN node 1 with `PowerStopButton` on `0o03` and `UrgentStopButton` on `0o02`; their Chinese emergency-stop/pause descriptions are counterintuitive.
- The IO table identifies ALL_CAN-4, bus `1#9352 BUS-2`, CAN ID 1, DI03 as pause feedback, and DI04 as emergency-stop feedback, but does not define relationship-channel mapping.
- The source says old function codes became incompatible after gateway firmware upgrade and that changing the codes restored normal behavior.

The reusable conclusion is to validate versioned schema and effective runtime binding before CAN wiring. The exact corrected codes and durable repair are not independently proven.

- `m145-pt-0157`: gateway firmware/schema version, exact corrected rows, loader/binding logs, effective runtime hash, channel-to-DI mapping, live input state, post-fix screenshot, and restart regression remain unavailable.

## Cable Carrier Sag, Support Contact, And Wear-Pad Retrofit

Knowledge file: `docs/m145/knowledge/drag-chain-sag-stainless-bracket-scrape.md`

### First Checks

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

### Evidence

- Dynamic forward/reverse video showing the carrier fold and support interface through the exact contact zone.
- Robot position, direction, speed/acceleration, load and event clock aligned to the video/audio.
- Measured free length, unsupported span, bend radius, cable fill/torsion, endpoint reserve, fold-point travel and static/dynamic clearance.
- Close-up witness marks and post-run carrier, cable, tray, pad, fastener and debris inspection.
- Drawing/BOM/revision/material certificate and installed-part photos proving part, orientation, coverage and fastening.
- Neighboring-section and known-good M145 geometry comparison.
- Before/after and endurance evidence under normal and worst permitted travel dynamics.

### Exclusions

- A handheld clip without carrier travel does not prove the dynamic contact instant.
- Audio without synchronized visible contact does not identify scraping.
- A drawing proves a proposal, not manufacture, installation or successful repair.
- Installing a pad does not prove excess carrier length was the root cause or geometry is acceptable.
- Do not shorten the carrier until bend radius, cable fill, endpoint reserve and both travel limits are verified.
- Do not blame the support alone without local/neighbor and known-good comparison.
- Generated image descriptions do not override visible drawing dimensions.
- Do not assign embedded, CAN or scheduler ownership without synchronized abnormal motion-command/state evidence.

### Examples

- A reviewed M145 source reports a long carrier sagging onto a lower stainless support near D door and proposes a black UHMW-PE pad. The drawing names `拖链垫板` part `M145-K01-120A`, shows a tapered lead-in and countersunk mounting pattern, and visibly specifies 550 mm overall length, 490 mm outer hole-center span and 30 mm end offset.

- Available handheld video shows the carrier immediately above/on the lower support but no robot/carrier travel or unambiguous contact. No installed pad, measurement, before/after pass or endurance evidence proves the proposed retrofit.

## Lift-Belt Physical-Speed Scaling And Minimum-Parcel Short Transfer

Knowledge file: `docs/m145/knowledge/lift-belt-coefficient-roller-diameter-small-parcel.md`

### First Checks

1. Reconcile the event before comparing evidence.
   - Preserve site/library, parcel dimensions/mass/surface, task, controller version, command, direction, load, test mode, and synchronized clock.
   - Confirm the video, tachometer readings, config, and command belong to comparable runs.
2. Distinguish parcel stop from belt or drive stop.
   - Add a visible belt marker or encoder overlay and align command, drive state/current/RPM, sensors, and parcel video.
   - Separate fixed duration/distance end, state-machine cancellation, drive stop/fault, belt moving under a slipping/stuck parcel, sensor stop, and transfer-geometry blockage.
3. Trace the complete physical-speed chain.
   - `command/duration -> coefficient -> effective config -> motor RPM -> reducer ratio -> roller/effective radius -> belt surface speed -> parcel displacement -> sensor/transfer endpoint`.
   - Equal command or equal coefficient does not imply equal surface speed after mechanical geometry changes.
4. Measure both belts under aligned conditions.
   - Use the same command, duration, direction, load, operating state, tachometer model/contact point, and repeated sample method.
   - Normalize units and retain uncertainty. In this case the direct display pair differs by approximately 27.2%, not exactly 25%.
5. Check coefficient and effective configuration.
   - Record raw before/after values, units, formulas, file/library path, precedence, mechanical-revision mapping, runtime readback, and reload/restart behavior.
   - A correct edit in the wrong production library or an uneffective cached value is not a fix.
6. Check reducer, roller, and transmission mechanics.
   - Verify reducer component assignment and ratio direction from nameplate/drawing or measured input/output RPM.
   - Verify roller drawing/revision/effective diameter, belt thickness/tension/slip, load, bearing drag, and parcel-to-belt slip.
   - A claimed `30/38 = 0.7895` diameter ratio is directionally consistent but does not by itself close the observed `0.7280` ratio.
7. Validate the cause and rollout.
   - Re-run repeated minimum, nominal, and worst-supported parcels.
   - Verify transfer endpoint, belt speed, parcel length, sensor sequence, no overshoot/slip, and unaffected libraries/routes.
   - Record the exact affected mechanical revisions and production-library rollout, including rollback criteria.

### Evidence

- Raw command value, duration/distance, stop trigger, motor/drive state, RPM/current, sensor state, parcel-length computation, and aligned timestamps.
- Before/after coefficient names, values, units/formulas, source path/library, precedence, runtime readback, and reload/restart record.
- Tachometer model/calibration/contact setup, repeated readings, uncertainty, and synchronized lift/feeder measurement conditions.
- Reducer nameplate/drawing and ratio direction; roller drawing/BOM/revision/physical measurement; belt thickness, tension, slip, load, and bearing-drag checks.
- Post-change repeated minimum/nominal/worst parcel transfer, parcel-length, sensor, overshoot/slip, regression, and production-library rollout results.

### Exclusions

- Do not use generated alt text `355.25`; the lift tachometer pixels read `35.525 m/min`.
- Do not call equal command or equal coefficient observed facts without raw command/config evidence.
- Do not map `14:20`/`20:28` to components from the screenshot alone.
- Do not confirm `φ38 -> φ30` or coefficient mismatch as root cause from chat and arithmetic alone.
- Do not infer belt/drive stop from a stationary parcel without a belt marker, RPM, current, or state evidence.
- Do not exclude scheduler/state-machine, sensor, slip, or geometry before synchronized evidence separates them.
- Do not call the coefficient change or fleet rollout complete without effective config and repeated post-fix acceptance.

### Examples

- `m145-pt-0166` confirms a stopped-short parcel run and a `35.525` versus `48.795 m/min` displayed-speed pair. It supports the physical-speed-chain diagnostic rule but does not confirm the source-proposed roller/coefficient root cause or repair.

- `m145-pt-0166` lacks raw command/config, aligned repeated tachometer conditions, motor RPM, mechanical revision proof, stop/sensor timeline, post-change transfer/length results, and production-library rollout evidence.

## Overview Robot Width Geometry And Config Provenance

Knowledge file: `docs/m145/knowledge/overview-robot-width-scale-config-mismatch.md`

### First Checks

1. Separate display geometry from runtime/physical geometry.
   - Reproduce at a recorded map zoom and capture robot and slot dimensions in
     the same rendered frame.
   - Check physical clearance, station alignment, path execution, and
     reservation behavior. If those are normal, prioritize the overview data
     and rendering chain.
2. Prove configuration provenance before comparing values.
   - Identify the target project/site, robot model, running process/container,
     effective config path/hash, and loaded revision.
   - Capture the API/WebSocket payload used by the same frontend snapshot.
   - A screenshot whose path names another project is an evidence mismatch,
     even when its value looks plausible.
3. Reconcile model width.
   - Compare drawing/physical width, selected model preset, parameter-table
     value, and approved overrides.
   - If the selected value differs from preset notes, require an explicit
     model or customization rationale.
4. Trace the full geometry chain.
   - Compare physical/model width -> effective runtime width -> slot/grid
     geometry -> rendered pixels.
   - Verify units (`mm`, `m`, pixels), orientation/axis, coordinate system,
     map scale, page/map zoom, and device pixel ratio.
   - Check stale payload/cache, fixed CSS dimensions, double conversion, wrong
     axis, and separate scale functions for robots and cells.
5. Close the fault with controlled before/after proof.
   - Record the exact config/payload/code change.
   - Reproduce at the same zoom and verify both visual geometry and any
     scheduler/motion geometry that was in scope.

### Evidence

- Target process-effective config, path, hash/revision, and load provenance.
- Exact robot model/preset, physical width, and approved override.
- Runtime/API geometry payload consumed by the overview page.
- Slot/grid logical dimensions and the renderer's unit/axis/pixel formula.
- Map/page zoom and device-pixel-ratio state from the same rendered frame.
- Before/after screenshot plus config/code diff and operational validation.

### Exclusions

- Do not call a width config correct or incorrect until project, model,
  process, path, revision, and runtime payload provenance match.
- Numeric equivalence such as `674 mm == 0.674 m` proves only unit conversion;
  it does not prove that either value belongs to the target runtime.
- Do not claim a frontend defect without the consumed payload and rendering
  calculation.
- Do not route to CAN, IO, mechanics, or motion control without physical,
  command, reservation, collision, or alignment evidence.
- Do not compare pixel widths from screenshots captured at different zoom or
  scale states.

### Examples

- None. No reviewed case currently proves the initiating component and fix.

- `m145-pt-0156`: the M145 overview at `2026-06-11 18:01:15` visibly draws
  `M001/M002/M003` wider than adjacent slot cells. A parameter table shows
  `674 mm` while its note lists `480/549/655`; a separate screenshot shows
  `shuttleWidth: 0.674` but visibly comes from
  `Downloads/M147/rcs_config.json`. Therefore the M145 effective width,
  renderer input, root cause, and fix remain unknown.

## Scheduler Runtime Config Divergence Causing Invalid Motion Command

Knowledge file: `docs/m145/knowledge/scheduler-config-hardlink-loss-invalid-motion-command.md`

### First Checks

1. Start from the command payload sent to the robot.
   - If the move command has impossible speed/acceleration/deceleration, prioritize scheduler/config read path before robot hardware.
   - If move parameters are normal, investigate robot communication, lock state, position map mismatch, and drive execution.
2. Compare source configuration with runtime command payload.
   - In the visible M145 config, `vehicle_origin_max_speed: 1`, `vehicle_acceleration: 3.5`, and `vehicle_boost_acceleration: 3.2` are normal.
   - Runtime command payloads show `speed: 200`, `acc: 397887`, and `dec: 397887`, so the runtime process is not using the expected config values.
3. Resolve the effective configuration source used by the running process.
   - If the same scheduler/config file exists in multiple directories or a hardlink is lost, the UI may show one config while the running scheduler reads another.
   - Record process command line, working directory, `realpath`, inode/link count, mount/container path, environment overrides, and open config file; editing the visible copy is insufficient.
   - Runtime/visible value divergence confirms a config-source mismatch, but does not by itself prove hardlink loss.
4. If file identity matches, inspect value transformation.
   - Check config precedence, stale cache/reload, schema version, parser, unit conversion, fallback/default, and uninitialized or corrupted values.
5. Validate robot-side symptom after fixing the effective config path or transformation.
   - Clear stale robot state and verify the next `move_cmd payload` has normal speed/acc/dec.
   - Confirm map position and physical position converge and no `END CMD TIMEOUT ERROR` recurs.

### Evidence

- Runtime log line containing `move_cmd payload` for the failing robot.
- UI/screenshot or file content showing expected scheduler config values.
- Actual filesystem paths used by the running scheduler process and UI editor.
- Hardlink/symlink/inode check for the config file across deployment directories.
- Running process command line, working directory, environment, mount/container path, open config file, and effective parsed-config dump.
- Robot state timeline around start, move command, ack, timeout, and emergency/stop commands.
- Physical/map position screenshot or video if position mismatch matters.

### Exclusions

- If runtime `move_cmd payload` speed/acc/dec are normal, do not blame config hardlink loss from this pattern alone.
- If the robot is disconnected or voltage/power is abnormal, resolve connectivity/power before interpreting motion timeout.
- If UI and running scheduler are proven to read the same config file and inode, inspect config parsing, unit conversion, default fallback, or cached config.
- If only screenshots are available, treat command payload and config values as screenshot evidence; raw log/config files are needed for exact file-path proof.
- An ACK proves command receipt only; require position/status progression and `END_COMMAND_EVENT` for completion.
- Do not claim closure until a post-fix payload contains expected values and M002 completes the same startup/move sequence without timeout.

### Examples

- `m145-pt-0155`: M145 opened in self-test mode at `2026-06-11 13:55:54`; after successful startup, robot did not run and map position differed from actual position.
  - Overview screenshot at `2026-06-11 14:02:35` shows system running, M002 displayed near `B4-4`, while the annotated actual robot position is around the middle track area.
  - Robot page shows M002 online with voltage `56.4V` and state `去装货点`.
  - Alarm screenshot at `2026-06-11 14:01:27` shows `END CMD TIMEOUT ERROR`, `seq: 28`, `timeout: 600s`.
  - Log screenshot at `2026-06-11T14:03:02.032000+0800` shows `move_cmd payload` with `position: 3.54`, `speed: 200`, `acc: 397887`, `dec: 397887`.
  - Earlier log screenshot at `2026-06-11T13:56:58.739000+0800` shows the same invalid motion parameters followed by command timeout behavior.
  - Config screenshots show normal values: `vehicle_origin_max_speed: 1`, `vehicle_acceleration: 3.5`, `vehicle_boost_acceleration: 3.2`.
  - Source resolution states the excessive speed was caused by scheduler file configuration error, and checking found multiple directories with hardlink loss; no local inode/process-path output independently proves that mechanism.

- `m145-pt-0155` lacks raw logs, process/file-identity output, parsed effective config, and post-fix motion proof, so the exact mechanism and closure remain unverified locally.
- The case proves the M145 symptom pattern, but the same rule should be rechecked when another project uses a different scheduler deployment layout.

## Robot-Body Status Light Strip Harness Heat-shrink Warp

Knowledge file: `docs/m145/knowledge/status-light-strip-harness-heatshrink-warp.md`

### First Checks

1. Classify the equipment.
   - Robot body status indicators belong to robot device/mechanical diagnosis.
   - Workstation WLED/HLED routing requires explicit workstation evidence.
2. Separate geometry from electrical/control behavior.
   - End-only skew with complete sampled color/continuity prioritizes strip
     seating, harness load, and sleeve overlap.
   - Dead, dim, flickering, wrong-color, intermittent, or command-insensitive
     behavior opens hardware/driver/control branches.
3. Inspect both end assemblies.
   - Record strip seating and retention, channel/diffuser clearance, sleeve
     boundary relative to solder and first LED, harness contact, bend radius,
     slack, and strain relief.
4. Bound rework attribution.
   - Rerouting plus sleeve resizing followed by a straight powered band supports
     the combined remedy.
   - Two simultaneous changes cannot prove which was necessary or sufficient.
5. Close the process.
   - Define measurable dimensions and controlled work instructions.
   - Verify both ends at macro scale, multiple colors, repeated power cycles,
     and representative vibration/temperature before fleet closure.

### Evidence

- Both-end before/after macro images under identical orientation and scale.
- Sleeve length and boundary, harness bend radius, strip seating depth,
  retention, clearance, slack, and strain-relief measurements.
- Exact strip/harness part numbers, drawing/BOM, work instruction, ECN/process
  revision, assembly record, lot/serial scope, and known-good comparator.
- Powered macro sequence for each color; voltage/current/control evidence only
  if electrical behavior is abnormal.
- Representative vibration, temperature, power-cycle, operational-duration,
  and recurrence test.

### Exclusions

- Do not classify this robot-body indicator as workstation WLED/HLED.
- Do not route physical bead alignment to CAN gateway function-code or overview
  button compatibility.
- Do not call WLED software, driver, or LED electrical failure from geometric
  skew when sampled color/continuity responds.
- Do not infer each LED's health or exact displacement from a wide diffuser
  video.
- Do not claim separate harness-versus-sleeve causality without one-factor
  evidence.
- Do not treat a 5.27-second powered video as vibration/thermal/fleet closure.

### Examples

- `m145-pt-0161`: current revision `183` exposes five hash-matched originals.
  Source text names harness-under-strip bending stress and overlong transparent
  heat-shrink; original images show the before/rework assembly differences;
  sampled powered videos show multi-color continuity before and a continuous
  straight amber band after the combined rework.

- `m145-pt-0161`: exact dimensions/specification, separate contribution,
  powered per-bead macro behavior, lot scope, and endurance/recurrence are
  unavailable. Audio tracks were not transcribed and support no conclusion.

## Throwing Baffle And Drive-Pulley Clearance Interference

Knowledge file: `docs/m145/knowledge/throwing-baffle-drive-shaft-scrape.md`

### First Checks

1. Confirm the exact contact pair and event.
   - Preserve machine/side, cycle phase, direction, speed, load, and timestamp.
   - Mark candidate fixed and rotating surfaces; inspect transfer, scratches,
     debris, heat, and post-run witness patterns.
   - Measure rest and full-cycle clearance. Pixels can establish a near-zero
     clearance branch but cannot resolve a sub-pixel gap or exact contact.
2. Check slotted baffle installation.
   - Record orientation, bend/skew, slot position, fastener engagement,
     washers/spacers, torque, locating surfaces, and clamp marks.
   - Compare against the controlled assembly range. Verify the selected slot
     position cannot migrate under vibration.
3. Check the rotating-part envelope.
   - Measure shaft/pulley axial position, collar/fastener position, runout,
     bearing-seat alignment, belt tracking, and load-induced deflection.
   - Do not modify the baffle before excluding an out-of-position rotating
     assembly or wrong spacer stack.
4. Check design and tolerance robustness.
   - Review nominal clearance and worst-case stack across baffle bend,
     holes/slots, spacers, shaft, pulley, bearing seat, and frame.
   - Compare same-revision known-good units and affected population.
   - Every permitted assembly position must stay outside the rotating dynamic
     envelope.
5. Validate an upward slot adjustment as containment.
   - Preserve before/after position, torque, engagement, and measured
     clearance.
   - Repeat normal and worst permitted speed/load cycles; inspect contact,
     heat, debris, belt tracking, loosening, and slot migration.
6. Validate a relief-notch redesign as a permanent change.
   - Release drawing/BOM/change records with dimensions and tolerances.
   - Verify strength, guarding/reach, parcel/belt containment, edge finish,
     manufacturing repeatability, and neighboring interfaces.
   - Run prototype/endurance validation and define affected revisions,
     rollout, and recurrence checks.

### Evidence

- Marked fixed/rotating contact pair and calibrated static/dynamic clearance.
- Full-cycle video aligned with speed, load, direction, and mechanism phase.
- Baffle drawing/BOM/revision, bend and slot tolerances, assembly range,
  spacer/washer stack, fastener engagement, torque, and clamp evidence.
- Shaft/pulley axial position, collar location, runout, bearing alignment, belt
  tracking, and load-deflection measurements.
- Witness marks, transfer/debris, temperature, belt/bearing inspection, and
  known-good same-revision comparison.
- Before/after slot adjustment and released notch-design validation under
  repeated normal and worst permitted cycles.

### Exclusions

- Do not equate visual overlap with a calibrated contact measurement or exact
  part identity; pixels may hide a sub-pixel gap.
- Keep a source statement such as `设计时未做合理避让` separate from proof that
  excludes assembly position, runout, bearing alignment, and tolerance stack.
- Do not call upward slot movement a completed fix without torque, engagement,
  full-cycle clearance, and migration/endurance evidence.
- Do not cut a relief notch before checking rotating-part position and before
  validating strength, guarding, containment, edge, and revision control.
- Do not merge this interface with drag-chain/support scraping or lift-belt
  coefficient/parcel-transfer logic.
- Do not assign embedded, CAN, or scheduler root cause without synchronized
  abnormal command/state evidence.
- Audio alone cannot localize a scrape source.

### Examples

- None. No reviewed case currently includes calibrated contact measurements
  plus independently verified root cause and durable repair.

- `m145-pt-0158`: two close-ups and a 5.502-second operating clip show a
  rotating pulley/belt interface with the baffle edge at visually near-zero
  clearance. The source attributes this to missing design relief and proposes
  upward slot adjustment followed by a relief notch. Exact contact identity,
  clearance, slot/shaft/tolerance contribution, implementation, and post-fix
  endurance remain unproven.
