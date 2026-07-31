# RMS Status Visibility, Carrier Flap, And Ant Collision

source_set: `problem-tracking-unknown-pt-0105`
case_count: 1 OmniFlow Ant collision case with delayed status visibility, fleet command-lifecycle lateness, and host carrier loss
status: runtime guidance for separating command delivery, robot execution, status visibility, scheduler lateness, and traffic-safety response

Runtime area: `omniflow.ant_rms_status_visibility_carrier_collision`

## Product And Evidence Boundary

- Product classification: OmniFlow / 慧仓穿云箭, Ant equipment, established from the reviewed robot media.
- Exact project/floor remains unknown; source-corpus storage under `problem-tracking-unknown` is retained.
- The source concludes that RMS/robot message delay caused the collision. Treat that as a source claim until command-path and reservation evidence closes the causal chain.
- Dynamic robot label `A3772` is not proven to be physical label `J37A78`.

## Symptoms

- An Ant collision or chained collision is reported at a precise local time.
- RMS records a short command send, but `PROCESSING` or terminal status becomes visible several seconds later.
- `PROCESSING` and `COMPLETE_FAILURE` can arrive nearly together with `MOVE_SAFETY_STOP#REAR_BUMPER` and `ESTOP_TRIGGERED`.
- Other robots report `command leave time is too long` in the same interval.
- A host interface records `Lost carrier`, lease loss, and `Gained carrier` around the command/status window.

## Required Timing Decomposition

For one stable robot/task/command label, separate:

1. command-set/task creation;
2. RMS scheduler release and `command send to robot`;
3. wire arrival at the robot or gateway;
4. physical motion start/end;
5. robot status generation;
6. broker/transport forwarding;
7. RCS/RMS consumption and persistence;
8. reservation/occupancy release and follower admission.

Do not report the aggregate send-to-`PROCESSING` interval as network latency. Any one of these stages can own part of it.

## Likely Causes

These are branches to test, not confirmed causes for the reviewed case:

- delayed command delivery, delayed robot execution, or delayed status visibility;
- scheduler/work-queue lateness or stale reservation state;
- a relevant network-path interruption, only if topology and packet evidence place C111 `enp2s0` on that path;
- robot-local motion, localization, bumper, or E-stop behavior;
- traffic-safety admission that failed to retain occupancy while state was stale.

## Fault Tree

1. Clock and identity branch.
   - Normalize UTC payload, local UI, carrier, and video clocks.
   - Require event-valid mapping between dynamic A-labels and physical J-labels.
2. Physical collision branch.
   - Establish initiator, orientation, contact side, final geometry, and whether contact is visible or only source-reported.
   - Bumper/E-stop proves a safety reaction, not the initiating mechanism.
3. Command/status lifecycle branch.
   - Compare scheduler send, robot receive, physical movement, status publish, and consumer receive separately.
   - Near-simultaneous `PROCESSING -> COMPLETE_FAILURE` may indicate late/coalesced visibility or immediate safety stop; it does not prove a complete move in that interval.
4. Fleet scheduler/work-queue branch.
   - For `leave time is too long`, inspect the preceding command, planned leave, actual leave, queue ownership, and reservation state.
   - Multiple warned robots widen the scope but do not identify wire transit.
5. Network path branch.
   - Map the carrier-flapping interface to AP/switch/broker/RMS/robot paths.
   - Correlate link state with ping, pcap, MQTT, broker, and consumer timestamps before assigning ownership.
6. Traffic-safety branch.
   - During stale or missing state, reservations should remain occupied and conflicting followers should be held.
   - A network or status delay does not by itself explain why a physical conflict was admitted.
7. Robot-local branch.
   - Inspect command receive, motion/localization, bumper/E-stop, controller state, and status publish.

## Diagnostic Rules

- Preserve robot label, physical label, task label, command-set label, command label, expected/future state, host, interface, and timezone.
- Never equate dynamic and physical IDs without an event-valid mapping artifact.
- Treat `MOVE_SAFETY_STOP#REAR_BUMPER` as contact/safety evidence, not a bumper root cause.
- Treat `command leave time is too long` as scheduler/lifecycle lateness until its exact fields and preceding command are inspected.
- Same-window warnings across multiple robots justify shared scheduler/infrastructure checks, but do not prove packet loss.
- A `Lost carrier -> Gained carrier` interval is causal-path evidence only after topology or packet capture places that interface on the relevant route.
- Use video for movement and event timing only when labels/contact are visible.
- Use annotated whiteboards for final geometry; creation time and source annotations do not prove dynamic order.
- After any visibility gap, audit reservation retention, conflicting admission, and recovery ordering.
- Close only with synchronized end-to-end capture and a first-attempt safe replay after a named remediation.

## Confirmed Examples

In `problem-tracking-unknown-pt-0105`:

- C111 `enp2s0` is source-recorded down at local `14:27:28`, loses its DHCPv6 lease at `14:27:29`, and regains carrier at `14:27:38`.
- RMS sends A3772 command-label-1 at local `14:27:34.767`, during that carrier-down interval.
- A3772 status payload is `PROCESSING` at `06:27:43.949Z` and `COMPLETE_FAILURE` at `06:27:43.980Z`, a 31ms status interval, with rear-bumper safety stop and E-stop.
- Derived boundaries are exact: command send to `PROCESSING` visibility is `9.182s`; carrier regain to `PROCESSING` visibility is `5.949s`; `PROCESSING` to failure visibility is `0.031s` / `31ms`. The first two remain aggregate visibility/lifecycle intervals, not measured wire transit.
- The reviewed video shows an unlabeled Ant starting toward the left foreground around local `14:27:42.8`; contact and identity are occluded.
- Twelve event-window `leave time is too long` rows span A2055, A2046, A2044, and A3769, with about `2.286-11.856s` values.
- A source-authored whiteboard labels the next-day photographed lineup left-to-right as J37A72, J37A75, and J37A78.

This proves temporal correlation and delayed/stale visibility risk. It does not distinguish command delivery, scheduler queueing, robot execution, or status-return delay, and it does not prove that C111 `enp2s0` is on the robot path.

## Unresolved Examples

- The pt-0105 collision chain remains source-reported because contact and robot identities are occluded in the reviewed video.
- The exact owner of the 9.182s send-to-`PROCESSING` visibility interval remains unresolved without robot, broker, and consumer timestamps.
- The relevance of C111 `enp2s0` remains unresolved without event-time topology or packet-path evidence.
- Root cause, remediation, replay behavior, and recurrence status remain unknown because the source solution section is empty.

## Exclusion Checks

- Do not call `leave time` a wire-latency metric without field semantics and packet/consumer timestamps.
- Do not call C111 NIC, switch, AP, broker, or robot network the root cause from carrier overlap alone.
- Do not present A3772 as J37A78 without mapping evidence.
- Do not use a theoretical move duration as the measured normal duration of the full command/status lifecycle.
- Do not infer collision order from unreadable or occluded monitoring frames.
- Do not stop at a network explanation; verify scheduler reservation and follower-admission safety.
- Do not claim remediation or release readiness when the source solution section and post-fix replay are absent.

## Logs And Files To Inspect

- Raw RMS/RCS task and reservation logs from at least 30 seconds before through 60 seconds after the collision.
- Robot-side receive, motion-start/end, localization, bumper/E-stop, and status-publish logs.
- C111 interface topology, AP/switch/broker path, pcap, MQTT, and consumer timestamps.
- Definitions and planned/actual values behind each `leave time is too long` row.
- Event-valid dynamic-to-physical robot mapping and synchronized video.
- First-attempt replay and recurrence monitoring after a bounded remediation.

## Evidence Needed

Closure requires the event-time logs, topology, packet/consumer timestamps,
identity mapping, synchronized media, and bounded post-remediation replay listed
above. Until those artifacts are available, retain the causal and release gaps.

## Related Runtime Areas

- `omniflow.test_floor.ipc_enp2s0_carrier_drop_unmanaged_switch_collision`: use when AP/robot ping loss and unmanaged-switch topology establish a shared downstream outage.
- `omniflow.test_floor.ap_topology_cascade_latency_collision`: use when topology changes, pcap/RCS timing, or rollback tests dominate.
- This area remains distinct because pt-0105 has carrier overlap and status timing but no path, ping, switch, or topology proof.

## Specialist Routing

- Start with `network-infra` for C111 interface/path mapping and packet visibility.
- Add `scheduler-traffic` for send/leave timing, reservations, stale occupancy, and follower admission.
- Add `robot-motion` for orientation, collision geometry, and physical start/stop timing.
- Add `embedded-software` for robot receive, bumper/E-stop, controller state, and status publication.
- Add `vision-media` for clock alignment, identity limits, and annotated final geometry.
