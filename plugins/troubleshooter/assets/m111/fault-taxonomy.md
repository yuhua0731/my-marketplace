# M111 Fault Taxonomy

## omnisort.m111.baffle_motor_error_mapping_home_target_reached

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `embedded-software`, `robot-motion`
- Secondary specialists: `can-bus`, `vision-media`
- Symptom anchors: M111 Mini gate-motor alarm test, UI `未知错误`, missing new-error mapping, expected `GATE_UP_FAILED=0x0A02`, `GATE_DOWN_FAILED=0x0A01`, `HOME_GATE_ERROR=0x0506`, offset homing, false startup completion, and downstream motion release.
- Log anchors: `END_CMD_TIMEOUT_ERROR`, `urgent stop fail retry`, `GATE node-id 3`, `node 3 heartbeat timeout`, `BeltGateFSM::Homing`, `Gate status set to: DOWN`, `HomeComplete`, `target reached`, and gate-node fault before MOVE.
- Evidence boundary: node-1 `0x6064` failures belong to MOVE in the reviewed boot, not GATE; `恢复时电机初始化异常` is a second pre-fix recovery alarm, not proof that the original mapping was fixed; source-reported fixes remain unverified without code/build and post-fix traces.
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
- Primary specialists: `scheduler-traffic`, `embedded-software`
- Secondary specialists: `mantis-handling`, `vision-media`
- Symptom anchors: feeder overheight recovery, robot throw/load failure, pending parcel handoff, lift floor transition, forced discharge, `当前存在正在交接的包裹`, `错误正在处理中`, and `供包机恢复失败，请先恢复装货错误`.
- Evidence anchors: per-run alarm occurrence timestamps, recovery operation/audit records, parcel/task/robot IDs, event receipt and state-commit logs, recovery guard result, lift/parcel telemetry, and code diff.
- Evidence boundary: source-body and two video clocks are separate reproductions; popup display order is not event-generation order, handheld video does not prove floor movement, and source `已修复` plus eventual UI clearance does not identify the changed code path.
- Knowledge: `docs/m111/knowledge/conveyor-recovery-race.md`

## omnisort.m111.reported_position_receive_slot_mismatch

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `robot-motion`
- Secondary specialists: `vision-media`, `embedded-software`
- Symptom anchors: robot reported position and expected receive-slot mismatch,
  `没有空闲机器人`, overview says or appears to show a robot away from the
  expected station, startup forced discharge, safety light curtain, and parcel
  overlength.
- Evidence anchors: reason-coded candidate rejection; expected receive-slot
  assignment; synchronized physical pose, robot report, scheduler-normalized
  pose, and overview payload; map/layer/config revision; task, lock,
  reservation, station occupancy, and force-discharge ownership transitions.
- Evidence boundary: `m111-pt-0036` supplies a source claim plus one
  `M111-SITE-1` overview at `2026-04-09 16:33:54`. The original pixels show
  D002 in the far-right lane with an orange top strip, but provide no expected
  slot, physical pose, scheduler state, color legend, root cause, fix, or
  retest. Route this as a multi-source consistency investigation, not a
  confirmed mismatch mechanism.
- Knowledge: `docs/m111/knowledge/reported-position-receive-slot-mismatch.md`

## omnisort.m111.robot_direction_config_migration_collision

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `robot-motion`
- Secondary specialists: `embedded-software`, `vision-media`
- Symptom anchors: M111 uses a migrated M123Pro robot, startup collision,
  anti-collision posts damaged, walking or receiving/throwing direction
  reported reversed, source/destination direction conventions differ, add/import
  flow or destination version cannot expose/reconcile the fields.
- Diagnostic branches: direction/reference-frame semantics; configuration
  owner, persistence, revision and readback; central-control
  version/schema/default handling; fail-closed current-versus-expected release
  gate; map/localization/scheduler/command/drive/mechanical alternatives; staged
  commissioning and recurrence.
- Evidence boundary: revision `365` supplies source incident, causal and
  solution claims but zero assets, raw config, versions, event logs, geometry,
  implementation or retest. Mini Plus add-robot configuration and robot-side
  mismatch-stop are proposed independent barriers, not deployed fixes.
- Knowledge: `docs/m111/knowledge/robot-direction-config-migration-collision.md`

## omnisort.m111.feeder_panel_j5_no_voltage_j6_power_missing

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `hardware`, `embedded-software`, `vision-media`
- Conditional specialist: `can-bus` after physical node identity and raw CAN/CANIO evidence are available.
- Symptom anchors: Mini/M111 feeder panel, overheight detection sensor, CAN node 11 J5 no voltage, multimeter no output, panel J6 no power wire, temporary CAN node 10 connection, ALLCAN-4 / CANIO location mapping.
- Evidence anchors: source claims for the J5 meter result, drawing-review conclusion, and node-10 workaround; panel photos show active ALLCAN-4 / `PARCEL CONVEYOR PANEL`, visible J5/J2 headers on one board, and J4/J8 plus `CAN-STATE` on the close-up, but do not show node identity, J6, or the meter endpoint.
- Knowledge: `docs/m111/knowledge/feeder-panel-j5-no-voltage-j6-power-missing.md`

## omnisort.m111.lift_feeder_transfer_light_curtain_missing

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `hardware`, `vision-media`, `embedded-software`
- Conditional specialist: `can-bus` only after the physical detector and controller/CANIO channel are identified.
- Symptom anchors: Mini/M111 new feeder or retrofit, lift-module to feeder transfer, required detector reported missing or uncommissioned, `拉锯段`, `包裹丢失`, cannot throw, and source-reported normal supply after detector installation.
- Evidence anchors: an annotated transfer-interface image localizes two side positions but does not prove design intent, detector identity, complete absence, wiring, or causality; source statements provide the missing-detector, alarm, installation, and recovery chronology without raw input/state logs or post-fix acceptance.
- Knowledge: `docs/m111/knowledge/lift-feeder-transfer-light-curtain-missing.md`

## omnisort.m111.lift_belt_motor_noise_red_blink_no_load

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `mechanical-structure`, `hardware`, `embedded-software`, `vision-media`
- Conditional specialist: `can-bus` only when a raw CAN/CANopen trace and object dictionary exist.
- Symptom anchors: Mini/M111 lift-module belt motor abnormal noise, continuous-script stutter, source-described Xinliu motor red blink, and a rotation-correlated tone that remains after synchronous belt removal.
- Evidence anchors: loaded-belt motion/audio alignment; exposed output-pulley rotation after belt removal; roughly 396-408 Hz dominant component during the reviewed rotation windows; exact blink code, command profile, current/torque/speed, output-pulley/mount inspection, and controlled swap/retest.
- Evidence boundary: belt removal excludes the downstream belt/load path as the sole source of the remaining tone, but does not distinguish internal motor, output pulley/set screw, mount resonance, drive/feedback, or command behavior.
- Knowledge: `docs/m111/knowledge/lift-belt-motor-noise-red-blink-no-load.md`

## omnisort.m111.feeder_sensor_position_package_slide_multi_package

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`
- Secondary specialists: `can-bus`
- Symptom anchors: Mini/M111 feeder, no-scan infeed, first light curtain, `供包机包裹滑动`, second feeder section, `供包机多包`, recovery waits for a shuttle, apparent one-minute force-unload state.
- Log anchors: `package_length_is_correct 0`, `package_position_is_correct 0`, `package infeed error skip`, `sensors[0].length_sensor_state 0`, `LENGTH_SENSOR_ERROR`, `LOADING_ERROR`, `CONVEYOR_EVENT_0X01`, `CONVEYOR_EVENT_0X09`, `RECOVER_CONVEYOR_ERROR_WAITING_SHUTTLE_AT_SITE`, `/etc/station_config/sensor.json`, `funcId: 14`, `SEND_UDP_COMMAND_TIMEOUT`, `IntoEmergency`.
- Knowledge: `docs/m111/knowledge/feeder-sensor-position-package-slide-multi-package.md`

## omnisort.m111.baffle_added_drag_chain_bracket_interference

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `mechanical-structure`, `vision-media`, `robot-motion`
- Secondary specialists: `embedded-software`
- Symptom anchors: M111 after baffle retrofit, drag-chain mounting/fastener access blocked, original bracket incompatible, tool path or assembly sequence unavailable, cannot install/fix drag chain normally.
- Evidence anchors: recovered interference image, full inspection-video sequence, controlled old/new bracket geometry, static post-fix installation, measured fastener/tool and motion clearance, CAD/BOM/ECO identity, and bounded source confirmation.
- Knowledge: `docs/m111/knowledge/baffle-added-drag-chain-bracket-interference.md`

## omnisort.m111.wrs_lift_module_no_action_after_second_scan

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `vision-media`
- Secondary specialists: `embedded-software`, `can-bus`
- Symptom anchors: WRS scan/delivery, exception-slot fallback after missing robot, rapid second scan, `提升模组接包后无动作`, roughly one-minute system-unresponsive popup, and untimestamped D002 state `完成抛送货品`. Locate the first missing gate: command not issued, issued without acknowledgement, or acknowledged without physical action. Treat voltage/restart/lock/UI state narrowly; require IDs and timestamps before claiming stale ownership, module fault, or CAN timeout.
- Knowledge: `docs/m111/knowledge/wrs-lift-module-no-action-after-second-scan.md`

## omnisort.m111.wrs_timeout_rollback_physical_parcel_divergence

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `vision-media`
- Secondary specialists: `embedded-software`
- Symptom anchors: WRS return-box rollback after `WCS超时`, two parcels in flight, robot load failure/recovery, physical parcel still moving after logical rollback, and remaining/in-transit/entered/abnormal counts that no longer describe the physical disposition.
- Evidence anchors: reviewed video directly changes `sku002/upc002` from `50/42/2/6/0` to `50/44/0/6/0`, displays `分拣任务已超时处理` and D003 load failure, and shows an unidentified item enter an unlabeled bin. Aggregate count conservation is not physical consistency; exact parcel, destination, four-minute timing, code, and post-fix closure remain unproved.
- First decision: correlate stable parcel/task identity, WRS rollback transaction, RCS deadline receipt and throw-time check, late-event idempotency/compensation, backend counters, and labeled physical destination.
- Knowledge: `docs/m111/knowledge/wrs-timeout-rollback-physical-parcel-divergence.md`

## omnisort.m111.wrs_return_plan_fixed_system_id_mismatch

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `backend-application`, `scheduler-traffic`
- Secondary specialists: `release-deployment`, `vision-media`
- Symptom anchors: M111 WRS return plan accepted through Excel or API, list projects execution system `M115`, status `未激活`, and a later `/api/return-plans/1/activate` attempt shows `激活失败`.
- Evidence anchors: one screenshot proves only the unactivated `M115` projection; another proves only the failure toast, selected request URL, and provisional headers. It does not expose method, status, response, backend reason, or a stable join to the first row. Fixed-value and rebuild wording is a source claim.
- First decision: correlate create/list/activate/persistence by object ID, reconstruct request/auth-context/config/default precedence, and read the effective running value before calling the mismatch causal or the rebuild a fix.
- Knowledge: `docs/m111/knowledge/wrs-return-plan-fixed-system-id-mismatch.md`

## omnisort.m111.rcs_dispatcher_tcp_newline_framing_version_skew

- Product line: OmniSort / 慧仓闪电播
- Corpus: `m111`
- Primary specialists: `scheduler-traffic`, `embedded-software`
- Secondary specialists: `network-infra`, `vision-media`
- Symptom anchors: RCS/Sort branch update or restart followed by `send unRegisterRobots to dispatcher fail retry X times`, `SEND_LIFT_INIT_CMD_FAIL`, response parse failure, and startup failure; old/new endpoint versions change the outcome.
- Evidence anchors: `addonSocket.js` persistent buffer, `indexOf('\\n')`, `JSON.parse(message)`, `Ref #111`; historical S287 traffic contains four LF-ending `resetLiftStatus` responses and 1,097 exact no-LF JSON responses including two `unRegisterRobots` successes. Historical traffic proves the mechanism, not M111 event bytes.
- First decision: separate TCP connection, bytes, frame extraction, JSON parse, action correlation, and command-state advancement; capture exact endpoint builds and event bytes before declaring missing LF or closure.
- Knowledge: `docs/m111/knowledge/rcs-dispatcher-tcp-newline-framing-version-skew.md`
