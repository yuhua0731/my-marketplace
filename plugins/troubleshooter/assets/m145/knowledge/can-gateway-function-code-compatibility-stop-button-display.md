# Gateway Function-Code Schema Drift Hides Feeder Controls

## Symptoms

- An OmniSort/M145 overview renders normally but omits feeder emergency-stop and pause controls.
- Relationship rows look populated, upload succeeds, and services restart without restoring the controls.
- The symptom appears after CAN-gateway firmware or function-code schema changes.

## Fault Tree

1. Versioned function-code compatibility
   - Compare gateway firmware and config-schema versions.
   - A legacy name may remain syntactically valid but no longer bind to a recognized control semantic.
2. Effective configuration
   - Prove the running process loaded the intended file, hash, and schema.
   - Preserve parse, validation, filtering, cache, and binding output across restart.
3. Control metadata pipeline
   - Trace schema support -> config validation -> gateway/service metadata binding -> topic or payload publication -> frontend filtering -> rendered control.
4. Relationship-to-IO mapping
   - Reconcile node, channel, function, topic, and physical DI semantics.
   - Do not equate a relationship channel string with a DI number without the gateway's index definition.
5. CAN/physical input
   - Inspect heartbeat, frames, node input state, and wiring only when direct evidence indicates a transport/IO fault or after metadata branches are excluded.

## Key Rules

- When general overview widgets render but one control family disappears, start with selective metadata/schema binding rather than a total frontend outage.
- A complete-looking relationship row, successful upload, and service restart do not prove semantic acceptance by the upgraded runtime.
- Diff raw before/after rows with gateway ID, physical location, node ID, channel index, function code, topic, schema version, and deployed file hash.
- Treat counterintuitive or crossed function names/descriptions as version-dependent evidence; never invent the corrected names.
- Confirm the effective config from runtime dump or loader logs, not the file users intended to upload.
- Close the case only with corrected config, loader acceptance, restored controls, and restart/regression proof.

## Evidence Needed

- Gateway firmware before/after version and supported function-code schema.
- Raw relationship configuration before and after correction.
- Exact corrected function-code names and topics.
- Loader/gateway/frontend parse, validation, binding, filtering, and cache logs.
- Effective runtime config path, hash, and schema version after restart.
- Post-fix overview plus repeated restart/regression result.
- Live gateway IO state and CAN evidence only if controls remain missing after metadata validation.

## Logs And Files To Inspect

- Gateway firmware inventory and function-code schema/changelog.
- Relationship config source, deployed copy, runtime dump, and before/after diff.
- Config-loader and gateway logs around upload and restart.
- Service/API payload that carries control metadata to the overview.
- Frontend filtering/render logs when supported metadata arrives but controls remain absent.
- IO address table for physical semantics, with an explicit channel-index mapping definition.

## Likely Causes

- Legacy function-code name rejected or ignored by the upgraded gateway/config schema.
- Function-code semantic or topic contract changed across versions.
- Intended table uploaded but a stale path, cache, process, or schema remains effective.
- Valid gateway metadata omitted or filtered before reaching the overview.
- Channel/index mapping mismatch between relationship metadata and physical IO definition.

## Exclusion Checks

- Exclude total frontend outage when the rest of the overview and controls render.
- Do not infer corrected codes from legacy names or human-readable descriptions.
- Do not map channel strings directly to DI addresses without the schema/index definition.
- Do not treat file presence, upload success, or restart as runtime acceptance.
- Do not claim durable repair from a source statement alone; require post-fix artifacts and regression.
- Do not blame CAN electrical state or wiring without heartbeat, frame, live-input, or communication evidence.

## Confirmed Examples

Case `m145-pt-0157` provides these bounded facts:

- The overview renders general status and controls while source-marked feeder stop/pause controls are absent.
- Legacy relationship rows show CAN node 1 with `PowerStopButton` on `0o03` and `UrgentStopButton` on `0o02`; their Chinese emergency-stop/pause descriptions are counterintuitive.
- The IO table identifies ALL_CAN-4, bus `1#9352 BUS-2`, CAN ID 1, DI03 as pause feedback, and DI04 as emergency-stop feedback, but does not define relationship-channel mapping.
- The source says old function codes became incompatible after gateway firmware upgrade and that changing the codes restored normal behavior.

The reusable conclusion is to validate versioned schema and effective runtime binding before CAN wiring. The exact corrected codes and durable repair are not independently proven.

## Unresolved Examples

- `m145-pt-0157`: gateway firmware/schema version, exact corrected rows, loader/binding logs, effective runtime hash, channel-to-DI mapping, live input state, post-fix screenshot, and restart regression remain unavailable.

## Specialist Routing

- `embedded-software`: gateway firmware/schema compatibility, node/channel semantics, and config-loader behavior.
- `scheduler-traffic`: deployed service config, effective-runtime state, metadata/API flow, cache, and overview binding.
- `vision-media`: original table and overview interpretation, especially name/description conflicts and post-fix comparison.
- `can-bus`: add only when direct communication or live IO-state evidence makes transport/electrical diagnosis necessary.
