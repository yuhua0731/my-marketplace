# MOXA Switch Robot Link Loss

## Symptoms

- M123 / OmniSort robot becomes unreachable after its external path is moved from the original TP-LINK switch to a MOXA switch.
- The robot can stop with `END CMD TIMEOUT ERROR`, steady red body light, failed ping, and Wormhole disconnect.
- A same-server control endpoint remains reachable while the robot path returns `Destination Host Unreachable`.
- Wormhole logs may show `DELADDR`, `wwan0 disconnected`, `no servers found`, route flush, DNS failure, and `No internet` without a reboot.
- The failure can follow a regular DHCP renewal sequence; the immediate endpoint mechanism is lease/address loss even when the exact switch hop is not proven.

## Fault Tree

- **Global server/site outage:** lower or exclude when the same server continues reaching a control PC on the intended network while only the robot path fails.
- **Robot external path loss:** prioritize switch port, cable, negotiation, VLAN, MAC learning, loop/storm protection, QoS/BSP, and Wormhole WAN state.
- **DHCP lease/address teardown:** confirm with the last request/ACK, lease duration, first missing renewal window, `DELADDR`, route flush, and application disconnect.
- **Physical link transition:** keep separate from lease expiry. `lan2 Link is Down/Up` supports cable/port/negotiation or field manipulation; address deletion without a link-down marker supports an L3/lease branch.
- **MOXA-specific mechanism:** MOXA-to-TP-LINK rollback/reproduction is strong A/B localization, but port/config/firmware/hardware cause still needs switch telemetry or synchronized captures.
- **Dead downstream controller:** lower when the Wormhole `br-lan` capture shows the downstream device continuing to send traffic while no replies return.
- **Scheduler failure:** treat `END CMD TIMEOUT ERROR` as an effect until network reachability and Wormhole addressing are restored or excluded.

## First Checks

1. From the same server, continuously probe the affected robot and a known-good control endpoint; record exact first/last success.
2. Record robot IP/MAC, Wormhole WAN interface/MAC, MOXA port, cable label, VLAN, server interface, and control endpoint in one port map.
3. Read the DHCP lease duration and calculate expected T1/T2/expiry times from the last ACK.
4. Capture simultaneously on Wormhole `wwan0` and the server/MOXA-facing interface for at least one full renewal-to-expiry window.
5. Export MOXA model/firmware, running config, event log, MAC table, link transitions, and per-port CRC/drop/error counters before moving cables or resetting the Wormhole.
6. Align packet evidence with `DELADDR`, `wwan0 disconnected`, route flush, DNS loss, MQTT/Wormhole disconnect, and robot command timeout.
7. Repeat the same-duration test after a controlled port/cable/switch/config change; one short recovery is not a permanent fix.

## DHCP And Capture Rules

- A capture must span the expected renewal. A server capture that ends before the next T1 request cannot prove that the request was dropped.
- Always record the capture interface. A Wormhole `br-lan` capture proves downstream traffic and return-path behavior, but cannot prove that an external DHCP request left `wwan0`.
- Compare both directions with the same client MAC, client IP, transaction ID, and time base. The first side that lacks a frame localizes the missing segment.
- A regular request/ACK series followed by `DELADDR` supports lease-loss timing, but does not identify MOXA as the exact drop point without overlapping endpoint/server evidence.
- Preserve raw packet/log timestamps over prose, generated alt text, and screenshot captions; record timezone conversion and discrepancies.
- Keep physical link loss and DHCP renewal loss as separate branches. Link-down may cause lease loss, but lease loss can occur without a logged PHY transition.

## Evidence Boundaries From m123-pt-0149

- The MOXA path reproduced after `qos` and `bsp` were disabled; disabling those features was not a fix.
- TP-LINK rollback was followed by 48 hours without disconnect, but robot position was also swapped, so the comparison is strong rather than perfectly single-variable.
- For robot `10.0.64.103`, ping screenshots show failure from about `2026-06-16 22:05` through at least `2026-06-17 08:30`, while control PC `10.0.64.123` remains reachable.
- A separate `10.0.64.109` server capture has 12 DHCP request/ACK pairs every five minutes from `22:55:19` through `23:50:18`, transaction `0x0eefee60`, with a 600-second lease.
- That server capture ends at `23:52:31`, before the expected `23:55` request; absence after `23:55` is therefore a source claim, not a packet-level observation.
- The `109` Wormhole capture is on `br-lan`. It shows the downstream endpoint continuing to send toward server `10.0.64.108`, no inbound server packet after `00:07:26`, and zero inbound versus 1,290 outbound packets from `00:10..00:16`.
- The raw Wormhole log removes the address and flushes routes at `2026-07-02 00:15:15+08:00`. Source prose says `00:15:56`; retain the 41-second discrepancy.
- A separate `103` Wormhole log contains `lan2` link down/up and address reacquisition. It does not identify which transitions were deliberate cable actions.

## Evidence Needed

- Synchronized `wwan0` and server-facing PCAPs covering the last ACK, expected renewal, T2, expiry, and address deletion.
- MOXA switch model/firmware, config, port mapping, event/MAC logs, and per-port link/error/drop counters.
- Raw long-ping logs and ARP/neighbour state from both robot and server sides.
- Field-action timeline marking every cable move, port swap, reset, and config change.
- Final correction plus an equivalent-duration regression under the corrected topology.

## Logs And Files To Inspect

- Server-facing DHCP PCAP covering the last ACK through lease expiry; verify client IP/MAC, transaction ID, request/ACK direction, lease value, capture interface, and end time.
- Wormhole `wwan0` PCAP over the same interval; do not substitute a `br-lan` capture for external DHCP evidence.
- Wormhole system log around the first `DELADDR`, `wwan0 disconnected`, route flush, DNS failure, link transition, reconnect, and uptime change.
- Same-server robot/control long-ping logs plus ARP/neighbour tables from both sides.
- MOXA running config, model/firmware, event log, MAC table, VLAN/loop/QoS/BSP state, and per-port CRC/drop/error counters.
- Field-operation record for every cable move, port swap, reset, and topology change.

## Likely Causes

- External robot-path or return-path loss prevents DHCP renewal/ACK completion, leading the Wormhole to remove its address and routes.
- MOXA port/config/firmware, cable, negotiation, VLAN, MAC-learning, or protection behavior is high priority because the failure correlates with the MOXA path, but none is individually confirmed.
- A separate physical-link branch remains possible where Wormhole logs show `lan2 Link is Down/Up`; deliberate cable operations must be removed from that evidence first.
- Pure server, whole-site, scheduler, or dead-downstream-controller causes are lower when the control endpoint stays reachable and the downstream device continues sending.

## Exclusion Checks

- Do not call a server-wide outage while the same server reaches the control endpoint.
- Do not treat `END CMD TIMEOUT ERROR` as scheduler root cause while robot networking is down.
- Do not infer a missing `23:55` DHCP frame from a capture ending at `23:52`.
- Do not treat a `br-lan` packet as proof of `wwan0` transmission.
- Do not merge evidence from different robot IP/MAC episodes into one timeline.
- Do not claim MOXA hardware or one feature is defective without switch telemetry or synchronized packet localization.
- Do not treat disabling `qos`/`bsp` as a fix when the issue reproduces afterward.
- Do not call the issue permanently repaired without the source solution and a controlled regression.
- Do not route to workstation/WLED from a stale equipment label when body, network logs, and switch evidence concern a robot Wormhole path.

## Confirmed Examples

- `m123-pt-0149`: M123 added a MOXA switch. Robot `J42A67MN` stopped with `END CMD TIMEOUT ERROR`, failed ping, and Wormhole disconnect. TP-LINK rollback was stable for 48 hours; moving back to MOXA reproduced the issue even after disabling `qos` and `bsp`.
- `m123-pt-0149`: same-server probes separate robot `103` loss from a global outage because control PC `123` remains reachable.
- `m123-pt-0149`: the `109` evidence confirms regular 600-second DHCP leasing through `23:50:18`, loss of inbound application traffic before teardown, and `DELADDR`/route flush at `00:15:15`.

## Unresolved Examples

- `m123-pt-0149`: exact missing DHCP hop is unresolved because the center capture ends before the expected renewal and the Wormhole capture is on `br-lan`, not `wwan0`.
- `m123-pt-0149`: exact MOXA port/config/firmware or hardware cause and permanent correction remain unresolved.

## Specialist Routing

- Start with `network-infra` for DHCP timing, two-sided capture, switch topology/config/counters, ARP/MAC, VLAN, link, and port isolation.
- Add `embedded-software` for Wormhole interface state, `DELADDR`, route/DNS teardown, uptime, and reset behavior.
- Add `vision-media` to confirm cable labels, physical ports, and switch indicators from originals.
- Add `scheduler-traffic` only for downstream timeout impact after network reachability is restored or excluded.
