# M111 Fault Taxonomy

## omnisort.m111.baffle_motor_error_mapping_home_target_reached

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `embedded-software`, `robot-motion`
- Secondary specialists: `can-bus`, `vision-media`
- Symptom anchors: M111 Mini baffle motor alarm test, UI `未知错误`, `恢复时电机初始化异常`, robot `D002`, error mapping missing, baffle homing with `offset`, `target reached`.
- Log anchors: `END_CMD_TIMEOUT_ERROR`, `D002 urgent stop fail retry`, `CO_SDOclientUpload error`, `index 6064`, `node_id 1`, `BELT_HOME_SENSOR`, `operation enabled -> fault`.
- Knowledge: `docs/m111/knowledge/baffle-motor-error-mapping-home-target-reached.md`

## omnisort.m111.baffle_robot_boot_can_sync_loss

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `embedded-software`, `can-bus`, `hardware`
- Secondary specialist: `vision-media`
- Symptom anchors: firmware update, operator-reported probabilistic startup failure, orange flashing, `CAN同步帧丢失`, D002 `ACK TIMEOUT ERROR`, and emergency-stop/start sequence.
- Log anchors: `IntoEmergency`, `Ack -> MainController::Emergency`, nodes 1/2/3 `operation enabled -> fault`, node-1 `0x6064:00`/`0x05040000`, nodes 1/2/3 heartbeat timeout, reset/lockup markers, commit `952ee812a9db`, and logged/image version mismatch.
- Evidence boundary: repeated node-1 position polling is the first visible transport failure, not proof of an isolated position-sensor fault; raw CAN and power capture are required to separate SYNC, shared node power, wiring, and firmware timing.
- Knowledge: `docs/m111/knowledge/baffle-robot-boot-can-sync-loss.md`

## omnisort.conveyor_recovery_race

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `mantis-handling`, `vision-media`
- Symptom anchors: conveyor overheight recovery, robot throw/load failure, lift floor transition, forced discharge.
- Knowledge: `docs/m111/knowledge/conveyor-recovery-race.md`

## omnisort.m111.reported_position_receive_slot_mismatch

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `robot-motion`
- Secondary specialists: `vision-media`, `embedded-software`
- Symptom anchors: robot reported position and receive position mismatch, `没有空闲机器人`, overview shows robot not at station, startup forced discharge, safety light curtain, parcel overlength.
- Evidence anchors: `M111-SITE-1` overview, `D002`, `D004`, `D001`, timestamp `2026-04-09 16:33:54`, grid labels such as `A2-11` / `B2-15`, no raw scheduler or robot telemetry logs.
- Knowledge: `docs/m111/knowledge/reported-position-receive-slot-mismatch.md`

## omnisort.m111.robot_direction_config_migration_collision

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `robot-motion`
- Secondary specialists: `embedded-software`, `vision-media`
- Symptom anchors: M111 uses M123Pro robot, startup collision, anti-collision posts damaged, walking direction reversed, receiving/throwing direction reversed, robot direction setting configured during central-control add-robot, persisted after power loss, older M111 central control lacks direction configuration.
- Evidence anchors: source statement that M123 upper layer had opposite running-direction robots, robot was moved to M111, M111 default direction mismatched, Mini Plus should provide Mini Pro-style add-robot configuration flow.
- Knowledge: `docs/m111/knowledge/robot-direction-config-migration-collision.md`

## omnisort.m111.feeder_panel_j5_no_voltage_j6_power_missing

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `embedded-software`, `can-bus`, `vision-media`
- Symptom anchors: Mini/M111 feeder panel, overheight detection sensor, CAN node 11 J5 no voltage, multimeter no output, panel J6 no power wire, temporary CAN node 10 connection, ALLCAN-4 / CANIO location mapping.
- Evidence anchors: panel photos showing HC ROBOTICS ALLCAN-4 / `PARCEL CONVEYOR PANEL`, J4 V-/V+, J8 48V-/48V+, active panel LEDs, source statement that drawing review found J6 power wiring missing.
- Knowledge: `docs/m111/knowledge/feeder-panel-j5-no-voltage-j6-power-missing.md`

## omnisort.m111.lift_feeder_transfer_light_curtain_missing

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `vision-media`, `embedded-software`
- Secondary specialists: `can-bus`, `scheduler-traffic`
- Symptom anchors: Mini/M111 new feeder or retrofit, lift module to feeder transfer, missing Keyence light curtain, `拉锯段`, `包裹丢失`, cannot throw, normal feeder supply after installing light curtain.
- Evidence anchors: case image showing the lift-module / feeder transfer boundary with red-boxed side positions, source statement that no Keyence light-curtain sensor was installed, source resolution that installing the light curtain restored normal supply.
- Knowledge: `docs/m111/knowledge/lift-feeder-transfer-light-curtain-missing.md`

## omnisort.m111.lift_belt_motor_noise_red_blink_no_load

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `mantis-handling`, `embedded-software`, `vision-media`
- Secondary specialists: `can-bus`
- Symptom anchors: Mini/M111 lift-module belt motor abnormal noise, continuous-script stutter, Xinliu motor red blinking, squeak remains after synchronous belt removal.
- Evidence anchors: loaded belt video, no-belt motor-only video, motor status light, blink code, motor/driver/CAN/current logs, belt/pulley isolation.
- Knowledge: `docs/m111/knowledge/lift-belt-motor-noise-red-blink-no-load.md`

## omnisort.m111.feeder_sensor_position_package_slide_multi_package

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`
- Secondary specialists: `can-bus`
- Symptom anchors: Mini/M111 feeder, no-scan infeed, first light curtain, `供包机包裹滑动`, second feeder section, `供包机多包`, force unload after conveyor recovery.
- Log anchors: `package infeed error skip`, `sensors[0].length_sensor_state 0`, `LENGTH_SENSOR_ERROR`, `LOADING_ERROR`, `CONVEYOR_EVENT_0X01`, `CONVEYOR_EVENT_0X09`, `RECOVER_CONVEYOR_ERROR_WAITING_SHUTTLE_AT_SITE`, `/etc/station_config/sensor.json`.
- Knowledge: `docs/m111/knowledge/feeder-sensor-position-package-slide-multi-package.md`

## omnisort.m111.baffle_added_drag_chain_bracket_interference

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `vision-media`, `robot-motion`
- Secondary specialists: `embedded-software`
- Symptom anchors: M111 robot after baffle retrofit, drag-chain mounting hole blocked, original drag-chain bracket incompatible, cannot install/fix drag chain normally.
- Evidence anchors: before/after bracket images, new versus original bracket geometry, post-fix installation image/video, source confirmation that redesigned bracket solved the issue.
- Knowledge: `docs/m111/knowledge/baffle-added-drag-chain-bracket-interference.md`

## omnisort.m111.wrs_lift_module_no_action_after_second_scan

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `vision-media`
- Secondary specialists: `embedded-software`, `can-bus`
- Symptom anchors: WRS scan/delivery, exception-slot fallback, `提升模组接包后无动作`, 1-minute system unresponsive popup, D002 state `完成抛送货品`.
- Knowledge: `docs/m111/knowledge/wrs-lift-module-no-action-after-second-scan.md`

## omnisort.m111.wrs_timeout_rollback_physical_parcel_divergence

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `vision-media`
- Secondary specialists: `embedded-software`
- Symptom anchors: WRS return-box remaining delivery count rollback, two parcels on feeder, first robot load failure, second parcel waits on belt, about 4-minute timeout, first parcel force-discharged to exception, second parcel delivered to normal target slot, remaining delivery / recorded count unchanged.
- Evidence anchors: UI shows `剩余投递数量 44`, `在途中数量 0`, `已录入数量 6`, status `已扫描`; video metadata and frame show feeder/workstation equipment with WRS return-box detail UI; source fix injects timeout duration into barcode add and checks timeout at RCS throw.
- Knowledge: `docs/m111/knowledge/wrs-timeout-rollback-physical-parcel-divergence.md`

## omnisort.m111.wrs_return_plan_fixed_system_id_mismatch

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `embedded-software`
- Secondary specialists: `vision-media`
- Symptom anchors: M111 WRS return plan created by Excel or API, list shows execution system `M115`, status `未激活`, activation fails, request `/api/return-plans/activate`.
- Evidence anchors: return-plan list screenshot with `执行系统 M115`, activation-failed screenshot, source resolution that fixed code/config value was changed and service rebuilt.
- Knowledge: `docs/m111/knowledge/wrs-return-plan-fixed-system-id-mismatch.md`

## omnisort.m111.rcs_dispatcher_tcp_newline_framing_version_skew

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `embedded-software`
- Secondary specialists: `network-infra`, `vision-media`
- Symptom anchors: M111 branch update, RCS restart, `send unRegisterRobots to dispatcher fail retry X times`, startup failure, working old version, dispatcher version alignment fix.
- Evidence anchors: `addonSocket.js` TCP receive logic, `this.buffer`, `indexOf('\\n')`, `JSON.parse(message)`, commit note `fix: 修改接收调度报文的逻辑，增加缓冲池 Ref #111`, dispatcher branch `origin/release/release-lift-mini-protobuf`.
- Knowledge: `docs/m111/knowledge/rcs-dispatcher-tcp-newline-framing-version-skew.md`
