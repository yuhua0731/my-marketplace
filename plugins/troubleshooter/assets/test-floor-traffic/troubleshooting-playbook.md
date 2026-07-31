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

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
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

1. Establish arrival and stationary drain.
   - Align robot identity, final command, expected/actual coordinate, command completion, last nonzero motor state, battery sequence, and uptime.
   - A stationary decline confirms failed charging after arrival, not why charging failed.
2. Test mechanical contact.
   - Check pile height, robot/pile datum, duckbill insertion depth and travel, spring/pusher force, lateral/yaw alignment, contact wear/contamination, obstruction, and recent bracket/height work.
   - Preserve before-state measurements before adjustment; compare with a known-good pile/robot under the same pose.
3. Test charger power delivery.
   - Preserve as-found breaker reference/state, AC input, plug/socket, protection, relay/contactor, charger output voltage/current, fault/trip history, and operator actions.
   - A breaker photo or source report is not a timestamped trip event or cause.
4. Test robot-side acceptance and telemetry.
   - Correlate charger output with pack current/voltage, BMS charge permission, contactor, SOC, boost/power path, and robot-versus-RMS telemetry.
   - Use CAN/boost branches only when direct telemetry, error, or divergence exists.
5. Check scheduler only when the charge lifecycle is abnormal.
   - Require wrong-pile assignment, no/aborted charge task, premature release, reservation conflict, or map/config mismatch. Successful final motion makes traffic a secondary branch.
6. Add runtime protection.
   - After arrival, require contact plus current/voltage or bounded SOC response. Alarm and stop indefinite dwell when SOC continues falling without charging proof.

### Evidence

- Robot ID, charger ID, authoritative coordinate/pile mapping, final command, pose, motor state, uptime, and battery timeline.
- Charger/robot datums, measured height and insertion depth, pusher travel/force, contact surface, and timestamped before/after photos.
- Breaker as-found state with reference marks, AC input, charger output voltage/current, relay/contactor/contact-sensor state, fault/trip event, and operator history.
- Pack current/voltage, BMS charge permission/contactor, SOC response, boost/CAN evidence, and RMS comparison where relevant.
- Monitoring video with readable identity and complete docking/power-loss window; synchronize robot, charger, scheduler, and camera clocks.
- Post-fix charging curve, controlled A/B test, exact intervention, repeated cycles, and recurrence-free duration.

### Exclusions

- Do not classify as scheduler traffic only because archive `system_area` says `scheduler_traffic`.
- Do not infer contact, current, or battery acceptance from charging-coordinate arrival or physical proximity.
- Do not infer breaker trip state or cause from a static breaker photo without reference, event record, or measurements.
- Do not infer shutdown solely from battery value `0`.
- Do not use `PowerFsm` strings as charger-state evidence.
- Do not classify as boost/CAN stale battery from low SOC alone.
- Do not claim fixed from an intervention statement without post-fix charging telemetry and recurrence evidence.

### Examples

- `test-floor-traffic-pt-0110`, A3763/J33A50CS: the final MOVE to `(100000,115000)` completes at `09:57:26Z`; the robot is stationary near `(100000.6,114998.8)` by `09:57:31Z`, and battery falls from about 24% to first 0 at `11:40:03Z`. Source says a previous-day pile-height change prevented duckbill insertion, then height correction restored normal charging. This is an operationally sufficient mechanical contact resolution, but lacks pre-failure measurements, charger current, and post-fix charging curve.

- `test-floor-traffic-pt-0110`, A2055/2442F09CS: the final MOVE to `(108000,115000)` completes at `11:32:23Z`; the robot is stationary near `(108001.6,114999.8)` by `11:32:27Z`, and battery falls from about 24% to first 0 at `13:24:08Z`. Logging continues at 0 through `13:29:54Z`. Source says the pile tripped for an unknown reason and may have been affected by human action; no breaker event, AC/output telemetry, operator record, or shutdown edge confirms that branch.

## Ant Reboot Command Cancel Collision Chain

Knowledge file: `docs/test-floor-traffic/knowledge/ant-reboot-command-cancel-collision.md`

### First Checks

- Runtime discontinuity by owning layer: Wormhole/Linux host, NXP/motion controller, downstream CAN node, or service-only recovery.
- Reset initiator: planned firmware/operator action versus unexplained watchdog/hard fault, battery/boost/power, storage/resource pressure, controller hardware, or impact-induced reset.
- Scheduler stale-occupancy/reservation handling after heartbeat loss.
- Physical participant mapping, clock alignment, and first-contact order.
- Network visibility loss versus actual controller reset.
- CAN logging/resource branch: capture volume, retention lock ownership, free space, I/O latency, CPU/memory pressure, and controlled logging-on/off comparison.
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
- Do not classify CAN logging as reset cause from rotation counts, retention-lock skips, or later continuous uptime after logging stopped; require resource metrics, the exact stop command, and controlled recurrence comparison.
- Do not treat MQTT reconnect, robot-label recovery, or CAN-capture restart as proof that NXP motion, localization, heartbeat, reservation, or safe follower admission recovered.
- Do not classify `rsyslogd` startup alone as host reboot when the uptime counter does not roll back.
- Do not identify A3766 or first contact from unlabeled video or an unmapped post-event whiteboard.
- Do not call scheduler fault confirmed without reservation/occupied-segment/route-release evidence.
- Do not claim a fix without corrective action and recurrence-free replay.

### Examples

- `test-floor-traffic-pt-0108`: active A3766 command plus a later uptime reset/log discontinuity and delayed `CANCELLED / Rebooted` outcome. This proves restart during a missing interval, not reset cause or collision direction.
- `test-floor-traffic-pt-0009`: `UPTIME:3405 -> 31` plus the Wormhole/Linux startup sequence confirms a host-layer restart near local `16:47:13`; later MQTT/control, CAN-capture, and A3767-label recovery prove service visibility only. The NXP/controller state, reset trigger, scheduler safety state, and collision order remain open.

- `test-floor-traffic-pt-0108`: exact reset time/cause, raw heartbeat edge, participant mapping, scheduler reservation behavior, impact order, corrective action, and recurrence result remain unavailable.
- `test-floor-traffic-pt-0009`: no NXP/reset-reason evidence, resource telemetry, exact logging-disable command audit, raw scheduler reservations, label-readable synchronized collision sequence, controlled A/B replay, component fix, or recurrence acceptance is available.

## Ant Rotation Timeout With Unverified Collision Escalation

Knowledge file: `docs/test-floor-traffic/knowledge/ant-rotation-motion-timeout-nxp-firmware-skew-collision.md`

### First Checks

1. Establish one timebase before joining evidence.
   - Record timezone, clock owner, offset, and uncertainty for command JSON, camera overlay, narrative, ping logger, scheduler, Wormhole/NXP, and screenshot.
   - Determine whether `10:16` is collision time, report time, a rounded value, or a clock offset from the `10:12` command/video evidence.
2. Diagnose the first concrete command failure.
   - Start from A2044 `COMPLETE_FAILURE` and `DIFF402_ERROR#MOVER_MOTOR#motion timeout`, not from generic collision or packet loss.
   - Recover target/current angle, pose, trajectory, rotation start, encoder, motor current/torque, drive state, alarm, timeout threshold, obstacle, traction, mechanical resistance, and controller state.
   - A terminal command record proves an outcome at that layer; it does not identify motor, drive, NXP firmware, mechanics, or command-delivery ownership.
3. Test firmware/version causality with a cohort.
   - Compare A2044 and A2046 on `v0.7.0-20-ga0d677d` against A2048/A3778 and same-workload known-good robots on `v0.7.0-22-g4268900`.
   - A2046 is a same-version non-incident control unless its workload or logs show an equivalent timeout.
   - Require exact firmware diff, effective configuration, rollout identity, pre/post timeout rates, and same-path controlled retest.
4. Recompute network visibility in the event window.
   - Count sent, received, missing, duplicate, and late ping samples from raw logs instead of copying a repeated aggregate percentage.
   - Align robot-interface ping, Wormhole/NXP heartbeat, MQTT enqueue/QoS, broker ingress, and RCS/RMS consumption.
   - Continuous ICMP replies do not prove MQTT or scheduler-state health; an aggregate loss field does not prove loss during displayed successful rows.
5. Verify the stalled-robot traffic barrier.
   - From first physical non-completion or terminal failure, preserve A2044 occupancy and every conflict segment until a conservative, evidence-backed release.
   - Trace command status generation/delivery, heartbeat freshness, reservation ownership, route release, conflicting dispatch, stop/bumper events, and safe recovery for A2044/A2048/A3778.
6. Reconstruct physical collision order independently.
   - Use label-mapped synchronized video or robot pose/bumper/command logs.
   - Treat the whiteboard labels and rear/front narrative as source claims until corroborated.
7. Keep alternate timeout branches open.
   - Obstruction, wheel slip/traction, drive or motor fault, encoder/angle divergence, controller overload, CAN state, localization, and mechanical interference remain evidence-gated alternatives.

### Evidence

- Raw A2044 command/NXP/drive logs spanning at least local `10:11:50-10:16:30`: command receive, state transitions, target/current angle, encoder, current/torque, drive alarm, timeout threshold, position, obstruction, and recovery.
- Authoritative mapping from command UTC, camera overlay, ping logger, scheduler/RMS, Wormhole/NXP, and narrative clocks, including timezone and offset.
- Raw ping invocation and complete logs with counter start/reset semantics and missing-reply rows, plus robot-side heartbeat/MQTT and packet capture where available.
- Scheduler/RMS command-status, occupancy, reservation, conflicting-route admission, bumper/stop, and recovery records for A2044, A2048, and A3778.
- NXP `v0.7.0-20-ga0d677d -> v0.7.0-22-g4268900` changelog/diff, package/config identity, A2046 comparison, rollout record, and pre/post timeout statistics.
- Label-readable or independently mapped camera frames covering the first stop and each impact.
- Controlled post-update rotation, dense-traffic, forced-timeout, reservation-retention, and recurrence test report.

### Exclusions

- Do not call `44% loss` the `10:16:00-10:17:00` window loss when all 61 displayed seconds contain replies and counter semantics are missing.
- Do not use continuous ping replies to exclude MQTT, heartbeat, command-status, or reservation-visibility faults.
- Do not call AP/backbone failure from robot-row aggregate fields when the AP excerpt is continuous and no shared carrier/topology event exists.
- Do not call NXP firmware the root cause or the upgrade a fix without diff, same-workload controls, and post-update recurrence evidence.
- Do not identify robots or collision order from the unlabeled monitoring clip.
- Do not promote whiteboard text labels or generated alt text to independent identity, timestamp, or causal evidence.
- Do not assume the `10:12` command/video and `10:16` narrative/ping evidence are synchronized.
- Do not route to reboot, DM-camera loss, CAN, or pure scheduler cause without their own preceding evidence.
- Do not invent a minimum cycle count, soak duration, or zero-recurrence confidence from this case; the source contains no acceptance threshold.
- Do not claim the case repaired, verified, or closed.

### Examples

- None. The case confirms a rotation-command terminal failure pattern and a required stalled-robot containment workflow, not a confirmed component root cause.

- `test-floor-traffic-pt-0007`: source reports an A2044 stall and A2048/A3778/A2044 collision chain. A2044's structured command record ends in motion timeout after `21.150s`; video overlaps that command interval but not the reported `10:16` time, and source-visible media does not prove collision order. The displayed ping rows are continuous despite repeated aggregate loss fields. A2044 and A2046 share the older NXP build, and no firmware diff or post-update result is present.

## AP Topology, Command Overrun, And Collision

Knowledge file: `docs/test-floor-traffic/knowledge/ap-topology-cascade-latency-collision.md`

### First Checks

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

### Evidence

- Versioned before/after topology: AP physical placement, uplink ports, InHand/TL-SF1005/TP switch roles, VLAN/NAT/DHCP mode, broker and server NICs.
- AP controller and client telemetry: RSSI, roam, retries, disconnect reason, channel use, association history.
- Router/switch telemetry: link flaps, STP/loop events, drops, errors, queue/buffer, DHCP/ARP, CPU, watchdog/reboot.
- Robot/Wormhole/NXP evidence: physical trajectory timestamps, command receive/start/end, MQTT reconnect/QoS, CPU/load, localization and motor state.
- RCS/RMS evidence: command-set creation, MQTT publish, status receive, lock wait, Kafka publish, planned leave, reservation/occupancy release, conflicting dispatch.
- Pcap at more than one observation point when possible; deduplicate captures and calculate same-label ingress-to-consumer latency.
- Dynamic-label-to-physical-robot mapping and synchronized video for collision order.
- Post-change loaded repeat duration, fleet size, disconnect count, latency distribution, warning count, and reservation violations.

### Exclusions

- Do not call `PROCESSING -> COMPLETE_*` duration MQTT wire latency without physical-completion evidence.
- Do not blame RCS/Redis when measured service and lock waits are orders of magnitude smaller than the delay.
- Do not promote unrelated robot layout/command warnings to the collision root cause.
- Do not join an earlier `Rebooted` event to a later collision without synchronized reset and impact chronology.
- Do not infer initiating order from static photos.
- Do not name an InHand router, TL-SF1005, TP switch, or FAT AP as failed from rollback correlation alone.
- Do not treat server-side pcap visibility as proof that the wireless path before capture was healthy.
- Do not use duplicated multi-interface packet counts as unique-message statistics.
- Do not treat a post-impact motion timeout as an initiating fault unless the timeline places it before contact.

### Examples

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

- `test-floor-traffic-pt-0059`: exact SPIN overrun cause, physical collision order, reservation release, pre-server wireless behavior, device-specific topology fault, motion-timeout chronology, and bounded loaded post-change validation remain unresolved.
- `test-floor-traffic-pt-0006`: exact topology/port state, AP/router/switch telemetry, DHCP/ARP/STP/link counters, robot logs, scheduler reservation logs, and bounded post-rollback monitoring remain unresolved.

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
  - The `1.560s` `Trajectory_completed` line immediately before failure is the DM-loss braking/short-stop trajectory near `CoordY=103721`, not successful completion of the requested MOVE to `CoordY=102000`.
  - Current revision `241` exposes a recovered whiteboard: its post-event photograph labels `J37A71AN`, `J37A75AN`, `J37A69AN`, and `J37A78AN` in one lineup. It supports final identity/geometry only.
  - The 51.534-second monitoring video was sampled every five seconds and every 0.5 seconds from local `00:30:26-00:30:31`; no labeled or unambiguous collision is visible, so it cannot confirm or refute the source-reported `00:30:28` A3769/A3778 impact.
- Confirmed branch: MQTT/control-plane visibility can lag the robot-side failure.
  - In `test-floor-traffic-pt-0107`, A3778 generates local `COMPLETE_FAILURE` at `16:30:01Z`, logs `MQTT client disconnected -116` at `16:30:06Z`, fails 19 reconnect attempts in the inspected window, and reconnects at `16:30:38Z`.
  - The external status payload is timestamped `16:30:38.993Z` and RCS processes it at `16:30:39.022`; therefore the source statement that A3778 failed only after the local `00:30:28` impact conflates local terminal generation with upstream visibility. The attached robot log does not prove whether the first terminal payload reached the broker before disconnect.
  - After reconnect, eight `Missing block(s)` warnings, eight `ENET_GetRxFrameSize return: 4001` errors, and heartbeat responses coexist with the same `NoRead` episode that began at uptime `545756189ms`. No matching recovery appears before the four-hour log ends at `985300` occurrences.
- Likely branch: scheduler/traffic logic must be checked as the secondary safety layer.
  - The direct initiating fault is A3772 localization/link loss, but A3767 still received or continued a route into the occupied conflict area.
  - Determine whether scheduler knew A3772 was failed near `N3`, whether reservation/future-state occupancy was released incorrectly, and whether the blind spot/route segment had conflict protection.
  - In `test-floor-traffic-pt-0107`, source text says A3769 hit A3778 around `00:30:28`; this needs A3769 route/reservation logs to prove the scheduling branch.
- Excluded branch for this case: broad robot network outage as the primary explanation.
  - Around `02:02`, screenshots show A3767 addresses `.134/.135` at `0%` rolling loss and A3772 addresses `.140/.141` at `5%` rolling loss, all with low single-digit-millisecond average latency.
  - These narrow samples do not establish a whole-site/AP outage and do not prove the robot-local camera Ethernet segment healthy.
  - This does not exclude DM camera local link failure on A3772 `lan1`.
- Media boundary for this case: the local video is useful as 2F test-area scene/time evidence, but the source says the collision point is a monitoring blind spot. The recovered whiteboards show post-collision lineup and source-reported route geometry; neither proves dynamic order or scheduler state by itself.
- Boundary rule for terminal timing: a robot-local `COMPLETE_FAILURE` line proves status generation, not broker/RCS delivery. Keep local sensor/motion failure, MQTT delivery/ack, upstream processing, scheduler occupancy, and physical contact on separate clocks.
- Boundary rule for recovery: `Trajectory_completed`, `MQTT client connected!`, heartbeat response, and `Missing block(s)` each prove only their named layer. Require valid barcode coordinates plus a matching NoRead recovery and successful requested motion before calling localization recovered.

### Evidence

- Exact collision position, route segment, and whether the area is covered by traffic reservation/interlock.
- A3772 robot logs before first stop: DM/barcode, `lan1`, motion, future-state, and command status.
- A3767 command timeline and scheduler decision logs around `2026-04-08T17:59:37Z` to confirm when the route to `N3` was issued.
- A3778 robot logs before first stop: `A3778-S55772`, DM/barcode, `lan1`, MQTT disconnect/reconnect, future-state, and command status.
- A3769 command timeline and scheduler decision logs around local `2026-05-06 00:30:01` to `00:30:39` to confirm why it entered A3778's stopped/conflict area.
- Broker ingress/QoS acknowledgement and RCS/RMS receipt timestamps for the A3778 terminal payload generated locally at `16:30:01Z`.
- RCS/RMS/SAS reservation state for `N1`, `N2`, `N3`, and the relevant corridor before and after A3772 failure.
- Full camera coverage of the blind spot if physical collision sequence matters; recovered whiteboards provide only post-collision layout and a source-authored route sketch.
- Hardware swap results: DM camera cable, camera, Wormhole board, switch port, and whether the fault follows the robot or component.

### Exclusions

- Do not treat the last collision robot as root cause until the first failed/stopped robot is identified.
- Do not use successful ping to robot IPs to exclude DM camera link loss; inspect robot-local `lan1`, barcode heartbeat, GVSP/GVCP, and DM read logs.
- Do not blame scheduler first if robot logs show `DM LOST` and `FUTURE_STATE_NOT_MATCH` before the collision; scheduler is the secondary collision-prevention branch.
- Do not treat `MQTT client connected!` after recovery as proof the movement was safe; compare failure time, reconnect time, and command-status publish time.
- Do not treat `Missing block(s)`, heartbeat response, or MQTT reconnect as camera/localization recovery. In pt-0107, the same NoRead episode persists to the end of the attached log despite all three signals.
- Do not treat a local `COMPLETE_FAILURE` as proof the broker or scheduler saw it at that time; require publish/QoS acknowledgement and broker/RCS timestamps.
- Do not treat a short braking trajectory's `Trajectory_completed` as completion of the requested MOVE; compare its endpoint with the original target and future-state check.
- Do not claim physical link root cause from one event alone; confirm with cable/camera/board swaps and whether lan1 flapping follows the component.
- Do not use blind-spot video or post-collision whiteboards as proof of dynamic collision order; use robot and scheduler timelines, while media supports scene and geometry only.

### Examples

- `test-floor-traffic-pt-0008`: A3772 reports DM loss and future-state mismatch at `2026-04-08T17:59:36Z` to `17:59:37Z`; A3767 then collides with the stopped robot near `N3` according to the source analysis.
- `test-floor-traffic-pt-0107`: A3778 reports `DM LOST` at `2026-05-05T16:29:59Z`, short-stops and generates `FUTURE_STATE_NOT_MATCH#CoordY` / `COMPLETE_FAILURE` at `16:30:01Z`, disconnects MQTT at `16:30:06Z`, and reconnects at `16:30:38Z`; external status appears around `16:30:39Z`, while the same NoRead episode remains active to the `20:00:07Z` file end. Source says A3769 hit A3778 around `16:30:28Z`, but current video does not visibly confirm that impact.

- `test-floor-traffic-pt-0008`: A3772 `lan1` continues to flap after DM camera cable swap, and A3778/A3772 Wormhole board swap was planned. Final component-level root cause is not confirmed in the visible case.
- `test-floor-traffic-pt-0107`: final component-level cause of A3778 `lan1` down is not confirmed; broker-delivery proof and scheduler/RCS logs for A3769 are still needed to explain delayed visibility and prove the secondary collision-prevention failure; no valid localization recovery or loaded acceptance is present.

## C111 enp2s0 Carrier Drop With Unverified Collision Causality

Knowledge file: `docs/test-floor-traffic/knowledge/ipc-enp2s0-carrier-drop-unmanaged-switch-collision.md`

### First Checks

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

### Evidence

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

### Exclusions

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

### Examples

- None. The case confirms a local carrier-loss pattern and an associated multi-layer investigation, not a confirmed component root cause or collision cause.

- `test-floor-traffic-pt-0010`: C111 loses `enp2s0` carrier at local `08:51:01` and regains it at `08:51:11`; explicit J20A48AN and AP ping timeouts overlap. Scheduler planned-leave warnings span before and after the carrier interval, and three source-annotated static scenes show close-contact robot pairs. The unmanaged peer, physical initiator, recovery ladder, scheduler containment, collision bridge, repair, and closure remain unverified.

## Wormhole MQTT PUBREC Delay Collision

Knowledge file: `docs/test-floor-traffic/knowledge/wormhole-mqtt-pubrec-delay-collision.md`

### First Checks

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

### Evidence

- Robot NXP/Wormhole log spanning command receipt, each action, local terminal generation, QoS2 retries/acks, next command receipt, and post-event state.
- RMS/Kafka/RCS exported status records for the same command labels, with payload and processing timestamps.
- Raw pcap and broker/client logs for exact QoS2 PUBLISH/PUBREC/PUBREL/PUBCOMP message IDs.
- Wormhole CPU/load/thread scheduling, MQTT work-queue, inflight, queued, and dropped-message metrics.
- Scheduler/RCS/SAS reservation, occupancy, conflict-zone, route-release, and follower-admission trace.
- Both robots' command/pose logs, dynamic-to-physical identity mapping, and synchronized monitoring video.
- Post-event pose/barcode recovery, corrective action, loaded traffic rerun, and recurrence result.

### Exclusions

- Do not classify as motion slowness when reviewed MOVE elapsed time matches plan.
- Do not call Wormhole CPU high load confirmed without CPU/load metrics.
- Do not name broker, network, or MQTT client as root cause from client-side PUBREC timeout alone.
- Do not call scheduler fault confirmed without reservation/admission evidence.
- Do not identify collision participants or order from unreadable video or an unmapped post-event whiteboard.
- Do not classify initiating DM-camera/link loss from NoRead or state mismatch that starts after physical contact.
- Do not claim recovery from MQTT acknowledgement alone; require valid pose/localization, end-to-end timing, traffic-safety validation, and recurrence-free replay.

### Examples

- `test-floor-traffic-pt-0106`: A3771 label-1 and label-3 MOVE each complete locally in `3.170s` versus `3.162s`. Label-2 is a SPIN and completes in `2.110s` versus `2.000s`, then two QoS2 PUBREC waits fail for message IDs `39896` and `47964` with retries one/two.
- `test-floor-traffic-pt-0106`: PUBCOMP work items for the timed-out IDs and three additional IDs arrive in a burst at internal `21:14:51.198-51.289`; label-3 is parsed later. Upstream label-3 remains incomplete until `00:29:10.511Z`, while video shows unlabeled physical contact around camera `08:29:05`.
- `test-floor-traffic-pt-0106`: after the contact window, A3771 reports expected-orientation mismatch and the same NoRead episode continues to log end at `220250` occurrences without recovery.

- `test-floor-traffic-pt-0106`: no A3766 command/pose log, scheduler reservation/admission trace, raw pcap, broker log, MQTT queue metric, CPU/load metric, or dynamic identity map is available. The proven result is QoS2 completion-visibility lag plus physical contact in the same window; end-to-end collision causation and component ownership remain unconfirmed.
