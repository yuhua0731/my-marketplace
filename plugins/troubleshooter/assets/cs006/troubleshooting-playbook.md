# Cs006 Troubleshooting Playbook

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

## Mantis 1000W Xinliu Retrofit Following Error And Jitter

Knowledge file: `docs/cs006/knowledge/mantis-1000w-xinliu-retrofit-following-jitter.md`

### First Checks

1. Confirm retrofit scope before diagnosing a generic overload.
   - Preserve old/new motor model, reducer ratio, encoder resolution, drive parameters, wiring, and code branch.
   - `10:1` reducer ratio compatibility does not prove control compatibility.
2. Compare motor/drive parameterization.
   - Check electronic gear ratio, encoder direction/resolution, motor current/torque limits, speed/position loop gains, acceleration/deceleration, jerk profile, and following-error threshold.
3. Inspect paired-motor synchronization.
   - Capture actual/demand positions for both climb motors in the same timestamp window.
   - If positions diverge at high speed and still jitter at low speed, inspect dual-motor synchronization controller and mechanical load sharing.
4. Keep power-feed and mechanical branches as exclusions.
   - Rail power/capacitor voltage must still be measured, especially for upward climb.
   - Mechanical rail, chain, guide, coupling, or backlash issues need visual/current evidence before becoming primary.

### Evidence

- Raw NXP/node402/dual402/CAN logs around the following error.
- Drive parameter dump before and after 1000W Xinliu adaptation.
- Weichuang vs Xinliu motor and encoder specs, rated torque/current, inertia, pole pairs, and gear ratio confirmation.
- Paired motor actual/demand positions, velocity, current/torque, and following error during vertical motion.
- Video or frame sequence showing the abnormal jitter.
- Rail/supercapacitor voltage and current during the same vertical motion.
- Same-condition retest after parameter/tuning changes.

### Exclusions

- Do not assume `10:1` reducer ratio alone means retrofit compatibility.
- Do not route to `rail_power_zero` without rail/capacitor voltage or cabinet wiring proof.
- Do not classify jitter as mechanical jam without video/current/inspection evidence.
- Do not treat lowering speed/acceleration to `0.5` as a complete fix when jitter persists or the audit requirement is higher.
- Do not replace the motor before comparing parameters, logs, and synchronization evidence.

### Examples

- `cs006-pt-0003`: CS006-003 met Mantis 2.5 climb/horizontal `10:1` reducer ratio requirements, but the climb motor had been changed from Weichuang to `1000w 心流电机`. After code adaptation, vertical running at `1.5m/s`, acceleration `1.0m/ss`, produced climb-motor following error and two-motor position desynchronization. After torque analysis, reducing speed and acceleration to `0.5` still produced abnormal jitter. Local QuickLook thumbnail confirms the vertical Mantis test setup, but dynamic video details are not decoded locally.

- `cs006-pt-0003`: no raw drive/CAN logs, parameter dump, motor spec comparison, torque calculation, voltage/current waveform, decoded video frame sequence, or final retest result is local.

## Mantis Climb Overtorque From Zero Rail Power

Knowledge file: `docs/cs006/knowledge/mantis-climb-overtorque-rail-power-zero.md`

### First Checks

1. Confirm the load and motion profile.
   - Record load, direction, speed, acceleration, vertical distance, and whether capacitor lead-out or test wiring changed.
   - Upward climb under load is a stronger rail-power stress condition than descent.
2. Check external/rail power before motor replacement.
   - Measure rail-power voltage at the cabinet, rail, pickup, module input, and during climb.
   - Inspect cabinet neutral line, supply polarity, series-supply wiring, and rail pickup/contact.
   - If actual rail supply is `0V`, overtorque/following error is likely a consequence of supply collapse and capacitor depletion.
3. Correlate supercapacitor voltage with motor fault timing.
   - If capacitor voltage drops while current rises and motor reports overtorque/following error, treat power feed as the first branch.
   - Use raw NXP/CAN and waveform data when available to align voltage dip, torque warning, and fault reaction.
4. Verify after correction.
   - Correct neutral/polarity/rail-power wiring.
   - Repeat the same loaded upward climb and record rail voltage, capacitor voltage/current, and NXP/CAN logs.

### Evidence

- Raw NXP log around overtorque/following error.
- CAN/drive pcap/candump or fault frames around the climb fault.
- Oscilloscope waveform export for capacitor voltage/current and rail supply.
- Cabinet/rail wiring photos before and after correction.
- Measured rail-power voltage at cabinet output, rail, pickup, and module input.
- Same-condition retest after wiring correction: load, speed, acceleration, direction, voltage/current, and fault status.

### Exclusions

- Do not replace climbing motor, drive, or controller before verifying rail power and cabinet wiring.
- Do not treat `NODE402 OVERTORQUE` as proof of mechanical overload if rail supply is absent.
- Do not conclude CAN root cause from fault reaction screenshots without CAN frames.
- Do not use descent success to clear power-feed risk; upward loaded climb has different energy demand.
- Do not close without same-condition loaded upward climb retest after wiring correction.

### Examples

- `cs006-pt-0001`: CS006-001 tested a 35kg Mantis at `1.5m/s`, acceleration `1.0m/ss`, vertical displacement `0~6600mm`. Descent on `2026-04-02` did not show the issue; upward climb on `2026-04-03` emergency-braked and NXP reported motor following error. Local log screenshot shows repeated `NODE402 OVERTORQUE`, `dual402 following error`, and `FaultReaction`. Oscilloscope photo supports capacitor voltage dropping during climb. Source resolution found G-floor CS006 cabinet neutral not connected and two series `29V` rail supplies wired in opposite positive/negative directions, making actual rail power `0V`; after adjustment, later testing had no abnormality.

- `cs006-pt-0001`: no raw NXP log, CAN/drive trace, waveform export, wiring photos, exact rail voltage measurement record, or same-condition post-fix retest log is local.
