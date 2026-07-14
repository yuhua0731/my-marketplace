# IPC enp2s0 Carrier Drop Unmanaged Switch Collision

source_set: `test-floor-traffic-pt-0010`
case_count: 1 OmniFlow second-floor Ant collision case
status: runtime routing rules for industrial-PC downstream link loss, unmanaged switch evidence gaps, and multi-robot traffic collision

## Symptoms

- In the OmniFlow second-floor dispatch test area around local `2026-03-26 08:50-08:51`, Ant collision involved `A2046`, `A3771`, and `A3769`.
- RCS/processing logs show many robots with `command ... leave time is too long` during the same window.
- Robot ping snippets show `10.0.64.127` and `10.0.64.128` timing out from `08:51:02` to `08:51:11`.
- AP `10.0.64.51` also times out from `08:51:01` to `08:51:12`.
- Industrial PC `C111` systemd-networkd log shows `enp2s0: Lost carrier` at `08:51:01` and `Gained carrier` at `08:51:11`.

## Fault Tree

1. Treat IPC port carrier loss as the first branch.
   - `enp2s0 Lost carrier -> Gained carrier` exactly brackets the ping outage and severe command delay window.
   - This is stronger than a generic robot reboot or single-robot motion fault.
2. Scope the outage.
   - If AP and multiple robot/device IPs time out in the same seconds, the interruption is upstream/shared, not a single Ant.
   - Compare AP ping, robot ping, MQTT status delay, and RCS `leave time is too long` timestamps.
3. Bound the downstream device cause.
   - Source says the IPC downstream device is an unmanaged switch, so switch logs and port-state transitions are unavailable.
   - Possible branches remain switch reboot, switch power interruption, cable/connector bounce, physical link flap, or external power instability.
4. Check traffic safety during link loss.
   - Scheduler should hold reservations/occupied segments when command status/state visibility is delayed by link loss.
   - Review whether route release or follower admission occurred during `08:51:01-08:51:11`.
5. Improve observability for recurrence.
   - Replace unmanaged switch with managed switch or add IPC-side link-state and switch-reachability monitoring.
   - Closure requires recurrence-free monitoring plus port/link counters or logs.

## Evidence Needed

- IPC `enp2s0` link-state history, NIC driver logs, ethtool counters, and interface flap monitoring around `08:51`.
- Managed-switch port logs/counters if available: link up/down, PoE/power, errors, STP/loop, DHCP/ARP, and reboot/uptime.
- Power quality or external supply evidence for IPC/switch/AP chain.
- Pcap/MQTT latency evidence for `robot/state`, `robot/command/status`, and `robot/commandSet/create` during `08:51:01-08:51:12`.
- Scheduler reservation/route logs around the collision and command-delay window.
- Post-change observation after managed switch or link monitoring is added.

## Logs And Files To Inspect

- `cases/accepted/test-floor-traffic/0010-EUtowogtqiX1GPkeOD4cuUIMn5b-2026-03-26-二楼调度的蚂蚁机器人撞车.md`
- `assets/test-floor-traffic-pt-0010/001-image-c4fab2b16402.jpg`
  - JPEG, `1753 x 828`.
  - Shows dense `WARNING` rows from RCS/processing logs: multiple robots have `command ... leave time is too long` around `08:50:26-08:51:46`, including A2041, A3772, A3778, A2048, A2044, and A3763.
- `assets/test-floor-traffic-pt-0010/002-image-ccb02119d057.png`
  - PNG, `733 x 93`.
  - Shows `C111 systemd-networkd` `enp2s0: Lost carrier` at `08:51:01` and `enp2s0: Gained carrier` at `08:51:11`.
- Source ping snippets:
  - `10.0.64.127` and `10.0.64.128` time out for about 10 seconds.
  - AP `10.0.64.51` times out across the same link-loss window.
- Search terms: `test-floor-traffic-pt-0010`, `A2046`, `A3771`, `A3769`, `A2048`, `10.0.64.127`, `10.0.64.128`, `10.0.64.51`, `enp2s0`, `Lost carrier`, `Gained carrier`, `leave time is too long`, `非网管型交换机`, `可管理型交换机`.

## Likely Causes

- IPC downstream link dropped for about 10 seconds, interrupting AP/robot visibility and causing RCS command/status delays.
- The direct cause of the link drop is unconfirmed because the downstream switch is unmanaged.
- Plausible branches are unmanaged switch reboot, switch power loss, link/cable/connector bounce, external power disturbance, or physical layer instability.
- Collision likely followed stale/delayed traffic visibility during the link-loss window, but exact route admission needs scheduler logs.

## Exclusion Checks

- Do not route to robot reboot merely because source mentions possible switch reboot; no robot UPTIME reset or `Rebooted` command result is present.
- Do not route to single-robot motion timeout unless a robot-side `DIFF402_ERROR`, motor timeout, or motion log precedes the collision.
- Do not route to DM camera/link-loss unless `DM LOST`, `FUTURE_STATE_NOT_MATCH`, GVSP/GVCP, or robot camera-link evidence exists.
- Do not call the unmanaged switch the confirmed root cause without switch logs, power evidence, or a recurrence test.
- Do not ignore scheduler protection; link loss explains state delay, but traffic safety still depends on reservation/occupancy handling.

## Confirmed Examples

- None. `test-floor-traffic-pt-0010` confirms link-loss fault localization but not the downstream physical root cause.

## Unresolved Examples

- `test-floor-traffic-pt-0010`: multi-Ant collision around `08:50-08:51`; RCS logs show many `leave time is too long` warnings, robot/AP ping snippets time out, and C111 `enp2s0` loses carrier at `08:51:01` then recovers at `08:51:11`. Source confirms IPC-to-switch cable is a finished cable and basic physical connection is normal, but the downstream switch is unmanaged, so switch reboot/power/link cause remains unconfirmed.

## Specialist Routing

- Start with `network-infra` for IPC NIC carrier loss, switch/AP path, cable/connector, power, and link monitoring.
- Add `scheduler-traffic` for reservation/occupancy behavior during the 10-second visibility gap.
- Add `vision-media` only for collision scene confirmation if media is available.
- Add `embedded-software` only if robot-side logs show additional reboot, motion, or DM evidence.
