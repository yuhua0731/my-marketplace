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

## Full-box Light Strip Target Binding And State Clear

Knowledge file: `docs/m143/knowledge/full-box-light-strip-unbound-trolley.md`

### First Checks

1. Prove the global control baseline.
   - Confirm the target strip can display more than one color and neighboring
     strips remain powered.
   - If direct WLED control fails too, branch to device, power, network, preset
     ID, or API delivery.
2. Separate trigger receipt from resulting state.
   - A trigger-correlated color/off change means some response occurred; it
     does not prove the correct physical target or persistent state resolved.
   - Capture backend receipt before calling the sensor healthy.
3. Resolve the complete target graph.
   - Check `wall/cell -> line-rod cart -> WLED endpoint -> preset/state` using
     stable IDs.
   - A highlighted wall/cell screenshot does not prove cart binding.
4. Compare event lifecycle and cleanup.
   - Diff first/second trigger payloads, target IDs, command/ack, timeout, state
     owner, and cleanup/clear operation.
   - Transient red followed by off can be a state-clear path as well as an
     unresolved target.
5. Verify any binding diagnosis.
   - Save before/after binding evidence.
   - Replay both triggers and confirm the documented expected state persists.

### Evidence

- B0 wall/cell -> line-rod cart -> WLED endpoint/preset binding export before
  and after correction.
- First/second full-box event payloads, target-resolution trace, WLED
  request/response, and cleanup/state-transition log.
- Exact mapping between physical strip and B0 cell.
- Expected persistent state after each event.
- Post-change two-trigger video and a recurrence window.

### Exclusions

- Do not replace the light strip first when the same strip displays green and
  red and neighboring strips remain lit.
- Do not call this a generic preset failure solely from the B0 workflow when
  direct/generic UI control works.
- Do not call the sensor completely dead when its interaction is followed by a
  visible state change; still verify backend receipt.
- Do not treat a highlighted B0 layout image as proof of missing binding.
- Do not close from `没绑线棒车` alone; require a binding diff and both
  post-change trigger tests.

### Examples

- `m143-pt-0121`: revision 138 reports normal WLED preset/generic UI control
  and B0-specific first-off/second-red-to-off behavior. The original video
  shows the upper strip green before the first interaction, off afterward,
  red after the second interaction through 20.1s, and off at 20.2s while
  neighboring visible strip states remain unchanged.

- `m143-pt-0121`: source analysis says `没绑线棒车`, but there is no
  binding/config export, event/command/cleanup log, exact physical-to-logical
  strip mapping, expected-state definition, applied fix, or post-binding
  retest. The first exact switch frame is also hidden by camera movement.
