# Copied IO Definition Retains Nonexistent Site Points

## Symptoms

- A project IO definition contains emergency-stop, pause, sensor, or indicator
  points that the approved design or physical site is reported not to have.
- The table was created by copying another project or editing an existing site file.
- A screenshot may show plausible node, CAN-ID, channel, function, and remark
  values even though some rows belong to the source project.
- The proposed action is to rebuild and import an NXP9352/IO table from a blank template.

This is a configuration-provenance and physical-to-logical reconciliation
problem first. It is not automatically a wiring, CAN transport, controller,
or emergency-button failure.

## Fault Tree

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

## Diagnostic Rules

- Reconcile five layers: approved design, physical site, raw workbook,
  controller-effective mapping/readback, and runtime/UI behavior. No layer
  alone proves the others.
- Key every row by project/revision/location/node/bus/CAN-ID/channel/direction/
  function/polarity/remark before comparing source and target baselines.
- Treat a screenshot as evidence only for the visible displayed rows. It does
  not prove complete workbook content, provenance, formulas, deployed mapping,
  or live state.
- Treat a source statement that a table was copied and not cleaned as a claim
  until the source/target workbooks and row-level diff support it.
- Delete or change only the proven stale subset. Do not generalize one named
  stale emergency/pause pair to adjacent feeder inputs, other CAN IDs, indicators,
  spare channels, or future-reserved safety points.
- A blank template reduces cross-project residue only when paired with an
  approved point inventory, project-specific completeness checks, schema
  validation, deterministic diff, and peer review.
- Validate and back up before activation; after import, verify checksum,
  target identity, effective version, and controller readback.
- Never delete a safety-related row solely from a text claim or visual absence.
  Confirm approved fail-safe design, physical inventory, and NO/NC semantics.
- Separate copied-table residue from physical signal inversion, malformed RCS
  JSON/config upload, firmware mismatch, CAN transport failure, and hardware faults.
- Close only with corrected artifact identity, before/after diff, successful
  import/readback, affected-point tests, valid-point negative controls, restart
  persistence, and rollback proof.

## Evidence Needed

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

## Logs And Files To Inspect

- Raw IO-definition workbook and standard blank/project templates.
- Electrical and safety drawings, BOM, point list, commissioning checklist,
  cabinet/node labels, and field survey.
- Import service logs, validation output, upload response, artifact checksum,
  effective-version record, and controller mapping/readback.
- Live DI/DO telemetry, event/alarm logs, UI mapping, and restart logs.
- Search terms: `IO表错误`, `IO定义表`, `IO地址变量表`, `跨项目IO表残留`,
  `NXP9352`, `CAN-ID`, `DI01`, `DI02`, `异常格口暂停`, `异常格口急停`,
  `复制现有副本`, `空白模板`, `point inventory`, `effective mapping`,
  `controller readback`, `NO/NC`, `schema validation`, `rollback`.

## Likely Causes

- A previous project's site-specific rows survived copy/edit cleanup.
- The target project lacked an approved machine-readable point inventory or
  deterministic source-to-target diff.
- Reviews checked spreadsheet shape but not the physical-to-logical point tuple.
- Import accepted a plausible table without project-specific completeness and
  forbidden-point validation.
- A correct logical row was mislabeled physically, or an allegedly absent point
  is actually reserved/future, making deletion unsafe until design review.

## Exclusion Checks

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

## Confirmed Examples

- A screenshot-level example can directly show one node's CAN-ID and visible
  DI rows for abnormal-point pause/emergency signals beside feeder inputs, plus
  a second node's indicator outputs. This confirms displayed definitions only;
  it does not prove which rows are stale or deployed.

## Unresolved Examples

- When the source says abnormal-point rows came from another project but only a
  screenshot exists, keep physical absence, provenance, deployment, runtime
  impact, correction, and closure unconfirmed until the required artifacts exist.

## Specialist Routing

- Start with `embedded-software` for IO artifact validation, import lifecycle,
  effective mapping, readback, and runtime/UI correlation.
- Add `can-bus` for NXP9352 node/CAN-ID/channel identity and raw controller/bus evidence.
- Use `vision-media` for original spreadsheet, drawing, cabinet, connector, and
  physical-point images; do not treat generated descriptions as raw table evidence.
