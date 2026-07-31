# Ant Rotation Timeout With Unverified Collision Escalation

source_set: `test-floor-traffic-pt-0007`
case_count: 1 OmniFlow second-floor Ant dense-traffic case
status: runtime rules for a source-reported multi-robot collision after an A2044 rotation timeout; collision chronology, timeout cause, firmware causality, network contribution, repair, and closure remain unconfirmed

## Symptoms

- The source reports a local `2026-03-25 10:16` second-floor collision involving `A2044`, `A2048`, and `A3778`.
- It says `A2044` stalled on rotation, a rear robot hit it, and front-side `A2048` also collided after rotating.
- A source-embedded structured record says command `A2044-S42323-2026-03-25T02:11:58.570Z-command-label-3` for task `A2044_Task_20260325021157556516` reached `COMPLETE_FAILURE` at `2026-03-25T02:12:19.720Z` with `[WARNING]1202#DIFF402_ERROR#MOVER_MOTOR#motion timeout`.
- The command-label and terminal timestamps are `21.150s` apart.
- The source action updated two Ant NXP firmwares to `v0.7.0-22-g4268900`; it supplies no post-update result.

## Evidence Boundary

- Time sources do not yet form one proved chronology. The command interval is local `10:11:58.570-10:12:19.720` after UTC+8 conversion. The complete monitoring clip shows camera time `10:11:56-10:12:42`. The narrative and ping excerpts use `10:16`, and the device-list screenshot is updated at `14:10:16`.
- The monitoring clip has 1,414 decoded frames over `47.133s`. Full-span and dense event-window review shows moving Ant traffic, including an unlabeled blue robot crossing the foreground during the command interval. It does not show readable robot labels or an unambiguous source-named collision sequence. Its audio track is digital silence.
- The whiteboard contains one post-event image and source-authored labels `A2044`, `A2048`, and `A3778`. It supports the annotated final-position claim but does not independently prove robot identity, movement direction, first contact, or event order.
- Seven ping excerpts each contain 61 successful one-second records from `10:16:00` through `10:17:00`, with no missing row in the displayed window. The repeated fields are `2%` for `10.0.64.126/127`, `44%` for `10.0.64.142/143` and `10.0.64.122/123`, and `0%` for AP `10.0.64.51`.
- The repeated percentage may be a cumulative logger counter that began before the excerpt. Without invocation, counter start/reset, and raw missing-reply records, it is not an incident-window loss measurement.
- The `14:10:16` device screenshot directly shows `A2044` and non-incident `A2046` on NXP `v0.7.0-20-ga0d677d`; visible surrounding rows, including `A2048` and `A3778`, show `v0.7.0-22-g4268900`. Generated image alt text misreads versions and MACs and is not evidence.

## Fault Tree

1. Establish one timebase before joining evidence.
   - Record timezone, clock owner, offset, and uncertainty for command JSON, camera overlay, narrative, ping logger, scheduler, Wormhole/NXP, and screenshot.
   - Determine whether `10:16` is collision time, report time, a rounded value, or a clock offset from the `10:12` command/video evidence.
2. Diagnose the first concrete command failure.
   - Start from A2044 `COMPLETE_FAILURE` and `DIFF402_ERROR#MOVER_MOTOR#motion timeout`, not from generic collision or packet loss.
   - Recover target/current angle, pose, trajectory, rotation start, encoder, motor current/torque, drive state, alarm, timeout threshold, obstacle, traction, mechanical resistance, and controller state.
   - A terminal command record proves an outcome at that layer; it does not identify motor, drive, NXP firmware, mechanics, or command-delivery ownership.
3. Test firmware/version causality with a cohort.
   - Compare A2044 and A2046 on `v0.7.0-20-ga0d677d` against A2048/A3778 and same-workload known-good robots on `v0.7.0-22-g4268900`.
   - A2046 is a same-version non-incident control unless its workload or logs show an equivalent timeout.
   - Require exact firmware diff, effective configuration, rollout identity, pre/post timeout rates, and same-path controlled retest.
4. Recompute network visibility in the event window.
   - Count sent, received, missing, duplicate, and late ping samples from raw logs instead of copying a repeated aggregate percentage.
   - Align robot-interface ping, Wormhole/NXP heartbeat, MQTT enqueue/QoS, broker ingress, and RCS/RMS consumption.
   - Continuous ICMP replies do not prove MQTT or scheduler-state health; an aggregate loss field does not prove loss during displayed successful rows.
5. Verify the stalled-robot traffic barrier.
   - From first physical non-completion or terminal failure, preserve A2044 occupancy and every conflict segment until a conservative, evidence-backed release.
   - Trace command status generation/delivery, heartbeat freshness, reservation ownership, route release, conflicting dispatch, stop/bumper events, and safe recovery for A2044/A2048/A3778.
6. Reconstruct physical collision order independently.
   - Use label-mapped synchronized video or robot pose/bumper/command logs.
   - Treat the whiteboard labels and rear/front narrative as source claims until corroborated.
7. Keep alternate timeout branches open.
   - Obstruction, wheel slip/traction, drive or motor fault, encoder/angle divergence, controller overload, CAN state, localization, and mechanical interference remain evidence-gated alternatives.

## Diagnostic Rules

- `timebase before causality`: never join camera, command, ping, scheduler, and narrative events until clock ownership and offset are explicit.
- `terminal outcome boundary`: `COMPLETE_FAILURE` plus `motion timeout` is a command outcome, not a root-cause component diagnosis or proof that upstream services observed it promptly.
- `windowed ping accounting`: recompute exact event-window sample counts and missing replies; keep cumulative percentage semantics separate.
- `firmware cohort`: version skew plus an upgrade action is a hypothesis. Same-version non-incident controls, firmware diff, recurrence statistics, and controlled pre/post testing are required for causality.
- `stalled occupancy invariant`: when physical state is failed or unknown, retain occupied/conflict reservations until conservative recovery evidence exists.
- `annotation boundary`: source-authored labels identify intended interpretation, while original pixels prove only visible geometry; generated alt text is not a version or identity source.
- `collision sequence`: participant names and final positions do not prove first stop, first impact, direction, or secondary barrier behavior.
- `repair acceptance`: repeat the original rotation geometry and dense-traffic load in both directions on affected and control robots; record command duration, target/current angle, encoder, current/torque, timeout/alarms, heartbeat/MQTT delivery, reservation retention, forced-stall containment, collision-free cycles, and recurrence observation. Predeclare the workload, cycle count, observation window, and pass/fail rule from the release plan; do not invent a minimum cycle or duration when the case supplies none.

## Evidence Needed

- Raw A2044 command/NXP/drive logs spanning at least local `10:11:50-10:16:30`: command receive, state transitions, target/current angle, encoder, current/torque, drive alarm, timeout threshold, position, obstruction, and recovery.
- Authoritative mapping from command UTC, camera overlay, ping logger, scheduler/RMS, Wormhole/NXP, and narrative clocks, including timezone and offset.
- Raw ping invocation and complete logs with counter start/reset semantics and missing-reply rows, plus robot-side heartbeat/MQTT and packet capture where available.
- Scheduler/RMS command-status, occupancy, reservation, conflicting-route admission, bumper/stop, and recovery records for A2044, A2048, and A3778.
- NXP `v0.7.0-20-ga0d677d -> v0.7.0-22-g4268900` changelog/diff, package/config identity, A2046 comparison, rollout record, and pre/post timeout statistics.
- Label-readable or independently mapped camera frames covering the first stop and each impact.
- Controlled post-update rotation, dense-traffic, forced-timeout, reservation-retention, and recurrence test report.

## Logs And Files To Inspect

- Failed command lifecycle and A2044 robot-side NXP, drive, encoder, motor, alarm, and motion traces.
- Complete camera recording with camera identity and clock mapping; original whiteboard image plus annotation nodes.
- Raw ping logs and invocation, Wormhole/NXP heartbeat, MQTT QoS, broker/RCS/RMS timestamps, and packet captures.
- Scheduler reservation, occupancy, conflicting-dispatch, bumper, safety-stop, and recovery state.
- Device inventory, firmware packages/configuration, changelog/diff, rollout audit, same-version controls, and post-update results.
- Search terms: `A2044`, `A2048`, `A3778`, `A2046`, `A2044-S42323-2026-03-25T02:11:58.570Z-command-label-3`, `A2044_Task_20260325021157556516`, `COMPLETE_FAILURE`, `DIFF402_ERROR`, `MOVER_MOTOR`, `motion timeout`, `21.150s`, `10:11:56`, `10:12:19.720`, `10:16`, `v0.7.0-20-ga0d677d`, `v0.7.0-22-g4268900`, `cumulative ping loss`, `occupied segment`.

## Likely Causes

- Supported failure branch: A2044 did not complete the source-named rotation command and a terminal motion-timeout record was generated.
- Open controller/drive/mechanical branch: the timeout may arise from NXP motion control, motor/drive state, encoder/angle divergence, obstruction, traction, or mechanical resistance.
- Open firmware branch: A2044 used an older NXP build and the source upgraded it, but A2046 used the same old build without a reported incident and no diff/retest exists.
- Open escalation branch: scheduler or status visibility may have failed to contain a stalled robot, but no reservation or conflicting-dispatch evidence is available.
- Network causality is not established. The displayed ping window has a reply for every shown second, while the repeated loss percentages lack counter semantics.
- Exact collision order, root cause, repair effectiveness, and closure are unknown.

## Exclusion Checks

- Do not call `44% loss` the `10:16:00-10:17:00` window loss when all 61 displayed seconds contain replies and counter semantics are missing.
- Do not use continuous ping replies to exclude MQTT, heartbeat, command-status, or reservation-visibility faults.
- Do not call AP/backbone failure from robot-row aggregate fields when the AP excerpt is continuous and no shared carrier/topology event exists.
- Do not call NXP firmware the root cause or the upgrade a fix without diff, same-workload controls, and post-update recurrence evidence.
- Do not identify robots or collision order from the unlabeled monitoring clip.
- Do not promote whiteboard text labels or generated alt text to independent identity, timestamp, or causal evidence.
- Do not assume the `10:12` command/video and `10:16` narrative/ping evidence are synchronized.
- Do not route to reboot, DM-camera loss, CAN, or pure scheduler cause without their own preceding evidence.
- Do not invent a minimum cycle count, soak duration, or zero-recurrence confidence from this case; the source contains no acceptance threshold.
- Do not claim the case repaired, verified, or closed.

## Confirmed Examples

- None. The case confirms a rotation-command terminal failure pattern and a required stalled-robot containment workflow, not a confirmed component root cause.

## Unresolved Examples

- `test-floor-traffic-pt-0007`: source reports an A2044 stall and A2048/A3778/A2044 collision chain. A2044's structured command record ends in motion timeout after `21.150s`; video overlaps that command interval but not the reported `10:16` time, and source-visible media does not prove collision order. The displayed ping rows are continuous despite repeated aggregate loss fields. A2044 and A2046 share the older NXP build, and no firmware diff or post-update result is present.

## Specialist Routing

- Start with `robot-motion` and `embedded-software` for A2044 command geometry, motion lifecycle, NXP/drive state, encoder/current/torque, timeout, and firmware cohort.
- Add `scheduler-traffic` for status propagation, occupied/conflict reservation retention, conflicting dispatch, and safe recovery after the stall.
- Add `network-infra` for raw ping-counter semantics, heartbeat/MQTT visibility, and path-localized packet evidence.
- Add `vision-media` for camera-time mapping, original-versus-annotation boundaries, label mapping, and physical sequence.
- Add `can-bus` only when event-local drive/CAN state or capture is available.
