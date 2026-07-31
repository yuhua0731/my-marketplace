# RCS Config Import Non-Atomic Failure And Derived Grid Inconsistency

Runtime area: `omnisort.m135.rcs_config_upload_invalid_json_db_corruption`

source_set: `m135-pt-0164`
status: runtime diagnosis with confirmed invalid input and a strongly supported non-atomic code pattern; exact active-file/DB mutation and deployed fix remain unverified

## Symptoms

- RCS or scheduler becomes inaccessible after a library-body/`rcs_config.json` import fails.
- The API reports invalid JSON, but active configuration, in-memory state, or derived grid state may still have changed.
- A correct configuration restores access while the overview/grid remains wrong.
- Restart logs contain `GridModel.init`, undefined `version`, or application-level empty-config warnings.
- A site reports recovery after deleting `sort_sys/grid` or equivalent derived records.
- The software was updated without restarting, leaving installed and running versions uncertain.

## Fault Tree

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

## Diagnostic Rules

- Treat config import as one transaction across validated staging input, active config, parsed/in-memory state, derived DB records, and published UI/API state.
- Strict-parse, schema-validate, and semantic-validate before any active-state mutation.
- Use immutable staging plus atomic replacement; keep a verified backup and roll back every committed layer on failure.
- Assign one operation/config version to file, DB, memory, and projection, and reject stale rebuild publication.
- Before destructive recovery, preserve active/backup files, hashes, DB rows, logs, request/operation IDs, timestamps, and running-build identity.
- After import, read back the effective versions, restart, and verify that file, memory, DB, API, and overview still agree.
- Regression must cover malformed JSON, schema/semantic invalidity, duplicate/retried/concurrent uploads, write/rename failure, DB failure, crash after each commit boundary, rollback, and restart.

## Likely Causes

- Confirmed input branch: strict-invalid JSON reaches the upload handler.
- Strongly supported design branch: at least the supplied code revision mutates the active path before strict parse and later schema checks.
- Plausible incident branch: failure leaves active-file, parsed/in-memory config, and derived grid versions inconsistent because rollback is absent or incomplete.
- Plausible activation branch: installed and running RCS/scheduler revisions differ because the update was not restarted.
- Unconfirmed downstream branch: stale or partial `sort_sys/grid` state survives a later valid import and produces the wrong overview.

## Evidence Needed

- Exact uploaded file, strict parse result, schema/semantic validator output, request ID, and upload response.
- Staging, active, and backup config paths, byte lengths, SHA-256 values, timestamps, permissions, and contents before/after each transition.
- Running process start time, package/build identity, branch/commit, API version, and source line corresponding to the deployed handler.
- Full logs spanning update, upload, parse, file/DB mutation, exception, rollback, restart, correct upload, grid recovery, and UI readback.
- `sort_sys/grid` or equivalent derived-record queries/dumps with config version/provenance before and after import/recovery.
- Fix commit diff, deployed artifact identity, post-restart readback, and failure-matrix regression results.

## Logs And Files To Inspect

- `rcs_config.json`, staging upload, backup files, config loader output, and effective in-memory config/version.
- `POST /api/system/upload-config`, `UPLOAD_CONFIG_ERROR`, `Unexpected token`, `is not valid JSON`, `local rcs_config is empty`, `GridModel.init`, and `Cannot read properties of undefined (reading 'version')`.
- `uploadConfig`, `handleConfigFileChange`, `copyFileSync`, `JSON.parse`, active-file rename/write, catch/finally rollback, `cleanOldConfig`, and grid rebuild/publish code.
- `sort_sys/grid`, grid archives, layout/position-map derived records, operation/config versions, and UI/API readback.

## Exclusion Checks

- Do not equate `local rcs_config is empty` with a zero-byte `rcs_config.json`.
- Do not claim the displayed code was running without package/process/commit identity.
- Do not call `sort_sys/grid` the root cause merely because deleting it preceded recovery.
- Do not treat DB deletion, a successful page load, or an API error as proof of atomicity or closure.
- Do not count byte-identical uploaded JSON attachments as independent corroboration.
- Do not close as operator error; invalid input must not mutate active state.
- Do not blame frontend rendering until active config, in-memory config, derived DB, and API projection are version-coherent.
- Do not treat commit `6271140` as verified fix without diff, deployment/readback, and regression proof.

## Confirmed Examples

- `m135-pt-0164`: the two source-visible JSON attachments are byte-identical and strict-invalid because of two trailing commas. A startup screenshot shows `GridModel.init` reading undefined `version`; a later UI screenshot shows a reachable but wrong overview. A code screenshot contains backup and active copy before strict parse, while shape checks occur after the call. A next-day screenshot shows two `UPLOAD_CONFIG_ERROR` parse failures followed by application-level empty-config warnings. These observations support the transactional-import diagnosis and its evidence-preservation checks.

## Unresolved Examples

- `m135-pt-0164`: the source says the active file became empty, deleting `sort_sys/grid` restored the UI, and commit `6271140` fixed the defect. Active/backup bytes, DB before/after state, full logs, deployed code identity, commit diff, rollback, and regression are absent. Keep exact file-emptying, DB causality, and fix closure unconfirmed.
- The June 15 startup/UI captures and June 16 upload/restart capture lack a complete shared chronology; treat June 16 as a possible reproduction until linked by source evidence.

## Specialist Routing

- `scheduler-traffic`: primary for RCS import state, derived grid/layout publication, transaction boundaries, and operational recovery.
- `release-deployment`: required when update/restart state, running commit, fix deployment, rollback, or post-restart readback is uncertain.
- `vision-media`: inspect original log, UI, editor, and code screenshots.
- `embedded-software`: conditional only if controller/device-side config propagation appears after server-side import is isolated.
- `network-infra`: conditional only for observed transport truncation, remote-store failure, or partial delivery.
