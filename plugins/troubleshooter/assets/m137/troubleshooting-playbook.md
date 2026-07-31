# M137 Troubleshooting Playbook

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

## M137 ALLCAN-DM Center Offset After Mainboard Replacement

Knowledge file: `docs/m137/knowledge/allcandm-center-offset-default-after-mainboard-replacement.md`

### First Checks

1. Configuration migration or calibration loss after hardware replacement.
   - Compare the project baseline with the stored and effective ALLCAN-DM center-offset values.
   - Confirm that the active process and board loaded the intended configuration.
2. Vision/localization instability.
   - Align DM frames, decode quality, center error, scan updates, target pose, and actual pose around station arrival.
   - Determine whether loss or bias caused a corrective motion after arrival.
3. Forced-discharge command or state transition.
   - Reconstruct the exception, forced-discharge command, station target, and motion-state sequence.
   - Separate commanded lateral motion from localization correction.
4. Physical station or lift alignment.
   - Measure robot-to-lift geometry and final tolerance only after target pose and effective calibration are known.
5. Configuration application or communication.
   - Use embedded/CAN evidence only to verify config loading, ALLCAN-DM telemetry, or communication state; ALLCAN naming alone does not prove a CAN fault.
6. Media attribution.
   - Global video motion without a fixed reference can come from camera movement, stabilization, robot/platform motion, or a combination.

### Evidence

- Previous calibrated, reset/default, stored, and effective center-offset values plus configuration key/path.
- DM image/decode logs and scan-failure counters around `2026-06-11 10:59`.
- Robot target/actual pose, lateral correction, and localization/motion logs.
- RCS/RMS/WRS exception and forced-discharge command timeline.
- Mainboard ID, replacement record, software image, and config-restore checklist.
- Robot-to-lift alignment measurement and allowed tolerance.
- Fixed-reference pre/post video and repeated post-fix forced-discharge result.

### Exclusions

- Do not infer dirty floor-code contamination without DM imagery or scan evidence.
- Do not classify the case as generic CAN failure from stale metadata or the ALLCAN name.
- Do not mechanically realign the lift before verifying robot target/actual pose and effective DM calibration.
- Do not publish `10` pixels as a universal product setting.
- Do not claim the current MOV proves robot-only left movement, repeated oscillation, or its amplitude.
- Do not treat a source-reported successful setting change as full causal closure without before/after and repeated-run evidence.

### Examples

- `m137-pt-0154`: the source reports station-1 forced-discharge misalignment after mainboard replacement, attributes it to default ALLCAN-DM center offset, and says changing the setting to `10` pixels resolved the issue. Full-span video review supports a station/conveyor motion event but does not independently prove the configuration cause, robot-only lateral motion, or repeated oscillation.

- `m137-pt-0154`: exact previous/default/effective values, DM decode evidence, target/actual pose, measured alignment, camera-motion attribution, semantic audio, and repeated post-fix acceptance remain unavailable.

## M137 Light-curtain Recovery With Stale Logical Ownership

Knowledge file: `docs/m137/knowledge/safety-light-curtain-recovery-task-state-not-cleared.md`

### First Checks

1. Reconstruct the episode before changing state.
   - Keep raw light-curtain input, alarm latch, acknowledgement/clear, lift readiness, parcel position, robot task, parcel owner, grid reservation, assignment eligibility, and feeder recovery as separate timestamped facts.
   - Alarm clear is an operator/software state transition; it is not proof that the obstruction is gone or the lift can move.
2. Classify the recovery branch.
   - Retryable feeder-only exception with a runnable lift: retain the same ownership generation and resume only after all resume guards pass.
   - Lift-unavailable or unsafe physical state: freeze new assignments and enter an abort/compensation branch.
   - The reviewed source describes these branches ambiguously; do not copy “same processing flow” without defining the different terminal outcome.
3. Reconcile physical and logical ownership.
   - Capture one incident tuple: site, lift, robot, parcel/barcode, current task, grid task/reservation, state versions, and recovery generation.
   - Determine whether the parcel remains on the robot, belt, lift, or an exception location before releasing logical resources.
4. Audit compensation atomicity and replay.
   - In the abort branch, reconcile robot task, parcel ownership, grid task/reservation, station/lift state, and pending scheduler event as one idempotent operation.
   - Record each entity's before/after version. Reject stale callbacks and rerun reconciliation after partial commit, timeout, or process restart.
5. Audit starvation propagation.
   - A fleet with no eligible robot may be downstream of one or more unreconciled incidents.
   - Group occupied robots by incident generation and named rejection reason instead of clearing all occupancy blindly.
6. Audit restart behavior.
   - Compare volatile cache, persisted task/parcel/grid rows, controller readiness, and physical parcel position before and after restart.
   - Restart success can hide a missing cleanup branch or leave split-brain state.

### Evidence

- Raw light-curtain input, alarm latch, acknowledgement, clear, obstruction, lift state, readiness, and motion-permit transitions.
- RCS/scheduler event timeline with site, lift, robot, parcel/barcode, current task, grid task/reservation, operation ID, recovery generation, and per-robot eligibility reason.
- Before/after database and cache snapshots for robot task, parcel ownership, grid reservation, station/lift state, and pending events.
- Physical parcel position or disposition at trigger, recovery decision, cleanup commit, and resource release.
- Recovery code diff plus build, configuration, deployment, and active-process identity.
- Repeated acceptance runs with a declared workload, event permutations, pass criteria, and results.

### Exclusions

- Do not clear robot, parcel, or grid ownership before physical parcel disposition and lift readiness are known.
- Do not treat alarm clear, popup dismissal, or a green UI indicator as lift readiness.
- Do not replace the light-curtain sensor solely because it triggered; first establish whether the obstruction was real and whether recovery state converged.
- Do not normalize restart as the fix or infer persisted-state correctness from restart success.
- Do not treat a source note such as `已验证通过` as code, deployment, or repeat-acceptance proof.
- Do not interpret “same processing flow” literally when source wording also requires a different ownership outcome.
- Do not route to disabled-grid shutdown or ALLCAN-DM calibration unless their defining symptoms and evidence are present.

### Examples

- No root cause or corrected implementation is independently confirmed by raw logs, state snapshots, code, and repeated acceptance evidence.

- One reviewed M137 field record reports a light-curtain event followed by stale robot/grid occupancy, fleet starvation, and restart recovery. Its video confirms the M137-SITE-1 field context, a parcel/tray at the equipment, an unreadable dialog, and a robot/grid overview, but it does not prove exact alarm text, task IDs, cleanup, or recovery. The source's proposed cleanup and `已验证通过` follow-up remain source claims.

## M137 Shutdown Convergence With Disabled Grids And Load-complete State

Knowledge file: `docs/m137/knowledge/shuttle-mode-shutdown-disabled-grids-load-complete-state-gate.md`

### First Checks

1. Reconstruct the shutdown convergence barrier.
   - Capture shutdown request/generation, coordinator state, required terminal
     predicate, and one blocker reason for every robot.
   - Identify the exact robots that fail the barrier; do not infer them from a
     workstation package counter.
2. Check destination eligibility and topology.
   - Snapshot effective normal/abnormal grid enablement, robot layer, assigned
     shutdown target, candidate rejection reasons, and whether an abnormal
     grid is a legal shutdown destination.
   - Separate “no eligible destination” from “destination exists but arrival
     state is not normalized.”
3. Check mode-specific state semantics.
   - Verify the event-time mode and the robot/coordinator state contract for
     `装货完成`, `到达格口`, and `到达站点`.
   - Determine whether `装货完成` is a physical terminal condition, an
     operational task state, or merely a transient status in this build.
4. Check task, command, and physical safety state.
   - Prove no active/pending task, no command or acknowledgement in flight, no
     payload/ownership ambiguity, and a safe stationary physical pose.
   - A status field alone must not authorize an arrived-state substitution.
5. Check snapshot freshness and ownership.
   - Compare config version, mode, task ownership, robot telemetry, scheduler
     projection, and UI time. A stale or split snapshot can create either a
     false blocker or an unsafe false completion.
6. Check transition implementation and convergence.
   - Prefer an explicit shutdown-terminal equivalence predicate over mutating
     the robot's operational state solely to satisfy the coordinator.
   - If a state transition is required, scope it to the current shutdown
     generation and make it guarded, idempotent, auditable, and reversible on
     abort/restart.
7. Retain independent branches.
   - Robot offline, motion failure, power loss, network loss, emergency state,
     lock/reservation, and target rejection remain branches until their direct
     signals are checked.

### Evidence

- Shutdown/RCS logs from before the `13:13` request through terminal outcome,
  including request/generation ID, robot IDs, target selection/rejections,
  state transitions, and blocker reasons.
- Event-time effective mode and grid/layer configuration, including layers 37
  and 38, normal/abnormal grid semantics, version, consumer, and load time.
- Per-robot task/command/reservation/payload snapshot and physical position at
  one timestamp.
- Deployed state-machine contract and exact code/build/deployment evidence for
  any `装货完成` / `到达站点` equivalence.
- Post-change tests for enabled and disabled grids, idle and active tasks,
  commands in flight, unsafe/wrong positions, stale snapshots, duplicate
  shutdown requests, restart/reconnect, mixed robot states, backend/UI
  convergence, and recurrence.

### Exclusions

- Do not read the UI `0/2` supply counter as a two-robot arrival counter.
- Do not treat the chat statement as effective configuration or proof that the
  two blocking robots occupied layers 37 and 38.
- Do not diagnose power, reboot, network, or motion hardware without matching
  telemetry, command, heartbeat, voltage, or reset evidence.
- Do not equate an open abnormal grid with a legal shutdown position.
- Do not infer “no task” from `装货完成`; inspect active, pending, reserved, and
  in-flight ownership.
- Do not rewrite `装货完成` to `到达站点` outside the exact guarded shutdown
  context or before physical safety and state freshness are proven.
- Do not call the source proposal implemented, deployed, effective, safe,
  closed, or release-ready without code/build identity and post-change tests.

### Examples

- `m137-pt-0076`: direct evidence confirms that M137 still displayed
  `正在关机` at `13:15:24`, and a chat participant stated that two layers were
  disabled for project configuration. The source reports two robots missing
  shutdown positions and proposes a test-mode `装货完成` terminal equivalence;
  those causal and fix claims are not independently confirmed.

- `m137-pt-0076`: blocking robot IDs, effective configuration, runtime mode,
  target candidates, task/command state, physical pose, transition logs, code
  change, deployed build, shutdown outcome, and post-change retest are absent.
