# C111 enp2s0 Carrier Drop With Unverified Collision Causality

source_set: `test-floor-traffic-pt-0010`
case_count: 1 OmniFlow second-floor Ant case with three source-reported collision sites
status: runtime rules for a confirmed local IPC carrier drop; peer-side physical cause, scheduler behavior, collision chronology, causal bridge, repair, and closure remain unconfirmed

## Symptoms

- The source reports that around local `2026-03-26 08:50`, Ants `A2046`, `A3771`, and `A3769` were hit at different second-floor locations.
- A C111 systemd-networkd screenshot records `enp2s0: Lost carrier` at local `08:51:01` and `Gained carrier` at `08:51:11`.
- Ping excerpts for J20A48AN interfaces `10.0.64.127/.128` and AP `10.0.64.51` contain explicit timeout rows overlapping the carrier-down interval.
- A scheduler-processing screenshot contains `leave time is too long` warnings for several robots.
- The source says C111 connects downstream through an unmanaged switch and recommends managed-switch or IPC-side reachability monitoring. No actual repair or post-change result is supplied.

## Evidence Boundary

- The carrier screenshot directly proves that C111's local `enp2s0` physical link state went down and came back. It does not identify whether C111 NIC/PHY/driver, patch cable/connector, peer switch port, switch reboot or power, or an intermediate power path initiated the drop.
- The source statement that a finished cable is used and the basic connection appears normal is a claim, not a cable continuity, connector-retention, error-counter, or disturbance test.
- Each J20A48AN interface excerpt has 12 displayed rows: two successful replies and ten explicit `timed out` rows. Both recover within displayed second `08:51:11`.
- The AP excerpt has 13 displayed rows: twelve explicit timeouts from `08:51:01` through a second sample at `08:51:12`, followed by a success also stamped `08:51:12`.
- The repeated `1%`, `30%`, and `0%` fields are cumulative or otherwise outside-window aggregates: they conflict with the explicit timeout rows and must not be used as event-window loss rates.
- J20A48AN's two IPs are one robot's two monitored addresses, not proof that multiple robots were pinged. The AP plus that robot pair supports a shared C111 egress-path interruption, while exact topology still needs confirmation.
- The scheduler screenshot timestamps and embedded command labels are UTC. Converted to UTC+8, the principal warning interval is local `08:50:26.385-08:51:46.378`; one A2046 create-task warning at local `08:57:22.314` is outside the immediate carrier window.
- The screenshot contains 18 visible warnings across A2041, A3772, A3778, A2048, A2044, A3763, and later A2046. Reported lateness ranges from `273ms` to `12965.20361328125ms`.
- `leave time is too long` is planned-leave lateness. It is not measured ping, MQTT, broker, command-status, or wire latency. The first small warning precedes carrier loss, and most large warnings are emitted after carrier returns, so the warning set is not exactly bracketed by the carrier-down interval.
- The whiteboard has three static post-event photos and source-authored pair labels: `J37A67AN/J37A69AN`, `J20A46AN/J37A66AN`, and `J37A72AN/J37A71AN`. The photos show close-contact geometries at three scenes; they contain no timestamps, motion, first-contact sequence, route context, or proof of which robot struck which.
- Source narrative, carrier/ping evidence, scheduler warnings, and static photos align with a shared operational disturbance, but they do not prove that link loss caused any collision.

## Fault Tree

1. Establish timebase, topology, and identity.
   - Convert UTC scheduler/command timestamps to local time and record timestamp precision.
   - Map C111 `enp2s0`, switch port, AP uplink, J20A48AN dual addresses, broker/RCS path, and all six whiteboard physical labels.
2. Localize the confirmed link-state failure.
   - Preserve C111 kernel/netlink, driver, PHY, negotiation, ethtool, interface, routing, and power evidence.
   - The confirmed node is C111 local carrier loss, not an unmanaged-switch root cause.
3. Discriminate the physical initiator.
   - Test C111 NIC/PHY or driver reset, cable/connector intermittence, peer port fault, switch reboot/watchdog, switch power loss, shared power disturbance, loop/STP behavior, and AP/uplink effects.
   - Require managed-port counters, switch uptime/reset reason, power telemetry, controlled swaps, or safe fault injection.
4. Trace layered recovery after `Gained carrier`.
   - Verify link negotiation, IP and ARP/routing reachability, AP reachability, broker/MQTT session, robot-state freshness, and scheduler reservation reconciliation.
   - Carrier-up alone must not release protected traffic.
5. Decompose scheduler lateness.
   - For each warning, record planned leave, command `PROCESSING`/terminal states, next-command creation/publish, MQTT/broker/RCS receipt, occupancy release, reservation ownership, and conflicting dispatch.
   - Test whether warnings reflect pre-drop lateness, disconnect accumulation, reconnect backlog, physical command overrun, or another scheduler bottleneck.
6. Reconstruct each collision site independently.
   - Map the three source-annotated pairs to pose, command, bumper, stop, route, reservation, and synchronized media.
   - Do not merge separate sites into one collision chain or infer impact direction from final geometry.
7. Verify fail-closed traffic protection.
   - While robot state is stale or unreachable, retain occupied and conflict reservations and block conflicting admissions.
   - Reconcile physical state and all reservations before recovery dispatch.

## Diagnostic Rules

- `local carrier boundary`: a local NIC `Lost carrier` event proves interface-level physical link loss but not the failing side or component.
- `explicit timeout accounting`: count displayed timeout/success rows in the event window; keep repeated aggregate percentages separate.
- `dual-address scope`: two IPs for one robot are not two independent robot witnesses.
- `planned-leave boundary`: `leave time is too long` is scheduler lateness against a plan, not network latency.
- `recovery ladder`: require carrier -> L3 reachability -> broker/MQTT -> fresh robot state -> reservation reconciliation before normal traffic release.
- `stale-state invariant`: unknown physical state retains occupancy and conflict protection.
- `static-scene boundary`: source labels plus close-contact photos prove annotated final geometry only, not first stop, collision order, or causality.
- `monitoring is not repair`: replacing an unmanaged switch for observability or adding monitoring does not prove the old switch caused the event or that the fault is fixed.
- `acceptance threshold`: predeclare safe injection workload, cycle count, observation window, and pass/fail criteria from the release plan; do not invent a minimum from this case.

## Evidence Needed

- Authoritative topology and interface map from C111 `enp2s0` through switch, AP, robot WLAN, broker, RCS/RMS, and scheduler.
- Full C111 kernel/journal/netlink logs, NIC driver/firmware, ethtool counters, negotiation state, routes, CPU/I/O state, and power/reset evidence.
- Managed-switch port state, CRC/drop/error counters, speed/duplex negotiation, STP/loop events, uptime, reset reason, watchdog, configuration, and power telemetry.
- AP uptime, reboot reason, uplink/downlink counters, client association, and power evidence.
- Raw ping invocation, complete cadence, observer/interface, sequence semantics, and pre/post event windows.
- MQTT/pcap/broker/RCS timestamps for robot state, command status, reconnect, backlog drain, and state freshness.
- Per-site logs for all six annotated robots: command, pose, velocity, bumper/stop, heartbeat, terminal outcome, reservation, occupied segment, conflicting route, and recovery.
- Timestamped collision video or fixed-camera evidence that independently maps robot identity and impact sequence.
- Controlled cable, port, switch-power/reboot, NIC-reset, and carrier-loss isolation tests performed under a safe traffic plan.
- Post-change recurrence report with actual event count, carrier-drop count, explicit timeout count, scheduler lateness, conflict admissions, collisions, workload, observation window, and known-good controls.

## Logs And Files To Inspect

- C111: `enp2s0`, `Lost carrier`, `Gained carrier`, `systemd-networkd`, `ethtool`, `link up`, `link down`, `reset reason`, `uptime`.
- Network: `10.0.64.127`, `10.0.64.128`, `10.0.64.51`, `timed out`, `ARP`, `MQTT`, `reconnect`, `broker`, `AP`, `unmanaged switch`.
- Scheduler: `leave time is too long`, `planned leave`, `PROCESSING`, `COMPLETE_*`, `reservation`, `occupancy`, `conflicting dispatch`.
- Robots: `A2046`, `A3771`, `A3769`, `A2041`, `A3772`, `A3778`, `A2048`, `A2044`, `A3763`, `J37A67AN`, `J37A69AN`, `J20A46AN`, `J37A66AN`, `J37A72AN`, `J37A71AN`.

## Likely Causes

- Confirmed immediate fault: C111 `enp2s0` lost local physical carrier for about ten seconds.
- Open physical branches: C111 NIC/PHY/driver, cable/connector, peer switch port, switch reboot/watchdog, switch or shared power interruption, and other L1/L2 disturbances.
- Open service branch: reconnect sequencing or backlog may contribute to later scheduler warnings, but no MQTT/broker/RCS timeline proves it.
- Open safety branch: stale or missing robot state may have interacted with reservation release or conflicting dispatch, but no scheduler evidence proves the collision bridge.
- Exact physical root cause, three-site chronology, repair effectiveness, and closure are unknown.

## Exclusion Checks

- Do not call the unmanaged switch the root cause from C111 `Lost carrier` alone.
- Do not treat a finished cable statement as exclusion of intermittent cable, connector, or peer-port failure.
- Do not describe the J20A48AN dual-address ping as multi-robot ping evidence.
- Do not copy repeated `1%`, `30%`, or `0%` fields as event-window loss rates; use explicit timeout rows.
- Do not call `leave time is too long` wire, MQTT, or status latency without layer-specific timestamps.
- Do not say the carrier-down interval exactly brackets every warning; one precedes it and most large warnings are emitted after carrier recovery.
- Do not call `Gained carrier` full service or scheduler recovery.
- Do not infer collision order, hitter identity, or causality from whiteboard labels and static contact photos.
- Do not call monitoring installation, managed-switch substitution, non-recurrence, repair, or closure without controlled comparison and recorded acceptance criteria.
- Do not route to robot reboot, motion timeout, DM-camera loss, or embedded/CAN cause without preceding robot-side evidence.

## Confirmed Examples

- None. The case confirms a local carrier-loss pattern and an associated multi-layer investigation, not a confirmed component root cause or collision cause.

## Unresolved Examples

- `test-floor-traffic-pt-0010`: C111 loses `enp2s0` carrier at local `08:51:01` and regains it at `08:51:11`; explicit J20A48AN and AP ping timeouts overlap. Scheduler planned-leave warnings span before and after the carrier interval, and three source-annotated static scenes show close-contact robot pairs. The unmanaged peer, physical initiator, recovery ladder, scheduler containment, collision bridge, repair, and closure remain unverified.

## Specialist Routing

- Start with `network-infra` for C111 local carrier evidence, topology, NIC/PHY, cable/connector, peer switch/port, power, AP, ping, MQTT, and recovery-layer checks.
- Add `scheduler-traffic` for planned-leave semantics, reservation/occupancy retention, conflicting dispatch, stale-state handling, and recovery reconciliation.
- Add `vision-media` for static-scene limits, physical-label mapping, and any synchronized collision media.
- Add `embedded-software` only if robot-side reboot, motion, localization, or command-state evidence appears.
