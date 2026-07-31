# S321 Troubleshooting Playbook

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

## S321 Loading Belt Scan Stop Position Overlap

Knowledge file: `docs/s321/knowledge/loading-belt-scan-stop-position-overlap.md`

### First Checks

1. **Scan acquisition**
   - Correlate RFID input and parcel barcode assignment for the same UPC/parcel UUID.
   - If either is absent, stay in scanner, antenna, label, MQTT, or parcel-association branches.
2. **Physical conveyor state**
   - Confirm whether the parcel is truly stationary, where it is relative to scan/loading boundaries, and whether adjacent belts still move.
   - Check obstruction, slipping, sensor/light-curtain sequence, encoder scaling, and commanded motion before assuming a pure state-machine fault.
3. **Scan-section transition**
   - Search the same parcel's aligned event window for `0x02 包裹过扫描段` and its state transition.
   - A source statement that an event was absent is not a negative-log proof; record the searched window and terms.
4. **Position-ordering invariant**
   - Compare effective scan-stop, loading-stop, head position, comparison operator, units, quantization, and tolerance.
   - Equality is unsafe when the controller can settle just below a strict crossing threshold.
5. **Downstream handoff**
   - Only after the scan-section transition is proven should robot readiness, pickup command/acknowledgement, parcel ownership, and scheduler state become the leading branch.

### Evidence

- Effective scan-stop and loading-stop values, units, comparison operator, positioning tolerance, and firmware/config revision.
- Raw controller/event logs covering parcel UUID, RFID/barcode assignment, head position, target, `0x02`, state transition, pickup request, and acknowledgement in one aligned window.
- Camera-to-log time alignment and physical boundary markers.
- Before/after config dump and repeated post-change tests across representative package length, speed, and placement.

### Exclusions

- Do not call this an RFID read failure when the same parcel has both RFID receive and barcode-assignment evidence.
- A successful robot mission result does not prove physical pickup, and it does not by itself exclude robot or scheduler faults.
- The video proves a stationary parcel, not its identity or software state.
- The later `0.122 mm` sample supports the boundary mechanism but does not prove it occurred on the incident parcel.
- Do not claim that equal stop positions, missing `0x02`, or the `5 mm` fix is confirmed until raw config/event/retest evidence is obtained.

### Examples

- `s321-pt-0137`: `13:14` logs confirm RFID receive/barcode assignment and robot mission-success text; video confirms a stationary parcel; a later `16:45` sample confirms a repeated `0.122 mm` target shortfall.

- `s321-pt-0137`: equal effective stops, missing `0x02`, identity correlation across video/logs, application of `5 mm`, and post-change success remain unconfirmed because raw config/event/retest evidence is absent.

## S321 RFID Small Tag Belt Transfer Read Window

Knowledge file: `docs/s321/knowledge/rfid-small-tag-belt-transfer-read-window.md`

### First Checks

1. Establish the acquisition boundary.
   - Correlate tag ID and timestamps across reader output, MQTT, RCS parcel association, hold, and release.
   - If a valid same-parcel identity exists, leave this branch and inspect downstream transition or conveyor state.
2. Reproduce static versus dynamic behavior.
   - Use the same tag and reader configuration for static/top-down placement and controlled horizontal transfer.
   - Record read count, latency, RSSI when available, antenna/channel, speed, orientation, and package path for every trial.
3. Split tag and package variables.
   - Vary tag lot/inlay, side/orientation, edge/height, garment material, metallic or silver-thread content, and package posture one variable at a time.
4. Inspect reader-field geometry and configuration.
   - Capture antenna position, angle, distance, power, channel, polling, shielding, and firmware/config before moving hardware.
   - Map the effective read zone across the actual transfer trajectory; angle alone is not a complete geometry test.
5. Verify hold-before-release and admission ordering.
   - Hold an unread parcel in the accessible first/throwing segment.
   - Release only after the reader event is associated with that parcel.
   - Admit the next RFID identity only after the current parcel crosses the configured handoff boundary.
6. Validate capacity and integrity.
   - Measure read success, latency percentiles, false/duplicate IDs, manual interventions, and sustained throughput with representative prepared feeding.

### Evidence

- Raw reader/vendor-software records with tag ID, read count, RSSI, antenna/channel, and failed/successful latency.
- Aligned MQTT and RCS records for parcel association, first-segment hold/release, handoff, and admission of the next code.
- Before/after reader position, angle, distance, power, polling, firmware, and configuration snapshots.
- Controlled repeated matrix across tag lot, orientation, package edge/height, material, metallic content, speed, and transfer path.
- Post-change read-rate and latency distributions, duplicate/false-read checks, manual-intervention count, and sustained contractual-throughput result.

### Exclusions

- Do not merge this pre-acquisition branch with scan-success/`0x02`/position-threshold failures.
- Do not call RCS scheduling the primary cause before proving that the reader acquired and associated a code.
- Do not accept fixed dwell as a repair if edge/orientation cases remain unreadable or throughput falls.
- Do not promote tag quality, garment material, or silver thread to root cause without a controlled sample matrix.
- Do not generalize one unsuccessful reader-angle change; capture effective geometry and field coverage for the installation.
- Do not infer RFID state, exact delay, speed, or read success from package motion or operator contact alone.
- Do not call closure from an operationally improved source statement or a throughput result below the contractual target.

### Examples

- `s321-pt-0138`: the source reports static/top-down success and delayed horizontal transfer, an unsuccessful angle change, and improved containment after moving the read gate to the first/throwing segment. This supports the read-window and hold-before-release workflow, not a confirmed physical root cause.

- `s321-pt-0138`: tag/inlay quality, material coupling, effective field geometry, exact read latency, MQTT/RCS ordering, post-change reliability, and the `1200 items/hour` target remain unproven.
