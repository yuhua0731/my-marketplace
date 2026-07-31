# Cs002 Troubleshooting Playbook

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

## Baffle Light-Curtain Bracket Wear Inspection

Knowledge file: `docs/cs002/knowledge/baffle-light-curtain-bracket-wear-inspection.md`

### First Checks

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

### Evidence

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

### Exclusions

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

### Examples

- `cs002-pt-0063`: current revision and all eight original images confirm a
  multi-robot, left/right inspection set around the light-curtain/bracket
  interface. Irregular scuffing or transfer is visible on reported sides, while
  the regular orange/red inner-edge line also appears on `I39B71S`, labeled
  `无异常`. The source reports `1600` hours and severity by side but contains no
  causal analysis or solution.

- `cs002-pt-0063`: the exact contact pair, edge material, wear depth,
  progression, dynamic gap, datum/tolerance, retention, deformation, root
  cause, repair, safety impact, cycle result, and recurrence remain unknown.

## CS002 Throwing-Mechanism Fixed-Joint Fracture

Knowledge file: `docs/cs002/knowledge/throwing-mechanism-fastener-fatigue-fracture.md`

### First Checks

### Failure Mode And Origin

- Formed-member fatigue at a bend or fixed hole.
- Single-event overload or impact tear.
- Fastener pull-through, missing hardware, or slot slip.
- Material, bend-radius, weld, forming, thickness, or surface/process defect.

Inspect the fracture surface, initiation site, deformation direction, edge
distance, bend radius, material/thickness, and matching marks on nearby parts.

### Fastener Retention And Chronology

- Under-torque or lost preload.
- Missing/incorrect washer, locking hardware, or thread-locking process.
- Elongated-slot slip or fretting under cyclic load.
- Vibration loosening that amplifies joint motion.
- Apparent looseness created after bracket deformation or fracture.

Loose fasteners can be cause, amplifier, or consequence. Decide with witness
paint, removal torque/preload, slot wear/fretting, locking state, maintenance
history, and comparison with an unaffected unit.

### Lift/Horizontal-Rail Excitation

- Rail/plate height step, gap, or alignment error.
- Lift reducer backlash.
- Loaded crossing speed, wheel contact, or current/torque impulse.
- Structural resonance or insufficient damping/stiffness.

A visible step prioritizes measurement; it does not quantify severity or prove
causation. Measure height/alignment and reducer backlash separately, then record
fixed-reference video, acceleration, or motor current/torque during loaded
crossings.

### Local Load Path

- Too few fixing points for the actual dynamic load.
- Long-slot direction, edge distance, or fastener spacing concentrates bending.
- Thin formed sheet, small bend radius, or low bracket stiffness cycles at the
  fracture origin.

These geometries are risk indicators, not root causes by themselves. Compare
the drawing, tolerance, stiffness, fastener pattern, unaffected robots, and
measured strain/crack origin.

### Control Contribution

Check drive, trajectory, CAN, and software only when timestamps/logs show an
abnormal command, current/torque event, speed, or communication state before the
mechanical shock. Do not call control primary from a mechanical fracture alone.

### Evidence

- Original fracture-surface macro/micrographs before cleaning or repair.
- Fixed-reference slow-motion video of the loaded transition crossing.
- Lift/rail height, gap, alignment, and reducer-backlash measurements.
- Acceleration and/or motor current/torque over the crossing window.
- Fastener removal torque, witness paint, slot fretting, washers/locking parts,
  thread-locker process, and post-run retention.
- Part drawing, tolerance, material/thickness, bend radius, weld/forming record,
  and comparison with unaffected units.
- Same-window drive/CAN/software logs when control contribution is suspected.
- Exact repair and repeated loaded-crossing acceptance results.

### Exclusions

- Do not call screw looseness the initiating cause from a post-failure image or
  caption alone.
- Do not call fatigue confirmed without fracture-surface/history evidence.
- Do not call a visible rail step the root cause without measurements and a
  loaded crossing response.
- Do not call few fixing points or long slots defective without drawing,
  retention, load-path, and comparison evidence.
- Do not call CAN/software primary without preceding same-window evidence; do
  not claim it impossible when logs are absent.
- Replacing the fractured part or screws is not closure. Stop only after the
  correction, transition input, retention, crack inspection, and repeated
  recurrence result are documented.

### Examples

`cs002-pt-0062` concerns CS002 baffle robots `I39B67S` and `I39B45S`.
Revision `231` and all five source-visible assets were reviewed. The images
confirm the fracture location and fastening/slot context; complete video decode
and sampled visual review confirm the rail-joint gap/step and close-up geometry,
but not vibration magnitude, reducer backlash, screw-loosening chronology, or
fatigue. The source solution is empty, so the case remains a verified diagnostic
pattern rather than a confirmed root-cause or repair example.

- `cs002-pt-0062`: initiating cause, fatigue mechanism, fastener-loosening
  chronology, backlash/height/vibration magnitude, audio narration, exact
  repair, repeated loaded-crossing result, post-run retention, and recurrence
  remain unverified.
