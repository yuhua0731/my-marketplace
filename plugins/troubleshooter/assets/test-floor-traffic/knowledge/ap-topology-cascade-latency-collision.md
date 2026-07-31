# AP Topology, Command Overrun, And Collision

## Symptoms

- Multiple Ants collide or queue abnormally in the second-floor test area after AP/uplink/topology changes.
- RMS reports `leave time is too long`, command status appears stale, or several robots disconnect together.
- An added router/switch cascade or AP relocation is present, and rollback/simplification changes recurrence.

Do not collapse every delay into "network latency." This pattern spans robot action, MQTT visibility, RCS processing, scheduler timing, and physical traffic protection.

## Required Timing Decomposition

For one stable command label, build these separate intervals:

1. **Scheduler lateness**: planned `leave time` to actual release/creation of the next command.
2. **Robot action lifecycle**: `PROCESSING` to `COMPLETE_SUCCESS`, `COMPLETE_FAILURE`, or `CANCELLED`.
3. **Wire/path visibility**: robot-side send or first capture to broker/container/consumer capture for the same logical packet.
4. **RCS handling**: RCS receive to lock acquisition, persistence, and Kafka publish.
5. **Traffic-safety response**: reservation/occupancy hold and the next robot's conflicting dispatch.

Normalize clocks before joining these intervals. An eight-hour offset can be
consistent with UTC versus Beijing time, but without timezone and clock-offset
metadata it remains an alignment hypothesis rather than causal proof.

A 16-second `PROCESSING -> COMPLETE_SUCCESS` interval is not 16 seconds of MQTT propagation unless independent physical completion proves that the completion report itself waited in transit.

## Fault Tree

1. **Robot action or local completion is genuinely slow**
   - Compare expected motion distance/angle with robot trajectory, motor, localization, CPU, and Wormhole timestamps.
   - Determine whether physical completion was slow or only the completion publish was late.
   - Treat a later `motion timeout` as cause, consequence, or separate event according to chronology, not wording alone.
2. **Wireless/AP/uplink path delays or drops visibility**
   - Map FAT AP, router, PoE switch, broker, server NIC, NAT, container, and robot/Wormhole segments.
   - Inspect AP roaming/RSSI/retries/disconnect reason, port flap/STP/queue counters, DHCP/ARP, and MQTT reconnect/QoS behavior.
   - A server-side pcap cannot measure loss or delay before a frame reaches that server.
3. **RCS/server processing delays status propagation**
   - Align receive, lock wait, persistence, and Kafka publish for the same command label.
   - Compare measured lock/service time with the reported multi-second delay before blaming Redis or RCS.
4. **Scheduler uses stale planned departure or releases occupancy too early**
   - Check whether the preceding command exceeded its planned duration.
   - Verify that occupied/reserved nodes remain protected until observed completion or a conservative timeout.
   - Locate the conflicting robot's command authorization relative to the late robot's actual state.
5. **Shared topology change affects fleet scope**
   - Prefer this branch when several robots or collision clusters fail together or synchronized ping/MQTT loss exists.
   - Preserve exact before/after topology and device roles; an InHand router with DHCP disabled and used as a switch is still a named path element.
6. **Single-robot or unrelated noise**
   - Separate reboot, DM loss, motion timeout, and layout warnings by robot ID and event time.
   - Repeated warnings for other robot IDs are not causal without a shared resource bottleneck.

## Topology Evidence From The Second-Floor Test Area

Current topology document `XPLAweQeWi1TxokXz9zc3Z19nyc` contains three distinct diagrams:

- An initial path with C003 dual NICs, internal switch, EMQX at `192.168.2.40`, C003 LAN2 `10.0.64.108`, FAT AP, Wormhole, and robot-side `192.168.40.xxx` context.
- A before-adjustment path: `MQTT server -> InHand router (DHCP disabled, used as switch) -> TL-SF1005 -> FAT AP`.
- An after-adjustment path: `MQTT server -> TP 16-port PoE gigabit switch -> FAT AP`.

The parent source later says topology was restored to the state before AP relocation and the InHand plus cascaded TP PoE path was removed. Because wording and diagram chronology are not fully timestamped, record the exact tested path and ports during every A/B run instead of assuming which diagram is the final state.

## Diagnostic Rules

- Preserve exact robot, task, command-set, and command labels across RMS, RCS, pcap, robot, and scheduler evidence.
- For `leave time is too long`, inspect the preceding command first; its overrun may explain why the next command missed planned departure.
- Compare pcap ingress/forward timestamps with RCS receive/Kafka timestamps before calling a lifecycle interval network transit.
- Linux cooked captures may contain the same logical packet on several interfaces. Deduplicate before interpreting packet counts, resets, retransmissions, or topic frequency.
- Successful ping does not exclude MQTT/QoS or robot-local Wormhole faults; conversely, a long command lifecycle does not prove packet loss.
- Preserve per-host phase offsets and separate continuously unreachable baselines from recurring loss clusters; near-synchronous fleet loss can support a shared branch without being rewritten as exact same-second behavior.
- Repeated periodic loss should trigger checks for timed jobs, lease/ARP behavior, watchdogs, STP/reconvergence, and scheduled network management before robot parameter changes.
- A topology rollback with non-recurrence is useful operational evidence, but exact AP/router/switch attribution requires counters, logs, or repeated controlled A/B evidence.
- Scheduler collision protection must fail safe when status is late: hold occupancy/reservations on observed completion or conservative timeout, not planned leave alone.
- Static collision photos prove final contact geometry. Require label mapping and synchronized logs/video for initiating order.
- Close only after a stated loaded observation interval shows normal disconnect, command-lifecycle, leave-time, and reservation metrics.

## Evidence Needed

- Versioned before/after topology: AP physical placement, uplink ports, InHand/TL-SF1005/TP switch roles, VLAN/NAT/DHCP mode, broker and server NICs.
- AP controller and client telemetry: RSSI, roam, retries, disconnect reason, channel use, association history.
- Router/switch telemetry: link flaps, STP/loop events, drops, errors, queue/buffer, DHCP/ARP, CPU, watchdog/reboot.
- Robot/Wormhole/NXP evidence: physical trajectory timestamps, command receive/start/end, MQTT reconnect/QoS, CPU/load, localization and motor state.
- RCS/RMS evidence: command-set creation, MQTT publish, status receive, lock wait, Kafka publish, planned leave, reservation/occupancy release, conflicting dispatch.
- Pcap at more than one observation point when possible; deduplicate captures and calculate same-label ingress-to-consumer latency.
- Dynamic-label-to-physical-robot mapping and synchronized video for collision order.
- Post-change loaded repeat duration, fleet size, disconnect count, latency distribution, warning count, and reservation violations.

## Logs And Files To Inspect

- RMS `processing_logic`: `leave time is too long`, planned/current leave values, command and task labels.
- RCS: `robot_command_set.create`, MQTT publish, `RobotCommandStatusEvent`, lock wait, Kafka update, reservation/occupancy events.
- Robot/Wormhole/NXP: command receive/start/end, trajectory, motion/localization errors, MQTT reconnect/QoS retries.
- Pcap: `tcp port 1883`, exact robot IP/command label, capture interface, `robot/command/status`, `robot/commandSet/create`, and `robot/state`.
- AP/router/switch: client association, RSSI/roam/retry, port flap/STP/drop/queue, DHCP/ARP/NAT, watchdog/reboot.
- Media and mappings: synchronized collision video, dynamic label, physical serial, floor node, and camera clock offset.

## Likely Causes

- A preceding robot command physically or locally completes later than the scheduler's planned duration.
- Robot completion/status visibility is delayed before the server capture point by AP, wireless, Wormhole, or uplink behavior.
- Scheduler occupancy/reservations are released from planned leave instead of observed completion or conservative timeout.
- A shared AP/router/switch topology introduces intermittent disconnect, queueing, reconvergence, or asymmetric path behavior.
- Several branches may combine; the evidence must localize each interval rather than select a device from symptom wording.

## Exclusion Checks

- Do not call `PROCESSING -> COMPLETE_*` duration MQTT wire latency without physical-completion evidence.
- Do not blame RCS/Redis when measured service and lock waits are orders of magnitude smaller than the delay.
- Do not promote unrelated robot layout/command warnings to the collision root cause.
- Do not join an earlier `Rebooted` event to a later collision without synchronized reset and impact chronology.
- Do not infer initiating order from static photos.
- Do not name an InHand router, TL-SF1005, TP switch, or FAT AP as failed from rollback correlation alone.
- Do not treat server-side pcap visibility as proof that the wireless path before capture was healthy.
- Do not use duplicated multi-interface packet counts as unique-message statistics.
- Do not treat a post-impact motion timeout as an initiating fault unless the timeline places it before contact.

## Confirmed Examples

The observations below are confirmed; the exact failed component is not.

### `test-floor-traffic-pt-0059`

- A3775 SPIN label `A3775-S35362-2026-03-18T10:01:29.281Z-command-label-1` is captured `PROCESSING` at `18:01:32.599666` and `COMPLETE_SUCCESS` at `18:01:48.727407`, a `16.127741s` lifecycle.
- RCS sees those states at `18:01:32.608` and `18:01:48.761`; target lock waits are 14ms and 2ms. Across 846 inspected lock samples, maximum wait is 149ms.
- The following A3775 MOVE is reported `12536.722412109375ms` late against planned leave, then later fails with `motion timeout`. This proves a command overrun chain, not which layer made the SPIN slow.
- The pcap records the same logical packets on multiple server interfaces and shows microsecond local forwarding for target frames. It cannot evaluate pre-server wireless delay.
- Photos show several contact/queue clusters. A source claim links non-recurrence to topology simplification, but exact device failure and scheduler reservation behavior remain unproven.

### `test-floor-traffic-pt-0006`

- Full parsing of 91,440 lines and 78,652 logical ping records shows five reachable devices (`10.0.64.126`, `.127`, `.134`, `.135`, `.145`) timing out in eight two-pulse groups: `10:22:04/21`, `11:22:49/23:06`, `12:23:34/23:51`, and `13:24:19/24:36`.
- First-pulse starts recur every 3,645 seconds. Four hosts align exactly; `.145` is one second later, leaving all-five overlap of 5 then 7 seconds while the fleet-wide union is 6 then 8 seconds.
- `10.0.64.136` is excluded because all 13,108 logical probes time out and 12,788 lines report `ICMP Host Unreachable from 10.0.64.108`; it is a continuously unreachable baseline, not part of the recurrence cluster.
- The application warning screenshot is `04:23` while ping evidence is `12:23`; the source calls the latter Beijing time, but the application-log timezone is absent, so the apparent UTC/CST alignment remains unconfirmed.
- Synchronized multi-device loss supports shared infrastructure more directly than a single command's long lifecycle, but the exact AP/router/switch cause still needs device telemetry.

## Unresolved Examples

- `test-floor-traffic-pt-0059`: exact SPIN overrun cause, physical collision order, reservation release, pre-server wireless behavior, device-specific topology fault, motion-timeout chronology, and bounded loaded post-change validation remain unresolved.
- `test-floor-traffic-pt-0006`: exact topology/port state, AP/router/switch telemetry, DHCP/ARP/STP/link counters, robot logs, scheduler reservation logs, and bounded post-rollback monitoring remain unresolved.

## Specialist Routing

- `network-infra`: topology, AP/router/switch, MQTT path, pcap observation points, disconnect scope.
- `scheduler-traffic`: planned leave, command dependency, reservation/occupancy hold, conflicting dispatch.
- `robot-motion`: physical command duration, spin/move trajectory, localization, motion timeout chronology.
- `embedded-software`: robot/Wormhole command/status publication and local runtime evidence.
- `vision-media`: collision geometry, labels, and synchronized physical chronology.
