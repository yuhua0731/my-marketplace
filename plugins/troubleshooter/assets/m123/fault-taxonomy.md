# M123 Fault Taxonomy

## DM Code And Homing

- `omnisort.m123.dirty_dm_code_shuttle_home_fail`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/MiniSort Pro startup fails with `SHUTTLE_HOME_FAIL` and/or `回原点时编码器异常`; robot voltage can be normal.
  - Primary evidence: same-event alarm/robot correlation, physical robot location, degraded DM camera image, source-attributed contamination, and recovery after cleaning.
  - Boundary: a disturbed symbol does not by itself distinguish dirt from glare, exposure, focus, lens contamination, or geometry; require decoder evidence and repeated retest for durable closure.
  - Primary specialists: `vision-media`, `robot-motion`, `embedded-software`.
  - Knowledge: `knowledge/dirty-dm-code-shuttle-home-fail.md`.

## Power-cycle And Conveyor Reinit

- `omnisort.m123.server_status_bit_power_cycle_conveyor_reinit`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after drive-power or door-lock power interruption and restart, feeder/conveyor does not home; UI reports feeder motor error and CAN heartbeat loss.
  - Primary evidence: power-cycle timeline, `server status bit1` protocol definition, feeder/conveyor logs around shutdown and re-enable, UI error list, CAN heartbeat and SDO/PDO errors.
  - Primary specialists: `embedded-software`, `can-bus`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/server-status-bit-power-cycle-conveyor-reinit.md`.

## Feeder Light Curtain Length Measurement

- `omnisort.m123.feeder_exception_lift_continues_version_skew_recovery_stall`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro site-2 feeder/lift reports `提升机移动时上车段光幕传感器触发` and `供包机多包` together, and recovery does not move the feeder or lift.
  - Primary evidence: source-visible `11:54:12` site-2 event and a narrow all-log screenshot where the error set grows from `CONVEYOR_EVENT_0X01` to `0X01+0X10`, convey-statistics resume skips twice because `isPause` is false, and later site-error empty-loop handling skips on a single-origin guard while J42A60MN still reaches the site. The attached `.47` log is a complete but wrong-window May 6 rotation; source-attributed version mismatch and the proposed `供包机发生异常时提升机上的包裹继续运行` branch remain unconfirmed without effective builds, code, deployment and retest.
  - First decision: separate raw sensor/package state, deployed event-bit mapping, alarm latch, operator recovery request, guard decisions, clear/continue command, physical motion and UI convergence. A guarded no-op or no-target line proves only one stage; it does not prove the complete no-motion cause.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/feeder-exception-lift-continues-version-skew-recovery-stall.md`.

- `omnisort.m123.force_discharge_first_parcel_scan_trigger_missing`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after forced-discharge recovery, the first delivered package is not scanned or has no scanner record, while the immediately following package scans normally.
  - Primary evidence: recovery-to-first/second-package timeline; package motion and UI transition; scanner-query gap and `NoRead` count; trigger create/send/receive, scanner ready/armed, capture/decode, and association evidence for both packages. Popup clearance, stopped belts, a missing query row, or `0 NoRead` alone does not prove the failed edge.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/force-discharge-first-parcel-scan-trigger-missing.md`.

- `omnisort.m123.feeder_startup_stale_package_cache_multi_package`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after M123 startup or reconnect, the first normal feeder delivery reports `供包机多包` although the feeder may contain only the new parcel and operators report normal package size/light-curtain state.
  - Primary evidence: exact restart-to-first-parcel timing; physical occupancy and raw sensor snapshots; central/feeder package-state comparison; startup generation, clear/reset command, acknowledgement, terminal-empty, and intake-enable sequence. A UI popup or source stale-cache attribution alone is not root-cause proof.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/feeder-startup-stale-package-cache-multi-package.md`.

- `omnisort.m123.feeder_light_curtain_length_undermeasure_stop_outside`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123 feeder/loading module stops a package outside the light curtain or outlet boundary while package-tracking length is much shorter than the physical package and the normal sensor-0/ready terminal gate is absent.
  - Primary evidence: time-aligned stop-position video; target versus immediate-control lengths; raw `sort_conveyor` sequence through sensors 3/2/1/0 and `ready to aboard shuttle`; package-specific `abnormal trigger`; proof that generic `scan_trigger_on/off` messages also occur on successful controls.
  - Primary specialists: `embedded-software`, `vision-media`, `can-bus`, `scheduler-traffic`.
  - Knowledge: `knowledge/feeder-light-curtain-length-undermeasure-stop-outside.md`.

- `omnisort.m123.load_light_curtain_pretrigger_forward_parcel_no_item`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Plus reports `装货时没有检测到商品` after a parcel physically traverses the loading handoff and ends in abnormal collection; one light-curtain UID is already high before load-state entry.
  - Primary evidence: UID 1 high 26 ms before Loading and low 684 ms after entry; UID 0 separately rises 980 ms after entry, stays high 411 ms and falls; Loading faults at exactly 4.000 seconds with `sensor a 0, sensor b 0`; UI identifies M004L/barcode `111116`, and video shows the parcel's forward transfer and downstream location.
  - First decision: build a per-UID raw/filtered/edge/trigger-position timeline and map UID 0/1 to physical curtains and sensor A/B before evaluating the success predicate. Snapshot initial occupancy, but accept it only with active-load, direction/sequence and stuck-high guards.
  - Boundary: source attributes the initial high to an uncentered forward parcel and proposes centering plus pre-trigger-aware logic, but effective config, calibrated position, UID mapping, code, fixed build and post-fix regression are absent.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/load-light-curtain-pretrigger-forward-parcel-no-item.md`.

## Station Dispatch And Load State

- `omnisort.m123.shutdown_same_position_destination_message_id_collision`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after long-running M123 shuttle mode, shutdown stays in `正在关机` / spinning; the source may report no pre-shutdown alarm.
  - Primary evidence: a timestamped UI can prove only the rendered shutdown state. Separately preserve the source claim that central control sent same-position destinations with different semantic meanings, scheduler immediately returned `reached` using the same message ID / timestamp, and central-control abnormal-flow handling stalled. Without raw request/response lifecycles and protocol semantics, equal response/request IDs may be normal correlation and do not prove an ID collision, response misassociation, root cause, or repair.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/shutdown-same-position-destination-message-id-collision.md`.

- `omnisort.m123.no_scan_same_layer_task_other_site_trigger_missing`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro no-scan delivery has a pending station task but makes no progress; station 1 reports `系统检测到未知异常`, and a first-layer shuttle such as `M001R` does not come to pick. Treat source wording such as `死锁` as a symptom until a wait-for cycle is proven.
  - Primary evidence: source-stated station task creation at `2026-03-18T11:11:53.501000+0800`; direct unknown-exception occurrence at `11:12:53`; a later `11:14:42` view with eight listed robots green/running and `B3-20` in `分拣中`; and a source-authored flow diagram whose true/true path checks `ARRIVED_SITE` plus non-current `arrivedSiteUuid` before `tryToLetOtherSiteShuttleLeave`. These screenshots and the diagram do not prove event-time eligibility, function execution, root cause, or deployment of the proposed robot-arrival recheck.
  - First decision: distinguish a cyclic resource deadlock from missed work-ready/robot-ready reevaluation, candidate exclusion, dispatch-intent loss, and downstream command/motion failure. For the missed-edge branch, require dual-edge reevaluation or reconciliation plus a stable idempotency key.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/no-scan-same-layer-task-other-site-trigger-missing.md`.

- `omnisort.m123.devtmpfs_daemon_log_leak_shuttle_stop`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after long-running shuttle mode, multiple M123 shuttles stop with mixed surface errors such as `NODE402 ERROR`, `MOVE MARKER ERROR`, CANopen heartbeat timeout, motor over-current, or DM decode failure.
  - Primary evidence: affected/control build and script hashes; effective log destination mount; timestamped file count/bytes/inodes and memory/process/OOM trajectory; first-threshold correlation to each alarm; node/device mapping and raw motor/DM evidence; fix artifact and a monitored soak beyond the original window. Source text naming one-second `/dev` logs, devtmpfs memory fill, a fix, and M123 rollout is a hypothesis/closure claim until these artifacts exist.
  - Primary specialists: `embedded-software` for OS/script/memory and deployment proof, `scheduler-traffic` for long-run workload and soak context, `can-bus` for node/drive/heartbeat evidence, `robot-motion` for a persistent M002L load/motion branch, and `vision-media` for source images.
  - Knowledge: `knowledge/devtmpfs-daemon-log-leak-shuttle-stop.md`.

- `omnisort.m123.selftest_no_available_grid_cache_mismatch` (legacy-compatible route key)
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro self-test or forced-discharge recovery flow reports `任务失败，格口不可用` / `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` when creating a random test order.
  - Primary evidence: app log shows the exact random-order query, the active test-mission UUIDs that overlap candidate grids, and explicit order/grid release markers. In `m123-pt-0015`, six forced-discharge missions remained in an eight-mission list until a forced reset removed all eight test orders and reset their busy grids. Failure-time DB/cache snapshots are still required before selecting DB-empty versus cache-binding branches.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/selftest-no-available-grid-cache-mismatch.md`.

- `omnisort.m123.goto_target_send_storm_missing_completion`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro enters a go-to-target request but emits the same robot/track/offset command at high rate without target success, expected state advance, leave, or arrival.
  - Primary evidence: robot-specific begin/send/success census; one incomplete target transaction; immediate same-robot successful control; mission/parcel/site/track correlation; absence of completion, state-133 and pre-arrive markers.
  - Boundary: repeated application sends prove a command-lifecycle stall but do not identify scheduler/RCS, transport, robot, callback, or retry code as the first failing component.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `robot-motion`, `network-infra`, `vision-media`.
  - Knowledge: `knowledge/shuttle-load-stall-dispatch-loop.md`.

- `omnisort.m123.goto_load_point_stale_reached_load_no_item`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro robot loading fails after the lift/station feeds a parcel while the robot was not truly at the load point; logs later show `LOAD_NO_ITEM_DETECTED`.
  - Primary evidence: go-to-load-point request `HT3@3.023` with 43 responses (42 false, one true), an 18.135-second-old reached event for prior target `HT3@1.66`, odometry still near `1.66` when that event triggers load, and the later `LOAD_NO_ITEM_DETECTED`. The same event's 141 sends, one ACK, and 104 post-ACK sends identify a separate cleanup branch.
  - First decision: correlate request generation, accepted target, robot, track, offset, event ID/time, arrival handling, load start, and odometry. Splitting requesting/requested state is necessary but cannot reject an old event that arrives after target acceptance unless generation and offset are also checked.
  - Boundary: a successful load does not validate correlation because the same-robot control also consumed an older reached event. `LOAD_NO_ITEM_DETECTED` is downstream here, and post-ACK retransmission does not by itself explain false-arrival acceptance.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/goto-load-point-stale-reached-load-no-item.md`.

- `omnisort.m123.load_end_ack_gate_lift_not_feed`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro robot loading fails, but the package remains on the lift/loading module and was not supplied to the robot.
  - Primary evidence: physical package-still-upstream media; one active `load_cmd` generation; separately directed command ACK, terminal event and application ACK; hook cleanup and `isWaitForLoadEnd` transition; feed-predicate snapshot; conveyor command/motion; and downstream `SHUTTLE_LOAD_FAIL` / `LOAD_NO_ITEM_DETECTED`.
  - First decision: separate command send/retry, receipt ACK, robot execution, terminal result, application ACK, feed permission and physical transfer. A failed matching terminal event is not success, and a configured `ACK_TIMEOUT_ERROR` label is not proof that timeout fired.
  - Boundary: static gate code and a later false wait state do not identify the first failed predicate. When the parcel remains on the lift, no-item is downstream until feed issuance and transfer are proven; exact ACK stage and final fix require raw logs/schema and retest.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/load-end-ack-gate-lift-not-feed.md`.

- `omnisort.m123.recover_cmd_ack_success_no_physical_recovery`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after an M123 loading/no-item fault, the operator clicks recover/resume and UI reports success, but the field report says the equipment does not recover and a later UI row reports `系统检测到未知异常`.
  - Primary evidence: `recover_cmd` to `M003R` with `seq:363939` and `errorCodes:["LOAD_NO_ITEM_DETECTED"]`, matching command ACK and `END_COMMAND_EVENT.result:true`, plus the absence of post-END robot error-set/FSM/physical/business-state proof.
  - First decision: separate request acceptance, command ACK, terminal result, device fault clear, FSM/telemetry transition, central-control convergence, physical behavior, and UI projection. Pre-END `check load fail` / `81 -> 81` lines are not proof of post-END persistence.
  - Boundary: the source claims popup success and physical non-recovery; no popup correlation, robot-side post-state, synchronized physical media, later unknown-exception detail, deployed fix, or retest is attached. Do not infer a handler result from its name or merge the original no-item cause into the recovery-contract defect.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/recover-cmd-ack-success-no-physical-recovery.md`.

- `omnisort.m123.target_reached_ack_timeout_global_reached_no_pickup`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro station has a parcel ready in no-scan loading mode, but a named shuttle such as `M003L` stays at a station or middle lane and does not come to receive it.
  - Primary evidence: rapid idempotent same-target requests create distinct reached-event IDs; the immediate control event is ACKed but the second event is repeatedly sent without a matching sender-observed ACK; same-window inbound traffic and sibling ACKs continue; robot logs remain in `global reached`; station logs continue to `ready to aboard shuttle`.
  - First decision: trace create -> send -> receiver receipt -> ACK generation/send -> sender receipt/correlation -> pending clear -> next mission for the exact event ID. Repeated sender timeout is not proof of network loss, and station readiness is not proof of parcel-to-robot assignment.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `network-infra`, `vision-media`.
  - Knowledge: `knowledge/target-reached-ack-timeout-global-reached-no-pickup.md`.

- `omnisort.m123.forced_discharge_idle_waiting_point_robot_dispatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro feeder abnormal recovery reports `恢复感应输送机失败，等待空闲机器人前来处理`; source says forced discharge and feeder return-to-origin fail and attributes the branch to a new waiting/standby state omitted by older helper dispatch.
  - Primary evidence: UI directly records overlength at `09:50:58` and recovery failure at `09:52:33`; a separate layout only selects `B0-8` and its green legend is emergency-stop classification, not robot waiting status. Waiting-point occupancy, helper eligibility, code change, and fix remain unproved without scheduler/RCS logs and retest.
  - First decision: trace inventory -> discovery -> eligibility/rejection reason -> selection -> assist task -> command/arrival -> discharge terminal -> feeder home under one recovery operation ID.
  - Primary specialists: `scheduler-traffic`, `vision-media`, `embedded-software`.
  - Knowledge: `knowledge/forced-discharge-idle-waiting-point-robot-dispatch.md`.

- `omnisort.m123.shuttle_test_mode_partial_auto_run_single_origin_error`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro starts in `穿梭车测试模式`; robot list and startup appear normal, but only part of the seven shuttles continuously auto-run.
  - Primary evidence: all seven pass health/homing; K02A11MN and J42A58MN continuously receive missions, J42A67MN gets one mission between station-error set and service receipt, and later arrivals hit `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` plus `has single origin point, skip send empty loop`.
  - First decision: order each site's first arrivals against error set/receive visibility, then compare per-shuttle mission counts. Treat later `isUpLiftDamperWithLoad` UI state and fake-load text as config clues, not incident-time effective-config proof.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/shuttle-test-mode-partial-auto-run-single-origin-error.md`.

- `omnisort.m123.far_end_boot_homing_status_gate`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro starts at system level but far-end shuttles remain idle/"initializing" or do not auto-run; the issue may be described as `不回原点`.
  - Primary evidence: within one startup cycle, `handleHomingSuccess align origin successfully` exists but current-state/start-target handling, `arrive preStartPoint`, and `10 -> 220` remain absent before shutdown. Treat `status: 10, validStatus: 20,200,220` as downstream protection evidence and inspect bounded follow-up; the line can also appear transiently in successful cycles.
  - Primary specialists: `robot-motion`, `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/far-end-boot-homing-status-gate.md`.

## Layered Reset Epoch And Homing Gate

- `omnisort.m123.layered_reset_homing_gate_timeout`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123 Mini drag-chain shuttle test mode reports `END CMD TIMEOUT ERROR`; a move enters `MovementProgress::Move` and logs `MOVE START` despite `Please execute homing before moving`, then never emits its normal completion event.
  - Primary evidence: separately identify NXP uptime rollback plus Zephyr boot/reset reason, continuous NXP uptime plus CANopen node `bootup`/`CO_EM_HB_CONSUMER_REMOTE_RESET`, and independently dated Wormhole/OpenWrt uptime. Compare current-epoch homing receipt, event 12 versus event 19, command sequence, and timeout lifecycle.
  - Primary specialists: `embedded-software`, `robot-motion`, `network-infra`, `can-bus`, `scheduler-traffic`.
  - Knowledge: `knowledge/layered-reset-homing-gate-timeout.md`.

## MOXA Switch Robot Link Loss

- `omnisort.m123.moxa_switch_robot_link_loss`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: robot disconnects or reports `END CMD TIMEOUT ERROR` after being connected through a newly added MOXA switch; server ping to robot returns `Destination Host Unreachable` while a same-server test PC remains reachable, or Wormhole logs show DHCP-timed `DELADDR`, `wwan0 disconnected`, and route flush.
  - Primary evidence: MOXA/TP-LINK A/B topology, same-server robot/control probes, DHCP lease timing, synchronized Wormhole-`wwan0` and server-facing captures, physical port map, switch config/logs/counters, and Wormhole link/address logs. A `br-lan` capture alone cannot prove WAN DHCP transmission.
  - Primary specialists: `network-infra`, `embedded-software`, `vision-media`, `scheduler-traffic`.
  - Knowledge: `knowledge/moxa-switch-robot-link-loss.md`.

## MQTT Broker Robot Discovery

- `omnisort.m123.mqtt_broker_inflight_robot_discovery`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123 central control cannot find/search some robots while operators report that Wormhole IPs remain enterable in DHCP/DHCCP server context; startup alarms may show `解除急停后启动，该问题发生。请检查机器人电源状态`.
  - Primary evidence: independent per-robot DHCP/ARP/ICMP/TCP/MQTT checks, robot/client IDs and discovery topics, central-control discovery logs, effective Mosquitto config, QoS 1/2 inflight/ack/queue/drop evidence, `$SYS` metrics, and isolated restart-only versus setting-change-only recovery tests.
  - Primary specialists: `network-infra`, `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/mqtt-broker-inflight-robot-discovery.md`.

## Evidence Status

- For M123 startup/homing failure with DM-related alarm text, inspect barcode cleanliness and camera decode image before replacing encoder/motor hardware.
- Treat power-cut heartbeat loss as expected consequence until it persists after power-state transition and reinitialization.
- Treat `server status bit1` explanations as source analysis unless protocol evidence exists. A packet screenshot can directly support a sampled value when byte order is documented (for example server-status `0x62` means bit1=1), but raw history is still required to prove the complete transition sequence.
- Treat short feeder length measurements as evidence for a measurement/trigger-quality branch only after matching source annotations with raw `sort_conveyor` lines.
- For M123 `提升机移动时上车段光幕传感器触发` plus `供包机多包` where recovery does not move, trace raw sensor/package state through event-bit mapping, alarm latch, recovery request, guard, command/ack, physical motion and UI convergence. Check effective central-control/feeder capability only as one branch; source version prose, `isPause is false`, no-target, wrong-time or single-origin skip alone does not prove root cause.
- For M123 first-delivery-after-startup `供包机多包`, inspect retained feeder package state and startup clear commands before treating it as physical multi-package or sensor failure.
- For M123 first package after forced discharge not scanning while the second scans, compare scanner trigger/re-arm logs before replacing scanner hardware.
- For M123 `装货时没有检测到商品`, check whether the load optical curtain was already triggered before load-state entry and whether the parcel was too far forward before replacing sensors.
- Do not close light-curtain stop-position cases without exact stop-time logs, sensor IO waveform/config, or repeated reproduction when final root cause is requested.
- Treat MOXA-vs-TP-LINK topology correlation and DHCP/address teardown as strong localization evidence, but require synchronized endpoint-WAN/server captures or switch config/logs/counters before claiming the exact switch-side mechanism.
- Treat `max_inflight_messages=300` plus broker restart as a source-reported combined recovery for `m123-pt-0136`. It neither isolates the inflight setting as cause nor establishes a universal value; verify outgoing QoS 1/2 acknowledgement pressure, effective config, queue/drop behavior, and restart-only behavior first.
- For M123 command timeout with `Please execute homing before moving`, separate Wormhole host, NXP controller, CANopen drive, and scheduler-session epochs. Bind homing validity to the current dependent epoch and reject movement before `Check -> Move`; do not infer one whole-robot reboot from a generic warning or node bootup.
- Treat generic words such as `重启`, `报错`, `异常`, or `CAN` as insufficient for cross-corpus routing.
- For Mini Pro forced-discharge failures, distinguish "no idle robot exists" from "idle robot exists at the new waiting/standby point but is not selected by helper-dispatch logic".
- For shuttle test-mode partial auto-run, distinguish robot availability/homing success from downstream test-order generation and station-error empty-loop behavior.
- For M123 far-end startup `不回原点`, reconstruct one cycle through home END, application homing success, start-target handling, `preStartPoint`, and `10 -> 220`; neither homing-success text nor a valid-status mismatch alone proves physical homing completion or a scheduler root cause.
- For long-running shuttle mode with mixed robot errors, inspect shared test version, effective log mount, file growth, memory/process trajectory, and first-fault chronology before replacement; keep Node402/current/load and DM/heartbeat/image branches open until the common cause is measured, and require a monitored soak beyond the original window for closure.
- For M123 no-pickup cases where a station has parcels but a named robot remains in place, inspect the previous target-reached ack lifecycle before blaming station scan/light-curtain or mechanical pickup failure.
- For M123 repeated go-to-target commands, compare per-robot request-start, send, success, state-advance, leave, and arrival markers against an immediate same-robot control; do not merge the source-named physical robot with a different command-target robot.
- For M123 no-scan no-progress cases where a station task exists but the robot never comes to pick, first separate a wait-for-cycle deadlock from a missed work-ready/robot-ready reevaluation. Trace predicate evaluation, candidate rejection, dispatch intent, command, motion, and arrival as separate stages; require dual-edge reevaluation or reconciliation with idempotency before treating the robot as offline, scanner/RFID failed, or mechanically unable to move.
- For M123 shutdown stuck in `正在关机` after shuttle mode, first separate frontend projection from backend shutdown state, then trace shutdown generation, semantic destination, physical position, request ID, immediate-reached response, and state transition. A response echoing its request ID is not an ID collision by itself; require distinct request lifecycles and protocol semantics before naming duplicate-ID or response-misassociation cause.
- For M123 load failures after "robot did not come" or parcel-drop reports, compare requested load-point offset with `target_reached_event.currentOffset` and check whether go-to-load-point state was entered before `setTargetRes:true`.
- For M123 load failures where the package remains on the lift module, separate command send/retry, command ACK, failed/successful terminal result, application ACK, feed-predicate evaluation and physical transfer before diagnosing robot sensors or lift mechanics. Do not infer an ACK timeout from an error-name field or a failed gate from static code alone.
