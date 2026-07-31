# M137 Light-curtain Recovery With Stale Logical Ownership

source_set: `1 reviewed M137 field incident`
case_count: 1
status: runtime guidance for safety-light-curtain recovery where alarm clear is followed by stale robot, parcel, or grid ownership and feeder starvation

## Symptoms

- A parcel at the lift module triggers a safety-light-curtain / `安全光栅` alarm.
- After alarm acknowledgement or clear, a robot remains occupied and cannot accept a new parcel task.
- Robot current task, parcel ownership, grid task/reservation, station state, or lift state may disagree.
- Repetition can consume every eligible robot and stop feeder assignment.
- Restart may appear to recover service, but it does not prove that persisted and physical state were reconciled.

## Fault Tree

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

## Diagnostic Rules

- `RULE-state-separation`: never infer lift readiness from alarm acknowledgement; require raw sensor, latch, clear, obstruction, homing/readiness, and motion-permit evidence.
- `RULE-incident-snapshot`: freeze affected assignment and capture the full incident tuple before any cleanup mutation.
- `RULE-resume-or-abort`: choose exactly one generation-scoped path. Resume retains ownership and continues the same task; abort safely disposes or quarantines the physical parcel before releasing ownership.
- `RULE-atomic-compensation`: reconcile robot task, parcel owner, grid reservation, station/lift state, and pending scheduler work atomically or through an idempotent saga with explicit partial-failure recovery.
- `RULE-starvation-reconciliation`: when no robot is available, list per-robot rejection reasons and unresolved incident generations before treating feeder stop as an independent fault.
- `RULE-restart-not-proof`: restart is a workaround and an evidence point, not proof of correct cleanup or causal closure.
- `RULE-acceptance-matrix`: test real trigger, alarm clear while lift remains unready, retryable feeder-only error, lift-unavailable abort, duplicate callbacks, partial commit, process restart, one-robot and all-robot starvation, physical parcel disposition, safe release, new assignment, and feeder self-recovery.

## Evidence Needed

- Raw light-curtain input, alarm latch, acknowledgement, clear, obstruction, lift state, readiness, and motion-permit transitions.
- RCS/scheduler event timeline with site, lift, robot, parcel/barcode, current task, grid task/reservation, operation ID, recovery generation, and per-robot eligibility reason.
- Before/after database and cache snapshots for robot task, parcel ownership, grid reservation, station/lift state, and pending events.
- Physical parcel position or disposition at trigger, recovery decision, cleanup commit, and resource release.
- Recovery code diff plus build, configuration, deployment, and active-process identity.
- Repeated acceptance runs with a declared workload, event permutations, pass criteria, and results.

## Logs And Files To Inspect

- Search terms: `安全光栅`, `光幕触发`, `提升模组无法运行`, `alarm clear`, `lift ready`, `robot occupied`, `current task`, `parcel owner`, `grid task`, `reservation`, `recovery generation`, `compensation`, `idempotent`, `no eligible robot`, `feeder stop`.
- Align sensor/controller, scheduler, database/cache, and physical observations on one timeline.
- Compare entity versions before mutation, after each commit, after retry, and after restart.

## Likely Causes

- A feeder-continuation branch was applied to an event where the lift or physical parcel was not safe to continue.
- Recovery cleared or retained only one entity while robot, parcel, grid, station, and pending-event ownership remained inconsistent.
- Duplicate, late, or partially committed recovery callbacks recreated stale occupancy.
- Alarm acknowledgement was treated as physical readiness.

These are diagnostic branches, not confirmed causes without synchronized logs and state snapshots.

## Exclusion Checks

- Do not clear robot, parcel, or grid ownership before physical parcel disposition and lift readiness are known.
- Do not treat alarm clear, popup dismissal, or a green UI indicator as lift readiness.
- Do not replace the light-curtain sensor solely because it triggered; first establish whether the obstruction was real and whether recovery state converged.
- Do not normalize restart as the fix or infer persisted-state correctness from restart success.
- Do not treat a source note such as `已验证通过` as code, deployment, or repeat-acceptance proof.
- Do not interpret “same processing flow” literally when source wording also requires a different ownership outcome.
- Do not route to disabled-grid shutdown or ALLCAN-DM calibration unless their defining symptoms and evidence are present.

## Confirmed Examples

- No root cause or corrected implementation is independently confirmed by raw logs, state snapshots, code, and repeated acceptance evidence.

## Unresolved Examples

- One reviewed M137 field record reports a light-curtain event followed by stale robot/grid occupancy, fleet starvation, and restart recovery. Its video confirms the M137-SITE-1 field context, a parcel/tray at the equipment, an unreadable dialog, and a robot/grid overview, but it does not prove exact alarm text, task IDs, cleanup, or recovery. The source's proposed cleanup and `已验证通过` follow-up remain source claims.

## Specialist Routing

- Start with `scheduler-traffic` for incident ownership, task/grid/parcel reconciliation, assignment starvation, compensation atomicity, and replay.
- Add `embedded-software` for sensor, latch, alarm-clear, controller readiness, motion-permit, and recovery-generation semantics.
- Add `vision-media` for physical parcel position, obstruction, lift state, and UI evidence boundaries.
