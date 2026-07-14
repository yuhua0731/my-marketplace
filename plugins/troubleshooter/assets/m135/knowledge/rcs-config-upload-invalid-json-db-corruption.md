# RCS Config Upload Invalid JSON And DB Corruption

Runtime area: `omnisort.m135.rcs_config_upload_invalid_json_db_corruption`

## Symptoms

- M135 RCS or scheduler becomes inaccessible after uploading a library-body parameter config.
- UI returns upload failure, but `rcs_config.json` is still overwritten, emptied, or corrupted.
- Uploading a correct config later restores access but the overview map, grid, or layout remains wrong.
- Backend logs show JSON parse errors, empty local config, or model initialization failures such as `Cannot read properties of undefined (reading 'version')`.
- Recovery requires deleting derived DB records such as `sort_sys/grid`.

## Fault Tree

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

## Evidence Needed

- Uploaded config file and strict JSON parse result.
- Active `rcs_config.json` before upload, after failed upload, and after correct upload.
- Backend logs around `POST /api/system/upload-config`, restart, and RCS init.
- Code path for upload, including order of backup, copy/write, parse, schema validation, cleanup, and DB rebuild.
- DB dump or query for `sort_sys/grid` or equivalent derived grid/layout collections before and after recovery.
- Fix commit/diff and regression test proving invalid input does not mutate active config or DB state.

## Logs And Files To Inspect

- Config files: `rcs_config.json`, uploaded `*-wrong-rcs_config.json`, backup config files, and build/runtime config directory.
- Logs: `UPLOAD_CONFIG_ERROR`, `Unexpected token`, `is not valid JSON`, `local rcs_config is empty`, `Cannot read properties of undefined (reading 'version')`, `GridModel.init`.
- Code: `uploadConfig`, `handleConfigFileChange`, `copyFileSync`, `JSON.parse`, `cleanOldConfig`, `gridModel`.
- DB: `sort_sys/grid`, grid archive collections, layout/position-map derived records.

## Likely Causes

- Invalid JSON input with trailing comma or malformed structure.
- Upload handler writes the invalid file over active `rcs_config.json` before strict parsing/schema validation.
- Failure path returns an upload error but does not restore the previous active config.
- Cleanup/rebuild logic partially clears or leaves stale derived grid records, making the overview wrong after a later successful upload.
- Restart exposes the corruption because RCS initializes from empty/invalid config and derived DB records.

## Exclusion Checks

- Do not blame frontend overview rendering until active config and derived grid DB state are proven valid.
- Do not treat upload API error as proof that no state changed; inspect active config and DB.
- Do not delete DB records before preserving the corrupted config and DB evidence needed for root-cause analysis.
- Do not accept lenient JSON behavior if production uses strict `JSON.parse`.
- Do not close as "operator uploaded wrong file" without proving upload failure is atomic and rollbacks active state.

## Confirmed Examples

- `m135-pt-0164`: two local config JSON attachments fail strict JSON parsing because of trailing commas. Source says the UI reported upload error, but the wrong file was written to the central controller and `rcs_config.json` became empty. Startup screenshot shows `GridModel.init` failing with `Cannot read properties of undefined (reading 'version')`. Upload screenshot shows `UPLOAD_CONFIG_ERROR` and `Unexpected token '}' ... is not valid JSON`. Code screenshot shows backup/copy before `JSON.parse`, exposing a state-mutation-before-validation failure. Deleting `sort_sys/grid` restored the UI, and source says commit `6271140` fixed the bug.

## Unresolved Examples

- `m135-pt-0164`: the exact fix diff for `6271140`, full backend logs, active/backup file contents after failure, and before/after `sort_sys/grid` dumps are not local. The durable conclusion is the transactional config-import fault pattern, not a fully audited code-level patch.

## Specialist Routing

- `scheduler-traffic`: RCS/scheduler config upload flow, derived grid/layout state, `sort_sys/grid`, overview map recovery.
- `embedded-software`: only if controller-side config propagation or device runtime config is implicated after server-side import is validated.
- `network-infra`: only if upload request transport, remote config source, or deployment environment caused partial file delivery.
- `vision-media`: screenshots of logs, UI overview, code snippets, and config editor evidence.
