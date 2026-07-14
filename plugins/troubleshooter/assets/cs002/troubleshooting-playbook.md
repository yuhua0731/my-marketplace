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

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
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

### Evidence

- Original close-up images for every robot/side, not only alt text.
- Clearance measurements between light-curtain bracket, baffle fixed bracket, moving baffle, and nearby robot body.
- Full-cycle video showing baffle motion and possible contact path.
- Bracket drawing/installation standard, torque record, fastener condition, and any bracket deformation measurement.
- Post-adjustment cycle test with no new wear or powder.

### Exclusions

- Do not diagnose light-curtain electronics unless signal or alignment faults are present.
- Do not treat wear as normal aging without original photos and clearance measurements.
- Do not route directly to throwing-mechanism fracture unless source/photos show fixed-hole fracture, folded sheet-metal cracks, or loosened fasteners causing structural failure.
- Do not close the issue from visual replacement alone; revalidate dynamic clearance and light-curtain safety function after bracket adjustment.

### Examples

- `cs002-pt-0063`: source table records CS002 baffle robot long-run bracket wear after about 1600 hours. `I39B62S` has left/right light-curtain aluminum bracket wear and baffle fixed bracket impact marks; `I39B67S` has right light-curtain bracket severe wear; `I39B45S` has left light-curtain bracket severe wear. Original images are not local, so the training evidence is limited to visible source text and image alt descriptions.

- `cs002-pt-0063`: original images, clearance measurements, full-cycle video, bracket drawing, repair action, and retest evidence are missing locally. `I39B71S` should remain uncertain because image alt text mentions wear but the source table note says no abnormality.

## CS002 Throwing Mechanism Fastener Fatigue Fracture

Knowledge file: `docs/cs002/knowledge/throwing-mechanism-fastener-fatigue-fracture.md`

### First Checks

- Too few fixing points or poor load path:
  - Small corner fastener groups and long slots concentrate dynamic load at the
    folded sheet-metal edge.
- Fastener loosening under vibration:
  - Loose screws increase mechanism vibration amplitude, causing repeated
    bending at the fixed hole or fold.
- Lift backlash and height transition excitation:
  - Large reducer backlash or height difference between the lift plate and
    horizontal rail creates impact vibration as the robot passes the transition.
- Sheet-metal bend fatigue:
  - Folded regions can contain microcracks or lower fatigue margin; repeated
    bending eventually fractures the sheet metal.

### Evidence

- Robot IDs, location, runtime window, load state, and whether the fracture is
  on one or multiple robots.
- Close-up photos of the fracture surface, fixed holes, folded edge, screws,
  nuts, washers, and witness paint.
- Dynamic video or slow-motion capture when the robot crosses the lift/track
  transition.
- Measurement of lift reducer backlash and height difference between lift plate
  and horizontal rail.
- Fastener torque/process record, thread-locking method, washer/locking hardware
  spec, and post-run torque check.
- Repair action and retest result under the same transition and load.

### Exclusions

- Exclude CAN/software as primary when no logs show communication or drive
  errors before the mechanical crack.
- Exclude a pure material defect until fastener retention, fixing-point count,
  and vibration source are checked.
- Exclude simple screw replacement as a complete fix unless post-run torque and
  no-new-crack retest are recorded.

### Examples

- `cs002-pt-0062`: CS002 `I39B67S` / `I39B45S` baffle robots had throwing
  mechanism screw-fixed connection fractured during operation. Source analysis
  says the throwing mechanism and base frame had few fixing points; the CS002
  lift reducer had large backlash; the lift plate and horizontal rail had a
  large height difference; the robot generated severe vibration at this
  position. Loose screws increased mechanism vibration amplitude, and repeated
  bending caused sheet-metal fatigue fracture at the folded weak point. Local
  images show the cracked fastener/fold area and loose/clearance-prone fastener
  region; video thumbnails show lift/track transition and fastener group
  context.

- `cs002-pt-0062`: full frame-by-frame video inspection, vibration measurement,
  fastener torque/process record, fracture analysis, repair action, and retest
  evidence were not available locally.
