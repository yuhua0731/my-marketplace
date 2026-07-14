# M135 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Robot ALLCAN-LED State Mismatch And Firmware Flash Failure

Knowledge file: `docs/m135/knowledge/allcan-led-firmware-version-mismatch.md`

### First Checks

1. State-to-color evidence
   - Align expected robot state, expected color, generated LED command or frame, and observed color on one timeline.
   - Video color alone proves only visible behavior; it does not prove the commanded state or mapping.
2. Firmware identity and compatibility
   - Compare robot ID, target board/controller, commit and tag against the approved project matrix.
   - Preserve raw table/export data when screenshot headers or generated descriptions disagree.
3. Flashing pipeline
   - Separate file transfer and RAM staging from target flash programming.
   - A successful write-file, fill-memory or configure-memory response does not override a later `flash-image` failure.
4. FlexSPI NOR command failure
   - Preserve package hash, board, target region/offsets, flash layout, bootloader/HAB state and every command status.
   - Test package/layout/configuration, bootloader compatibility, target flash access and hardware as separate branches.
5. State propagation
   - Inspect embedded command generation first.
   - Add CAN/status-frame analysis only when direct transport evidence exists or command generation is known good.
6. Fallback programmer closure
   - Record J-Link image, target, offsets, connect/program/verify status, reboot and version readback.
   - Retest repeated running/fault/standby/idle transitions before declaring the LED issue fixed.

### Evidence

- Robot ID, board/controller and approved firmware matrix.
- Package name, hash, offsets, bootloader/HAB state and flash layout.
- Raw Wormhole and J-Link connect/program/verify logs.
- Before/after version readback and reboot result.
- Timestamped robot state, expected color, generated LED command/frame and observed color.
- Robot/NXP/STM logs and CAN/status frames only where the state boundary requires them.
- Repeated post-update transition test across running, fault, standby and idle.

### Exclusions

- Do not route by stale workstation or CAN metadata when source media shows a robot-body indicator.
- Do not infer exact firmware columns from generated alt text when the original table geometry conflicts.
- Do not treat host transfer or memory-configuration success as target flashing success.
- Do not infer a flash-chip hardware failure from one FlexSPI command status.
- Do not infer a color-state mismatch from unsynchronized video.
- Do not declare J-Link repair or CAN root cause without direct verification evidence.

### Examples

Case `m135-pt-0170` provides these bounded facts:

- A 91.034-second robot video shows initialization-like multicolor cycling for roughly 0-17 seconds followed by repeated orange-red on/off pulses, without synchronized robot-state evidence.
- A version table highlights `J51A76MN` with visible differing values, but original column geometry conflicts with the generated description and the approved baseline is absent.
- Wormhole output transfers `88876 (0x15b2c)` bytes, reports `0x88888888 Write File complete`, succeeds at fill/configure stages, then fails at `flash-image` with `20106 (0x4e8a) kStatus_FlexSPINOR_CommandFailure`.
- The source claims wrong firmware and says J-Link was used, but provides no J-Link log, before/after version readback or post-flash LED retest.

The reusable conclusion is a staged-versus-target flashing rule and a synchronized state-to-color verification workflow. The exact firmware mismatch, FlexSPI cause and repair remain unconfirmed.

- `m135-pt-0170`: exact NXP/STM column assignment, approved baseline, package and target details, cause of `0x4e8a`, J-Link result, version readback and post-flash LED transition behavior remain unresolved.

## Emergency-stop Button Harness Pinout Reversed

Knowledge file: `docs/m135/knowledge/estop-button-harness-pinout-reversed.md`

### First Checks

1. Treat signal inversion as physical contact/pinout evidence first.
   - Pressed -> no alarm and released -> continuous alarm is a classic NO/NC or pin assignment inversion pattern.
   - Check button contact, connector pinout, terminal crimp position, and wire color before changing software logic.
2. Inspect harness connector and drawing.
   - Source says the feeder emergency-stop button harness mating connector side was abnormal.
   - Source says checking the harness drawing found a drawing error.
   - Old drawing copy-modification is a high-risk path for stale or swapped pin definitions.
3. Verify at every layer.
   - Button contact continuity.
   - Harness connector pin state.
   - Controller/NXP9352 DI readback.
   - RCS emergency-stop alarm state.
4. Escalate to IO table/RCS only after physical wiring is proven correct.
   - If pinout and contact state are correct but RCS remains inverted, inspect DI polarity, IO definition, and software mapping.

### Evidence

- Harness drawing and connector pinout before/after correction.
- Photos of emergency-stop button terminals, mating connector, and re-crimped terminal positions.
- Continuity or voltage readings for pressed and released states at the button, connector, and controller DI.
- RCS/NXP9352 DI readback or alarm screenshots showing pressed -> alarm and released -> normal after repair.
- Old drawing source and diff proving which copied pin definition was wrong.

### Exclusions

- Do not diagnose RCS emergency-stop software logic until button contact and harness pinout are measured.
- Do not merge with stale IO-table cases unless the evidence is nonexistent point definition or copied IO table residue.
- Do not treat this as a failed emergency-stop button until NO/NC contact usage and connector pin positions are checked.
- Do not close the case without live pressed/released retest at both controller DI and RCS alarm layers.

### Examples

- `m135-pt-0169`: pressing the emergency-stop button produced no RCS emergency-stop alarm, while releasing/resetting the button caused continuous emergency-stop reporting. Source analysis found an abnormal feeder emergency-stop button harness mating connector, then a harness drawing error, and corrected it by re-crimping the terminal connector.

- `m135-pt-0169`: missing harness drawings, connector photos, pin numbers, continuity measurements, DI readback, RCS screenshots, and post-recrimp retest logs.

## IO Definition Table Retains Stale Emergency/Pause Signals

Knowledge file: `docs/m135/knowledge/io-definition-table-stale-emergency-pause-signals.md`

### First Checks

- Confirmed branch: logical IO definition mismatch before hardware fault.
  - Case `m135-pt-0168` source says the physical site has no matching abnormal-point emergency-stop/pause buttons.
  - The reviewed screenshot of `M135_IO地址变量表_V01.xlsx` still maps DI01-DI04 under `ALL_CAN-4`, `1#9352 BUS-2`, CAN-ID `1` to `暂停（黄）NO反馈` and `急停（红）NO反馈` for abnormal slot and feeder entries.
- Confirmed branch: copied project table residue.
  - Source analysis says the M135 IO definition table was created from another project's IO definition table copy.
  - The stale abnormal-slot emergency-stop/pause signals were missed during editing.
- Likely branch: stale IO definitions create nonexistent safety/pause points in the system model.
  - The system may display or expect IO points that cannot exist physically.
  - Troubleshooting can be misdirected toward wiring or NXP9352 hardware if the definition table is not checked first.
- Blocked branch: runtime effect.
  - No original `.xlsx`, upload log, controller import log, DI readback, or post-upload retest is available, so the case cannot prove whether this caused runtime alarms, UI-only mismatch, or upload validation failure.

### Evidence

- Original IO definition `.xlsx` and diff against the standard blank template.
- Physical IO point inventory or现场点位复核表 for M135.
- NXP9352 upload/import logs and controller DI mapping after upload.
- Before/after IO table and post-upload retest confirming nonexistent emergency/pause points are removed.

### Exclusions

- Do not start with wiring repair or NXP9352 hardware replacement until the IO definition table is compared with the physical point inventory.
- Do not trust project-copied IO tables without searching for stale site-specific rows, CAN-ID/channel residues, and device remarks.
- Do not treat a screenshot-only table as full version proof; request the original `.xlsx` and upload logs for release-quality closure.
- Exclude physical button absence only with现场点位复核; exclude logical table residue only after a clean blank-template rebuild and controller import verification.

### Examples

- `m135-pt-0168`: M135 IO table contains abnormal-slot pause/emergency-stop definitions, while the source says the library body has no corresponding physical abnormal-point buttons. Source analysis attributes the problem to copying another project's IO definition table and missing stale emergency/pause rows.

- `m135-pt-0168`: original `.xlsx`, NXP9352 upload log, controller DI mapping readback, and post-upload retest are missing, so runtime impact remains unproven.

## RCS Config Upload Invalid JSON And DB Corruption

Knowledge file: `docs/m135/knowledge/rcs-config-upload-invalid-json-db-corruption.md`

### First Checks

1. Confirm the uploaded file.
   - Parse the uploaded JSON with a strict parser before relying on UI validation.
   - Search for trailing commas, missing `positionMap`, missing `sites`, invalid array/object shape, and schema mismatches.
2. Confirm whether upload mutated active state before full validation.
   - Inspect code order around upload: parse/schema validation, backup, active-file write, DB cleanup, and DB rebuild.
   - If the active file is copied before `JSON.parse` or schema validation, an invalid file can corrupt runtime state even when the API returns an error.
3. Confirm runtime corruption.
   - Check whether `rcs_config.json` is empty or invalid after the failed upload.
   - Check startup logs for `local rcs_config is empty`, `GridModel.init`, and `Cannot read properties of undefined (reading 'version')`.
4. Confirm derived DB state.
   - If a valid config restores access but the overview is wrong, inspect derived grid/layout tables before assuming frontend rendering fault.
   - Deleting `sort_sys/grid` can be recovery evidence, but it is not the validation strategy.
5. Fix import as a transaction.
   - Parse and schema-validate uploaded content before replacing active config.
   - Keep old config until the new config is valid.
   - Roll back active file and DB changes on any failure.
   - Rebuild derived DB state only after a valid config object is committed.

### Evidence

- Uploaded config file and strict JSON parse result.
- Active `rcs_config.json` before upload, after failed upload, and after correct upload.
- Backend logs around `POST /api/system/upload-config`, restart, and RCS init.
- Code path for upload, including order of backup, copy/write, parse, schema validation, cleanup, and DB rebuild.
- DB dump or query for `sort_sys/grid` or equivalent derived grid/layout collections before and after recovery.
- Fix commit/diff and regression test proving invalid input does not mutate active config or DB state.

### Exclusions

- Do not blame frontend overview rendering until active config and derived grid DB state are proven valid.
- Do not treat upload API error as proof that no state changed; inspect active config and DB.
- Do not delete DB records before preserving the corrupted config and DB evidence needed for root-cause analysis.
- Do not accept lenient JSON behavior if production uses strict `JSON.parse`.
- Do not close as "operator uploaded wrong file" without proving upload failure is atomic and rollbacks active state.

### Examples

- `m135-pt-0164`: two local config JSON attachments fail strict JSON parsing because of trailing commas. Source says the UI reported upload error, but the wrong file was written to the central controller and `rcs_config.json` became empty. Startup screenshot shows `GridModel.init` failing with `Cannot read properties of undefined (reading 'version')`. Upload screenshot shows `UPLOAD_CONFIG_ERROR` and `Unexpected token '}' ... is not valid JSON`. Code screenshot shows backup/copy before `JSON.parse`, exposing a state-mutation-before-validation failure. Deleting `sort_sys/grid` restored the UI, and source says commit `6271140` fixed the bug.

- `m135-pt-0164`: the exact fix diff for `6271140`, full backend logs, active/backup file contents after failure, and before/after `sort_sys/grid` dumps are not local. The durable conclusion is the transactional config-import fault pattern, not a fully audited code-level patch.
