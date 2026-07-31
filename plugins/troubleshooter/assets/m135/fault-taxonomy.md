# M135 Fault Taxonomy

## Robot Indicator And Firmware

- `omnisort.m135.allcan_led_firmware_version_mismatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: robot `ALLCAN-LED` remains in an initialization-like sequence or does not follow running, fault, standby, or idle states, and the intended firmware cannot be programmed through Wormhole.
  - Primary evidence: timestamped state-to-color behavior; exact project version matrix; original flash output separating `Write File complete` and fill/configure success from a later `flash-image` `20106 (0x4e8a) kStatus_FlexSPINOR_CommandFailure`; J-Link program/verify/readback and post-update retest.
  - Primary specialists: `embedded-software` and `vision-media`; add `can-bus` only when direct state/LED command frames exist or embedded command generation is known correct.
  - Knowledge: `knowledge/allcan-led-firmware-version-mismatch.md`.

## IO Definition And Site Configuration

- `omnisort.m135.rcs_config_upload_invalid_json_db_corruption`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: an invalid M135 library-body/RCS config returns an error, yet restart makes RCS inaccessible or a later valid import leaves the overview/grid inconsistent.
  - Primary evidence: original upload bytes and strict parse result; staging/active/backup file hashes; `UPLOAD_CONFIG_ERROR`; `GridModel.init`; code-order and rollback evidence; running build identity; versioned `sort_sys/grid` state; and post-restart readback. Application text such as `local rcs_config is empty`, DB deletion recovery, a code screenshot, or a fix commit is not alone proof of a zero-byte file, DB root cause, deployed code, or closure.
  - Primary specialists: `scheduler-traffic` for transactional RCS import and derived grid state, `release-deployment` for installed-versus-running version and fix activation, and `vision-media` for screenshots; use `embedded-software` only if device-side propagation is observed.
  - Knowledge: `knowledge/rcs-config-upload-invalid-json-db-corruption.md`.

- `omnisort.m135.io_definition_table_stale_emergency_pause_signals`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: a copied project IO table contains emergency-stop, pause, or other points that the approved design or physical M135 site is reported not to have.
  - Primary evidence: original workbook provenance and source/target diff; approved design and physical point inventory; screenshot evidence limited to displayed node/CAN-ID/channel/function/remark rows; import checksum and controller-effective mapping/readback; live IO/alarm behavior. A source claim may identify abnormal-slot DI rows as stale, but it does not make adjacent feeder inputs or other CAN-ID outputs stale without independent reconciliation.
  - Primary specialists: `embedded-software` for IO import/validation, `can-bus` for NXP9352/CAN-ID/DI mapping, plus `vision-media` when reading table screenshots or physical point images.
  - Knowledge: `knowledge/io-definition-table-stale-emergency-pause-signals.md`.

- `omnisort.m135.estop_button_harness_pinout_reversed`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: RCS emergency-stop indication is reported inverted: press produces no alarm while release/reset produces continuous reporting. This does not establish whether the physical safety function also failed.
  - Primary evidence: independently correlate physical safe stop/restart inhibition, both safety-controller channels and fault diagnostics, and any auxiliary DI/RCS indication; reconcile approved contact/connector/harness drawings with as-built cavities, terminals, continuity and rework. The source claims connector abnormality, drawing error and re-crimp, but provides none of this proof.
  - Primary specialist: `hardware` for safety-loop/contact/connector/harness and design/build containment. Conditional specialists: `embedded-software` for safety-controller and auxiliary DI/RCS state correlation, `can-bus` only for mapped NXP9352/CAN evidence, and `vision-media` for original drawings and physical connector evidence.
  - Knowledge: `knowledge/estop-button-harness-pinout-reversed.md`.

## Evidence Status

- Treat `ALLCAN-LED` as a robot/device branch, not workstation WLED/HLED, unless the source explicitly names a workstation light strip.
- Treat generated image descriptions as claims when original table columns or command values conflict; original pixels or raw exports are authoritative.
- Treat firmware mismatch as supported, not confirmed, until the exact controller column, expected version matrix, package checksum, before/after readback, and post-flash retest are available.
- Treat host transfer, `Write File complete`, `fill-memory`, and `configure-memory` success as distinct from target `flash-image` success.
- Treat `0x4e8a kStatus_FlexSPINOR_CommandFailure` as a flash-command failure boundary, not proof of NOR hardware damage.
- Treat J-Link use as an action until connect/program/verify, reboot, readback, and repeated LED state-transition proof exist.
- Treat CAN involvement as unproven until CAN/status-frame evidence is collected.
- Treat copied IO definition tables as suspect until approved design, physical inventory, raw workbook, controller-effective mapping, and runtime behavior are reconciled; a blank-template rebuild is a prevention step, not proof of correctness or deployment.
- Treat emergency-stop pressed/released RCS inversion as a safety-critical divergence, not proof of pinout reversal. Verify physical stop/restart inhibition, both safety channels/fault detection, and auxiliary indication separately; never bypass the circuit or change RCS polarity to mask unverified wiring.
- Treat config upload errors as unsafe until active `rcs_config.json` and derived grid DB state are inspected; an API error does not prove no state mutation happened.
- Treat deleting `sort_sys/grid` as recovery evidence for derived-state corruption, not as proof that the uploaded config was valid.
