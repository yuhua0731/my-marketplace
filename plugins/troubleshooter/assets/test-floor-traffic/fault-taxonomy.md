# Test Floor Traffic Fault Taxonomy

## Collision Chains

- `omniflow.test_floor.ant_rotation_motion_timeout_nxp_firmware_skew_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: a source-reported second-floor Ant collision chain includes one robot (`A2044`) stalled on rotation with `DIFF402_ERROR#MOVER_MOTOR#motion timeout`; collision chronology and escalation remain unverified until clocks, identities, reservations, and media are reconciled.
  - Primary evidence: A2044 command `A2044-S42323-2026-03-25T02:11:58.570Z-command-label-3` reaches `COMPLETE_FAILURE` after `21.150s`; the complete monitoring clip spans local camera time `10:11:56-10:12:42`, while the narrative and ping excerpts use `10:16`. Each ping excerpt displays 61/61 successful one-second rows, so repeated `2%`/`44%` fields are not event-window loss without logger-counter semantics. The screenshot shows A2044 and non-incident A2046 on `v0.7.0-20-ga0d677d`, while A2048/A3778 show `v0.7.0-22-g4268900`; the source firmware update has no diff or post-update retest.
  - Primary specialists: `robot-motion`, `embedded-software`, `scheduler-traffic`, `network-infra`, `vision-media`; add `can-bus` only when CANopen/motor evidence exists.
  - Knowledge: `knowledge/ant-rotation-motion-timeout-nxp-firmware-skew-collision.md`.

- `omniflow.test_floor.ipc_enp2s0_carrier_drop_unmanaged_switch_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: the source reports three separate second-floor Ant collision sites while IPC `C111` port `enp2s0` loses carrier for about 10 seconds and scheduler logs later emit multiple `leave time is too long` warnings.
  - Primary evidence: `systemd-networkd` records `Lost carrier` at local `08:51:01` and `Gained carrier` at `08:51:11`; J20A48AN IPs `10.0.64.127/.128` each show ten explicit timeout rows, and AP `10.0.64.51` shows twelve. The repeated `1%`/`30%`/`0%` fields are not this event-window loss calculation. The warning screenshot uses UTC and contains planned-leave lateness, not measured wire latency. Static whiteboard photos map three source-annotated robot pairs but do not prove collision order or causality. Local carrier loss is confirmed; NIC, cable, switch port/reboot/power, external power, and the causal bridge to collision remain open because the downstream switch is unmanaged and scheduler/robot timelines are absent.
  - Primary specialists: `network-infra`, `scheduler-traffic`, `vision-media`; add `embedded-software` only if robot-side evidence appears.
  - Knowledge: `knowledge/ipc-enp2s0-carrier-drop-unmanaged-switch-collision.md`.

- `omniflow.test_floor.ap_topology_cascade_latency_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: second-floor Ant traffic/collision appears after AP relocation or network topology changes while command lifecycle overruns, `leave time is too long`, disconnects, or stale occupancy are reported.
  - Primary evidence: exact before/after topology; same-command planned leave, RCS publish, robot `PROCESSING`/`COMPLETE_*`, broker/capture, Kafka, reservation, and conflicting-dispatch timestamps; synchronized multi-device loss when present. In `pt-0059`, the `16.127741s` A3775 lifecycle is not observed MQTT wire latency: local pcap forwarding and RCS handling are millisecond-scale, while the following command is `12536.722412109375ms` late and later reports `motion timeout`.
  - Primary specialists: `network-infra`, `scheduler-traffic`, `robot-motion`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/ap-topology-cascade-latency-collision.md`.

- `omniflow.test_floor.wormhole_mqtt_pubrec_delay_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: one Ant appears to execute too slowly before a source-attributed collision, but robot-side trajectory elapsed time is normal and MQTT QoS2 completion/status visibility is delayed while physical contact occurs in the same operational window.
  - Primary evidence: exact command types and local `Trajectory_completed`; `timeout or error during PUBREC wait`; failed QoS2 publish/retry count; delayed PUBCOMP burst; local versus upstream terminal timestamps; Wormhole/NXP clock divergence; reservation state; and label-mapped media timing.
  - Primary specialists: `network-infra`, `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/wormhole-mqtt-pubrec-delay-collision.md`.

- `omniflow.test_floor.ant_reboot_command_cancel_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: one Ant loses heartbeat or runtime continuity while a command/traffic interaction is active; a later command outcome is `CANCELLED / Rebooted`, and a nearby collision is reported. Reboot-before-impact remains a chronology question until synchronized evidence proves it.
  - Primary evidence: last pre-gap command/pose/velocity; an uptime rollback tied to its owning host/controller layer; boot versus service-only recovery sequence; raw heartbeat edge; delayed command outcome; dynamic-label/physical-serial map; scheduler reservation/ghost-occupancy state; and synchronized collision video.
  - CAN logging boundary: capture rotation and retention-lock skips prove logging activity, not resource exhaustion or reset cause. A logging-disable mitigation remains correlation until exact command audit, CPU/memory/storage/I/O evidence, and controlled logging-on/off recurrence comparison are available.
  - Primary specialists: `embedded-software`, `robot-motion`, `scheduler-traffic`, `vision-media`; add `network-infra` for interface/shared outage evidence and `can-bus` only for event-local CAN evidence.
  - Knowledge: `knowledge/ant-reboot-command-cancel-collision.md`.

- `omniflow.test_floor.dm_camera_link_loss_collision`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: one Ant loses DM/barcode localization and stops near a route node; following robots collide with the stopped robot.
  - Primary evidence: first failed robot, last valid barcode, `DM code lost`, `DM LOST`, fallback-brake endpoint versus requested target, `FUTURE_STATE_NOT_MATCH`, `gvsp/gvcp poll timeout`, robot command labels, local `lan1` link state, local terminal-generation time versus MQTT/broker/RCS visibility, route node, scheduler reservations, and synchronized media if available.
  - Recovery boundary: `Trajectory_completed`, MQTT reconnect, heartbeat, and `Missing block(s)` do not prove requested motion or localization recovery. In `pt-0107`, the same NoRead episode persists to the four-hour log end at 985300 occurrences even though MQTT reconnects and partial barcode traffic returns.
  - Primary specialists: `robot-motion`, `network-infra`, `scheduler-traffic`, `vision-media`, `embedded-software`.
  - Knowledge: `knowledge/dm-camera-link-loss-collision-chain.md`.

## Power And Battery Telemetry

- `omniflow.test_floor.ant_charging_pile_docking_or_power_loss_battery_drain`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: Ant completes a MOVE to a charging coordinate, remains stationary, and battery continues falling or reaches 0.
  - Diagnostic boundary: prove `arrival -> mechanical contact -> charger delivery -> battery acceptance` as separate phases; no earlier phase proves a later one.
  - Primary evidence: final command/pose/motor/battery chronology, authoritative coordinate-to-pile mapping, measured docking geometry, charger contact/voltage/current/relay/trip state, BMS pack current/permission, and post-fix response.
  - Primary specialists: `hardware`, `embedded-software`, `vision-media`; add `scheduler-traffic` only for charge-task/assignment/reservation evidence and `boost-module`/`can-bus` only for direct power-path or telemetry-divergence evidence.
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
- Decompose `receive time is too long`, `leave time is too long`, and delayed command status into scheduler lateness, robot action lifecycle, MQTT path visibility, RCS handling, and reservation safety. Do not relabel `PROCESSING -> COMPLETE_*` duration as wire latency without independent physical-completion evidence.
- Deduplicate Linux cooked multi-interface captures before using packet/topic counts or resets as unique-message evidence.
- Treat topology rollback as a high-value shared-infrastructure correlation, but require device telemetry or controlled A/B evidence before naming an AP/router/switch root cause.
- Treat MQTT QoS2 `PUBREC` wait timeout and publish retries on a completion/status path as direct control-plane visibility-lag evidence; compare robot-side trajectory time before blaming motion.
- Treat a delayed PUBCOMP burst as acknowledgement/work-queue backlog evidence, not proof of broker, network, client, or CPU ownership without matching metrics or pcap.
- Treat a collision seen while upstream status remains stale as a safety-risk correlation; require scheduler reservation/admission and participant logs before claiming the visibility delay caused the collision.
- Treat expected-state mismatch or persistent NoRead beginning after visible contact as downstream state/recovery evidence, not an initiating DM-camera cause.
- Treat collision order as unconfirmed until robot logs or scheduler logs identify the first stopped robot.
- Treat `CANCELLED` / `Rebooted` as command outcome evidence; reset cause still needs reset-reason, power, firmware, or CAN evidence.
- Treat an UPTIME drop across a missing log interval as bounded restart evidence, not an exact reset timestamp, initiator, or proof that reboot preceded impact.
- Attribute an uptime rollback only to the component that owns that counter; Wormhole/Linux host restart does not establish NXP/controller or downstream-node restart.
- Treat `rsyslogd`, MQTT, label, or capture recovery without the matching owning-layer state as service visibility, not complete operational readiness.
- Treat CAN capture volume, retention-lock skips, and later continuous uptime after logging stops as mitigation correlation, not logging-induced reset proof.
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
