# Wormhole MQTT PUBREC Delay Collision

## Symptoms

- Second-floor OmniFlow Ant traffic test has a collision after one robot appears to execute a command "too slowly".
- Robot-side motion log shows `Trajectory_completed` elapsed time close to planned time, but RMS/Kafka command status is delayed by tens of seconds.
- NXP/Wormhole log contains `timeout or error during PUBREC wait`, `failed to mqtt publish. qos: 2`, and retry count on a command completion/status path.
- NXP external timestamp and internal bracket timestamp diverge during the event, suggesting communication-side load, time-reporting stall, or Wormhole processing delay.

## Fault Tree

1. Separate physical motion from control-plane visibility.
   - Compare RMS/Kafka command timestamps with robot-side `PROCESSING`, `COMPLETE_SUCCESS`, and `Trajectory_completed`.
   - If `elapsed_minus_planned` is near zero, do not treat the primary fault as slow drive execution.
2. Confirm the delayed completion/status publish.
   - Look for `timeout or error during PUBREC wait`, `failed to mqtt publish. qos: 2`, `ret: -1`, and increasing `retries`.
   - Check whether the delayed publish is for the completion of the prior command that gates the next command set.
3. Check Wormhole/NXP load or time drift.
   - A frozen external timestamp while internal log time advances is evidence of logging/time-reporting stall.
   - Prioritize Wormhole CPU/load, MQTT client work queue, broker path, QoS2 inflight/ack handling, and pcap/broker logs.
4. Check scheduler stale-state safety.
   - Delayed completion replies can leave upstream systems with stale occupancy or processing state.
   - Verify reservation hold/release policy when command completion is late and whether following robots were routed based on optimistic theoretical execution time.
5. Exclude robot-local initiating faults.
   - DM/barcode link loss needs `DM LOST`, `gvsp/gvcp poll timeout`, `FUTURE_STATE_NOT_MATCH`, or `lan1` evidence before the event.
   - Reboot needs UPTIME reset, boot banner, reset reason, or `failureReason: Rebooted`.
   - Power/CAN needs voltage, boost, CANopen, or heartbeat evidence.

## Evidence Needed

- Robot NXP/Wormhole log covering command receive, motion completion, status publish, MQTT retries, and next command receive.
- RMS/Kafka command-status screenshots or exported records for the same command labels.
- MQTT broker log or pcap for QoS2 `PUBLISH/PUBREC/PUBREL/PUBCOMP` timing.
- Wormhole CPU/load/work-queue metrics if available.
- Scheduler/RCS reservation and route logs for the follower robot during the stale-state window.
- Monitoring video or photos for physical collision timing; do not use them alone to identify robot IDs.

## Logs And Files To Inspect

- Search terms: `PUBREC`, `failed to mqtt publish`, `qos: 2`, `retries:`, `Trajectory_completed`, `elapsed_minus_planned`, `robotCommandLabel`, `PROCESSING`, `COMPLETE_SUCCESS`.
- Compare NXP external timestamp (`[2026-...]`) with internal bracket timestamp (`[21:14:...]`) across the suspected delay.
- In pcap, filter MQTT QoS2 packets by robot command-status topic, command label, broker IP, and robot/Wormhole IP.
- In scheduler logs, inspect reservation release/hold, command timeout, and stale robot-state handling for the follower robot.

## Likely Causes

- Wormhole or MQTT client work queue high load delays QoS2 publish acknowledgement handling.
- Broker/network path delays `PUBREC` for command completion/status messages.
- Scheduler relies on theoretical action duration or stale status and allows a follower into a conflict segment before the first robot is safely cleared.
- Time-reporting/logging stall hides the true local duration unless internal timestamps are compared.

## Exclusion Checks

- Do not classify as motion slowness if robot-side trajectory elapsed time matches planned time.
- Do not classify as DM camera/link loss without local DM/GVSP/GVCP/future-state evidence before the collision.
- Do not classify as AP topology cascade unless multi-device outage, topology change, or rollback evidence exists.
- Do not prove collision order from video alone when robot labels are not visible.
- Do not call Wormhole CPU high load confirmed unless CPU/load metrics exist; without metrics, keep it as likely communication-side load/stall.

## Confirmed Examples

- `test-floor-traffic-pt-0106`: A3771 command set `A3771-S54981-2026-04-22T00:27:51.612Z` in the 2F test environment. Local NXP log shows `command-label-1` trajectory completed in `3.170s` vs planned `3.162s`, then `command-label-2` completion/status hit two MQTT QoS2 PUBREC waits with retries `1` and `2`. `command-label-3` was received only after the retry window. Source text says A3766 hit A3771 because A3771's command completion was too late. Video frames confirm the scene and abnormal adjacent robots around camera time `08:29:09` to `08:29:14`, but do not label the robots.

## Unresolved Examples

- `test-floor-traffic-pt-0106`: no A3766 scheduler/reservation log, no broker-side pcap/log, and no Wormhole CPU metric are local. The reusable conclusion is a PUBREC/status visibility-lag collision pattern, not a confirmed hardware CPU root cause.

## Specialist Routing

- `network-infra`: MQTT QoS2 handshake, broker path, Wormhole load, pcap, command-status latency.
- `scheduler-traffic`: stale command completion, reservation hold/release, follower route admission.
- `embedded-software`: NXP/Wormhole log timing, work queues, timestamp drift.
- `vision-media`: physical scene timing and collision context.
