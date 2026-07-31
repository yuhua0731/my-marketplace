# Problem Tracking Unknown Fault Taxonomy

## Actuator Scanner State

- `problem_tracking_unknown.actuator_lock_scan_success_result_hidden`
  - Product line: OmniSort / 慧仓闪电播; source says M131 requirement, final project assignment remains unknown.
  - Typical symptom: the source says actuator/manual-scan lock-sowing reports scan success but omits the expected barcode; the current screenshot actually shows success notifications and eight concrete scan-history records while both `上包结果` surfaces are empty.
  - Primary evidence: current UI pixels distinguish scan history from result surfaces; one JSX diff narrows `renderScanResultFromSocket` to `orderGroupType || actuatorType`, and another narrows lock quantity to `orderGroupType`.
  - First decision: name the exact missing surface and trace event -> store -> selector -> predicate -> component -> DOM. The first diff adds a conjunct to an already broader predicate, so it does not by itself prove that an omitted `actuatorType` branch caused or fixed the incident.
  - Boundary: source title/analysis/resolution claim a frontend code error and display fix, but no pre-fix marked screenshot, runtime predicate values, file/commit/build identity, backend correlation, deployed bundle, or post-fix mode-matrix test is supplied.
  - Primary specialists: `frontend-application`, `vision-media`, `scheduler-traffic`.
  - Knowledge: `knowledge/actuator-lock-scan-success-result-hidden.md`.

- `problem_tracking_unknown.actuator_non_lock_barcode_pool_stale_display`
  - Product line: OmniSort / 慧仓闪电播; project `M123`, confirmed by the reviewed operation-desk video and the repository's M123 product mapping.
  - Typical symptom: in actuator mode with `非锁定`, scan and delivery succeed but the delivered barcode remains visible instead of returning to `未扫到条码`.
  - Primary evidence: video shows desk 2 transition from `未扫条码` to `123455`, parcel progression, and `123455` persisting through the end; a code screenshot exposes a conditional return before `qty--` but does not prove that branch ran in the failure.
  - Primary specialists: `scheduler-traffic`, `vision-media`, `embedded-software`.
  - Knowledge: `knowledge/actuator-non-lock-barcode-pool-stale-display.md`.

## WMS/WCS Light Command Color Mapping

- `problem_tracking_unknown.wms_mult_led_color_override_ignored`
  - Product line: OmniSort / 慧仓闪电播, but project assignment remains mixed because source says M123 installed M131 version.
  - Typical symptom: `POST /wms/common/mult-led` succeeds, but two distinct requested `color` values leave the same predominantly green wall-light state.
  - Primary evidence: the reviewed video shows `index: 4` with `color: 4` and then `color: 1`, successful responses, and unchanged physical color; the reviewed code image only adds `_color_ =` to two `color` assignments, making parallel state synchronization a strong candidate rather than a confirmed root cause or repair.
  - Primary specialists: `workstation`, `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/wms-mult-led-color-override-ignored.md`.

## WCS Offline Update And Version Metadata

- `problem_tracking_unknown.wcs_offline_update_wrong_frontend_git_info_missing`
  - Product line: OmniSort / 慧仓闪电播; direct evidence names `OmniSortApplication`, `Azure_OmniSortWCSFrontend`, and Sort-WCS. The prior OmniFlow label was generated archive metadata rather than source-visible product proof.
  - Typical symptom: WCS frontend offline update reports success, but UI service-status version does not match the intended build; after a repair/update, `/server-status` can become blank while other Sort-WCS pages still load.
  - Primary evidence: `Azure_OmniSortWCSFrontend` build `#102` uses repository `OmniSortApplication/_git/wcs-frontend`, `APP_NAME=hc_sort_wcs`, `OFFLINE=yes`, branch `release-v2`, and commit `d2eb5fd5`, but creates, transfers, executes, and reports success for `rcs-frontend`; a second video shows `/pda` loading and `/server-status` blank. Missing backend `git_info.json` is a source claim, not independently proven package content.
  - Primary specialists: `release-deployment`, `embedded-software`, `vision-media`; add `network-infra` or `scheduler-traffic` only after artifact identity is established and their evidence exists.
  - Knowledge: `knowledge/wcs-offline-update-wrong-frontend-git-info-missing.md`.

## Wormhole Network Boot

- `problem_tracking_unknown.wormhole_low_temp_reboot_lan_unreachable`
  - Product line: unknown or newly classified; evidence points to Wormhole/MT7621 board-level network boot, not a finished product line.
  - Typical symptom: under low-temperature repeated power-cycle testing, CAN command send succeeds but `192.168.40.1` network detection fails three times after reboot.
  - Primary evidence: cycle number, low-temperature condition, post-reboot wait window, `192.168.40.1` test output, installed-image identity, OpenWrt compatibility metadata, `hc_firstint`/`first_boot_flag`, active UCI, and serial/netifd/DSA/PHY logs.
  - Primary specialists: `network-infra`, `embedded-software`, `can-bus`, `vision-media`.
  - Knowledge: `knowledge/wormhole-low-temp-reboot-lan-unreachable.md`.

- `omniflow.ant_wormhole_runtime_reboot_uptime_drop`
  - Product line: OmniFlow / 慧仓穿云箭; site context is G楼测试环境 and the exact project remains unknown.
  - Typical symptom: an Ant application runtime enters a new reset epoch during normal operation, or several Ant robots stop with evidence that a shared OrangePi/edge host rebooted.
  - Primary evidence: rollback of two independent monotonic clocks plus startup markers; the last completed command; logger block continuity; separate transport and operational recovery; normalized host boot/process continuity for shared-host events. In pt-0115, the video directly proves only one visible robot transitions from motion to a green-lit stop in the reported window; the two-robot stop, `IDLE`, no-alarm, OrangePi boot, and lost-`screen` facts are source claims.
  - Required boundary: normalize clock offset direction before correlating host boot time, distinguish host reboot from process/session loss, and do not infer board/storage/power cause from replacement success. A runtime epoch change does not identify host/controller/process scope or reset cause; DHCP/MQTT recovery does not prove pose, readiness, task, or command recovery.
  - Primary specialists: `embedded-software`, `network-infra`; add `hardware`, `robot-motion`, or `vision-media` only when their evidence exists.
  - Knowledge: `knowledge/ant-wormhole-runtime-reboot-uptime-drop.md`.

## System Reset And Queue State

- `problem_tracking_unknown.system_pause_manual_robot_reboot_heartbeat_gate`
  - Product line: unknown/new; UI scan records reference `M137-WALL-B-*`, but project assignment is not confirmed.
  - Typical symptom: while the system is paused, an operator manually power-cycles a robot, sees the robot indicator turn green, resumes the system, and later parcel handling reaches that layer but the robot does not receive; the UI eventually reports `END CMD TIMEOUT ERROR`.
  - Primary evidence: one original screenshot shows `END CMD TIMEOUT ERROR` for `K16A36MN`, `seq: 148033`, `timeout: 600s`, occurrence `11:37:09`; a separate later row shows `机器人因心跳丢失而离线`. The `HEALTH_EVENT` 3s cadence, 9s threshold, resume gate, and recovery policy are source-defined requirements, not runtime-verified root cause or repair proof.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`; add `network-infra` only if heartbeat loss aligns with network evidence.
  - Knowledge: `knowledge/system-pause-manual-robot-reboot-heartbeat-gate.md`.

- `system_reset_queue_lock_race`
  - Product line: unknown or newly classified; screenshot suggests operation-station/shuttle workflow but metadata does not confirm product line.
  - Typical symptom: after deliberate mains power cut/system reset during shuttle-mode self-run or test workflow, UI reports `QUEUE RESET`.
  - Primary evidence: revision 91 screenshot shows `异常：QUEUE RESET`, event time `2026-06-17 15:54:06`, `RETRY CREATE TEST ORDER`, and later UI-header time `16:26:04`; source claims reset clears queue data during an in-flight lock, but no backend log confirms that race or recovery consistency.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/system-reset-queue-lock-race.md`.

## OmniFlow Ant Status Visibility, Carrier Flap, And Collision

- `omniflow.ant_rms_status_visibility_carrier_collision`
  - Product line: OmniFlow / 慧仓穿云箭; reviewed media shows Ant equipment. Exact project/floor remains unknown.
  - Typical symptom: an Ant collision or rear-bumper safety stop is reported while RMS command/status visibility is delayed, several robots show command-lifecycle lateness, and a host NIC loses and regains carrier.
  - Primary evidence: stable command/status timestamps, physical movement timing, multi-robot `leave time is too long` rows, C111 `enp2s0` carrier transitions, and reservation/admission behavior. Do not equate `leave time` with wire latency or dynamic A-labels with physical J-labels.
  - Primary specialists: `network-infra`, `scheduler-traffic`, `robot-motion`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/rms-robot-message-delay-network-carrier-collision.md`.

## OmniSort Baffle Robot Loading Sensor Edge

- `omnisort.problem_tracking_unknown.empty_move_gate_up_missed_loading_edge`
  - Product line: OmniSort / 慧仓闪电播; project remains unknown.
  - Typical symptom: in-wave parcel reaches a baffle robot, can be thrown to the abnormal outlet, and UI reports `装货时没有检测到商品` / loading failure even though sensor events exist in the raw robot log.
  - Primary evidence: K16A40MN UI event plus 12 raw-log Loading sessions. Nine successes place UID-1 rise 553-632 ms after Loading; all three faults place it 104-177 ms before Loading during a GateDown started 716-719 ms earlier, then fault at 4.001 seconds with reason 3 and A/B zero. UID 0 still rises after Loading, so preserve per-UID mapping and do not claim a global missing edge.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`; use `can-bus` only if gate motor/CAN evidence contradicts the state-machine race.
  - Knowledge: `knowledge/empty-move-gate-up-missed-loading-edge.md`.

## Lift Module Mechanical Cover And Noise

- `problem_tracking_unknown.lift_descend_auxiliary_wheel_derail_guide_rail_break_collision`
  - Product line: archive classification OmniFlow / 慧仓穿云箭; current source itself names project/site `CS002` dual-motor test library.
  - Typical symptom: source reports a descending-end layer-board auxiliary wheel derailment, guide/nearby structural damage, then robot collision and shutdown. Treat that order as a source claim until synchronized physical and log evidence proves it.
  - Primary evidence: the original JPEG shows paired rollers, guide/contact structure, scuffing, fasteners, and a separately held metal strip; the fully decoded 11.767-second MOV shows only post-incident guide/roller/carriage-like geometry and a yellow roller. Neither asset shows wheel departure, rail fracture, robot, collision, or shutdown, and the held strip is not independently identified as the broken guide.
  - Primary specialists: `mechanical-structure` for failed-object identity, capture margin, fracture/load path, dual-side geometry, and repair validation; `vision-media` for evidence boundaries. Add `scheduler-traffic`/`robot-motion` only for the secondary collision barrier, and software/CAN only from synchronized drive evidence.
  - Knowledge: `knowledge/lift-descend-auxiliary-wheel-derail-guide-rail-break-collision.md`.

- `problem_tracking_unknown.lift_module_dust_cover_drop_noise_after_endurance`
  - Product line: unknown or newly classified; source only says large-version lift module.
  - Typical symptom: source reports that after `8KG` load and about `163h` cumulative endurance running, lift-module sound becomes louder/changed and the stainless cover moves downward about `2-3mm`.
  - Primary evidence: current revision 15 has one unscaled annotated JPEG showing the marked cover region, but no unobscured datum, before state, joint/contact detail, audio, motion, logs, diagnosis, or retest. The image does not independently measure displacement or prove noise causation.
  - Primary specialists: `mechanical-structure` for as-found retention, geometry, load/endurance and dynamic clearance; `vision-media` for calibrated before/after and synchronized media. Add motion/control specialists only from aligned evidence.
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
  - Typical symptom: after startup or a power-state transition, Sort Control System reports rail 1/2 power alarms that self-clear, recur after popup dismissal, or create duplicate-looking event bursts.
  - Required semantics: after charging completes and the system starts, rail voltage `<=25V` for more than 30 continuous seconds triggers one active alarm; popup close does not clear it; normal voltage for 30 continuous seconds clears it.
  - Primary evidence: correlated site/run identity, raw rail telemetry, expected-on/readiness state, timer and alarm-key/event-ID decisions, database/API/event transport, UI rows, and deployed requirement/software revision.
  - Primary specialists: `alarm-lifecycle`, `embedded-software`, `hardware`, `vision-media`.
  - Knowledge: `knowledge/rail-power-alarm-flood-after-power-cut.md`.

## Startup Power Preconditions

- `omnisort.m137.startup_power_absent_delayed_prompt`
  - Product line/project: OmniSort / 慧仓闪电播, M137; direct context is Sort Control System and `M137-SITE-1`.
  - Typical symptom: source reports startup remains clickable while动力电源 is intentionally absent and gives only delayed generic feedback; the UI later shows red动力电源 and `开机中` simultaneously.
  - Primary evidence: source operation/expectation claims; original frame at `2026-06-12 15:15:53` with displayed start time `15:05:47`, red动力电源, green `启动`, `57.71V/4.9A`, and four gray/`初始化` robots.
  - Required boundary: the frame does not prove clickability, API acceptance, click-to-error latency, raw signal state, implementation owner, or repair; map freshness and power domains before localizing.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `hardware`, `vision-media`.
  - Knowledge: `knowledge/startup-power-absent-delayed-prompt.md`.

## Door Lock Safety Interlock State

- `problem_tracking_unknown.door_lock_estop_power_cut_state_divergence`
  - Product/project context: OmniSort / M141 from current Sort Control System station identity `M141-3-SITE-2`; ingestion metadata remains `unknown_or_new`.
  - Typical symptom: while class-1 emergency stop remains active and动力电源 is red/cut, C-door close produces `电磁锁上锁失败`, while a local green indicator and source/operator statements say the door is already closed.
  - Primary evidence: `problem-tracking-unknown-pt-0175` video shows the unchanged safety state and two distinct failure timestamps, `2026-06-16 14:16:37` and `14:16:44`; this proves reproducibility, not timeout, feedback, EasyBox, or lock-hardware cause.
  - Required split: command admission -> lock output/power domain -> physical latch/local indicator -> feedback validity/freshness/epoch -> alarm mapping.
  - Adjacent branch: load `m141/knowledge/easybox-power-cycle-safety-state-stale.md` only when a gateway power transition or stale startup snapshot is evidenced; never inherit its `V3.1.4` fix from station similarity.
  - Primary specialists: `embedded-software`, `frontend-application`, `backend-application`, `alarm-lifecycle`, `can-bus`, `hardware`, `vision-media`; add `scheduler-traffic` only for task/reservation evidence and `workstation` only for proven operator picking-workstation integration.
  - Knowledge: `knowledge/door-lock-estop-power-cut-state-divergence.md`.

## Evidence Status

- Treat successful CAN command send before reboot as test-fixture evidence; do not diagnose CAN first when the failure is `192.168.40.1` after reboot.
- Treat Ant wormhole reboot reports as cross-layer reset-epoch problems first; use a second clock/startup sequence, keep host/controller/process/node/session epochs separate, and split transport recovery from operational recovery.
- Treat OpenWrt image metadata such as `image 1.1, device 1.0` and `swconfig` to `DSA` migration failure as a configuration/firmware risk branch, not a confirmed root cause.
- Treat low-temperature recurrence as stress-condition evidence; hardware root cause still needs serial logs, link/PHY status, or power/reset measurements.
- Cases may remain `needs-assets` after distilled training when the reusable symptom pattern is valuable but charger-side logs, decoded CAN frames, or exact current/voltage data are missing.
- Root cause must remain `unknown` unless LED state, SOC/current/voltage trend, and charger/robot state logs align in the same time window.
- Treat stale `system_area: CAN` labels as weak evidence; `QUEUE RESET` after reset/power-cut routes to scheduler/queue-state first unless CAN logs exist.
- Treat rail-power alarms after intentional动力电源切断 as alarm-lifecycle/power-state gating first; escalate to real hardware only when rail telemetry remains abnormal after the startup/maintenance grace period.
- Treat M137 startup under absent/red动力电源 as a reason-coded precondition transaction: prove a fresh authoritative snapshot, backend rejection before STARTING/side effects, and deterministic handling of pre-existing absence versus mid-start loss; a screenshot or delayed generic message does not prove command acceptance or correct validation.
- Treat C-door lock failures while class-1 E-stop and动力电源 cut are active as command/feedback/safety-state divergence first; do not replace the lock or call it hardware failure until command acceptance, lock output, feedback input, physical indicator, and UI alarm mapping are separated.
- Treat actuator non-lock stale barcode after successful scan/delivery as barcode-pool state cleanup first; do not route to scanner hardware or barcode-format debugging unless scan success is contradicted.
- Treat `/wms/common/mult-led` success as handler evidence only; preserve actual target/enum mapping, compare `color` with `_color_` across every actuator/default/full-box branch, and verify the generated WLED/HLED payload before diagnosing hardware or confirming the supplied code change.
- Treat offline update success messages as incomplete proof; verify Jenkins job, copied package basename, deployed host, UI version, and required metadata such as `git_info.json`.
- Treat green robot indication after pause-time power cycling as insufficient readiness proof; require fresh heartbeat, voltage, `IDLE`, scheduler/session and command-channel readiness before releasing package commands, and treat documented 3s/9s thresholds as requirements until runtime timestamps verify them.
- Treat descending-end lift shelf auxiliary-wheel derailment plus guide-rail break as mechanical wheel/rail containment evidence first; investigate robot/scheduler as collision-prevention branch after the mechanical failure path is bounded.
- Treat lift-module abnormal noise plus visible stainless dust-cover drop after endurance as mechanical retention/clearance evidence first; do not start from motor/CAN/software unless aligned logs, current, alarms, or motor-only isolation support that branch.
- Treat OmniSort baffle-robot `装货时没有检测到商品` as a gate/load-arm race first when failed controls place UID-1 rise before Loading during GateDown while successful controls place it after Loading. Final A/B zero does not erase earlier UID pulses; hold feeder release until gate DOWN plus Loading armed, or carry pre-entry occupancy with transaction and stuck-high guards.
