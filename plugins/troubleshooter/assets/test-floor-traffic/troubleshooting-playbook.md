# Test Floor Traffic Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Ant Charging Pile Docking Or Power-Loss Battery Drain

Knowledge file: `docs/test-floor-traffic/knowledge/ant-charging-pile-docking-or-power-loss-battery-drain.md`

### First Checks

1. Confirm the stationary drain pattern.
   - Read robot-side logs for `robotLabel`, `bat_percentage`, `current_x`, `current_y`, and motor velocity.
   - If battery decreases to `0` while `current_x/current_y` remain fixed and `motor_1_vel = 0, motor_2_vel = 0`, treat it as a stationary drain-at-charger problem.
2. Split the charger branch.
   - Mechanical docking/contact failure: duckbill did not enter the charging port, height/alignment changed, connector travel is blocked, or contacts are worn.
   - Charger power/trip failure: breaker/switch is off or tripped, AC input is absent, plug/socket is loose, charger output relay/contactor is off, or the pile was manually powered down.
3. Check scheduler only after charger contact/power.
   - Scheduler may route the robot to the charger, but it does not explain continued drain at a stationary charger coordinate unless logs show wrong-pile assignment, early charge release, or no charging task.
4. Exclude boost/CAN stale-battery branch unless there is direct CAN/boost evidence.
   - Require CANopen `7F`, `0x8110`, PDO loss, boost voltage/SOC collapse, or RMS-vs-robot telemetry mismatch before using the boost-module stale-battery pattern.

### Evidence

- Robot ID and charger ID from source, photo, or label.
- Robot-side battery sequence and last stationary pose.
- Charging-pile physical photo: robot position, duckbill, charging port, pile height/alignment.
- Charger power photo or log: breaker/switch, AC input, plug/socket, relay/output status.
- Charger telemetry: charging current, voltage, state, relay, fault/trip record.
- Monitoring video only if it can show the docking/undocking sequence or power event.
- Human operation record if trip or manual power action is suspected.

### Exclusions

- Do not classify as scheduler traffic only because the archive `system_area` is `scheduler_traffic`.
- Do not classify as CAN/boost stale battery from low battery alone.
- Do not infer active charging from physical proximity to a pile.
- Do not infer breaker trip cause from a breaker photo without event logs or operator records.
- Do not treat photos as charging-current proof.
- Do not treat wide-angle monitoring video as insertion/trip proof unless labels, connector state, breaker movement, or indicator state are visible.
- Do not treat a generic charging-pile green-light route as sufficient when the fault is battery drain from docking or charger power loss.

### Examples

- `test-floor-traffic-pt-0110`: A3763 was found dead in front of `J33A50CS`; source says the duckbill did not insert after charger height was changed, and charging returned to normal after height correction. Photos show A3763/J33A50CS and the duckbill mechanism. Log identifies `robotLabel: A3763`, battery drops from `49` to repeated `0`, and tail pose stays near `current_x = 100000.601562`, `current_y = 114998.796875` with motor velocity zero. Direct charger-current telemetry is missing, so the reusable confirmed pattern is mechanical docking/contact failure from source plus stationary drain evidence.

- `test-floor-traffic-pt-0110`: A2055 was found dead near `2442F09CS`; source says the pile tripped for unknown reason and may have been human-caused. Photos show A2055/2442F09CS and the Schneider breaker/power connector. Log identifies `robotLabel: A2055`, battery drops to repeated `0`, and tail pose stays near `current_x = 108001.601562`, `current_y = 114999.796875` with motor velocity zero. Direct charger-side trip telemetry and operator-action records are missing, so the power/trip branch is likely but not electrically confirmed.

## Ant Reboot Command Cancel Collision Chain

Knowledge file: `docs/test-floor-traffic/knowledge/ant-reboot-command-cancel-collision.md`

### First Checks

- Robot-controller/NXP restart while the command set was active.
- Reset initiator: firmware/watchdog/hard fault, battery/boost/power, controller hardware, operator action, or impact-induced reset.
- Scheduler stale-occupancy/reservation handling after heartbeat loss.
- Physical participant mapping, clock alignment, and first-contact order.
- Network visibility loss versus actual controller reset.
- DM/localization and CAN branches only when event-local evidence appears.

### Evidence

- Raw heartbeat and reconnect history for the affected robot.
- Continuous robot logs through reset, reset reason/registers, crash dump, watchdog, brownout, rail/boost/battery telemetry, and operator actions.
- RCS/RMS/SAS reservation, occupied/conflict-segment, route-release, follower-admission, and collision-event logs.
- Dynamic-label-to-physical-serial mapping and synchronized robot/scheduler/CCTV clocks.
- Video covering the complete impact window with readable identities or independently aligned positions.
- Event-local interface, MQTT, raw CAN, CANopen/motor, and controller-power evidence.
- Corrective action plus repeated dense-traffic replay and recurrence duration.

### Exclusions

- Do not infer reset time or cause from delayed `CANCELLED / Rebooted` alone.
- Do not call reboot the proven collision initiator until heartbeat/reset and collision clocks establish order; impact-induced reset remains possible.
- Do not classify DM camera/link loss from recurrent NoRead warnings or unrelated earlier GVCP timeouts without event-local `DM LOST`, future-state mismatch, or link evidence.
- Do not classify CAN root cause from archive metadata or post-restart `CANopenStack starting`; require raw frames, CANopen errors, node heartbeat loss, motor faults, or power evidence.
- Do not identify A3766 or first contact from unlabeled video or an unmapped post-event whiteboard.
- Do not call scheduler fault confirmed without reservation/occupied-segment/route-release evidence.
- Do not claim a fix without corrective action and recurrence-free replay.

### Examples

- `test-floor-traffic-pt-0108`: active A3766 command plus a later uptime reset/log discontinuity and delayed `CANCELLED / Rebooted` outcome. This proves restart during a missing interval, not reset cause or collision direction.
- `test-floor-traffic-pt-0009`: low-uptime Wormhole startup, MQTT/control resubscription, CAN/BRLAN capture restart, and A3767 label recovery support a robot-runtime restart family; reset cause and collision order remain open.

- `test-floor-traffic-pt-0108`: exact reset time/cause, raw heartbeat edge, participant mapping, scheduler reservation behavior, impact order, corrective action, and recurrence result remain unavailable.
- `test-floor-traffic-pt-0009`: no reset reason, raw scheduler reservations, label-readable synchronized collision sequence, component fix, or recurrence acceptance is available.

## Ant Rotation Motion Timeout NXP Firmware Skew Collision

Knowledge file: `docs/test-floor-traffic/knowledge/ant-rotation-motion-timeout-nxp-firmware-skew-collision.md`

### First Checks

1. Start from the first stopped robot and command failure.
   - The initiating evidence is `A2044` rotation timeout, not only "撞车".
   - Pull the failed command label, robot task, command type, target angle/pose, planned duration, motor state, and DIFF402/MOVER_MOTOR detail.
2. Separate motion-control timeout from network visibility.
   - `DIFF402_ERROR#MOVER_MOTOR#motion timeout` points to robot-side motion/drive/firmware branch.
   - Ping loss on `A2044` and `A3778` IP pairs is a supporting network-quality clue, but source also says IPC-to-Wormhole/AP network had no packet loss in the same window.
   - Do not diagnose AP backbone/topology first unless shared AP/switch/router loss or MQTT latency is proven.
3. Check NXP firmware/version skew.
   - Screenshot evidence highlights `A2044` and `A2046` with older NXP version `v0.7.0-20-ga0d677d` while surrounding robots show `v0.7.0-22-g4268900`.
   - Source resolution updates two Ant NXP firmwares to `v0.7.0-22-g4268900`.
   - Treat firmware update as a strong mitigation/resolution clue, but still require retest or firmware diff to call root cause confirmed.
4. Check traffic protection after the first robot stalls.
   - Once `A2044` is motion-timeout/stalled, scheduler should hold its occupied/conflict segment and prevent following or front-side robots from entering collision space.
   - Review heartbeat, reservation, occupied segment, command status propagation, and route-release policy.
5. Keep neighboring collision order explicit.
   - `A2048` and `A3778` are affected collision participants; do not assume they initiated the fault unless their logs show an earlier timeout, reboot, DM loss, or route violation.

### Evidence

- A2044 NXP/drive log around `2026-03-25T02:11:58Z` to `02:12:20Z`: command receive, rotation start, DIFF402 state, MOVER_MOTOR status, encoder/angle, current/torque, motor alarm, and timeout threshold.
- A2044, A2048, and A3778 scheduler/RMS logs around local `10:11:58` to `10:16:30`: command status propagation, heartbeat, route reservation, occupied/conflict segment, and collision/safety-stop events.
- Robot-side ping/MQTT/heartbeat evidence for both wireless interfaces; distinguish robot-link packet loss from AP/backbone loss.
- NXP firmware inventory before and after update, plus firmware changelog or diff for rotation timeout / motor control fixes.
- Post-update retest under the same 2F dense-traffic rotation scenario.
- Label-readable video or synchronized event reconstruction proving collision order.

### Exclusions

- Do not route to AP topology rollback unless there is AP relocation, router/switch topology change, shared synchronized outage, or source resolution says topology rollback fixed recurrence.
- Do not route to reboot branch unless UPTIME reset, `Rebooted`, heartbeat disappearance/reconnect, or Wormhole startup logs are present.
- Do not route to DM camera/link-loss collision unless `DM LOST`, `FUTURE_STATE_NOT_MATCH`, GVSP/GVCP, or camera link-flap evidence appears before the collision.
- Do not call packet loss the root cause from ping alone; the command failure is a robot-side motion timeout and the AP ping is clean.
- Do not call NXP firmware root cause confirmed without post-update retest, firmware diff, or repeated timeout disappearance under the same scenario.
- Do not use unlabeled monitoring video as proof of which robot hit first.

### Examples

- None. `test-floor-traffic-pt-0007` confirms a reusable diagnostic pattern and source mitigation, but local evidence does not prove the exact firmware defect or post-update recurrence result.

- `test-floor-traffic-pt-0007`: A2044 failed rotation command `A2044-S42323-2026-03-25T02:11:58.570Z-command-label-3` at `2026-03-25T02:12:19.720Z` with `DIFF402_ERROR#MOVER_MOTOR#motion timeout`; A2048/A3778/A2044 collision followed in 2F dense traffic. Ping snippets show 44% loss on A2044/A3778 IP pairs but clean AP ping, and device-list screenshot highlights older NXP version on A2044/A2046. Source resolution updated two Ant NXP firmwares to `v0.7.0-22-g4268900`. Missing drive logs, scheduler reservations, firmware diff, label-readable collision video, and retest keep root cause partially unresolved.

## AP Topology Cascade Latency Collision

Knowledge file: `docs/test-floor-traffic/knowledge/ap-topology-cascade-latency-collision.md`

### First Checks

1. Start with topology change.
   - Preserve the exact before/after AP, router, PoE switch, server, and robot subnet paths.
   - If the issue appears after AP relocation or electrical-cabinet network changes, do not start from single-robot hardware.
2. Quantify MQTT/control-plane latency.
   - Compare command status publish times, command set creation, and robot state freshness.
   - Look for `receive time is too long`, delayed `robot/command/status/*`, and stale `robot/state/*`.
   - If ping logs exist, group `timed out` windows by second across robot IPs; synchronized multi-device windows are stronger shared-infrastructure evidence than single-host loss.
3. Inspect cascaded network devices.
   - Extra router/NAT or cascaded PoE switch can add asymmetric routing, buffering, broadcast isolation, or unstable AP uplink behavior.
   - Check whether MQTT broker paths cross multiple subnets such as robot `10.0.64.x`, server `192.168.2.x`, and container `172.24.x.x`.
   - Repeating two-pulse outages, such as a 5-6 second disconnect followed shortly by a 7-8 second disconnect once per hour, should trigger checks for router/switch/AP scheduled jobs, STP/loop reconvergence, ARP/DHCP behavior, watchdogs, or uplink resets.
4. Check scheduler collision protection as the second layer.
   - Delayed robot state can make scheduler reservations stale.
   - Verify whether route/occupancy protection holds segments when robot state is late or disconnected.
5. Validate by rollback/simplification.
   - Restore known-good AP topology, remove added router/switch cascade, and rerun the same multi-robot traffic.
   - Closure requires no recurrence plus latency/disconnect counters returning to normal.

### Evidence

- Before/after network topology diagram, including AP uplink, InHand router, TP PoE switch, broker/server, and robot subnet.
- AP controller logs: client roaming, RSSI, retries, disconnect reason, channel utilization.
- Switch/router logs: port flaps, loops, NAT/firewall, DHCP, ARP, packet drops, queue/buffer stats.
- Pcap decoded by robot ID/topic, including publish-to-consume latency for `robot/state`, `robot/command/status`, and `robot/commandSet/create`.
- Scheduler reservation/route logs around collision.
- Physical collision photos/video and exact robot IDs involved.

### Exclusions

- Do not blame DM camera/link loss unless robot-local DM/GVSP/GVCP/link-flap evidence exists before collision.
- Do not blame reboot unless UPTIME reset, reset reason, or heartbeat disappearance proves it.
- Do not blame a single Ant if many robot topics show latency or network topology rollback removes recurrence.
- Do not blame a single Ant if multiple robot/device IPs time out in the same seconds.
- Do not include hosts that are unreachable for the whole capture as evidence of synchronized outage.
- Do not treat physical collision photos as proof of initiating order.
- Do not call the network fix proven by topology change alone; verify latency/disconnect counters and repeat traffic.

### Examples

- `test-floor-traffic-pt-0059`: second-floor dispatch test environment collision case. Source says after `2026-03-23 14:28`, topology was restored to match the state before AP relocation, and the InHand router plus cascaded TP PoE switch were removed; disconnection had not recurred. Local assets include collision/blocked-scene photos, Wireshark screenshots where A3775 command status goes from `PROCESSING` at `18:01:32.599666` to `COMPLETE_SUCCESS` at `18:01:48.727407`, terminal `receive time is too long` warnings, RCS logs with repeated A2036/A4883 layout warnings, and a pcap carrying MQTT robot state/command traffic.

- `test-floor-traffic-pt-0006`: second-floor dispatch test collision involving `A3767`, `A3775`, and `A2048`. Source says after `2026-03-23 14:28`, topology was restored to the pre-AP-move state and the InHand router plus cascaded TP PoE switch were removed; no disconnection had appeared at source time. Local ping logs show five devices (`10.0.64.126`, `.127`, `.134`, `.135`, `.145`) all timed out in eight synchronized groups: `10:22:04/21`, `11:22:49/23:06`, `12:23:34/23:51`, and `13:24:19/24:36`, with roughly 6-second then 8-second outages. `10.0.64.136` was excluded because it was unreachable from the beginning. The `processing_logic` screenshot shows `A3775` and `A3767` command `leave time is too long` warnings around the same event family.

- `test-floor-traffic-pt-0059`: exact topology diagram, AP/switch/router logs, per-robot pcap latency statistics, and scheduler reservation logs are not local; collision order remains unproven from photos alone.
- `test-floor-traffic-pt-0006`: exact topology diagram, AP/router/switch logs, DHCP/ARP/STP/link counters, robot logs, scheduler reservation logs, and post-rollback monitoring logs are not local; ping logs prove shared outage timing but not which infrastructure device caused it.

## Boost Module Protection With CANopen Pre-op And Stale Battery

Knowledge file: `docs/test-floor-traffic/knowledge/boost-module-canopen-preop-battery-stale.md`

### First Checks

1. **Establish telemetry freshness before diagnosing power.**
   - Compare raw producer frames, NXP-consumed battery, Wormhole/helper output,
     and RMS/Kafka with timestamps and source-file identity.
   - `pt-0109`: raw CAN2 SOC falls `18.9 -> 0%`; NXP/RMS stays `58`; Wormhole
     stays `19.0%` while citing one older `04:27:09.pcap`.
2. **Separate CAN interfaces and producer/consumer roles.**
   - Full CAN1 decode: node `0x50` heartbeat `05` in all `13,770` samples.
   - Full CAN2 decode: node `0x50` heartbeat `7f` in all `2,696` samples.
   - CAN2 boost `0x1FB/0x2FB` frames continue at about 5 Hz. A transmitting
     producer does not prove the Pre-operational NXP consumer processes PDOs.
3. **Treat the overflow transition as a claim until the edge is captured.**
   - Embedded code analysis maps `CO_CAN_ERRTX_OVERFLOW` ->
     `CO_EM_CAN_TX_OVERFLOW` -> `0x8110`, error register `0x10`, and with
     `NMT_CONTROL=0x2011`, `05 -> 7f`.
   - The reviewed PCAPs contain no EMCY `0x8110`, NMT command, boot-up, error
     frame, or state transition. CAN2 begins and ends in `7f`.
4. **Keep the physical power/protection branch open.**
   - Very low SOC plus output-voltage sag and high battery current support a
     depleted-energy, battery/BMS, or boost-protection risk.
   - Source says voltage below `3.2V` triggered protection, but available
     logs/PCAPs stop before the reported shutdown and contain no protection
     state or reset reason.
5. **Treat network/media clues as side branches.**
   - 4G power cycling and `ttyS2` overrun are not CANopen overflow evidence.
   - A brief red robot state light without identity or blackout is not
     electrical shutdown proof.

### Evidence

- Pre-event CAN2 capture containing the asserted EMCY and `05 -> 7f` edge.
- CAN2/NXP/Wormhole logs through and after the reported shutdown.
- Raw BMS/pack voltage and current, calibrated terminal waveform, boost
  protection state/threshold, and charging-pile electrical state.
- Exact NXP and CANopen source/firmware revision matching the code analysis.
- Video or physical evidence identifying the target robot and charging state.
- Repair/change record, repeat reproduction, and long recurrence-free test.

### Exclusions

- Do not claim `0x8110` from byte search when no decoded EMCY frame exists.
- Do not use CAN1 `05` to clear CAN2 `7f`.
- Do not call raw `0x1FB/0x2FB` presence proof that the NXP consumer updated.
- Do not call a constant Wormhole value current when every line references one
  old source file.
- Do not call RMS online/battery state proof of physical power health.
- Do not attribute the shutdown to boost protection, BMS, battery, charging
  pile, scheduler, collision, or 4G without event-aligned evidence.
- Do not declare fixed without a recorded change and post-change acceptance.

### Examples

- `test-floor-traffic-pt-0109`, Ant 3.0 `K17A31AN`:
  - source-reported power-off at local `13:17:33`;
  - RMS at `13:17:19`: K1731 online, idle, no errors, battery `58`;
  - NXP: 552 battery reports all `58`, ending `13:16:11` local;
  - Wormhole: 93 reports all `19.0%`, each from old `04:27:09.pcap`;
  - raw CAN2: SOC `18.9 -> 0%`, node `0x50` always `7f`, boost frames continue;
  - raw CAN1: node `0x50` always `05`;
  - both captures: no `0x8110`, NMT edge, boot-up, or CAN error frame;
  - source protection and overflow causes remain unverified because event data
    and post-fix evidence are missing.

- `test-floor-traffic-pt-0109`: the initiating `0x8110`/state edge, final
  shutdown sequence, protection state, electrical cause, repair, and
  acceptance remain unresolved.

## DM Camera Link Loss Collision Chain

Knowledge file: `docs/test-floor-traffic/knowledge/dm-camera-link-loss-collision-chain.md`

### First Checks

- Confirmed branch: the first stopped robot must be identified before blaming the later collision.
  - In `test-floor-traffic-pt-0008`, source text says A3772 reported `DM code lost` at `01:59:37` and stopped near `N3`.
  - A3767 then executed `A3767-S46169-2026-04-08T17:59:37.818Z-command-label-6` from `N1` toward `N3` and collided with A3772.
  - The monitoring video thumbnail shows the relevant 2F area at `2026-04-09 02:03:28`, but the collision point is a blind spot.
  - Recovered whiteboard `014` is a post-collision photograph labeling A3772 at the front and A3767 immediately behind; whiteboard `015` is a route sketch labeling N1/N2/N3, A3772 nearest N3, and A3767 immediately behind toward N2. These support the source-reported physical layout, not dynamic order or scheduler reservation state.
- Confirmed branch: A3772 had local DM/barcode link symptoms before the stop.
  - `011-source-O2T4bo311oT5LOxJuJGcPKybn5e.log` shows `gvsp poll timeout`, `gvcp poll timeout`, `failed to receive success ack`, and barcode heartbeat failures before the final stop.
  - At `2026-04-08T17:59:36Z`, A3772 logs `DM LOST, distance without barcode update: 3005.832722 mm`.
  - At `2026-04-08T17:59:37Z`, A3772 logs `CoordY is not as expected. expected value: 102000, actual value: 103767.265625, tolerance: 100`.
  - A3772 command `A3772-S44142-2026-04-08T17:59:05.997Z-command-label-6` ends with `COMPLETE_FAILURE` for `DIFF402_ERROR#MOVER_MOTOR#DM code lost` and `FUTURE_STATE_NOT_MATCH#CoordY`.
- Confirmed branch: A3772 local `lan1` link flapped during and after the failure window.
  - `010-source-Jv0zbRPa0okCzzxfCs1czK0UnWf.log` shows dense `lan1: Link is Down` / `Link is Up - 100Mbps/Full` events from `2026-04-08T17:59:34Z` through the following minutes.
  - Image evidence also shows the same `lan1` flapping around the event.
  - For `test-floor-traffic-pt-0008`, the revision-522 proof pack reviewed 4 logs and 9 images: `010` has 19 `lan1: Link is Down` and 17 `lan1: Link is Up` events; `011` has 14 `gvsp poll timeout`, 13 `gvcp poll timeout`, 3 heartbeat/packet failure groups, one `DM LOST` at `2026-04-08T17:59:36Z`, and one `COMPLETE_FAILURE` at `17:59:37Z`; `012` has 1,432 down and 1,450 up events through `2026-04-13`; `013` has 520 down and 491 up events on `2026-04-15` after cable-swap context.
  - Newly visible image `016-image-QJDkbXZFkobiPPxN36ecd7RonOh.png` independently shows repeated A3772/Wormhole `lan1` Down/Up transitions from `2026-04-12T22:01:26Z` through `2026-04-13T05:45:14Z`; it corroborates persistence but still does not isolate the failed component.
  - Training pack: `training/test-floor-traffic/case-packs/test-floor-traffic-pt-0008.md`.
- Confirmed branch: A3778 repeated the same failure pattern in `test-floor-traffic-pt-0107`.
  - A3778 command `A3778-S55772-2026-05-05T16:29:51.767Z-command-label-0` starts as `PROCESSING` for a `MOVE` to `coordY=102000`.
  - At `2026-05-05T16:29:58Z`, A3778 logs dense `gvsp poll timeout` and `gvcp poll timeout`; at `16:29:59Z`, barcode heartbeat logs `failed to receive success ack`, `failed to send packet`, and `failed to get heartbeat status`.
  - At `2026-05-05T16:29:59Z`, A3778 logs `DM LOST, distance without barcode update: 3012.835117 mm`.
  - At `2026-05-05T16:30:01Z`, A3778 fails future-state check: `CoordY` expected `102000`, actual `103721.218750`.
  - At `2026-05-05T16:30:01Z`, A3778 reports `COMPLETE_FAILURE` for `DIFF402_ERROR#MOVER_MOTOR#DM code lost` plus `FUTURE_STATE_NOT_MATCH#CoordY`; the following spin command is cancelled.
  - A Wormhole screenshot at `2026-05-06T00:29:58+0800` shows `lan1: Link is Down` and `br-lan: port 1(lan1) entered disabled state`, aligning the robot-local DM timeout with the NXP-Wormhole physical link branch.
- Confirmed branch: MQTT/control-plane visibility can lag the robot-side failure.
  - In `test-floor-traffic-pt-0107`, A3778 logs `MQTT client disconnected -116` at `2026-05-05T16:30:06Z`, reconnects at `16:30:38Z`, then reports `Missing block(s)` and `NoRead status ongoing`.
  - The command-status screenshot shows external `COMPLETE_FAILURE` visible at local `2026/5/6 00:30:39`, after robot-side failure at `00:30:01`.
- Likely branch: scheduler/traffic logic must be checked as the secondary safety layer.
  - The direct initiating fault is A3772 localization/link loss, but A3767 still received or continued a route into the occupied conflict area.
  - Determine whether scheduler knew A3772 was failed near `N3`, whether reservation/future-state occupancy was released incorrectly, and whether the blind spot/route segment had conflict protection.
  - In `test-floor-traffic-pt-0107`, source text says A3769 hit A3778 around `00:30:28`; this needs A3769 route/reservation logs to prove the scheduling branch.
- Excluded branch for this case: broad robot network outage as the primary explanation.
  - Around `02:02`, screenshots show A3767 addresses `.134/.135` at `0%` rolling loss and A3772 addresses `.140/.141` at `5%` rolling loss, all with low single-digit-millisecond average latency.
  - These narrow samples do not establish a whole-site/AP outage and do not prove the robot-local camera Ethernet segment healthy.
  - This does not exclude DM camera local link failure on A3772 `lan1`.
- Media boundary for this case: the local video is useful as 2F test-area scene/time evidence, but the source says the collision point is a monitoring blind spot. The recovered whiteboards show post-collision lineup and source-reported route geometry; neither proves dynamic order or scheduler state by itself.

### Evidence

- Exact collision position, route segment, and whether the area is covered by traffic reservation/interlock.
- A3772 robot logs before first stop: DM/barcode, `lan1`, motion, future-state, and command status.
- A3767 command timeline and scheduler decision logs around `2026-04-08T17:59:37Z` to confirm when the route to `N3` was issued.
- A3778 robot logs before first stop: `A3778-S55772`, DM/barcode, `lan1`, MQTT disconnect/reconnect, future-state, and command status.
- A3769 command timeline and scheduler decision logs around local `2026-05-06 00:30:01` to `00:30:39` to confirm why it entered A3778's stopped/conflict area.
- RCS/RMS/SAS reservation state for `N1`, `N2`, `N3`, and the relevant corridor before and after A3772 failure.
- Full camera coverage of the blind spot if physical collision sequence matters; recovered whiteboards provide only post-collision layout and a source-authored route sketch.
- Hardware swap results: DM camera cable, camera, Wormhole board, switch port, and whether the fault follows the robot or component.

### Exclusions

- Do not treat the last collision robot as root cause until the first failed/stopped robot is identified.
- Do not use successful ping to robot IPs to exclude DM camera link loss; inspect robot-local `lan1`, barcode heartbeat, GVSP/GVCP, and DM read logs.
- Do not blame scheduler first if robot logs show `DM LOST` and `FUTURE_STATE_NOT_MATCH` before the collision; scheduler is the secondary collision-prevention branch.
- Do not treat `MQTT client connected!` after recovery as proof the movement was safe; compare failure time, reconnect time, and command-status publish time.
- Do not treat `Missing block(s)` after reconnect as root cause by itself; it is usually recovery/stale stream evidence after local link loss.
- Do not claim physical link root cause from one event alone; confirm with cable/camera/board swaps and whether lan1 flapping follows the component.
- Do not use blind-spot video or post-collision whiteboards as proof of dynamic collision order; use robot and scheduler timelines, while media supports scene and geometry only.

### Examples

- `test-floor-traffic-pt-0008`: A3772 reports DM loss and future-state mismatch at `2026-04-08T17:59:36Z` to `17:59:37Z`; A3767 then collides with the stopped robot near `N3` according to the source analysis.
- `test-floor-traffic-pt-0107`: A3778 reports `DM LOST` at `2026-05-05T16:29:59Z`, `FUTURE_STATE_NOT_MATCH#CoordY` and `COMPLETE_FAILURE` at `16:30:01Z`, MQTT disconnect at `16:30:06Z`, reconnect at `16:30:38Z`, then `Missing block(s)`/`NoRead` after reconnect. Source says A3769 hit A3778 during this stale/failure window.

- `test-floor-traffic-pt-0008`: A3772 `lan1` continues to flap after DM camera cable swap, and A3778/A3772 Wormhole board swap was planned. Final component-level root cause is not confirmed in the visible case.
- `test-floor-traffic-pt-0107`: final component-level cause of A3778 `lan1` down is not confirmed; scheduler/RCS logs for A3769 are still needed to prove the secondary collision-prevention failure.

## IPC enp2s0 Carrier Drop Unmanaged Switch Collision

Knowledge file: `docs/test-floor-traffic/knowledge/ipc-enp2s0-carrier-drop-unmanaged-switch-collision.md`

### First Checks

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

### Evidence

- IPC `enp2s0` link-state history, NIC driver logs, ethtool counters, and interface flap monitoring around `08:51`.
- Managed-switch port logs/counters if available: link up/down, PoE/power, errors, STP/loop, DHCP/ARP, and reboot/uptime.
- Power quality or external supply evidence for IPC/switch/AP chain.
- Pcap/MQTT latency evidence for `robot/state`, `robot/command/status`, and `robot/commandSet/create` during `08:51:01-08:51:12`.
- Scheduler reservation/route logs around the collision and command-delay window.
- Post-change observation after managed switch or link monitoring is added.

### Exclusions

- Do not route to robot reboot merely because source mentions possible switch reboot; no robot UPTIME reset or `Rebooted` command result is present.
- Do not route to single-robot motion timeout unless a robot-side `DIFF402_ERROR`, motor timeout, or motion log precedes the collision.
- Do not route to DM camera/link-loss unless `DM LOST`, `FUTURE_STATE_NOT_MATCH`, GVSP/GVCP, or robot camera-link evidence exists.
- Do not call the unmanaged switch the confirmed root cause without switch logs, power evidence, or a recurrence test.
- Do not ignore scheduler protection; link loss explains state delay, but traffic safety still depends on reservation/occupancy handling.

### Examples

- None. `test-floor-traffic-pt-0010` confirms link-loss fault localization but not the downstream physical root cause.

- `test-floor-traffic-pt-0010`: multi-Ant collision around `08:50-08:51`; RCS logs show many `leave time is too long` warnings, robot/AP ping snippets time out, and C111 `enp2s0` loses carrier at `08:51:01` then recovers at `08:51:11`. Source confirms IPC-to-switch cable is a finished cable and basic physical connection is normal, but the downstream switch is unmanaged, so switch reboot/power/link cause remains unconfirmed.

## Wormhole MQTT PUBREC Delay Collision

Knowledge file: `docs/test-floor-traffic/knowledge/wormhole-mqtt-pubrec-delay-collision.md`

### First Checks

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

### Evidence

- Robot NXP/Wormhole log covering command receive, motion completion, status publish, MQTT retries, and next command receive.
- RMS/Kafka command-status screenshots or exported records for the same command labels.
- MQTT broker log or pcap for QoS2 `PUBLISH/PUBREC/PUBREL/PUBCOMP` timing.
- Wormhole CPU/load/work-queue metrics if available.
- Scheduler/RCS reservation and route logs for the follower robot during the stale-state window.
- Monitoring video or photos for physical collision timing; do not use them alone to identify robot IDs.

### Exclusions

- Do not classify as motion slowness if robot-side trajectory elapsed time matches planned time.
- Do not classify as DM camera/link loss without local DM/GVSP/GVCP/future-state evidence before the collision.
- Do not classify as AP topology cascade unless multi-device outage, topology change, or rollback evidence exists.
- Do not prove collision order from video alone when robot labels are not visible.
- Do not call Wormhole CPU high load confirmed unless CPU/load metrics exist; without metrics, keep it as likely communication-side load/stall.

### Examples

- `test-floor-traffic-pt-0106`: A3771 command set `A3771-S54981-2026-04-22T00:27:51.612Z` in the 2F test environment. Local NXP log shows `command-label-1` trajectory completed in `3.170s` vs planned `3.162s`, then `command-label-2` completion/status hit two MQTT QoS2 PUBREC waits with retries `1` and `2`. `command-label-3` was received only after the retry window. Source text says A3766 hit A3771 because A3771's command completion was too late. Video frames confirm the scene and abnormal adjacent robots around camera time `08:29:09` to `08:29:14`, but do not label the robots.

- `test-floor-traffic-pt-0106`: no A3766 scheduler/reservation log, no broker-side pcap/log, and no Wormhole CPU metric are local. The reusable conclusion is a PUBREC/status visibility-lag collision pattern, not a confirmed hardware CPU root cause.
