# M143 Troubleshooting Playbook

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

## Full-box Light Strip Unbound Trolley

Knowledge file: `docs/m143/knowledge/full-box-light-strip-unbound-trolley.md`

### First Checks

1. Prove baseline control first.
   - If WLED presets do not light, diagnose WLED device, power, network, preset ID, or API.
   - If presets and generic UI trigger are normal, do not start with hardware replacement.
2. Preserve wall/cell scope.
   - Record wall `B0` and affected cells such as `B0-1` through `B0-5`.
   - Compare with A wall/B2 wall or other cells only after B0 evidence is preserved.
3. Inspect line-rod cart binding.
   - Missing cart binding can leave a full-box event without a resolved physical target.
   - The event may execute and temporarily set a color, then clear to off because target/cart mapping is absent.
4. Inspect workflow target resolution.
   - Compare full-box event payload, wall/cell ID, trolley/cart ID, WLED device ID, and preset/color command.
   - Check whether first and second full-box events use different states or cleanup paths.
5. Verify after binding.
   - Bind the line-rod cart.
   - Trigger first and second B0 full-box events and confirm the intended state persists.

### Evidence

- Binding/config export showing B0 wall/cell to line-rod cart mapping before and after correction.
- WLED preset list and device ID mapping.
- Full-box event logs for first and second trigger, including wall/cell/cart target and WLED command result.
- Video/frame sequence showing red-to-off transition and post-binding retest.
- Confirmation whether other walls/cells share the same missing binding.

### Exclusions

- Do not replace WLED/light-strip hardware if manual preset and generic UI light-up are normal.
- Do not classify as generic WLED preset error if the preset works outside the B0 full-box workflow.
- Do not diagnose full-box sensor failure if the UI event is triggered and the visible issue is the light state after the trigger.
- Do not close from binding alone; retest first and second B0 full-box triggers.

### Examples

- `m143-pt-0121`: WLED presets and UI-triggered full-box light-up are normal, but B0 wall first full-box trigger turns the light strip off and second trigger changes red to off. Source analysis says `没绑线棒车`. Local layout image highlights B0-1 through B0-5; local video representative frame shows the physical light-strip scene.

- `m143-pt-0121`: no raw binding export, WLED preset mapping, event logs, frame-by-frame red-to-off video extraction, fix, or post-binding retest is local.
