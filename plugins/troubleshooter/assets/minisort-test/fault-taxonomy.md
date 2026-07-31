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
  - Typical symptom: a long, head-heavy, source-defined conical item changes orientation, exits the intended belt envelope, and is later found in a belt-edge/guide gap, causing throw-off failure.
  - Primary evidence: `minisort-test-pt-0103` revision `169` says the current feeder/robot configuration is unsuitable and requires a tray; its video shows pose change at `0.50-1.15 s` and a later side-gap position at `12.6-16.2 s`, but not the exact entry path or identifiable motor contact. The source's future dual-retaining-strip proposal is conditional and unverified.
  - Diagnostic gate: qualify the supported item envelope and map continuous feeder -> transfer -> robot -> throw containment before motor/CAN branches. A strip on one machine is not end-to-end containment.
  - Primary specialists: `mechanical-structure`, `vision-media`; add `robot-motion` only for measured motion-profile evidence and `embedded-software` only for abnormal command/state evidence.
  - Knowledge: `knowledge/conical-screw-belt-edge-baffle-gap-jam.md`.

## IO And CAN Documentation

- `omnisort.minisort_test.io_address_table_can_termination_ambiguity`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: MiniSort/M131 IO address variable table or debugging manual does not clearly state the ALLCAN-4 terminal-resistor DIP switch state.
  - Primary evidence: recovered `M131_IO地址变量表_V01.xlsx` assigns both `1#9352 BUS-1-1` and `1#9352 BUS-1-2` content to `1*9352 BUS-1`, contains no termination-state instruction, and embeds a photo whose `120R` label does not define switch position; this proves document ambiguity, not a runtime CAN fault.
  - Primary specialists: `can-bus`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/io-address-table-can-termination-ambiguity.md`.

## Network And Robot Identity

- `omnisort.minisort_test.nxp_mac_source_mismatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: Mini/MiniSort initialization needs NXP MAC, but field comparison mixes outer Wormhole/site-LAN DHCP/ARP identity, internal NXP `eth0`, and RCS robot records; some exact NXP/RCS values disagree.
  - Primary evidence: twelve original CS007 screenshots show DHCP=ARP for all three `10.0.64.x` endpoints, each Wormhole page exposing NXP `eth0` at `192.168.40.10`, exact K02A17/D004 equality, and exact K02A20/D002 plus K02A11/D001 mismatches. Normalize only separators/case; first map device/interface/L2 scope, then audit RCS provisioning and the script consumer.
  - Primary specialists: `network-infra`, `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/nxp-mac-source-mismatch.md`.

## Scheduler And Map Data

- `omnisort.minisort_test.same_sku_split_line_duplicate_add_barcode_child_quantity`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, the child side transiently or finally inherits a smaller quantity than the mother-side state implies; duplicate add-barcode admission, stale split generation, non-atomic father-to-child transfer, or misleading API success may coexist.
  - Primary evidence boundary: reviewed backend pixels show two visibly equivalent `111112` / `M123-SITE-2` requests 13 ms apart, a second serialized split-transfer task failing on undefined `isLock`, and HTTP 200 for both calls. A separate UI recording shows child `5 -> 2` while mother retains larger capacity. The captures are about 36 minutes apart with no shared operation ID, so neither scanner origin nor one-transaction causality is confirmed.
  - Diagnostic invariant: use a stable package-operation ID plus split generation/job-cache version; replay one operation without a second mutation, preserve distinct rapid same-SKU packages, atomically conserve mother/child quantities, and couple HTTP outcome to committed queue state.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for operation identity, idempotency, versioned transaction and response semantics, plus `vision-media` for UI transition and evidence-boundary review.
  - Knowledge: `knowledge/same-sku-split-line-duplicate-add-barcode-child-quantity.md`.

- `omnisort.minisort_test.same_sku_split_line_lift_parcel_double_count_zero_child_task`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, after the mother side finishes its JOB and closes, the child-side popup remains but the inherited JOB task data displays as `0`.
  - Primary evidence boundary: the reviewed UI sequence directly shows a non-zero child JOB before mother completion and a persistent child `0/0/0` projection after the mother popup closes. A source-provided parcel snapshot and formula attribute this to one lift-associated parcel being counted in both feeder and robot-side in-transit totals, but no incident-linked operation ID, cache generation, raw query sets, code diff, deployment identity, or post-fix replay independently confirms that mechanism.
  - Diagnostic invariant: freeze one operation/generation, enumerate stable parcel IDs, and calculate feeder/lift/robot set intersections. Derive in-transit quantity from one ownership ledger or a union of IDs; remove only proven duplicate membership, conserve mother/child/completed/unique-in-transit/abnormal quantities, and publish both station projections atomically.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for identity-set membership, versioned cache arithmetic, de-duplication, and atomic publication, plus `vision-media` for UI chronology and projection-only evidence boundaries.
  - Knowledge: `knowledge/same-sku-split-line-lift-parcel-double-count-zero-child-task.md`.

- `omnisort.minisort_test.same_sku_split_line_closed_mother_repair_reopens_stale_zero_task`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, the original mother faults and closes its task; after role handoff, the repaired station unexpectedly re-enters a split popup or old task and the new-mother projection becomes `0`.
  - Primary evidence boundary: the reviewed UI sequence directly shows one station's split popup, packaging fault and closed-system page, followed by simultaneous split popups and a persistent `0/0/0` versus available-`98` divergence. Original/new mother roles, absence of a scan, old-task resurrection and reuse of the active last-delivery exception-reopen branch are source claims without operation/task/generation logs, cache snapshots, code diff, deployed identity or post-fix replay.
  - Diagnostic invariant: a committed closed task is terminal for its split generation. Correlate operation ID, task lifecycle, split generation, station role epoch, JOB owner, scan/admission, callback ID and projection version; promote the child and publish both station projections from one committed version, admit the repaired old mother only as a new child in the current generation, and reject stale callbacks idempotently.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for lifecycle/role-generation gates, atomic promotion, admission and idempotent callback handling, plus `vision-media` for UI chronology and projection-only evidence boundaries.
  - Knowledge: `knowledge/same-sku-split-line-closed-mother-repair-reopens-stale-zero-task.md`.

- `omnisort.minisort_test.same_sku_split_line_child_last_parcel_lift_recovery_inherits_mother_partial_quantity`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, a station reported as the child faults on the claimed last parcel of its current JOB; after lift recovery its projection changes from `3/3/1` through `6/0/0` to a next-quantity `6` prompt and then `6/6/1`, while the peer remains at current/remaining `6/6`.
  - Primary evidence boundary: the reviewed UI sequence directly proves the lift/light-curtain fault, recovery boundary, quantity mutation and peer equality. Child/mother roles, last-parcel identity, current-task close and peer-JOB inheritance are source claims without incident-linked parcel/JOB ownership, lifecycle, callback, DB/cache, build/deployment or post-fix evidence.
  - Diagnostic invariant: equipment recovery does not terminalize an abnormal parcel. Correlate operation, split generation, task lifecycle, JOB owner, parcel owner/disposition, station role epoch, exception/recovery/callback IDs, quantity vector and projection version; retain the interrupted JOB until explicit terminal disposition, gate close/advance on the complete terminal parcel set, make reassignment explicit and quantity-conserving, reject stale callbacks idempotently, and publish both stations from one committed version.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for parcel/JOB lifecycle, ownership/reassignment, recovery idempotency and versioned publication, plus `vision-media` for UI chronology and projection-only evidence boundaries.
  - Knowledge: `knowledge/same-sku-split-line-child-last-parcel-lift-recovery-inherits-mother-partial-quantity.md`.

- `omnisort.minisort_test.same_sku_split_line_lift_route_reorder_feeder_order_track_sync`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line / multi-piece delivery, lift-route optimization reorders a parcel destination, then recovery or split-cache recalculation leaves one order contribution projected on both stations.
  - Primary evidence boundary: a reviewed screenshot directly shows simultaneous SKU `123455` projections at `146/4/36` and `3/2/1`, but no JOB or parcel ID. Route reorder, stale feeder order/layer metadata, overlapping station partitions and the synchronization remedy are source claims without incident-linked events, DB/cache revisions, code diff, deployed identity or post-fix replay.
  - Diagnostic invariant: bind route order, order identity, destination layer and owner to stable parcel IDs. Correlate operation, split generation, task/JOB, parcel/order, route revision, feeder-metadata revision, ownership-ledger revision, cache revision and projection revision; recompute disjoint mother/child partitions from one ledger snapshot, conserve their union and quantity, reject mixed versions idempotently, and publish both stations from one committed partition version.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for route/metadata commit ordering, identity/version gates and cache-partition regression, plus `vision-media` for projection evidence boundaries.
  - Knowledge: `knowledge/same-sku-split-line-lift-route-reorder-feeder-order-track-sync.md`.

- `omnisort.minisort_test.same_sku_multi_piece_popup_cache_key_product_uuid`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: station 1 opens the same-SKU multi-piece popup after scanning and setting temporary delivery quantity, but station 2 scans the same SKU and only reports scan success without opening the popup.
  - Primary evidence: reviewed video shows station 1 `当前分类sku详情` for `111113` and two station-2 `扫码成功` notifications without a popup. A source-provided comparison changes one `productPackageDataCache[siteUuid]` reader from `productBarcode` to `productUuid`; without runtime cache values, writer code, build/deployment identity, or post-change replay, this is the strongest candidate mechanism rather than a confirmed root cause or verified fix.
  - First split: trace scan acceptance -> product identity -> `siteUuid` -> cache writer/read contract -> multi-piece eligibility -> popup decision/render. Keep barcode/UUID identity, site selection, role ownership, stale visibility, suppression, exception, and render failure separate.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for cache-schema and event-path review, plus `vision-media` for UI evidence boundaries.
  - Knowledge: `knowledge/same-sku-multi-piece-popup-cache-key-product-uuid.md`.

- `omnisort.minisort_test.same_sku_split_line_lockmission_order_group_miss`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU split-line or multi-piece delivery, the source reports mother-side popup closure, child-side job takeover, and an uncollected parcel while the mission path cannot find a valid order in the selected group.
  - Primary evidence: the screenshot directly shows `orderSplitMsg`, HTTP `200` for manual confirmation, parcel `1774420484325-7` / barcode `111113`, `matchSpecialMultiBarcode`, group `260325130824`, `ORDER_NOT_FOUND_IN_ORDER_GROUP`, then acknowledged `createMissionByConveyFailAndSet` / nofind fallback whose terminal result is cut off. HTTP success and the lookup miss do not prove committed split state or an ownership/cache root cause.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/same-sku-split-line-lockmission-order-group-miss.md`.

- `omnisort.minisort_test.same_sku_multi_piece_child_abnormal_site_cache`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU multi-piece delivery, the child-side last JOB's last abnormal parcel should display under the mother-side abnormal mouth, but after mother-side redelivery and child-side same-SKU rescan the abnormal data appears under the child side.
  - Primary evidence: video shows desk 1 abnormal quantity `8` through `81s`, `0` after redelivery at `82s`, then desk 2 quantity `2` at `89-95s`. A source-provided code image adds owner-site resolution in `updateProductPackageSortDataCacheByTrashBin` through `packageFatherSiteUuid` or `sitesInstance.instances[*].lockProductUuid`; without runtime cache/API values or a post-fix retest, this is a strong candidate rather than verified cause/repair.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/same-sku-multi-piece-child-abnormal-site-cache.md`.

- `omnisort.minisort_test.locked_sowing_allocation_in_transit_count_not_excluded`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in locked-sowing mode, a 50%/50% allocation or one-side-close recalculation happens while parcel state is changing on the feeder/lift/robot path. One sequence yields `0/37 + 0/38` and later `0/74`; another directly shows `0/21 + 3/21 -> 0/41`, later recomputation to `0/19 + 0/20`, and a second close to `0/39`, while the source expected unfinished work as `2/41`.
  - Primary evidence: in `minisort-test-pt-0046`, the video directly shows station 2 change `1/76 -> 2/76` while the allocation modal remains open, an in-delivery warning, then `0/37 + 0/38`, followed by `0/74`. In `minisort-test-pt-0047`, the video directly shows station 2 advance `1/21 -> 2/21 -> 3/21`, first close to persistent `0/41`, reopen to `0/19 + 0/20`, and second close to `0/39`. Sources attribute both to missing in-transit exclusion, but parcel locations, count-field semantics, snapshot/version, ownership ledger, callback/transaction outcome, code diff, deployment, and post-fix replay are absent. Keep pool membership, pool-versus-progress semantics, close/reopen reconciliation, stale projection, and mixed-version branches open.
  - Primary specialists: `scheduler-traffic` for state sets, snapshot/version, ownership, transaction, and cache semantics; `embedded-software` for formula and exactly-once event ordering; `vision-media` for UI chronology and evidence boundaries.
  - Knowledge: `knowledge/locked-sowing-allocation-in-transit-count-not-excluded.md`.

- `omnisort.minisort_test.test_mode_no_available_grid_feeder_stuck_unrecoverable`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in report/no-scan or test mode, a parcel has entered scan/arrive/begin-leave processing before `CREATE_TEST_ORDER_FAIL_NO_AVAILABLE_GRID_FOUND`; the leave handler fails and the source reports that later grid release does not clear the feeder/conveyor stop.
  - Primary evidence: `minisort-test-pt-0162` directly shows busy order group `260612104355`, event parcel UUID `1781242596075-1` with parcel-model ID `6025796122959872`, scan/arrive/begin-leave, four free shuttles, target `K16A39MN`, random test-order creation for `HT2`, two no-grid returns, and `onParcelBeginLeaveEvent in test mode fail` within 28 ms. The screenshot proves this immediate boundary only. Physical lift location, target-layer absence, persistent stop after release, ignored state transition, abnormal-mouth implementation, and `验证通过` remain source claims without raw/later logs, state snapshots, diff, deployment identity, or replay.
  - Diagnostic boundary: explain grid eligibility and parcel-flow compensation independently. Once begin-leave starts, a no-grid result requires exactly one rollback, bounded retry, quarantine, safe return, or acknowledged abnormal-mouth terminal path. Later grid availability and unrelated robot recovery do not clear parcel ownership or a feeder error latch.
  - Exclude the M123 retained-mission/cache branch unless matching product context and candidate/grid/cache evidence exists; free shuttle selection excludes only an immediate no-shuttle branch, not grid/layer assignment failure.
  - Primary specialists: `scheduler-traffic` for candidate, ownership, release/retry, and fallback policy; `embedded-software` for handler compensation, feeder/lift FSM, latch, idempotency, and acknowledgement; `vision-media` for screenshot chronology and evidence limits.
  - Knowledge: `knowledge/test-mode-no-available-grid-feeder-stuck-unrecoverable.md`.

- `omnisort.minisort_test.locked_sowing_trash_bin_mission_barcode_filter_missing`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in locked-sowing mode, the current barcode has no abnormal-mouth work but is blocked by `有多件投递未处理的异常口任务` because an unrelated barcode has active trash-bin work. The query helper is configuration-driven and may lose identity scope when it receives a configuration key literal instead of the resolved query-policy value.
  - Primary evidence: `minisort-test-pt-0029` directly contrasts `111112` with `异常口未处理商品(4)` and `111116` with `异常口未处理商品(0)`. Its code image shows the old branch passing literal `'missionCardScanQueryType'` to `createMissionQuery` and the changed branch resolving `modifiableConfigModel.get('missionCardScanQueryType')` first. The source says the old branch queried all barcodes, but warning correlation, effective predicate, matched rows, deployed build, and same-state retest remain gaps.
  - Primary specialists: `scheduler-traffic` for identity/context/status scope, `embedded-software` for config value/type and generated-query review, and `vision-media` for chronology and evidence boundaries.
  - Knowledge: `knowledge/locked-sowing-trash-bin-mission-barcode-filter-missing.md`.

- `omnisort.minisort_test.locked_sowing_close_site_clear_pool_feedback_order`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in Mini Plus same-SKU locked sowing, closing one station should merge its remaining quantity into the peer, but the peer loses its locked barcode/count assignment even though its locked-sowing mode may remain enabled.
  - Primary evidence: case `minisort-test-pt-0045` video directly shows both desks at `111114 / 0/5`, desk 2 clearing first, then peer desk 1 losing that assignment within about 0.1 seconds while desk 1 mode remains enabled. The code screenshot contrasts interleaved `clearProductBarcodePool`/`feedLockModelBack` with two phases, but its feedback loop contains `break`; runtime cause, snapshot semantics, eligible-peer cardinality, deployment, inherited quantity, and post-fix success remain unverified.
  - Primary specialists: `scheduler-traffic` for ownership, target set, operation/generation, atomicity, and idempotency; `embedded-software` for mutation order, object-reference semantics, and `break`; `vision-media` for mode-versus-assignment chronology.
  - Knowledge: `knowledge/locked-sowing-close-site-clear-pool-feedback-order.md`.

- `omnisort.minisort_test.locked_sowing_start_quantity_abnormal_mouth_exclusion_missing`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after 50%/50% same-SKU locked-sowing allocation, one site closes while a parcel is on its feeder; the peer should inherit `0/5`, the source reports persistent `0/6`, and a later scan fails. Video post-failure context directly shows `5/6` and `扫码失败:111114` while global state remains `正在运行`.
  - Primary evidence: case `minisort-test-pt-0048` source attributes the mismatch to abnormal-mouth unhandled split-line quantities and proposes pre-start exclusion, but neither cause nor fix is confirmed. Its screenshot has one `status = already` row with `M123-SITE-2`, barcode `111114`, and `specification = 4`; absent schema/query context means it does not prove four parcels or abnormal membership. Diagnose a versioned parcel-identity ledger, exactly-once close transfer, abnormal-state reconciliation, scan business predicate, and DB/cache/UI convergence.
  - Primary specialists: `scheduler-traffic` for ownership/reconciliation, `embedded-software` for predicates and writers, and `vision-media` for post-state and motion/narration boundaries.
  - Knowledge: `knowledge/locked-sowing-start-quantity-abnormal-mouth-exclusion-missing.md`.

- `omnisort.minisort_test.locked_sowing_dual_exception_recovery_preallocation_count_shift`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: two same-SKU locked-sowing stations recover exceptions in sequence; `0/2 + 0/8` becomes `0/3 + 0/7`, so aggregate quantity remains 10 while the per-station ownership vector shifts by one.
  - Primary evidence: case `minisort-test-pt-0049` video directly shows `1/2 + 1/8` with both popups, station 1 recovery producing `0/3 + 1/8`, and station 2 recovery producing `0/3 + 0/7`. The source attributes this to a later-side in-transit unit and proposes per-side pre-allocation rollback; the exact formula and fix remain unverified without service evidence.
  - Primary specialists: `scheduler-traffic` for ownership-vector, recovery-order, idempotency, and version checks; then `embedded-software` for writers/formulas/cache; plus `vision-media` for the UI timeline.
  - Knowledge: `knowledge/locked-sowing-dual-exception-recovery-preallocation-count-shift.md`.

- `omnisort.minisort_test.locked_sowing_full_box_abnormal_mouth_forced_refresh_count_increase`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: in locked-sowing mode, a full-grid exception sends station 2's parcel to the abnormal mouth; expected station 2 `0/60`, actual `1/60`.
  - Primary evidence: case `minisort-test-pt-0051` video directly shows a full-grid-unavailable popup and the post-event vector `0/59 + 1/60`; it does not show the transition or backend operation. The source attributes the excess to forced refresh while another parcel is between first belt and lift, but that mechanism, the total-count increase, and the proposed remedy remain unverified claims.
  - Primary specialists: `scheduler-traffic` for the full-grid/abnormal-mouth reconciliation transaction, identity ledger, idempotency, and versions; then `embedded-software` for refresh writers and cache/persistence/UI publication; plus `vision-media` for the UI evidence boundary.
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
  - Primary evidence: source says shutdown at `2026-05-06 15:29` failed after locking robots and names `M002L`; screenshot only shows the later responsive UI and `M002L` as `初始化`, not lock state or backend acceptance.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/locked-robot-blocks-system-shutdown.md`.

- `omnisort.minisort_test.cross_site_shuttle_dispatch_info_stale_after_force_throw`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after MiniSort Pro `LOAD_NO_ITEM_DETECTED` force-throw recovery, cross-site dispatch/yield is blocked or delayed; the recovered robot may stay at the original site with no local mission, or a later B3/HT3 parcel may be unable to call the shuttle back from the opposite station.
  - Primary evidence: `TRIGGER_CONVEYOR_LIFT_FORCE_THROW`, station `clear mission`, cached HT3 shuttle/site ownership inconsistent with current `arrive_site`, unchanged `dispatchShuttleInfo` after undefined-UUID cleanup, `tryToLetOtherSiteShuttleLeave`, `has shuttle dispatching, trackName: HT3`, committed mission with `shuttleUuid: undefined`, `setMissionToTargetShuttle: no targetShuttle`, and later event-driven recovery. In pt-0067, the recovery callback does run, sees the opposite parcel, evaluates `oppositeParcelDestinationInArea:false` with incomplete target context, and emits no yield action until a new parcel wakes the flow. In pt-0069, the first request-to-command/arrival delays are `23.430s`/`25.144s`; `10:06:12` is arrival, not the start of permanent no-motion.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` only if robot command/ACK evidence is missing, plus `vision-media` for station context.
  - Knowledge: `knowledge/cross-site-shuttle-dispatch-info-stale-after-force-throw.md`.

## Feeder External Error Recovery

- `omnisort.minisort_test.conveyor_external_error_replay_force_unload`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after feeder/conveyor disconnect and an independent reset boundary, source reports old external error `0x06` is replayed into cleared central state and force unload cannot finish; `CONVEYOR_RECONNECTED` may appear in the nearby observed disconnect/recover window but is not itself replay proof.
  - Primary evidence: source equipment and event/generation ID, producer/consumer boot epochs, feeder persistence/replay, central reset/error-state cleanup, acknowledgements and active/cleared state, popup/recovery actions, force-unload end conditions, pause command lifecycle, selected fix version, and controlled reboot/reconnect regressions.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `network-infra`, `vision-media`.
  - Knowledge: `knowledge/conveyor-external-error-replay-force-unload.md`.

## WINS/WRS Integration Contract Drift

- `omnisort.minisort_test.wins_wrs_product_barcode_route_config_drift`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: Mini WRS product-master or product barcode/UPC sync fails after interface address, route, or request-body changes; historical contract paths differ from current `WINS_ROUTES_SYNC_PRODUCT_*` values.
  - Primary evidence: `minisort-test-pt-0040` has one composite screenshot with two historical POST/JSON contract panes and one `.env`-style pane. Manual arrows relate the old paths to `WINS_ROUTES_SYNC_PRODUCT_BASIC_INFO=syncCommodityMessageFromWins` and `WINS_ROUTES_SYNC_PRODUCT_BARCODES=syncCommodityBarcodeMessage`, but do not prove loaded runtime values or HTTP execution.
  - Evidence boundary: the source attributes product-master recovery to using the latest configured address, while barcode body confirmation remains pending. Raw transactions, running-config readback, schemas, logs, deployment identity, and post-change barcode proof are absent.
  - Primary specialists: `backend-application`, `release-deployment`, and `scheduler-traffic`; add `network-infra` only for measured transport evidence and `vision-media` for screenshot/redaction boundaries.
  - Knowledge: `knowledge/wins-wrs-product-barcode-route-config-drift.md`.

## WRS Return-Box Aggregate Accounting

- `omnisort.minisort_test.wrs_multi_piece_timeout_partial_on_the_way_rollback`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after WRS scan/feed timeout in multi-piece delivery, on-the-way quantity is only partially returned to remaining delivery quantity.
  - Primary evidence: `minisort-test-pt-0027` source claims a multi-piece timeout should return more than one unit; two untimestamped UI images show `upc002` vectors `50/24/8/18/0` and `50/25/7/18/0`. Under the source-provided order, the direct delta is remaining `+1` / on-the-way `-1` and both totals conserve `50`; this proves one unit moved, not that the other seven were timeout-eligible.
  - Diagnostic boundary: build the per-ticket expired/live cohort and preserve request, record, timer, and rollback quantity cardinality before calling the one-unit delta a defect.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for quantity/timer/idempotency implementation, plus `vision-media` for screenshot boundaries.
  - Knowledge: `knowledge/wrs-multi-piece-timeout-partial-on-the-way-rollback.md`.

- `omnisort.minisort_test.return_box_batch_exception_aggregate_negative_remaining`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after WRS return-box batch exception handling, remaining delivery quantity becomes negative or aggregate components violate workflow-state invariants even though their total still equals plan quantity.
  - Primary evidence: `minisort-test-pt-0028` return box `0414142813` shows plan `200`, remaining `-1`, on-the-way `1`, recorded `136`, and abnormal `64`; pre-batch logs already show on-the-way `1`; the `17:38:16` request body is `{"ids":[5],"abnormalReasonId":5}`; the SQL path inserts `64` sorting-detail rows and updates box/detail aggregates but exposes no bound values. The source subtraction formula is a high-confidence claim, not independent code proof.
  - Diagnostic boundary: require non-negative components, ticket ownership, and DB/API/UI convergence in addition to total conservation; do not zero on-the-way without cancelling, completing, or compensating a live ticket.
  - Primary specialists: `scheduler-traffic`; add `embedded-software` only if active WCS delivery callbacks still change `on_the_way_quantity`; add `vision-media` for UI/log screenshots.
  - Knowledge: `knowledge/return-box-batch-exception-aggregate-negative-remaining.md`.

## Full-box Sensor Trigger Configuration

- `omnisort.minisort_test.full_box_trigger_num_can_gateway_mapping`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: full-box sensor trigger window loads for minutes, wall trigger count is missing/transparent, editing trigger count fails without popup, and logs may show `PUBLISH_FAIL_MAX_RETRY_TIMES_EXCEEDED`.
  - Primary evidence: before/after schema rows; event-aligned gateway mapping generation; central allCan import; exact runtime MQTT request/response. Corrected target tables or row-count equality alone are insufficient.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `can-bus`, `vision-media`; add `network-infra` only with broker/connectivity evidence.
  - Knowledge: `knowledge/full-box-trigger-num-can-gateway-mapping.md`.

## Robot Motion Parameter Timing

- `omnisort.minisort_test.full_box_exception_unload_delayed_move_slow_run`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: after a Mini Plus full-box check-complete/recover path starts an exception-mouth move, command fields look plausible but effective robot position/speed and completion duration show sustained low motion immediately after a prior terminate/new-move transition.
  - Primary evidence: stable robot/move identity and clock mapping; position-distance/duration calculation; central command/seq/ACK; prior terminate and new state entry; parameter callback enqueue/execution; PDO/SDO object/write/readback; movement-start consumption; effective velocity; safety/localization/current/torque state; exact code/build and cause-directed post-fix regression. In `minisort-test-pt-0052`, screenshots confirm approximately 0.056 units/s over 45.715 seconds, not the source-proposed ordering root cause.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`; add `robot-motion` when calibrated trajectory/localization/safety telemetry exists.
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
- For cross-site shuttle no-action after force throw, inspect `dispatchShuttleInfo` cleanup and `tryToLetOtherSiteShuttleLeave`, then distinguish an absent recovery callback from a false/unknown yield predicate and from a missing command execution before scanner, grid, or robot-drive branches.
- For same-SKU split-line popup-close reports with `ORDER_NOT_FOUND_IN_ORDER_GROUP`, separate HTTP acceptance from business-state commit, replay every group/site/barcode/serial/second-match/status predicate, and follow acknowledged nofind fallback to terminal mission, dispatch, physical, and cleanup state before naming ownership/cache or lift causes.
- For same-SKU split-line inherited quantity mismatch after fault/recovery, preserve duplicate `add-barcode` timestamps, `siteUuid`, `productBarcode`, split-cache queue task ID, mother/child UI quantities, and backend idempotency decision before diagnosing allocation formulas.
- For same-SKU split-line child task data becoming `0` after mother-side completion, inspect whether a lift-module parcel is counted once as feeder-side quantity and again as robot/shuttle in-transit quantity.
- For same-SKU split-line faults where the mother task was explicitly closed, require a fresh scan and role assignment before reopening a popup; do not reuse active last-delivery abnormal popup-reopen logic.
- For same-SKU multi-piece scan success without second-station popup, preserve `siteUuid`, `productBarcode`, `productUuid`, SKU, popup state, and `productPackageDataCache` before diagnosing scanner or dispatch.
- For command-normal/effective-motion-slow transitions, calculate position delta over duration and trace the prior terminate through new command/ACK, parameter update/write/readback, movement-start consumption and completion.
- Treat equal PDO/SDO profile values as equality of the captured numbers only; do not use them to exclude ordering, overwrite, object mapping, conversion, write acceptance or later writers.
- Treat source whiteboards and red screenshot labels as engineering hypotheses/annotations, not runtime chronology or root-cause proof.
- Do not compare command speed and `MOVE_EVENT` speed until units and scaling are documented, and do not quantify speed from panning video without identity, clock, fixed reference and scale.
- For same-SKU multi-piece child-side abnormal-mouth display errors, preserve `productUuid`, current `siteUuid`, computed `targetSiteUuid`, `packageFatherSiteUuid`, `lockProductUuid`, and abnormal cache state before diagnosing physical delivery or scanner failure.
- For locked-sowing allocation or one-side close, exclude robot/lift in-transit
  parcels from the new allocatable pool without deleting them from stable
  ownership or active-work progress. Preserve one parcel ledger, define the
  displayed numerator/denominator, validate the per-station vector and
  aggregate, and correlate close, completion, reopen, cache, API, and UI
  versions before accepting the result.
- For locked-sowing scan blocked by abnormal-mouth task warnings, match trash-bin mission counts to the current `productBarcode`; another barcode's abnormal-mouth goods must not block the current barcode.
- For locked-sowing one-side close, distinguish mode from lock assignment, prove all participating pool clears precede feedback, prove the saved pool is an immutable pre-clear snapshot, and validate `break` against the eligible-peer cardinality before accepting reassignment.
- For locked-sowing start/allocation quantity, subtract abnormal-mouth unhandled quantity before calculating deliverable station counts; inflated counts such as expected `0/5` but actual `0/6` can cause downstream scan failure.
- For locked-sowing dual exception recovery, verify per-station pre-allocation rollback and station ownership before accepting total quantity equality.
- For locked-sowing full-grid abnormal-mouth handling, do not force-refresh quantity while a parcel is between feeder first belt and lift module.
- For feeder force-unload after reset, distinguish stale, duplicate, and live external errors using source identity, event generation, boot epochs, acknowledgements, and active/cleared state. Popup disappearance and `CONVEYOR_RECONNECTED` do not prove replay or recovery; verify the matching current error record and force-unload end condition.
- For WINS/WRS product-master or barcode/UPC failures after interface changes, separate the two contracts, reconstruct configuration precedence, read back effective runtime values, and capture one complete transaction per interface; a file screenshot, manual arrow, or product-only source success claim is not closure.
- For WRS scan/feed timeout in multi-piece delivery, compare the counter delta with the timestamped expired/cancelled ticket cohort, not total `在途中数量`; `24/8 -> 25/7` proves one transfer but does not prove the remaining seven were eligible, and arithmetic conservation alone proves neither correctness nor defect.
- For WRS return-box batch exception counter anomalies, require total conservation, non-negative components, detail-to-box convergence, and live-ticket ownership independently; SQL placeholders and `200 OK` prove execution paths, not correct state.
- For full-box trigger-count configuration, verify source schema, CAN-gateway `FullBoxTriggersNumber` generation, central allCan import, and runtime MQTT request/response; `/FullWatcherForBox/...`, corrected XLSX, historical mappings, or table-count equality alone are not enough.
- For full-box recovery followed by abnormal robot speed to the exception mouth, compare central-control command values with robot move lifecycle timing before blaming full-box sensor mapping or locked-sowing count logic.
