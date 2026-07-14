# Test Floor Traffic Fault Taxonomy

## Collision Chains

- `omniflow.test_floor.ant_rotation_motion_timeout_nxp_firmware_skew_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: second-floor Ant collision starts with one robot (`A2044`) stalled on rotation, command failure `DIFF402_ERROR#MOVER_MOTOR#motion timeout`, nearby robots collide from rear/front, and source mitigation updates NXP firmware.
  - Primary evidence: A2044 command `A2044-S42323-2026-03-25T02:11:58.570Z-command-label-3` fails at `2026-03-25T02:12:19.720Z`; A2044/A3778 ping snippets show `44% loss` while AP `10.0.64.51` is clean; screenshot highlights A2044/A2046 on older NXP `v0.7.0-20-ga0d677d`; source updates two Ant NXP firmwares to `v0.7.0-22-g4268900`.
  - Primary specialists: `robot-motion`, `embedded-software`, `scheduler-traffic`, `network-infra`, `vision-media`; add `can-bus` only when CANopen/motor evidence exists.
  - Knowledge: `knowledge/ant-rotation-motion-timeout-nxp-firmware-skew-collision.md`.

- `omniflow.test_floor.ipc_enp2s0_carrier_drop_unmanaged_switch_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: second-floor Ant collision and multi-robot `leave time is too long` warnings occur while IPC `C111` network port `enp2s0` loses carrier for about 10 seconds.
  - Primary evidence: AP `10.0.64.51` and robot IPs time out in the same window; `systemd-networkd` logs `enp2s0: Lost carrier` at `08:51:01` and `Gained carrier` at `08:51:11`; source states downstream switch is unmanaged so switch logs are unavailable.
  - Primary specialists: `network-infra`, `scheduler-traffic`, `vision-media`; add `embedded-software` only if robot-side evidence appears.
  - Knowledge: `knowledge/ipc-enp2s0-carrier-drop-unmanaged-switch-collision.md`.

- `omniflow.test_floor.ap_topology_cascade_latency_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: second-floor Ant traffic/collision appears after AP relocation or network topology changes; MQTT command/status latency or disconnects are visible.
  - Primary evidence: source says restoring AP topology and removing the InHand router plus cascaded TP PoE switch stopped recurrence; local assets show synchronized multi-device ping timeouts, `receive time is too long` / `leave time is too long`, delayed A3775 MQTT command status, collision photos, RCS command-status/layout warnings, and MQTT pcap traffic.
  - Primary specialists: `network-infra`, `scheduler-traffic`, `vision-media`; add `robot-motion` only after network delay is excluded.
  - Knowledge: `knowledge/ap-topology-cascade-latency-collision.md`.

- `omniflow.test_floor.wormhole_mqtt_pubrec_delay_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: one Ant appears to execute too slowly before collision, but robot-side trajectory elapsed time is normal and MQTT QoS2 completion/status publish is delayed.
  - Primary evidence: `timeout or error during PUBREC wait`, `failed to mqtt publish. qos: 2`, retry count, command label completion/status delay, NXP external/internal timestamp divergence, and video/photo scene timing.
  - Primary specialists: `network-infra`, `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/wormhole-mqtt-pubrec-delay-collision.md`.

- `omniflow.test_floor.ant_reboot_command_cancel_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: one Ant loses heartbeat or runtime continuity while a command/traffic interaction is active; a later command outcome is `CANCELLED / Rebooted`, and a nearby collision is reported. Reboot-before-impact remains a chronology question until synchronized evidence proves it.
  - Primary evidence: last pre-gap command/pose/velocity, UPTIME reset or boot sequence, raw heartbeat edge, delayed command outcome, dynamic-label/physical-serial map, scheduler reservation/ghost-occupancy state, and synchronized collision video.
  - Primary specialists: `embedded-software`, `robot-motion`, `scheduler-traffic`, `vision-media`; add `network-infra` for interface/shared outage evidence and `can-bus` only for event-local CAN evidence.
  - Knowledge: `knowledge/ant-reboot-command-cancel-collision.md`.

- `omniflow.test_floor.dm_camera_link_loss_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: one Ant loses DM/barcode localization and stops near a route node; following robots collide with the stopped robot.
  - Primary evidence: first failed robot, `DM code lost`, `DM LOST`, `FUTURE_STATE_NOT_MATCH`, `gvsp/gvcp poll timeout`, robot command labels, local `lan1` link state, MQTT disconnect/reconnect timing, route node, scheduler reservations, and video if available.
  - Primary specialists: `robot-motion`, `network-infra`, `scheduler-traffic`, `vision-media`, `embedded-software`.
  - Knowledge: `knowledge/dm-camera-link-loss-collision-chain.md`.

## Power And Battery Telemetry

- `omniflow.test_floor.ant_charging_pile_docking_or_power_loss_battery_drain`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: Ant is found battery-depleted or shutdown at/near a charging pile while robot-side battery drains to 0 and pose/motor velocity stay fixed.
  - Primary evidence: robot label and charger ID, `bat_percentage` trajectory to 0, fixed final pose, physical charger/docking photos, breaker/power photos, charger-side current/voltage/relay/trip evidence when available.
  - Primary specialists: `embedded-software`, `vision-media`, `network-infra`; add `scheduler-traffic` only after charger contact/power is separated or wrong-pile/early-release evidence exists.
  - Knowledge: `knowledge/ant-charging-pile-docking-or-power-loss-battery-drain.md`.

- `omniflow.test_floor.boost_module_canopen_preop_battery_stale`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: Ant abnormal power-off while RMS/Kafka still reports stale normal battery, such as `batteryCharge: 58`.
  - Primary evidence: timestamped raw boost `0x1FB/0x2FB` telemetry versus NXP/RMS/helper values; interface-specific `0x750` heartbeat state; decoded EMCY/NMT edge when present; boost/battery/BMS protection evidence through the event.
  - Boundary: CAN1 `05` does not clear CAN2 `7f`; continuing boost frames do not prove the Pre-operational NXP consumer processed PDOs; code analysis or raw byte matches do not prove `0x8110` occurred.
  - Primary specialists: `boost-module`, `can-bus`, `embedded-software`, `network-infra`, `vision-media`.
  - Knowledge: `knowledge/boost-module-canopen-preop-battery-stale.md`.

## Evidence Status

- Treat AP/topology changes as primary evidence when recurrence disappears after topology rollback.
- Treat synchronized ping loss across many robot/device IPs as shared-infrastructure evidence; exclude hosts that were offline for the entire capture.
- Treat `DIFF402_ERROR#MOVER_MOTOR#motion timeout` on the first stopped Ant as robot-motion/embedded evidence before broad AP/topology conclusions; use ping loss and firmware skew as supporting branches.
- Treat IPC `enp2s0 Lost carrier` aligned with AP and multi-robot ping timeouts as network-infra carrier-drop evidence; do not misroute possible switch reboot wording to robot reboot.
- Treat `receive time is too long` and delayed MQTT command status as stronger network/control-plane signals than ordinary ping.
- Treat MQTT QoS2 `PUBREC` wait timeout and publish retries on a completion/status path as direct control-plane visibility-lag evidence; compare robot-side trajectory time before blaming motion.
- Treat collision order as unconfirmed until robot logs or scheduler logs identify the first stopped robot.
- Treat `CANCELLED` / `Rebooted` as command outcome evidence; reset cause still needs reset-reason, power, firmware, or CAN evidence.
- Treat an UPTIME drop across a missing log interval as bounded restart evidence, not an exact reset timestamp, initiator, or proof that reboot preceded impact.
- Treat a monitoring clip that ends before the reported collision as pre-event traffic context; treat an unmapped post-event whiteboard as position evidence only.
- Require dynamic-label-to-physical-serial mapping before assigning collision participants from photos or video.
- Treat monitoring video in blind spots as scene/time evidence only.
- Treat ordinary ping success as insufficient to exclude robot-local DM camera link loss.
- Treat MQTT reconnect and post-reconnect `Missing block(s)` as visibility/recovery evidence, not as proof that the original movement completed safely.
- Treat RMS battery display as unconfirmed when robot-side CAN/Wormhole/boost telemetry disagrees.
- Treat CANopen Pre-operational conclusions as node/channel-specific until pcap mapping is known.
- Treat a robot physically near a charging pile as docking context, not proof of charging current.
- Treat wide-angle charging-pile monitoring video as scene/time evidence unless it clearly shows robot label, duckbill insertion, breaker movement, or indicator state.
- Treat `scheduler_traffic` archive labels as secondary for dead-at-charger cases until charger contact/power branches are checked.
