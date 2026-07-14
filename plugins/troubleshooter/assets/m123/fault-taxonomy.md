# M123 Fault Taxonomy

## DM Code And Homing

- `omnisort.m123.dirty_dm_code_shuttle_home_fail`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/MiniSort Pro startup fails with `SHUTTLE_HOME_FAIL` and/or `回原点时编码器异常`; robot voltage can be normal.
  - Primary evidence: UI alarm timestamp/robot ID, physical robot location, DM camera image, source-confirmed dirty DM code, and recovery after cleaning the barcode.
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
  - Primary evidence: source-visible `11:54:12` site-2 event, all-log screenshot with `CONVEYOR_EVENT_0X01` / `CONVEYOR_EVENT_0X10`, `setMissionToTargetShuttle: no targetShuttle`, `ROBOT_EXEC_ACTION_FAIL_WRONG_TIME`, `has single origin point`, and source analysis that central-control and feeder versions mismatch until central control merges `供包机发生异常时提升机上的包裹继续运行`.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/feeder-exception-lift-continues-version-skew-recovery-stall.md`.

- `omnisort.m123.force_discharge_first_parcel_scan_trigger_missing`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after forced-discharge recovery, the first delivered package is not scanned, while the immediately following second package scans normally.
  - Primary evidence: exact recovery-to-first-package timing, UI `未扫到条码`, video of package/barcode path, scanner trigger logs for first versus second package, and feeder recovery state.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/force-discharge-first-parcel-scan-trigger-missing.md`.

- `omnisort.m123.feeder_startup_stale_package_cache_multi_package`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after M123 startup, the first normal no-scan/unscanned feeder delivery reports `供包机多包` even though parcel size and light-curtain state appear normal.
  - Primary evidence: startup-first-delivery timing, UI `供包机多包` popup, source analysis that old feeder package information was not cleared across shutdown/startup, and startup external-error / forced-clear action.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/feeder-startup-stale-package-cache-multi-package.md`.

- `omnisort.m123.feeder_light_curtain_length_undermeasure_stop_outside`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123 feeder/loading module stops a package outside the light curtain or outlet boundary while package-tracking length is much shorter than the physical package.
  - Primary evidence: physical stop-position image/video, source-estimated package length, raw `sort_conveyor` lines for `validation new package`, `package passed sensor_id`, `pkt len`, `abnormal trigger`, and `scan_trigger_on/off` near the same `pack_num` / `pack_id`.
  - Primary specialists: `embedded-software`, `vision-media`, `can-bus`, `scheduler-traffic`.
  - Knowledge: `knowledge/feeder-light-curtain-length-undermeasure-stop-outside.md`.

- `omnisort.m123.load_light_curtain_pretrigger_forward_parcel_no_item`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro reports `装货时没有检测到商品` after a parcel is positioned too far forward on the lift/loading module and the robot/load optical curtain was already triggered before load handling started.
  - Primary evidence: UI no-item event, `sort_handling raw 1 filtered 1` before `SortHandlingFSM idle -> Loading`, later `raw 0 filtered 0`, `Loading running -> fault`, `sensor a 0, sensor b 0`, and image/video showing forward parcel position.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/load-light-curtain-pretrigger-forward-parcel-no-item.md`.

## Station Dispatch And Load State

- `omnisort.m123.shutdown_same_position_destination_message_id_collision`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after long-running M123 shuttle mode, shutdown stays in `正在关机` / spinning with no pre-shutdown alarm.
  - Primary evidence: shutdown UI timestamp, source/log evidence that central control sent same-position destinations with different semantic meanings, scheduler immediately returned reached with the same message id / timestamp, and central-control abnormal-flow handling stalled.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/shutdown-same-position-destination-message-id-collision.md`.

- `omnisort.m123.no_scan_same_layer_task_other_site_trigger_missing`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro no-scan delivery deadlocks after a station task is set, station 1 reports `系统检测到未知异常`, and a first-layer shuttle such as `M001R` never comes to pick.
  - Primary evidence: station task creation around `2026-03-18T11:11:53.501000+0800`, UI showing robots online and `B3-20` in `分拣中`, flow/code path showing `tryToLetOtherSiteShuttleLeave` only fires on `ARRIVED_SITE` plus `arrivedSiteUuid != 当前站点 uuid`, and source/fix evidence adding same-layer task detection after robot arrival.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/no-scan-same-layer-task-other-site-trigger-missing.md`.

- `omnisort.m123.devtmpfs_daemon_log_leak_shuttle_stop`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after long-running shuttle mode, multiple M123 shuttles stop with mixed surface errors such as `NODE402 ERROR`, `MOVE MARKER ERROR`, CANopen heartbeat timeout, motor over-current, or DM decode failure.
  - Primary evidence: shared test version or SquashFS/SQUAFS change, daemon/app script writing logs every second into `/dev`, `/dev` mounted as devtmpfs, memory/filesystem fill over long runtime, and post-fix long-duration test.
  - Primary specialists: `embedded-software` for OS/script/memory and secondary CAN/DM failures, `scheduler-traffic` for shuttle-mode soak context, `can-bus` or `robot-motion` only after resource pressure is excluded.
  - Knowledge: `knowledge/devtmpfs-daemon-log-leak-shuttle-stop.md`.

- `omnisort.m123.selftest_no_available_grid_cache_mismatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro self-test or forced-discharge recovery flow reports `任务失败，格口不可用` / `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` when creating a random test order.
  - Primary evidence: app log shows `create random test order` query such as `trackName: HT1` with `sampleWallId` in `A0/B0/A1/B1`; UI reports no available grid; DB query for the same condition returns matching `already`, `ban:false`, `normal` grids; code path returns the error when `gridsInCache` is empty.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/selftest-no-available-grid-cache-mismatch.md`.

- `omnisort.shuttle_load_stall`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: shuttle has parcel after loading but does not leave station, or UI shows stale station/opposite-shuttle involvement.
  - Primary evidence: station UI, `oppositeShuttle`, `dispatchShuttleInfo`, repeated go-to-target commands, scanner reachability.
  - Primary specialists: `scheduler-traffic`, `network-infra`, `vision-media`.
  - Knowledge: `knowledge/shuttle-load-stall-dispatch-loop.md`.

- `omnisort.m123.goto_load_point_stale_reached_load_no_item`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro robot loading fails after the lift/station feeds a parcel while the robot was not truly at the load point; logs later show `LOAD_NO_ITEM_DETECTED`.
  - Primary evidence: go-to-load-point request such as `HT3@3.023`, repeated `setTargetRes:false`, stale `target_reached_event` with mismatched `currentOffset`, premature go-to-load-point status transition, and source/code fix splitting request-in-progress from request-accepted status.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/goto-load-point-stale-reached-load-no-item.md`.

- `omnisort.m123.load_end_ack_gate_lift_not_feed`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro robot loading fails, but the package remains on the lift/loading module and was not supplied to the robot.
  - Primary evidence: physical package-still-on-lift image/video, active `load_cmd` sequence such as `363926`, robot/load ACK or load-end timeout/error, `SHUTTLE_LOAD_FAIL`, `ACK_TIMEOUT_ERROR`, `LOAD_NO_ITEM_DETECTED`, and code/runtime gate requiring `isWaitForLoadEnd` before lift/conveyor supply.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/load-end-ack-gate-lift-not-feed.md`.

- `omnisort.m123.recover_cmd_ack_success_no_physical_recovery`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after an M123 loading/no-item fault, the operator clicks recover/resume and UI reports success, but the equipment does not recover and later reports `系统检测到未知异常`.
  - Primary evidence: `recover_cmd` to `M003R` with `seq:363939` and `errorCodes:["LOAD_NO_ITEM_DETECTED"]`, later `reply_seq:363939` / `END_COMMAND_EVENT` / success ACK, while `LOAD_NO_ITEM_DETECTED`, `check load fail`, and UI unknown-exception state remain.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/recover-cmd-ack-success-no-physical-recovery.md`.

- `omnisort.m123.target_reached_ack_timeout_global_reached_no_pickup`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro station has a parcel ready in no-scan loading mode, but a named shuttle such as `M003L` stays at a station or middle lane and does not come to receive it.
  - Primary evidence: repeated `ack timeout` for the same `target_reached_event`, repeated TCP sends of the same event id, robot log stuck in `global reached` / `[IGNORE] update_next_distance: global reached`, and station `sort_conveyor.log` showing `ready to aboard shuttle`.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `network-infra`, `vision-media`.
  - Knowledge: `knowledge/target-reached-ack-timeout-global-reached-no-pickup.md`.

- `omnisort.m123.forced_discharge_idle_waiting_point_robot_dispatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro feeder abnormal recovery / forced discharge fails with `恢复感应输送机失败，等待空闲机器人前来处理` while a robot is idle at a Mini Pro waiting/standby point.
  - Primary evidence: UI overlength/forced-discharge failure, robot layout showing waiting-point robot such as `B0-8`, scheduler/RCS helper-candidate selection, and source fix adding waiting-point handling.
  - Primary specialists: `scheduler-traffic`, `vision-media`, `embedded-software`.
  - Knowledge: `knowledge/forced-discharge-idle-waiting-point-robot-dispatch.md`.

- `omnisort.m123.shuttle_test_mode_partial_auto_run_single_origin_error`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro starts in `穿梭车测试模式`; robot list and startup appear normal, but only part of the seven shuttles continuously auto-run.
  - Primary evidence: all shuttles pass health/homing, per-shuttle `auto create mission` counts are concentrated on a subset, and non-continuous shuttles hit `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` followed by `has single origin point, skip send empty loop`.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/shuttle-test-mode-partial-auto-run-single-origin-error.md`.

- `omnisort.m123.far_end_boot_homing_status_gate`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123/Mini Pro starts successfully but far-end shuttles such as `J42A59MN` / `J42A60MN` remain gray/idle or "initializing" and do not auto-run; the issue may be described as `不回原点`.
  - Primary evidence: `logShuttlesPosition` places the shuttles at far-end offsets such as `HT1@5.41` / `HT2@5.42`; `handleHomingSuccess align origin successfully` exists, but the next gate reports `status: 10, validStatus: 20,200,220`.
  - Primary specialists: `scheduler-traffic`, `robot-motion`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/far-end-boot-homing-status-gate.md`.

## Robot Reboot And Homing State Loss

- `omnisort.m123.wormhole_reboot_homing_before_moving_timeout`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123 Mini drag-chain shuttle test mode reports `END CMD TIMEOUT ERROR`, while robot-side logs show a wormhole/NXP reboot followed by `Please execute homing before moving` when a move command is accepted.
  - Primary evidence: uptime rollback such as `UPTIME:247597 -> UPTIME:25`, `Booting Zephyr OS build v4.0.0`, wormhole/OpenWrt uptime corroboration, post-boot `cmd_pos 1660000mm`, `MovementProgress::Check -> MovementProgress::Move`, `MOVE START`, and repeated `main task exception`.
  - Primary specialists: `embedded-software`, `robot-motion`, `network-infra`, `can-bus`, `scheduler-traffic`.
  - Knowledge: `knowledge/wormhole-reboot-homing-before-moving-timeout.md`.

## MOXA Switch Robot Link Loss

- `omnisort.m123.moxa_switch_robot_link_loss`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: robot disconnects or reports `END CMD TIMEOUT ERROR` after being connected through a newly added MOXA switch; server ping to robot returns `Destination Host Unreachable` while a same-server test PC ping remains normal.
  - Primary evidence: before/after topology comparison between MOXA and original TP-LINK, server-to-robot and server-to-PC long-ping logs, physical port mapping, switch config/logs/counters, and robot/wormhole link logs.
  - Primary specialists: `network-infra`, `embedded-software`, `vision-media`, `scheduler-traffic`.
  - Knowledge: `knowledge/moxa-switch-robot-link-loss.md`.

## MQTT Broker Robot Discovery

- `omnisort.m123.mqtt_broker_inflight_robot_discovery`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M123 central control cannot find/search some robots although wormhole IPs are reachable in DHCP/DHCCP server context; startup alarms may show `解除急停后启动，该问题发生。请检查机器人电源状态`.
  - Primary evidence: robot IP/DHCP reachability, central-control discovery logs, MQTT broker config/logs, `max_inflight_messages` before/after, and recovery after broker restart.
  - Primary specialists: `network-infra`, `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/mqtt-broker-inflight-robot-discovery.md`.

## Evidence Status

- For M123 startup/homing failure with DM-related alarm text, inspect barcode cleanliness and camera decode image before replacing encoder/motor hardware.
- Treat power-cut heartbeat loss as expected consequence until it persists after power-state transition and reinitialization.
- Treat `server status bit1` explanations as source analysis unless protocol evidence exists. A packet screenshot can directly support a sampled value when byte order is documented (for example server-status `0x62` means bit1=1), but raw history is still required to prove the complete transition sequence.
- Treat short feeder length measurements as evidence for a measurement/trigger-quality branch only after matching source annotations with raw `sort_conveyor` lines.
- For M123 `提升机移动时上车段光幕传感器触发` plus `供包机多包` where recovery does not move, inspect central-control/feeder version compatibility and the feeder-abnormal lift-continue branch before replacing light curtains or treating it as target-reached ACK timeout.
- For M123 first-delivery-after-startup `供包机多包`, inspect retained feeder package state and startup clear commands before treating it as physical multi-package or sensor failure.
- For M123 first package after forced discharge not scanning while the second scans, compare scanner trigger/re-arm logs before replacing scanner hardware.
- For M123 `装货时没有检测到商品`, check whether the load optical curtain was already triggered before load-state entry and whether the parcel was too far forward before replacing sensors.
- Do not close light-curtain stop-position cases without exact stop-time logs, sensor IO waveform/config, or repeated reproduction when final root cause is requested.
- Treat MOXA-vs-TP-LINK topology correlation as strong diagnostic evidence, but require switch config/logs/counters or packet capture before claiming the exact switch-side mechanism.
- Treat `max_inflight_messages=300` as source-proven recovery for `m123-pt-0136`, not a universal broker default without robot-count and MQTT traffic evidence.
- For M123 command timeout with `Please execute homing before moving`, inspect robot uptime continuity and Zephyr/OpenWrt reboot evidence before treating the timeout as pure scheduler, MOXA, or mechanical homing failure.
- Treat generic words such as `重启`, `报错`, `异常`, or `CAN` as insufficient for cross-corpus routing.
- For Mini Pro forced-discharge failures, distinguish "no idle robot exists" from "idle robot exists at the new waiting/standby point but is not selected by helper-dispatch logic".
- For shuttle test-mode partial auto-run, distinguish robot availability/homing success from downstream test-order generation and station-error empty-loop behavior.
- For M123 far-end startup "不回原点", distinguish true homing failure from successful homing followed by a `status: 10, validStatus: 20,200,220` startup/scheduler gate.
- For long-running shuttle mode with mixed robot errors, inspect shared test version, memory-backed filesystems, and daemon logging before treating Node402, marker, DM, or motor errors as independent root causes.
- For M123 no-pickup cases where a station has parcels but a named robot remains in place, inspect the previous target-reached ack lifecycle before blaming station scan/light-curtain or mechanical pickup failure.
- For M123 no-scan deadlocks where a station task exists but the robot never comes to pick, inspect the same-layer task detection and `tryToLetOtherSiteShuttleLeave` trigger before treating the robot as offline, scanner/RFID failed, or mechanically unable to move.
- For M123 shutdown stuck in `正在关机` after shuttle mode with no pre-shutdown alarm, inspect central-control/scheduler destination semantics and message-id correlation before treating it as scanner/RFID, power hardware, or generic locked-robot shutdown.
- For M123 load failures after "robot did not come" or parcel-drop reports, compare requested load-point offset with `target_reached_event.currentOffset` and check whether go-to-load-point state was entered before `setTargetRes:true`.
- For M123 load failures where the package remains on the lift module, inspect `load_cmd` ACK/load-end lifecycle and `isWaitForLoadEnd` feed permission before diagnosing robot load sensors, light curtains, or lift mechanics.
