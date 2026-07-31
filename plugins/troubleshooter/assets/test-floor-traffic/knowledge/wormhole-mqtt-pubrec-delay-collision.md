# Wormhole MQTT PUBREC Delay Collision

## Symptoms

- An OmniFlow Ant appears to execute a command too slowly before a traffic collision, while robot-side MOVE trajectories still match planned duration.
- Local command completion is generated, but RMS/RCS visibility is delayed and the next command set arrives late.
- Wormhole/NXP output contains `timeout or error during PUBREC wait`, failed QoS2 publish attempts, increasing retries, or a later burst of PUBCOMP work items.
- Physical contact may occur while upstream still shows stale `PROCESSING`; this is a collision-risk pattern, not proof that MQTT delay alone caused the collision.

## Fault Tree

1. Separate physical motion from control-plane visibility.
   - Align RMS creation, robot receipt, `Trajectory_completed`, local terminal generation, QoS2 acknowledgement, broker/RCS visibility, scheduler occupancy, and video.
   - If MOVE `elapsed_minus_planned` is near zero, reject slow drive execution as the primary explanation for a long upstream status interval.
   - Identify every command in the set. A later SPIN or handling action may gate completion even when the first MOVE is normal.
2. Confirm the delayed QoS2 completion path.
   - Search the exact terminal payload for PUBLISH, PUBREC, PUBREL, PUBCOMP, message IDs, retry count, inflight queue, and acknowledgement bursts.
   - `PUBREC wait` timeout plus increasing retries proves completion-visibility risk, but does not by itself identify broker, network, client queue, or CPU ownership.
   - A later PUBCOMP burst is queue/ack-backlog evidence; correlate each ID with broker pcap before assigning root cause.
3. Check Wormhole processing and clock behavior.
   - Compare outer/Wormhole timestamp, UPTIME, and NXP internal bracket timestamp across the exact wait.
   - Cross-clock divergence with continuing heartbeat and position logs prioritizes communication work queue, logging, scheduling, and time-source checks rather than motion tuning.
   - Require measured CPU/load/thread/queue evidence before calling high CPU confirmed.
4. Check scheduler stale-state safety.
   - Delayed terminal status can leave upstream occupancy unknown while the robot is physically in or near a conflict segment.
   - Retain reservation/occupancy and block conflicting admission until trusted completion and physical clearance are confirmed.
   - Verify whether a follower was admitted from actual reservation state, optimistic theoretical timing, stale status, or another independent fault.
5. Align physical contact and identity.
   - Use video for visible contact and timing, and whiteboards/photos for post-event geometry only.
   - Require readable dynamic labels or an independently verified dynamic-to-physical serial map before assigning participants or first-contact order.
6. Separate post-impact consequences from initiating faults.
   - Expected-state mismatch, orientation displacement, or NoRead beginning after visible contact is downstream state/recovery evidence.
   - Search the remaining log for explicit episode recovery; do not promote a post-contact localization symptom into the initiating DM branch.

## Evidence Needed

- Robot NXP/Wormhole log spanning command receipt, each action, local terminal generation, QoS2 retries/acks, next command receipt, and post-event state.
- RMS/Kafka/RCS exported status records for the same command labels, with payload and processing timestamps.
- Raw pcap and broker/client logs for exact QoS2 PUBLISH/PUBREC/PUBREL/PUBCOMP message IDs.
- Wormhole CPU/load/thread scheduling, MQTT work-queue, inflight, queued, and dropped-message metrics.
- Scheduler/RCS/SAS reservation, occupancy, conflict-zone, route-release, and follower-admission trace.
- Both robots' command/pose logs, dynamic-to-physical identity mapping, and synchronized monitoring video.
- Post-event pose/barcode recovery, corrective action, loaded traffic rerun, and recurrence result.

## Logs And Files To Inspect

- Search terms: `PUBREC`, `failed to mqtt publish`, `qos: 2`, `retries:`, `pubcomp work item`, `Trajectory_completed`, `elapsed_minus_planned`, `robotCommandLabel`, `PROCESSING`, `COMPLETE_SUCCESS`, `EXPECTED_STATE_NOT_MATCH`, and `NoRead status recovered`.
- Preserve QoS2 message IDs across timeout, retry, delayed acknowledgement, and broker-side records.
- Compare local motion completion with upstream payload time and RCS processing time; do not treat the whole `PROCESSING -> COMPLETE_*` interval as physical movement.
- In scheduler logs, inspect reservation retention/release, stale robot state, conflict admission, and fallback behavior when terminal status is late or unknown.

## Likely Causes

- MQTT client acknowledgement/work-queue processing stalls while robot motion and heartbeat handling continue.
- Broker or network path delays PUBREC/PUBCOMP progress for QoS2 terminal messages.
- Wormhole scheduling, logging, or time-source behavior delays completion visibility; high CPU is only one unverified sub-branch.
- Scheduler handles late/unknown completion non-conservatively and permits a conflicting approach before trusted clearance.
- An independent follower, localization, or route fault remains possible until both robots and scheduler reservations are aligned.

## Diagnostic Rules

- A normal local trajectory plus delayed upstream terminal status routes first to MQTT visibility and scheduler stale-state safety, not drive tuning.
- A QoS2 PUBREC timeout is direct client-side handshake evidence, not direct proof of high CPU, broker overload, packet loss, or scheduler fault.
- Multiple delayed PUBCOMP work items arriving together increase suspicion of acknowledgement/work-queue backlog; ownership remains open without broker/client metrics.
- Keep the robot's conflict occupancy conservative while terminal state is delayed or unknown.
- Video contact does not prove participant labels or the causal route decision.
- Post-contact expected-state mismatch and persistent NoRead constrain recovery; they do not establish the initial collision cause.

## Exclusion Checks

- Do not classify as motion slowness when reviewed MOVE elapsed time matches plan.
- Do not call Wormhole CPU high load confirmed without CPU/load metrics.
- Do not name broker, network, or MQTT client as root cause from client-side PUBREC timeout alone.
- Do not call scheduler fault confirmed without reservation/admission evidence.
- Do not identify collision participants or order from unreadable video or an unmapped post-event whiteboard.
- Do not classify initiating DM-camera/link loss from NoRead or state mismatch that starts after physical contact.
- Do not claim recovery from MQTT acknowledgement alone; require valid pose/localization, end-to-end timing, traffic-safety validation, and recurrence-free replay.

## Confirmed Examples

- `test-floor-traffic-pt-0106`: A3771 label-1 and label-3 MOVE each complete locally in `3.170s` versus `3.162s`. Label-2 is a SPIN and completes in `2.110s` versus `2.000s`, then two QoS2 PUBREC waits fail for message IDs `39896` and `47964` with retries one/two.
- `test-floor-traffic-pt-0106`: PUBCOMP work items for the timed-out IDs and three additional IDs arrive in a burst at internal `21:14:51.198-51.289`; label-3 is parsed later. Upstream label-3 remains incomplete until `00:29:10.511Z`, while video shows unlabeled physical contact around camera `08:29:05`.
- `test-floor-traffic-pt-0106`: after the contact window, A3771 reports expected-orientation mismatch and the same NoRead episode continues to log end at `220250` occurrences without recovery.

## Unresolved Examples

- `test-floor-traffic-pt-0106`: no A3766 command/pose log, scheduler reservation/admission trace, raw pcap, broker log, MQTT queue metric, CPU/load metric, or dynamic identity map is available. The proven result is QoS2 completion-visibility lag plus physical contact in the same window; end-to-end collision causation and component ownership remain unconfirmed.

## Specialist Routing

- `network-infra`: MQTT QoS2 handshake, message IDs, broker/client path, inflight queues, pcap, and status latency.
- `scheduler-traffic`: stale terminal state, reservation retention/release, conflict admission, and fail-safe occupancy.
- `embedded-software`: NXP/Wormhole command lifecycle, work queues, clock divergence, and post-event state.
- `vision-media`: physical contact timing, post-event geometry, identity limits, and clock alignment.
