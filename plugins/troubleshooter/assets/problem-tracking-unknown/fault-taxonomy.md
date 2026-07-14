# Problem Tracking Unknown Fault Taxonomy

## Actuator Scanner State

- `problem_tracking_unknown.actuator_lock_scan_success_result_hidden`
  - Product line: OmniSort / 慧仓闪电播; source says M131 requirement, final project assignment remains unknown.
  - Typical symptom: in actuator/manual-scan lock-sowing mode, the UI shows `扫码成功` and scan records contain barcodes, but the upload/result panel does not render the scanned barcode.
  - Primary evidence: UI screenshot with `扫码成功` and scan records, code diff adding `currentModeInfo.type === 'actuatorType'` to `renderScanResultFromSocket`, and code diff limiting lock quantity display to `orderGroupType`.
  - Primary specialists: `scheduler-traffic`, `vision-media`, `embedded-software`.
  - Knowledge: `knowledge/actuator-lock-scan-success-result-hidden.md`.

- `problem_tracking_unknown.actuator_non_lock_barcode_pool_stale_display`
  - Product line: unknown or newly classified; source UI says system ID `M123`, but case metadata does not prove final product line/project assignment.
  - Typical symptom: in actuator mode with `非锁定`, scan and delivery succeed but the delivered barcode remains visible instead of returning to `未扫到条码`.
  - Primary evidence: UI screenshot/video showing `非锁定`, barcode `123455`, post-delivery stale barcode display, and code screenshot of `tryToPullProductBarcodeFromPool` returning before `qty--`.
  - Primary specialists: `scheduler-traffic`, `vision-media`, `embedded-software`.
  - Knowledge: `knowledge/actuator-non-lock-barcode-pool-stale-display.md`.

## WMS/WCS Light Command Color Mapping

- `problem_tracking_unknown.wms_mult_led_color_override_ignored`
  - Product line: OmniSort / 慧仓闪电播, but project assignment remains mixed because source says M123 installed M131 version.
  - Typical symptom: `POST /wms/common/mult-led` succeeds, but changing `"color"` does not change the wall light-strip color; wall grid lights remain green or otherwise follow default/full-box color.
  - Primary evidence: video frames show a successful `/wms/common/mult-led` request and wall light strips remaining mostly green; code screenshot shows actuator color assignment around `isColorByWms || colorInfo.DOWN`, `_color_`, `colorInfo.FULL`, and `isCoverFullBoxColorWhenActuatorMode`.
  - Primary specialists: `workstation`, `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/wms-mult-led-color-override-ignored.md`.

## WCS Offline Update And Version Metadata

- `problem_tracking_unknown.wcs_offline_update_wrong_frontend_git_info_missing`
  - Product line: unknown/new; source metadata says OmniFlow, but inspected artifacts show Sort-WCS / Azure_OmniSort WCS jobs.
  - Typical symptom: WCS frontend offline update reports success, but UI service-status version does not match the intended build; after a repair/update, `/server-status` can become blank while other Sort-WCS pages still load.
  - Primary evidence: Jenkins `Azure_OmniSortWCSFrontend` offline update flow, copied artifact name such as `rcs-frontend.update.run`, Sort-WCS `/server-status` version mismatch, blank `/server-status`, and source resolution that WCS backend package missed `git_info.json`.
  - Primary specialists: `embedded-software`, `vision-media`, `network-infra`, `scheduler-traffic`.
  - Knowledge: `knowledge/wcs-offline-update-wrong-frontend-git-info-missing.md`.

## Wormhole Network Boot

- `problem_tracking_unknown.wormhole_low_temp_reboot_lan_unreachable`
  - Product line: unknown or newly classified; evidence points to Wormhole/MT7621 board-level network boot, not a finished product line.
  - Typical symptom: under low-temperature repeated power-cycle testing, CAN command send succeeds but `192.168.40.1` network detection fails three times after reboot.
  - Primary evidence: cycle number, low-temperature condition, post-reboot wait window, `192.168.40.1` test output, OpenWrt/Wormhole firmware metadata, serial/netifd/DSA/PHY logs.
  - Primary specialists: `network-infra`, `embedded-software`, `can-bus`, `vision-media`.
  - Knowledge: `knowledge/wormhole-low-temp-reboot-lan-unreachable.md`.

- `omniflow.ant_wormhole_runtime_reboot_uptime_drop`
  - Product line: OmniFlow / 慧仓穿云箭; project context is G楼测试环境.
  - Typical symptom: Ant robot or shared OrangePi/Wormhole edge host reboots during normal operation; robots may stop together with green indicators, no alarms, and final `IDLE`, while host uptime/boot time/process continuity proves reboot.
  - Primary evidence: robot ID such as `A2036`, uptime rollback such as `UPTIME:7295 -> UPTIME:43`, last command state before the gap, post-reboot `net_dhcpv4`, gateway `192.168.40.1`, `MQTT client connected`, OrangePi boot time near the event window, lost `screen` processes, no terminal/display access, and replacement observation.
  - Primary specialists: `embedded-software`, `network-infra`, `robot-motion`, `vision-media`.
  - Knowledge: `knowledge/ant-wormhole-runtime-reboot-uptime-drop.md`.

## System Reset And Queue State

- `problem_tracking_unknown.system_pause_manual_robot_reboot_heartbeat_gate`
  - Product line: unknown/new; UI scan records reference `M137-WALL-B-*`, but project assignment is not confirmed.
  - Typical symptom: while the system is paused, an operator manually power-cycles a robot, sees the robot indicator turn green, resumes the system, and later parcel handling reaches that layer but the robot does not receive; the UI eventually reports `END CMD TIMEOUT ERROR`.
  - Primary evidence: source final solution adds robot `HEALTH_EVENT` heartbeat checking every 3 seconds and treats 9 seconds without heartbeat as offline; screenshot shows `END CMD TIMEOUT ERROR` for robot `K16A36MN`, `seq: 148033`, `timeout: 600s`, and follow-up screenshot shows `机器人因心跳丢失而离线`.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`; add `network-infra` only if heartbeat loss aligns with network evidence.
  - Knowledge: `knowledge/system-pause-manual-robot-reboot-heartbeat-gate.md`.

- `system_reset_queue_lock_race`
  - Product line: unknown or newly classified; screenshot suggests operation-station/shuttle workflow but metadata does not confirm product line.
  - Typical symptom: after deliberate mains power cut/system reset during shuttle-mode self-run or test workflow, UI reports `QUEUE RESET`.
  - Primary evidence: `problem-tracking-unknown-pt-0176` screenshot shows `异常：QUEUE RESET`, `发生时间：2026-06-17 15:54:06`, and `RETRY CREATE TEST ORDER`; source analysis says reset clears queue data and in-flight task lock can fail.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/system-reset-queue-lock-race.md`.

## RMS / Robot Communication Delay And Collision

- `problem_tracking_unknown.rms_robot_message_delay_network_carrier_collision`
  - Product line: unknown or newly classified; source case names J-position collision and robot `A3772`, but does not prove a final product-line/project assignment.
  - Typical symptom: robot collision or rear-bumper safety stop occurs after RMS command send is delayed before robot `PROCESSING`; same window may show many robots with `command leave time is too long`.
  - Primary evidence: RMS `command send to robot` for `A3772`, delayed `PROCESSING` / `COMPLETE_FAILURE`, `[ERROR]2002#MOVE_SAFETY_STOP#REAR_BUMPER`, same-window multi-robot leave-time warnings, and host `C111` `enp2s0` `Lost carrier` / `Gained carrier`.
  - Primary specialists: `scheduler-traffic`, `network-infra`, `robot-motion`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/rms-robot-message-delay-network-carrier-collision.md`.

## OmniSort Baffle Robot Loading Sensor Edge

- `omnisort.problem_tracking_unknown.empty_move_gate_up_missed_loading_edge`
  - Product line: OmniSort / 慧仓闪电播; project remains unknown.
  - Typical symptom: in-wave parcel reaches a baffle robot, can be thrown to the abnormal outlet, and UI reports `装货时没有检测到商品` / loading failure even though sensor events exist in the raw robot log.
  - Primary evidence: UI exception for robot `K16A40MN`, annotated screenshots showing `BeltGateFSM::Up` before the next `Handle::GateDown`, and raw log where sensor `raw 1, filtered 1` occurs before `SortHandlingFSM::Loading`, followed by `handling error, reason 3, sensor a 0, sensor b 0`.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`; use `can-bus` only if gate motor/CAN evidence contradicts the state-machine race.
  - Knowledge: `knowledge/empty-move-gate-up-missed-loading-edge.md`.

## Lift Module Mechanical Cover And Noise

- `problem_tracking_unknown.lift_descend_auxiliary_wheel_derail_guide_rail_break_collision`
  - Product line: OmniFlow / 慧仓穿云箭; project remains unknown, source site is `CS002` dual-motor test library.
  - Typical symptom: descending-end lift shelf/layer-board auxiliary wheel derails, guide rail breaks, surrounding mechanical structure is damaged, and a robot collides with the failed layer board and stops.
  - Primary evidence: source text names `层板辅助轮脱轨` and `导向轨道断裂`; local image/video show post-incident guide/rail area, chain/toothed-belt path, auxiliary wheel/bracket region, nearby robot body, and a removed metal guide/rail-like part.
  - Primary specialists: `vision-media`, `robot-motion`, `scheduler-traffic`, `embedded-software`; add `can-bus` only if aligned drive/CAN evidence exists.
  - Knowledge: `knowledge/lift-descend-auxiliary-wheel-derail-guide-rail-break-collision.md`.

- `problem_tracking_unknown.lift_module_dust_cover_drop_noise_after_endurance`
  - Product line: unknown or newly classified; source only says large-version lift module.
  - Typical symptom: after `8KG` load and about `163h` cumulative endurance running, lift-module sound becomes louder/changed and the stainless dust cover drops about `2-3mm`.
  - Primary evidence: source body plus local JPEG showing the stainless dust-cover edge below the annotated red reference line; no audio, running video, logs, or teardown are local.
  - Primary specialists: `vision-media`, `robot-motion`, `embedded-software` only if drive logs/current/torque implicate control behavior.
  - Knowledge: `knowledge/lift-module-dust-cover-drop-noise-after-endurance.md`.

## OmniFlow Charging

- `omniflow.charging_pile_green_fast_blink`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: Ant auto-charge starts normally, then charging pile green light fast-blinks or frequency-blinks after 1 to 15 minutes.
  - Primary evidence: robot ID, pile ID, LED video/frame, SOC/current/voltage trend, BMS/CAN charge status, pile controller log.
  - Primary specialists: `can-bus`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/charging-pile-green-fast-blink.md`.

## OmniSort Rail Power Alarm Lifecycle

- `omnisort.rail_power_alarm_flood_after_power_cut`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after intentional动力电源 cut and startup, Sort Control System repeatedly reports `导轨供电电源1异常，请检查` and `导轨供电电源2异常，请检查`, often self-closing without handling, and can flood the event table during equipment inspection.
  - Primary evidence: UI alarm screenshots, backend alarm lifecycle logs, rail power voltage/current/status telemetry, startup timing, and maintenance-mode state.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/rail-power-alarm-flood-after-power-cut.md`.

## Startup Power Preconditions

- `problem_tracking_unknown.startup_power_absent_delayed_prompt`
  - Product line: unknown or newly classified; screenshot shows Sort Control System / `M137-SITE-1`, but source metadata does not confirm final product line or project.
  - Typical symptom: with动力电源 intentionally cut off, startup can still be clicked, the UI enters `开机中`, and only after tens of seconds reports a generic `请检查机器人电源状态` message instead of immediately prompting no动力电源.
  - Primary evidence: source operation steps, screenshot at `2026-06-12 15:15:53` showing `动力电源` red, `启动` green, station `M137-SITE-1`, and right-side state `开机中`.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/startup-power-absent-delayed-prompt.md`.

## Door Lock Safety Interlock State

- `problem_tracking_unknown.door_lock_estop_power_cut_state_divergence`
  - Product line: OmniSort candidate from Sort Control System / M141-style UI context; source metadata remains `unknown_or_new`.
  - Typical symptom: while class-1 emergency stop remains active and动力电源 is red/cut, a C-door close command reports `电磁锁上锁失败`, but the source says the physical lock has already locked and the green light is steady.
  - Primary evidence: `problem-tracking-unknown-pt-0175` video frames show Sort Control System,动力电源 red, class-1 emergency stop pink/red, C-door operation context, and popup `电磁锁上锁失败` at `2026-06-16 14:16:44`.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`; add `workstation` only if later evidence proves workstation-door integration.
  - Knowledge: `knowledge/door-lock-estop-power-cut-state-divergence.md`.

## Evidence Status

- Treat successful CAN command send before reboot as test-fixture evidence; do not diagnose CAN first when the failure is `192.168.40.1` after reboot.
- Treat Ant wormhole reboot reports as uptime-continuity problems first; post-reboot DHCP/MQTT recovery proves recovery, not root cause.
- Treat OpenWrt image metadata such as `image 1.1, device 1.0` and `swconfig` to `DSA` migration failure as a configuration/firmware risk branch, not a confirmed root cause.
- Treat low-temperature recurrence as stress-condition evidence; hardware root cause still needs serial logs, link/PHY status, or power/reset measurements.
- Cases may remain `needs-assets` after distilled training when the reusable symptom pattern is valuable but charger-side logs, decoded CAN frames, or exact current/voltage data are missing.
- Root cause must remain `unknown` unless LED state, SOC/current/voltage trend, and charger/robot state logs align in the same time window.
- Treat stale `system_area: CAN` labels as weak evidence; `QUEUE RESET` after reset/power-cut routes to scheduler/queue-state first unless CAN logs exist.
- Treat rail-power alarms after intentional动力电源切断 as alarm-lifecycle/power-state gating first; escalate to real hardware only when rail telemetry remains abnormal after the startup/maintenance grace period.
- Treat startup attempts while动力电源 is already red as startup precondition gating first; a delayed `请检查机器人电源状态` message proves late failure feedback, not correct immediate validation.
- Treat C-door lock failures while class-1 E-stop and动力电源 cut are active as command/feedback/safety-state divergence first; do not replace the lock or call it hardware failure until command acceptance, lock output, feedback input, physical indicator, and UI alarm mapping are separated.
- Treat actuator non-lock stale barcode after successful scan/delivery as barcode-pool state cleanup first; do not route to scanner hardware or barcode-format debugging unless scan success is contradicted.
- Treat `/wms/common/mult-led` success as transport evidence only; for color-not-effective defects, inspect WMS color resolution, default/down/full-box override, and generated WLED/HLED command payload before diagnosing hardware.
- Treat offline update success messages as incomplete proof; verify Jenkins job, copied package basename, deployed host, UI version, and required metadata such as `git_info.json`.
- Treat green robot indicator after pause-time manual reboot as insufficient readiness proof; require fresh heartbeat, voltage, and `IDLE` checks before resuming package commands.
- Treat descending-end lift shelf auxiliary-wheel derailment plus guide-rail break as mechanical wheel/rail containment evidence first; investigate robot/scheduler as collision-prevention branch after the mechanical failure path is bounded.
- Treat lift-module abnormal noise plus visible stainless dust-cover drop after endurance as mechanical retention/clearance evidence first; do not start from motor/CAN/software unless aligned logs, current, alarms, or motor-only isolation support that branch.
- Treat OmniSort baffle-robot `装货时没有检测到商品` after visible package arrival as a gate/loading state-machine timing problem first when logs show `BeltGateFSM::Up`, `Handle::GateDown`, pre-Loading sensor triggers, and final `sensor a 0, sensor b 0`.
