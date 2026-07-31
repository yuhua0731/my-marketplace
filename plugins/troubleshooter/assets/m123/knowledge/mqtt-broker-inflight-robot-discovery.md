# MQTT Broker Inflight Robot Discovery

## Symptoms

- M123 / OmniSort central control cannot discover or search some robots after all robots are added.
- Operators report that robot Wormhole IP addresses remain enterable from `DHCCP_SERVER` / DHCP server context while application discovery fails.
- Startup after emergency-stop release reports repeated alarm summaries such as `解除急停后启动，该问题发生。请检查机器人电源状态`.
- The source reports recovery only after a combined Mosquitto setting change and broker restart; the two effects were not isolated.

## Fault Tree

- Layer-separation branch: independently test DHCP lease, ARP/ICMP, broker TCP, MQTT CONNECT/CONNACK, subscriptions, discovery/state publish, broker delivery, and central-control consumption.
  - In `m123-pt-0136`, source text says two robots could not be found while all Wormhole IP addresses could be entered/viewed in `DHCCP_SERVER`; this is a source claim, not captured reachability evidence.
  - If lower-layer access is confirmed, prioritize MQTT application state before replacing network or power hardware.
- Outgoing QoS flow-control branch: inspect effective `max_inflight_messages`, inflight count, PUBACK/PUBREC progress, retries, queues, drops, and `$SYS` metrics.
  - Mosquitto defines this parameter as the global maximum number of outgoing QoS 1/2 messages simultaneously being transmitted, handshaken, or retried; it is not a robot connection-count limit.
  - Full-fleet startup could create a burst, but `m123-pt-0136` has no broker counters or logs proving saturation.
- Restart-state branch: broker restart can independently clear connections, sessions, retained/transient state, or a stalled delivery path.
  - Source text states: `将调整mosquitoo max_inflight_messages 为300 重启mqtt的broker后恢复`.
  - Because the setting change and restart were combined, the case does not identify which action caused recovery.
- UI-alarm branch: the image confirms generic startup/reset symptoms, not a per-robot power or MQTT cause.
  - Local screenshot shows repeated entries from `2026-05-11 16:57:51` to `18:52:14`.
  - The visible abnormal text is `解除急停后启动，该问题发生。请检查机器人电源状态`; multiple handling rows show `RESET SYSTEM`.
- Central-consumer branch: central discovery state/cache remains open because no consumer log or before/after robot list exists.
- Scheduler branch: deprioritize while robots are absent from discovery; re-enter only after discovery succeeds and task assignment fails.

## Evidence Needed

- Missing robot IDs, Wormhole IP/MAC, MQTT client IDs, expected discovery/state topics, and central-control state transitions.
- DHCP lease, ARP/ICMP, broker TCP, and MQTT CONNECT/CONNACK evidence for each missing robot.
- Mosquitto version and effective configuration before/after changing `max_inflight_messages` to `300`.
- Broker restart log, service name, version, and timestamp matching recovery.
- MQTT broker logs around robot add/startup: client connect/disconnect, outgoing QoS 1/2 inflight count, PUBACK/PUBREC timing, queued/dropped messages, retained/session state, and subscriptions.
- `$SYS` metrics including published, queued, and dropped message counters where enabled.
- Restart-only and setting-change-only comparison when operationally safe.
- Before/after screenshot or API output showing the two robots reappeared after broker change.
- Repeated full-fleet startup or equivalent-duration regression proving recovery is durable.

## Logs And Files To Inspect

- Mosquitto effective config and include chain; broker service journal around startup/restart.
- Broker connect/disconnect, subscription, publish, acknowledgement, queue/drop, session, retained-state, and `$SYS` output.
- Robot/Wormhole MQTT client logs and network probes tied to exact robot/client IDs.
- Central-control discovery consumer logs and before/after robot inventory.
- Case evidence image `ZXt0bSwXhoWtQ0xtL2xcEXcPnof`: six rows span `2026-05-11 16:57:51..18:52:14`; all show the same generic power-state prompt, and five handling rows show `RESET SYSTEM`.
- Search terms: `m123-pt-0136`, `DHCCP_SERVER`, `虫洞IP`, `mosquitoo`, `mosquitto`, `max_inflight_messages`, `max_queued_messages`, `QoS 1`, `QoS 2`, `PUBACK`, `PUBREC`, `$SYS/broker/publish/messages/dropped`, `client id`, `subscription`, `retained`, `discovery topic`.

## Likely Causes

- Outgoing QoS 1/2 messages stalled behind acknowledgement progress or an effective inflight/queue constraint during a full-fleet startup burst.
- Broker connection, session, subscription, retained, or transient delivery state cleared by restart.
- Central-control discovery consumer/cache failed to consume otherwise delivered state.
- Lower-layer reachability or robot power remains possible until the operator's access claim is independently verified for the two missing robots.

## Exclusion Checks

- Do not equate `DHCCP_SERVER` access with end-to-end MQTT discovery; verify every layer with the exact missing robot IDs.
- Do not state that IP reachability was observed when only the source claims it.
- Do not treat `max_inflight_messages` as a client/robot-count limit; it controls simultaneous outgoing QoS 1/2 handshakes.
- Do not treat repeated `RESET SYSTEM` as the root cause; it is an operational recovery action or alarm handling symptom unless logs prove reboot causality.
- Do not diagnose physical power failure from the generic UI alarm without robot-specific telemetry.
- Do not route to station dispatch/load-stall knowledge from `M123` alone; require station, parcel, `oppositeShuttle`, or dispatch-loop evidence.
- Do not attribute recovery uniquely to `300`; the broker restart was part of the same intervention.
- Do not claim `max_inflight_messages=300` as universally correct; record robot count, QoS, broker version, acknowledgement behavior, queue limits, and message rate first.
- Do not call the correction durable without broker evidence, before/after discovery proof, and a repeat startup regression.

## Confirmed Examples

- `m123-pt-0136`: the source reports that M123 Mini Pro could not find two robots, that Wormhole IPs were enterable in `DHCCP_SERVER`, and that operation recovered after adjusting `mosquitoo` / Mosquitto `max_inflight_messages` to `300` plus restarting the broker. The image independently confirms only six generic startup-after-emergency-stop alarm rows and repeated `RESET SYSTEM` handling.

## Unresolved Examples

- `m123-pt-0136`: remains evidence-limited because it lacks missing robot/client IDs, independent reachability proof, effective config, broker/central logs and counters, isolated interventions, exact recovery timing, before/after robot lists, and repeat-startup validation. The exact mechanism and permanent fix are unconfirmed.

## Specialist Routing

- Start with `network-infra` for MQTT broker, DHCP/wormhole reachability, robot discovery, and application-layer network state.
- Add `embedded-software` if robot-side MQTT client, NXP/wormhole logs, or reboot/power-state evidence is available.
- Add `scheduler-traffic` only if robots are discovered but not assigned tasks or not transitioning in scheduler state.
- Add `vision-media` only for UI screenshot verification, not root-cause analysis.
