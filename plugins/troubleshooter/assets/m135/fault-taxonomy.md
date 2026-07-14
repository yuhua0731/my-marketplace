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
  - Typical symptom: uploading an invalid M135 library-body/RCS config returns an error but still corrupts `rcs_config.json` or derived grid DB state; restart makes RCS inaccessible or overview map wrong.
  - Primary evidence: invalid JSON parse failure such as trailing comma, `UPLOAD_CONFIG_ERROR`, `Unexpected token`, `local rcs_config is empty`, `GridModel.init` reading `version`, upload code writing active config before `JSON.parse`, and recovery by deleting `sort_sys/grid`.
  - Primary specialists: `scheduler-traffic` for RCS config/import and grid DB state, `vision-media` for screenshots, `embedded-software` only after server/config import is separated from device runtime.
  - Knowledge: `knowledge/rcs-config-upload-invalid-json-db-corruption.md`.

- `omnisort.m135.io_definition_table_stale_emergency_pause_signals`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: IO table contains emergency-stop or pause points that do not exist on the physical M135 library body.
  - Primary evidence: source says the M135 IO definition table was copied from another project and stale abnormal-slot emergency-stop/pause signals were not deleted; screenshot of `M135_IO地址变量表_V01.xlsx` shows `ALL_CAN-4`, `1#9352 BUS-2`, CAN-ID `1`, and DI01-DI04 mapped to abnormal-slot/feeder pause and emergency-stop signals.
  - Primary specialists: `embedded-software` for IO import/validation, `can-bus` for NXP9352/CAN-ID/DI mapping, plus `vision-media` when reading table screenshots or physical point images.
  - Knowledge: `knowledge/io-definition-table-stale-emergency-pause-signals.md`.

- `omnisort.m135.estop_button_harness_pinout_reversed`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: emergency-stop signal logic is inverted: pressing the button does not alarm, but releasing/resetting it causes continuous emergency-stop reporting.
  - Primary evidence: source says emergency-stop loop check found abnormal feeder emergency-stop button harness mating connector; harness drawing review found a drawing error; terminal connector was re-crimped.
  - Primary specialists: `embedded-software` for DI/RCS alarm state, `can-bus` if NXP9352/IO mapping evidence exists, plus `vision-media` for harness drawings or connector photos.
  - Knowledge: `knowledge/estop-button-harness-pinout-reversed.md`.

## Evidence Status

- Treat `ALLCAN-LED` as a robot/device branch, not workstation WLED/HLED, unless the source explicitly names a workstation light strip.
- Treat generated image descriptions as claims when original table columns or command values conflict; original pixels or raw exports are authoritative.
- Treat firmware mismatch as supported, not confirmed, until the exact controller column, expected version matrix, package checksum, before/after readback, and post-flash retest are available.
- Treat host transfer, `Write File complete`, `fill-memory`, and `configure-memory` success as distinct from target `flash-image` success.
- Treat `0x4e8a kStatus_FlexSPINOR_CommandFailure` as a flash-command failure boundary, not proof of NOR hardware damage.
- Treat J-Link use as an action until connect/program/verify, reboot, readback, and repeated LED state-transition proof exist.
- Treat CAN involvement as unproven until CAN/status-frame evidence is collected.
- Treat copied IO definition tables as suspect until the table is reconciled against the physical point inventory and a blank-template rebuild/import is verified.
- Treat emergency-stop pressed/released inversion as NO/NC, connector pinout, or terminal crimp evidence first; do not change RCS logic before verifying the button contact and harness drawing.
- Treat config upload errors as unsafe until active `rcs_config.json` and derived grid DB state are inspected; an API error does not prove no state mutation happened.
- Treat deleting `sort_sys/grid` as recovery evidence for derived-state corruption, not as proof that the uploaded config was valid.
