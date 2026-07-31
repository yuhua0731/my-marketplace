# M143 Fault Taxonomy

M143 belongs to OmniSort / 慧仓闪电播. Classify light-strip cases by whether
the failure is hardware/control, workflow target binding, or wall/cell mapping.

## Workstation / WLED Target Binding And State Lifecycle

- `omnisort.m143.full_box_light_strip_unbound_trolley`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: WLED presets and generic UI light-up are normal, but B0 wall full-box trigger turns the target strip off or changes it from red to off.
  - Primary evidence: `m143-pt-0121`; video-observed trigger-correlated state sequence and source-claimed `没绑线棒车`.
  - Cause boundary: missing binding is probable, not confirmed, until the target graph and post-change two-trigger retest are recorded.
  - Primary specialists: `workstation`, `scheduler-traffic`, `vision-media`; add `embedded-software` only if binding/workflow checks isolate WLED/API command execution.
  - Knowledge: `knowledge/full-box-light-strip-unbound-trolley.md`.

## Evidence Status

- Treat WLED preset success as proof that the strip can be controlled, not proof that full-box workflow target mapping is correct.
- Treat a trigger-correlated color/off change as proof of a response, not proof of correct target resolution or persistence.
- Preserve wall/cell/cart IDs before diagnosing light behavior.
- Treat highlighted layout cells as scope evidence, not binding evidence.
- Require binding/config exports, event lifecycle logs, expected-state definition, and post-change replay before closure.
