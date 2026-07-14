# Omnistorage Mini Test Troubleshooting Playbook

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

## RCS Mode Switch Preset To Work Mode Display Mismatch

Knowledge file: `docs/omnistorage-mini-test/knowledge/rcs-mode-switch-preset-to-work-mode-display-mismatch.md`

### First Checks

1. Confirm both mode domains.
   - Preset plan and work mode are separate inputs.
   - In `omnistorage-mini-test-pt-0043`, the preset plan should become `上包不扫码模式[测试模式2]`, while work mode becomes `标准模式`.
2. Check display mapping.
   - If UI maps `标准模式` directly to production mode, it may ignore the preset plan's no-scan/test-mode context.
   - If UI cache is stale, it may show the previous or default display label after a successful switch.
3. Check runtime persistence.
   - Compare API response, persisted config, runtime execution mode, and UI label.
   - A success toast only proves the switch command completed; it does not prove all displayed mode fields refreshed correctly.
4. Fix branch.
   - Display mode should derive from the correct combined state or authoritative runtime field, not from work-mode enum alone.
   - Regression must cover preset-plan test mode 3 -> test mode 2 and work-mode preset actuator -> standard.

### Evidence

- Frontend/backend logs for preset-plan switch, work-mode switch, API response, and UI refresh.
- DB/config snapshots for preset plan, work mode, display mode, and runtime execution mode before/after switch.
- Source code/diff for mode mapping and display label calculation.
- Post-fix retest proving the UI displays `上包不扫码模式[测试模式2]` or the correct no-scan feeding label after switch.

### Exclusions

- Do not diagnose scanner/RFID first; the source symptom is mode label mismatch after RCS configuration switch.
- Do not treat success toast as complete verification; check the post-switch displayed mode and persisted runtime mode.
- Do not collapse `标准模式` into `生产模式` without checking the active preset plan.
- Exclude this branch only after proving preset plan, work mode, runtime mode, and UI label are all consistent.

### Examples

- `omnistorage-mini-test-pt-0043`: source says preset plan switches from external-task test mode 3 to no-scan feeding test mode 2, and work mode switches from preset actuator mode to standard mode. After switch, UI displays production mode rather than no-scan feeding mode. Local video frames show the switch workflow and success toast.

- `omnistorage-mini-test-pt-0043`: no raw logs, DB/config snapshots, source diff, or post-fix retest are local. Video confirms the UI workflow context but not the internal mapping source.
