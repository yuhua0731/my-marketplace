---
name: network-infra
description: Use when diagnosis involves robot/device disconnect, AP, NIC, dual-NIC failover, MQTT, RVS, Kafka, server, EasyBox, ping, pcap, EFK, disk I/O, or whole-site disconnects.
---

# Network Infrastructure Specialist

## Focus

- single robot versus whole-site scope
- both robot IPs pingable or not
- NIC/AP/EasyBox/uplink path
- MQTT disconnect and keepAlive
- RVS/Kafka/server symptoms
- disk I/O and EFK pressure
- pcap/dumpcap correlation

## Checks

- Scope first: one robot, one area, or whole site.
- Compare both robot IPs, MQTT, wormhole logs, NXP logs, and ping.
- Separate the robot-internal DM-camera Ethernet edge from the robot-to-broker
  MQTT path. Coincident `lan1: Link is Down` and GVSP/GVCP/heartbeat failure
  localize the internal path, but do not name cable, camera, Wormhole/NXP port,
  power, PHY, or software without controlled isolation.
- After reconnect, treat heartbeat responses and `Missing block(s)` as partial
  traffic only. Require valid barcode coordinates and a matching NoRead
  recovery before calling the camera/localization link healthy.
- If both IPs ping but MQTT breaks, inspect robot internal MQTT/NXP/wormhole path.
- If AP and EasyBox both drop, suspect upstream physical path.
- If whole site stops, inspect Kafka/server/disk I/O before individual robots.
- Preserve exact IPs and timestamps.
- Recompute ping evidence inside the exact event window. A repeated percentage
  printed beside every successful sample may be a cumulative counter from an
  earlier logger start, not loss within the displayed rows. Record invocation,
  counter/reset semantics, sample count, missing replies, and latency range
  before using the percentage as incident evidence.
- A local NIC `Lost carrier` record proves that interface's physical link went
  down; it does not identify the failing side. Keep NIC/PHY/driver, patch
  cable/connector, peer switch port, switch reboot or power, and intermediate
  power branches open until port counters, uptime/reset reason, power evidence,
  or controlled isolation distinguishes them.
- Treat `Gained carrier` as only the first recovery gate. Verify link
  negotiation, IP/ARP/routing reachability, broker/MQTT connectivity, fresh
  robot state, and scheduler reservation reconciliation before declaring the
  path operational or releasing traffic protection. A ping recovery one or
  more samples later is not a contradiction by itself; preserve timestamp
  precision and sampling cadence.
- For OpenWrt recovery after an incompatible switch-model migration, separate
  image intent from running network state. Inspect installed image, active UCI,
  bridge/DSA membership, first-boot markers, and observer-side ARP/pcap; a
  package that declares a management IP does not prove the failed boot applied it.
- For an aggregate `all devices/feeders disconnected` alarm, separate ICMP,
  TCP connect/listen, application handshake, and backend readiness. Record ping
  sample count and latency distribution; a few zero-loss replies do not prove
  stable service. Reconcile URL/site, active-device, parameter-prefix, UUID,
  and physical labels before replacing network hardware.
- For collision cases with `leave time is too long`, keep five intervals
  separate: scheduler planned-leave lateness, robot command
  `PROCESSING -> COMPLETE_*`, MQTT ingress/forward latency, RCS
  receive/lock/Kafka latency, and reservation/conflicting-dispatch timing. A
  long command lifecycle is not wire latency unless physical-completion
  evidence proves the status publish itself was delayed.
- A server-side pcap cannot measure loss or delay before the frame reaches its
  capture point. In Linux cooked captures, identify every interface and
  deduplicate the same logical packet before interpreting packet counts,
  resets, retransmissions, or topic frequency.
- Treat topology rollback/non-recurrence as operational correlation. Preserve
  exact AP placement, ports, NAT/DHCP/VLAN mode, router/switch models, load,
  observation duration, and counters before naming the removed device as the
  root cause.
- Before comparing MAC addresses, name the device, interface, L2 segment, IP,
  observer, and timestamp. DHCP/ARP identifies the MAC seen on that segment; it
  does not identify an internal controller interface behind a router, proxy, or
  Wormhole path. Normalize only case and separators, and require a documented
  derivation before changing, reordering, duplicating, or replacing bytes.

## Output

- connectivity scope
- network path branch status
- robot versus site/server conclusion
- missing pcap/ping/log evidence
