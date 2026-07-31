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

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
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

1. Separate safety action from diagnostic indication.
   - Verify hazardous-energy removal/STO or contactor action and restart inhibition independently from the RCS alarm.
   - Correct stopping does not prove channel diagnostics or RCS mapping; a missing RCS alarm does not prove the safety stop failed.
2. Test contact selection.
   - Verify exact button/contact-block model and approved contact semantics before assigning NO/NC expectations.
   - Wrong contact pair or orientation can invert the state, but the reported pattern alone does not prove it.
3. Test connector cavity and terminal mapping.
   - Preserve keyed orientation, manufacturer cavity marks, mating-face versus wire-side view, terminal insertion, retention, endpoints, and pin definitions.
   - Connector fit, wire color, or copied label is not identity proof.
4. Test both safety channels.
   - Check channel 1/2 for swap, cross-connect, common short, wrong safety input, wire break, and discrepancy detection.
   - A machine may stop while losing required short, break, or channel-discrepancy diagnostics.
5. Test harness integrity.
   - Isolate poor crimp, open/intermittent conductor, insulation fault, short, and connector retention under safe controlled conditions.
6. Test the safety controller and reset chain.
   - Verify input mode, discrepancy timing, reset, EDM, STO/contactor, restart interlock, and power-cycle behavior.
7. Test auxiliary DI/RCS mapping.
   - Trace any auxiliary contact or standard DI through controller/NXP9352/CAN mapping, polarity, and RCS interpretation only after the physical safety chain is measured.
8. Test the device.
   - Retain welded/damaged contact, incompatible block, or mechanical latch/reset failure until isolated.
9. Test design/change control.
   - Diff copied source/target drawings and reconcile approved design, harness/BOM, physical build, work instruction, fixture, WIP, inventory, and field units.

### Evidence

- Approved safety specification/risk assessment, schematic, harness drawing, connector pinout, old/new diff, BOM, and work instruction.
- Original button/contact-block, connector, terminal, crimp, cavity, orientation, and as-built photos.
- Per-channel continuity/insulation/voltage matrix from button through each connector to safety input and any auxiliary diagnostic branch.
- Safety relay/PLC channel, discrepancy, reset, EDM, STO/contactor, restart-inhibit, and fault-detection records.
- Controller DI, NXP9352/CAN mapping, and synchronized RCS alarm evidence where that auxiliary path exists.
- Exact rework record and repeated post-change tests for press, latch, reset, restart, wire break, short/cross-short, channel discrepancy, power cycle, and correct RCS indication.
- Affected drawing revision, harness lot, unit serials, WIP/inventory, and field containment evidence.

### Exclusions

- Do not call connector pinout reversal confirmed from the RCS symptom or source narrative.
- Do not equate no RCS alarm with failed safe stop, or successful stopping with correct channel diagnostics/RCS indication.
- Do not assume generic normally-closed semantics without the approved design and exact contact block.
- Do not merge with copied IO-table residue unless approved/physical point inventory and controller-effective mapping support that branch.
- Do not replace the button before contact, connector, harness, and safety-input isolation.
- Do not call re-crimp, drawing correction, or prevention text a deployed and safety-validated fix.

### Examples

- `m135-pt-0169`: confirmed only as a revision-130 source record reporting pressed/no-RCS-alarm and released/continuous-RCS-emergency-stop behavior. The same body claims connector abnormality, drawing error, and terminal re-crimp; this heading does not confirm those claims or the actual safety response.

- `m135-pt-0169`: actual safe-stop behavior, channel states, exact pin/contact defect, drawing/as-built diff, rework implementation, affected scope, and post-rework safety validation remain unknown.

## Copied IO Definition Retains Nonexistent Site Points

Knowledge file: `docs/m135/knowledge/io-definition-table-stale-emergency-pause-signals.md`

### First Checks

1. **Artifact identity and revision**
   - Establish project, approved baseline, workbook hash/revision, author/reviewer,
     target controller/node, bus, CAN-ID, import generation, and deployed version.
2. **Approved physical design**
   - Determine required safety inputs, pause inputs, sensors, indicators, spares,
     and future-reserved points from approved drawings, BOM, safety design, and IO list.
3. **Actual physical site**
   - Inventory buttons, contacts, harnesses, cabinet labels, controller channels,
     and wiring. Classify each point as installed, absent, spare, reserved, or mislabeled.
4. **Workbook provenance and row diff**
   - Compare the target workbook with both the approved blank template and the
     source-project table. Mark inherited, modified, missing, duplicated, and
     target-specific rows.
5. **Logical mapping**
   - Validate location, node, bus, CAN-ID, channel, input/output direction,
     function, NO/NC/feedback semantics, monitoring area, remark, and termination.
6. **Import and effective-state boundary**
   - Prove parse/schema validation precedes activation. Record upload target,
     result, checksum, effective version, controller readback, and rollback point.
7. **Runtime effect**
   - Correlate effective mapping with live IO, alarms, UI objects, safety behavior,
     restart persistence, and event logs. A stale draft row may never have been deployed.
8. **Physical-defect neighbor**
   - If an approved point exists but pressed/released behavior is wrong, inspect
     contact mode, connector pinout, terminal crimp, wiring, and controller input.

### Evidence

- Original workbook, full sheet/row inventory, file hash, formulas/validation,
  revision history, author/reviewer, and approved baseline.
- Approved project drawing, BOM, safety design, IO point list, cabinet labels,
  and signed physical point survey.
- Source-project workbook, standard blank template, and deterministic row diff.
- NXP9352/controller import request, parser/schema result, response, target,
  checksum, effective version, and mapping readback.
- Live input/output states and alarm/UI behavior for suspect rows and valid controls.
- Corrected workbook, reviewed diff, deployment record, restart test, recurrence
  window, and rollback result.

### Exclusions

- Do not call every neighboring IO row stale when only one point group is named.
- Do not mark another CAN-ID or indicator-output table erroneous because it is
  adjacent to suspect inputs.
- Do not infer physical absence from a spreadsheet screenshot.
- Do not infer copy provenance from a screenshot without source-table history or diff.
- `需重新制作并上传` is not proof that rebuild, upload, readback, or correction occurred.
- Do not replace a controller, repair wiring, or change software polarity before
  logical and physical mappings are reconciled.
- Do not remove safety points without approved design and fail-safe semantics.
- Pressed/released inversion belongs to contact/pinout/wiring diagnosis unless
  nonexistent logical definitions or copied-table residue are also proven.
- RCS JSON upload and derived-grid corruption require active JSON/DB mutation evidence.
- LED firmware/programming mismatch requires state, version, and flash evidence.

### Examples

- A screenshot-level example can directly show one node's CAN-ID and visible
  DI rows for abnormal-point pause/emergency signals beside feeder inputs, plus
  a second node's indicator outputs. This confirms displayed definitions only;
  it does not prove which rows are stale or deployed.

- When the source says abnormal-point rows came from another project but only a
  screenshot exists, keep physical absence, provenance, deployment, runtime
  impact, correction, and closure unconfirmed until the required artifacts exist.

## RCS Config Import Non-Atomic Failure And Derived Grid Inconsistency

Knowledge file: `docs/m135/knowledge/rcs-config-upload-invalid-json-db-corruption.md`

### First Checks

1. Freeze the chronology and version identity.
   - Record installed package/commit, running process start time and version, upload request IDs, restart, correct import, DB recovery, and UI recovery.
   - An update without restart creates a separate version-activation branch; a code screenshot or later commit is not running-version proof.
2. Validate the immutable upload input.
   - Strict-parse the staging file, then validate schema and semantic invariants such as `positionMap`, `sites`, references, IDs, and ranges.
   - In `m135-pt-0164`, the original JSON has trailing commas before the closing `walls` and `sites` arrays and fails strict parsing at line 62 column 5.
3. Separate every state layer.
   - Capture staging bytes, active-file bytes/hash, backup, parsed object, in-memory/local config, derived DB version, and UI projection independently.
   - `local rcs_config is empty` is an application result; it does not prove a zero-byte file.
4. Inspect mutation order and rollback.
   - Validation must finish before active-path replacement or derived-state cleanup.
   - The supplied 0164 code window backs up and copies to the active path before `JSON.parse`; caller-side shape checks occur later. This is a non-atomic pattern, but the screenshot does not identify the deployed build.
5. Reconcile derived grid state.
   - If valid config restores access but the overview is wrong, compare config version/provenance with `sort_sys/grid` and UI/API readback.
   - Recovery after deleting grid records suggests regeneration involvement, not that the DB was the initiating root cause.
6. Test retries, concurrency, and crash boundaries.
   - Serialize or version-gate imports, make retries idempotent, and ensure a failure cannot publish a mixed file/DB/in-memory version.

### Evidence

- Exact uploaded file, strict parse result, schema/semantic validator output, request ID, and upload response.
- Staging, active, and backup config paths, byte lengths, SHA-256 values, timestamps, permissions, and contents before/after each transition.
- Running process start time, package/build identity, branch/commit, API version, and source line corresponding to the deployed handler.
- Full logs spanning update, upload, parse, file/DB mutation, exception, rollback, restart, correct upload, grid recovery, and UI readback.
- `sort_sys/grid` or equivalent derived-record queries/dumps with config version/provenance before and after import/recovery.
- Fix commit diff, deployed artifact identity, post-restart readback, and failure-matrix regression results.

### Exclusions

- Do not equate `local rcs_config is empty` with a zero-byte `rcs_config.json`.
- Do not claim the displayed code was running without package/process/commit identity.
- Do not call `sort_sys/grid` the root cause merely because deleting it preceded recovery.
- Do not treat DB deletion, a successful page load, or an API error as proof of atomicity or closure.
- Do not count byte-identical uploaded JSON attachments as independent corroboration.
- Do not close as operator error; invalid input must not mutate active state.
- Do not blame frontend rendering until active config, in-memory config, derived DB, and API projection are version-coherent.
- Do not treat commit `6271140` as verified fix without diff, deployment/readback, and regression proof.

### Examples

- `m135-pt-0164`: the two source-visible JSON attachments are byte-identical and strict-invalid because of two trailing commas. A startup screenshot shows `GridModel.init` reading undefined `version`; a later UI screenshot shows a reachable but wrong overview. A code screenshot contains backup and active copy before strict parse, while shape checks occur after the call. A next-day screenshot shows two `UPLOAD_CONFIG_ERROR` parse failures followed by application-level empty-config warnings. These observations support the transactional-import diagnosis and its evidence-preservation checks.

- `m135-pt-0164`: the source says the active file became empty, deleting `sort_sys/grid` restored the UI, and commit `6271140` fixed the defect. Active/backup bytes, DB before/after state, full logs, deployed code identity, commit diff, rollback, and regression are absent. Keep exact file-emptying, DB causality, and fix closure unconfirmed.
- The June 15 startup/UI captures and June 16 upload/restart capture lack a complete shared chronology; treat June 16 as a possible reproduction until linked by source evidence.
