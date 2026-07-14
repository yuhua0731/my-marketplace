# MiniSort Test Fault Taxonomy

## Baffle And Motor Parameters

- `omnisort.minisort_test.baffle_motor_gear_ratio_accdec_sdo_range`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: Mini drag-chain baffle robot intermittently fails to lower the baffle during parcel throwing.
  - Primary evidence: fixed-camera non-descent plus later `CO_SDOClientDownload error` on CANopen objects `6083` and `6084`, node `3`, abort decimal `101253169` / `0x06090031`; source diagnosis says baffle motor ratio `1:18` was configured with `1:1` throw-motor acceleration/deceleration scaling.
  - Primary specialists: `can-bus`, `embedded-software`, `vision-media`; add `hardware` only after valid profile writes for physical obstruction/load branches.
  - Knowledge: `knowledge/baffle-motor-gear-ratio-accdec-sdo-range.md`.

## Baffle Throw-Off Object Geometry

- `omnisort.minisort_test.conical_screw_belt_edge_baffle_gap_jam`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: a head-heavy/conical item rotates in place, drifts to the belt edge during throw-off, and jams near the baffle motor or belt/baffle gap.
  - Primary evidence: `minisort-test-pt-0103` source says screw testing found `头重脚轻（锥形物品）` objects rotate in place and slide to the belt edge; photos show the screw geometry and the screw head at the baffle-side belt edge.
  - Primary specialists: `vision-media`, `mantis-handling`; add `robot-motion` for motion timing and `embedded-software` only if motor/command evidence is abnormal.
  - Knowledge: `knowledge/conical-screw-belt-edge-baffle-gap-jam.md`.

## IO And CAN Documentation

- `omnisort.minisort_test.io_address_table_can_termination_ambiguity`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: MiniSort/M131 IO address variable table or debugging manual does not clearly state the ALLCAN-4 terminal-resistor DIP switch state.
  - Primary evidence: `M131_IO地址变量表_V01.xlsx` screenshot shows same physical CAN bus split across sheet tabs such as `1#9352 BUS-1-1` and `1#9352 BUS-1-2`; source says `9352-1` and `9352-2` node connections were hard to understand.
  - Primary specialists: `can-bus`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/io-address-table-can-termination-ambiguity.md`.

## Network And Robot Identity

- `omnisort.minisort_test.nxp_mac_source_mismatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: Mini/MiniSort baffle robot initialization requires NXP MAC, but DHCP Server, industrial PC `arp -a`, NXP `net iface`, and RCS scan discovery show different or crossed MAC/address values.
  - Primary evidence: `minisort-test-pt-0097` visible table compares `K02A17MN`, `K02A20MN`, and `K02A11MN`; examples include `02:04:a0:a1:31:c8`, `02:04:9F:31:A1:C8`, and `02049F31A1C8`.
  - Primary specialists: `network-infra`, `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/nxp-mac-source-mismatch.md`.

## Scheduler And Map Data

- `omnisort.minisort_test.same_sku_split_line_duplicate_add_barcode_child_quantity`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, child side inherits or selects a smaller JOB quantity than the mother side's displayed remaining maximum after the mother side fault/recovery path.
  - Primary evidence: `minisort-test-pt-0021` log screenshot shows duplicate `POST /api/site/conveyor/add-barcode` calls for `productBarcode: 111112`, `siteUuid: M123-SITE-2`, only 13 ms apart, followed by `split-father-site-cache-to-son-site-cache-queue` and `Cannot set properties of undefined`; video frames show mother side with high remaining capacity while child side has `可投递量(2)`.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for backend idempotency / queue mutation, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/same-sku-split-line-duplicate-add-barcode-child-quantity.md`.

- `omnisort.minisort_test.same_sku_split_line_lift_parcel_double_count_zero_child_task`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, after the mother side finishes its JOB and closes, the child-side popup remains but the inherited JOB task data displays as `0`.
  - Primary evidence: `minisort-test-pt-0019` source sequence with SKU `111111`, JOBs `4/3/1`, child-side zero display, source JSON showing a same-SKU parcel on the lift module, and source formula showing lift-module quantity counted in both feeder-side and robot-side in-transit buckets.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for split-line quantity-cache formula and lift-module filtering, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/same-sku-split-line-lift-parcel-double-count-zero-child-task.md`.

- `omnisort.minisort_test.same_sku_split_line_closed_mother_repair_reopens_stale_zero_task`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, the mother side faults and closes the task; after repair it enters the previously closed split-line task without scanning, causing the new mother data to become `0`.
  - Primary evidence: `minisort-test-pt-0022` source sequence where child should become the new mother and original mother should become a child only after scan; source analysis says the case incorrectly reused the active last-delivery abnormal popup-reopen flow.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for split-line role/state-machine branch separation, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/same-sku-split-line-closed-mother-repair-reopens-stale-zero-task.md`.

- `omnisort.minisort_test.same_sku_split_line_child_last_parcel_lift_recovery_inherits_mother_partial_quantity`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, the child side hits a lift-module exception on the current JOB's last parcel; after recovery the current task closes and the child inherits part of the mother-side current JOB quantity.
  - Primary evidence: `minisort-test-pt-0023` source sequence and local video frames for SKU `111116`; frame 25.0s shows a recovery-time next-delivery quantity prompt for `6` while the peer station still shows current/remaining `6/6`.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for lift recovery state-machine / cache rebinding, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/same-sku-split-line-child-last-parcel-lift-recovery-inherits-mother-partial-quantity.md`.

- `omnisort.minisort_test.same_sku_split_line_lift_route_reorder_feeder_order_track_sync`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, child-side last-parcel lift-module fault/recovery leaves both child and mother sides displaying the same JOB after lift route/order optimization.
  - Primary evidence: `minisort-test-pt-0024` source analysis says split efficiency optimization changed parcel destination order after lift-module routing but feeder-side parcel order number and destination track/layer were not synchronized; screenshot shows both operation desks displaying SKU `123455` with inconsistent split quantities.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for feeder metadata update ordering and cache recalculation, plus `vision-media` for screenshot confirmation.
  - Knowledge: `knowledge/same-sku-split-line-lift-route-reorder-feeder-order-track-sync.md`.

- `omnisort.minisort_test.same_sku_multi_piece_popup_cache_key_product_uuid`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: station 1 opens the same-SKU multi-piece popup after scanning and setting temporary delivery quantity, but station 2 scans the same SKU and only reports scan success without opening the popup.
  - Primary evidence: case `minisort-test-pt-0018` video frames show station 1 `当前分类sku详情` for SKU `111113` and station 2 scan-success/no-popup behavior; source fix changes `productPackageDataCache[siteUuid][productBarcode]` to `[productUuid]`.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for cache-key code review, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/same-sku-multi-piece-popup-cache-key-product-uuid.md`.

- `omnisort.minisort_test.same_sku_split_line_lockmission_order_group_miss`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line or multi-piece delivery, the mother-side popup closes, the child side receives all jobs, a parcel remains on the lift, and UI only reports an unknown error.
  - Primary evidence: log screenshot shows `begin send orderSplitMsg data`, `POST /api/order/manual-confirm-sort-specification`, `matchSpecialMultiBarcode`, `busyOrderGroup: 260325130824`, `siteUuid: M123-SITE-2`, barcode `111113`, and `ORDER_NOT_FOUND_IN_ORDER_GROUP` / `create mission fail`.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/same-sku-split-line-lockmission-order-group-miss.md`.

- `omnisort.minisort_test.same_sku_multi_piece_child_abnormal_site_cache`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU multi-piece delivery, the child-side last JOB's last abnormal parcel should display under the mother-side abnormal mouth, but after mother-side redelivery and child-side same-SKU rescan the abnormal data appears under the child side.
  - Primary evidence: source says `代码错误`; video frames show operation desks 1/2 handling SKU `111113` in multi-piece mode and abnormal-mouth unhandled goods shifting to operation desk 2; code screenshot fixes `updateProductPackageSortDataCacheByTrashBin` by resolving `targetSiteUuid` through `packageFatherSiteUuid` or `sitesInstance.instances[*].lockProductUuid`.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/same-sku-multi-piece-child-abnormal-site-cache.md`.

- `omnisort.minisort_test.locked_sowing_allocation_in_transit_count_not_excluded`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in locked-sowing mode, a 50%/50% allocation or one-side close recalculation happens while another station has in-transit parcels, yielding count displays such as `0/37` vs `0/38` or `0/41` instead of expected `2/41`.
  - Primary evidence: case `minisort-test-pt-0046` source says station 2 has a parcel on a robot; video frames show the allocation dialog, in-transit warning toast, and final `0/37` vs `0/38`. Case `minisort-test-pt-0047` source says station 2 has one parcel on feeder/lift and one on robot when station 1 closes; expected `2/41`, actual `0/41`. Both source analyses say locked-sowing did not remove in-transit quantity.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for formula/code review, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/locked-sowing-allocation-in-transit-count-not-excluded.md`.

- `omnisort.minisort_test.test_mode_no_available_grid_feeder_stuck_unrecoverable`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in report/no-scan or test mode, `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` occurs while a parcel is already in the feeder/lift flow; later grid release does not clear the error and feeder/conveyor remains stopped.
  - Primary evidence: `minisort-test-pt-0162` log screenshot around 2026-06-12 13:36:39 shows `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND` and `onParcelBeginLeaveEvent in test mode fail`; source analysis says no target layer was sent to the lift module and the parcel did not complete the feed flow.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for feeder/lift state-machine fallback, plus `vision-media` for log screenshot confirmation.
  - Knowledge: `knowledge/test-mode-no-available-grid-feeder-stuck-unrecoverable.md`.

- `omnisort.minisort_test.locked_sowing_trash_bin_mission_barcode_filter_missing`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in locked-sowing mode, scanning barcode `111116` is blocked by `有多件投递未处理的异常口任务`, even though `111116` has no abnormal-mouth goods and another barcode such as `111112` owns the unhandled abnormal-mouth tasks.
  - Primary evidence: `minisort-test-pt-0029` screenshot shows `111112` with `异常口未处理商品(4)`; video frame shows `111116` with `异常口未处理商品(0)`; source analysis says `countTrashBinMission` code queried all barcodes.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for query filter/code review, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/locked-sowing-trash-bin-mission-barcode-filter-missing.md`.

- `omnisort.minisort_test.locked_sowing_close_site_clear_pool_feedback_order`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU locked-sowing mode, closing one station's task should merge the closed side's remaining quantity into the peer station, but the peer station also closes/unlocks instead.
  - Primary evidence: case `minisort-test-pt-0045` source says station 1 delivered `1/2`, station 2 delivered `2/18`, then one side closed after exception; video frames show both stations locked with barcode `111116` and final `锁定条码可投递数量发生变化` with station 2 no longer locked; code screenshot says all stations must run `clearProductBarcodePool` before `feedLockModelBack`.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for cleanup/feedback ordering, plus `vision-media` for before/after UI state.
  - Knowledge: `knowledge/locked-sowing-close-site-clear-pool-feedback-order.md`.

- `omnisort.minisort_test.locked_sowing_start_quantity_abnormal_mouth_exclusion_missing`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after 50%/50% locked-sowing allocation and one-side close, station 2 should inherit `0/5` but displays `0/6`; later delivery scan fails because abnormal-mouth unhandled parcels were counted as deliverable.
  - Primary evidence: case `minisort-test-pt-0048` source says 4 split-line parcels belonged to abnormal-mouth unhandled goods and resolution is to query delivery quantity after removing abnormal-mouth quantity before enabling locked sowing; local DB/filter screenshot shows `status = already`, `M123-SITE-2`, `productBarcode = 111114`, `specification = 4`; video frame shows station 2 locked count `5/6` and a scan failure record.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for pre-start quantity query/exclusion, plus `vision-media` for UI count evidence.
  - Knowledge: `knowledge/locked-sowing-start-quantity-abnormal-mouth-exclusion-missing.md`.

- `omnisort.minisort_test.locked_sowing_dual_exception_recovery_preallocation_count_shift`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in locked-sowing mode, both stations have exceptions; after processing station 1 first and station 2 second, expected `0/2` and `0/8` becomes `0/3` and `0/7` while total quantity remains correct.
  - Primary evidence: case `minisort-test-pt-0049` source describes dual-side exceptions and says the first processed side is computed as total minus the later side's quantity because an in-transit unit remains on the later side; video frames show both exception popups, intermediate `0/2` and `0/8`, final `0/3` and `0/7`, and `锁定条码可投递数量发生变化`.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for allocation/recovery formula and cache review, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/locked-sowing-dual-exception-recovery-preallocation-count-shift.md`.

- `omnisort.minisort_test.locked_sowing_full_box_abnormal_mouth_forced_refresh_count_increase`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in locked-sowing mode, a full-grid exception sends station 2's parcel to the abnormal mouth; expected station 2 `0/60`, actual `1/60`.
  - Primary evidence: case `minisort-test-pt-0051` source says forced locked-sowing refresh while a parcel has passed the first feeder belt but has not reached the lift module causes count abnormality and total delivery count increase; video frames show station 1 `0/59` and station 2 `1/60`.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for forced-refresh/cache review, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/locked-sowing-full-box-abnormal-mouth-forced-refresh-count-increase.md`.

- `omnisort.minisort_test.dirty_grid_shuttle_standby_offset_mismatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: MiniSort Pro robot overview position differs from physical position; a layer cannot receive parcel; UI may have no alarm.
  - Primary evidence: `setTarget`, `robot_move_command`, `target_reached_event`, and `odom_report_event` agree on a wrong standby/load offset; DB query shows dirty `grid` data or stale `shuttle` standby point.
  - Primary specialists: `scheduler-traffic`, `robot-motion`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/dirty-grid-shuttle-standby-offset-mismatch.md`.

- `omnisort.minisort_test.emergency_recover_receive_unload_action_missing`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: robot recovers from `STATE_EMERGENCY` to `STATE_IDLE`, but central control immediately raises an unhandled `.includes` TypeError and the business flow does not resume.
  - Primary evidence: `handleEmergencyRecover recover success` followed by `Cannot read properties of undefined (reading 'includes')` at deployed `shuttle.js:6707:75`; source code screenshot highlights `targetStatus.receiveUnloadAction.includes` in a later line layout.
  - Primary specialists: `embedded-software`, `scheduler-traffic`; add `can-bus` only when emergency command/status transport is missing.
  - Knowledge: `knowledge/emergency-recover-receive-unload-action-missing.md`.

- `omnisort.minisort_test.locked_robot_blocks_system_shutdown`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: MiniSort Pro self-test/no-scan mode locks a robot, then system shutdown hangs or cannot complete.
  - Primary evidence: source says shutdown at `2026-05-06 15:29` failed after locking robots; source analysis names `M002L` locked state; screenshot shows `M002L` grey/initializing while other robots run and UI remains alive.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/locked-robot-blocks-system-shutdown.md`.

- `omnisort.minisort_test.cross_site_shuttle_dispatch_info_stale_after_force_throw`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after MiniSort Pro `LOAD_NO_ITEM_DETECTED` force-throw recovery, cross-site dispatch/yield is blocked or delayed; the recovered robot may stay at the original site with no local mission, or a later B3/HT3 parcel may be unable to call the shuttle back from the opposite station.
  - Primary evidence: `TRIGGER_CONVEYOR_LIFT_FORCE_THROW`, station `clear mission`, stale or uncleared `dispatchShuttleInfo` on HT3, `tryToLetOtherSiteShuttleLeave`, `has shuttle dispatching, trackName: HT3`, `setMissionToTargetShuttle: no targetShuttle`, `oppositeSiteParcel`, `there is no mission at site, wait for setting mission`, `unsetDispatchShuttleInfo, shuttleUuid: undefined`, and `setDispatchShuttleInfo error`.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` only if robot command/ACK evidence is missing, plus `vision-media` for station context.
  - Knowledge: `knowledge/cross-site-shuttle-dispatch-info-stale-after-force-throw.md`.

## Feeder External Error Recovery

- `omnisort.minisort_test.conveyor_external_error_replay_force_unload`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after feeder/conveyor disconnect and system reset, old external error `0x06` / `CONVEYOR RECONNECTED` is replayed at startup and force unload cannot finish.
  - Primary evidence: feeder disconnect/recover logs, central-control reset/error-state cleanup, external-error replay after boot, force-unload lifecycle, and recovery behavior.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `network-infra`, `vision-media`.
  - Knowledge: `knowledge/conveyor-external-error-replay-force-unload.md`.

## WRS Return-Box Aggregate Accounting

- `omnisort.minisort_test.wins_wrs_product_barcode_route_config_drift`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: Mini WRS product master or product barcode/UPC sync fails after interface address/request-body changes; old document paths no longer match deployed WINS route config.
  - Primary evidence: `minisort-test-pt-0040` screenshot shows old `/databus/api/publish/tjqcs/syncMatBasicInfo` and `/databus/api/publish/tjqcs/synMatAliasCode` paths mapped to current `WINS_ROUTES_SYNC_PRODUCT_BASIC_INFO=syncCommodityMessageFromWins` and `WINS_ROUTES_SYNC_PRODUCT_BARCODES=syncCommodityBarcodeMessage`.
  - Primary specialists: `scheduler-traffic`; add `embedded-software` for service/config code and `network-infra` only if WINS reachability is implicated.
  - Knowledge: `knowledge/wins-wrs-product-barcode-route-config-drift.md`.

- `omnisort.minisort_test.wrs_multi_piece_timeout_partial_on_the_way_rollback`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after WRS scan/feed timeout in multi-piece delivery, on-the-way quantity is only partially returned to remaining delivery quantity.
  - Primary evidence: `minisort-test-pt-0027` source says each scan increases `在途中数量`, and after about 4 minutes timed-out parcels should return to `剩余投递数量`; screenshots show `upc002` changing from remaining/on-the-way `24/8` to `25/7`, so only one unit rolled back.
  - Primary specialists: `scheduler-traffic`; add `vision-media` for before/after UI screenshots and `embedded-software` only if WCS/device callbacks still claim live physical parcels.
  - Knowledge: `knowledge/wrs-multi-piece-timeout-partial-on-the-way-rollback.md`.

- `omnisort.minisort_test.return_box_batch_exception_aggregate_negative_remaining`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after WRS return-box batch exception handling, remaining delivery quantity becomes negative and on-the-way quantity remains positive.
  - Primary evidence: `minisort-test-pt-0028` return box `0414142813` shows plan `200`, remaining `-1`, on-the-way `1`, recorded `136`, abnormal `64`; `wrs.log` shows `POST /api/return-boxes/batch-exception-handling` at `2026-04-14 17:38:16` with body `{"ids":[5],"abnormalReasonId":5}`; source analysis identifies subtracting detail remaining sum from current box remaining as the formula fault.
  - Primary specialists: `scheduler-traffic`; add `embedded-software` only if active WCS delivery callbacks still change `on_the_way_quantity`; add `vision-media` for UI/log screenshots.
  - Knowledge: `knowledge/return-box-batch-exception-aggregate-negative-remaining.md`.

## Full-box Sensor Trigger Configuration

- `omnisort.minisort_test.full_box_trigger_num_can_gateway_mapping`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: full-box sensor trigger window loads for minutes, wall trigger count is missing/transparent, editing trigger count fails without popup, and logs may show `PUBLISH_FAIL_MAX_RETRY_TIMES_EXCEEDED`.
  - Primary evidence: corrected config rows with `-trigger-num`, `FullBoxTriggersNumber`, `/FullBoxTriggersNumber/...`; CAN gateway ODTM/mapping rows; central-control retry/publish logs; mapping/relationship table count match.
  - Primary specialists: `scheduler-traffic`, `network-infra`, `embedded-software`, `can-bus`, `vision-media`.
  - Knowledge: `knowledge/full-box-trigger-num-can-gateway-mapping.md`.

## Robot Motion Parameter Timing

- `omnisort.minisort_test.full_box_exception_unload_delayed_move_slow_run`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus locked sowing mode, after a grid is full and recovered, the robot moves toward the exception mouth at abnormal/slow speed.
  - Primary evidence: `M004L` around `14:28:42~14:29:28`; central-control command has normal `position: 2.42`, `speed: 4`, `acc: 3.2`, `dec: 3.2`; robot move lifecycle shows pre-arrival/terminate then new `Move`; PDO and SDO profile velocity are both `4753`; source resolution says delayed-call move parameters must take effect after movement-start event.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/full-box-exception-unload-delayed-move-slow-run.md`.

## Evidence Status

- Treat `target_reached_event` as evidence that the robot reached the commanded offset, not proof that the command was the correct physical target.
- Compare commanded offset with source-of-truth station coordinates before blaming robot localization.
- Deleting dirty `grid` rows is insufficient if `shuttle` standby data was already generated from stale records.
- Treat UI overview screenshots as symptom evidence; use logs and DB/config records for root-cause proof.
- Treat source code screenshots as version-specific leads; align them to the exact deployed stack line before naming an undefined field.
- For baffle non-descent, align physical and log clocks, decode the exact original SDO abort, compare motor ratio/template, and prove both writes/readbacks before replacing hardware.
- For screw/conical-item throw failures, inspect item geometry, rotation, edge drift, and belt/baffle gap capture before CANopen or motor-parameter branches.
- For IO table ambiguity, verify CAN topology and terminal-resistor documentation before treating it as a runtime CAN failure.
- For NXP MAC mismatch, align physical robot label, IP, DHCP/ARP, `net iface`, and RCS scan source before changing robot bindings.
- For shutdown failure after robot lock, preserve the lock-state precondition and inspect scheduler/system shutdown barriers before hardware power branches.
- For cross-site shuttle no-action after force throw, inspect `dispatchShuttleInfo` cleanup and `tryToLetOtherSiteShuttleLeave` before scanner, grid, or robot-drive branches.
- For same-SKU split-line popup close with a parcel left on the lift, preserve order split, `LockMission`, busy order group, barcode, site, and mission query evidence before diagnosing lift hardware or scanner failure.
- For same-SKU split-line inherited quantity mismatch after fault/recovery, preserve duplicate `add-barcode` timestamps, `siteUuid`, `productBarcode`, split-cache queue task ID, mother/child UI quantities, and backend idempotency decision before diagnosing allocation formulas.
- For same-SKU split-line child task data becoming `0` after mother-side completion, inspect whether a lift-module parcel is counted once as feeder-side quantity and again as robot/shuttle in-transit quantity.
- For same-SKU split-line faults where the mother task was explicitly closed, require a fresh scan and role assignment before reopening a popup; do not reuse active last-delivery abnormal popup-reopen logic.
- For same-SKU multi-piece scan success without second-station popup, preserve `siteUuid`, `productBarcode`, `productUuid`, SKU, popup state, and `productPackageDataCache` before diagnosing scanner or dispatch.
- For same-SKU multi-piece child-side abnormal-mouth display errors, preserve `productUuid`, current `siteUuid`, computed `targetSiteUuid`, `packageFatherSiteUuid`, `lockProductUuid`, and abnormal cache state before diagnosing physical delivery or scanner failure.
- For locked-sowing allocation count mismatch, subtract robot/lift in-transit quantity from the allocatable pool before accepting the split result.
- For locked-sowing scan blocked by abnormal-mouth task warnings, match trash-bin mission counts to the current `productBarcode`; another barcode's abnormal-mouth goods must not block the current barcode.
- For locked-sowing one-side task close, clear every station `productBarcodePool` before running any `feedLockModelBack`; the peer station should remain locked and inherit remaining quantity instead of also closing/unlocking.
- For locked-sowing start/allocation quantity, subtract abnormal-mouth unhandled quantity before calculating deliverable station counts; inflated counts such as expected `0/5` but actual `0/6` can cause downstream scan failure.
- For locked-sowing dual exception recovery, verify per-station pre-allocation rollback and station ownership before accepting total quantity equality.
- For locked-sowing full-grid abnormal-mouth handling, do not force-refresh quantity while a parcel is between feeder first belt and lift module.
- For feeder force-unload after reset, distinguish a stale replayed external error from a live feeder fault; check whether central control still has the matching error-code record before treating force unload as a physical recovery.
- For WINS/WRS product master or barcode/UPC sync failures after interface changes, resolve effective routes from `WINS_URL`, `WINS_ROUTES_BASE_PATH`, and `WINS_ROUTES_SYNC_PRODUCT_*` before using old interface documents.
- For WRS scan/feed timeout in multi-piece delivery, compare before/after `剩余投递数量` and `在途中数量`; arithmetic conservation is not enough if timed-out quantity remains semantically stuck in transit.
- For WRS return-box batch exception counter anomalies, do not accept total arithmetic equality as proof; check non-negative counter semantics and whether residual detail quantities were converted to abnormal.
- For full-box trigger-count configuration, verify both central-control allcan import and CAN gateway `FullBoxTriggersNumber` ODTM/mapping generation; `/FullWatcherForBox/...` sensor status alone is not enough.
- For full-box recovery followed by abnormal robot speed to the exception mouth, compare central-control command values with robot move lifecycle timing before blaming full-box sensor mapping or locked-sowing count logic.
