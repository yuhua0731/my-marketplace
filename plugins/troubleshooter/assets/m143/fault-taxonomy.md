# M143 Fault Taxonomy

M143 belongs to OmniSort / 慧仓闪电播. Classify light-strip cases by whether
the failure is hardware/control, workflow target binding, or wall/cell mapping.

## Workstation / WLED Binding

- `omnisort.m143.full_box_light_strip_unbound_trolley`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: WLED presets and generic UI light-up are normal, but B0 wall full-box trigger turns the light strip off or changes red to off.
  - Primary evidence: `m143-pt-0121`, B0 wall/cell layout screenshot, source analysis `没绑线棒车`.
  - Primary specialists: `workstation`, `scheduler-traffic`, `vision-media`; add `embedded-software` only if WLED/API commands fail after binding is corrected.
  - Knowledge: `knowledge/full-box-light-strip-unbound-trolley.md`.

## Evidence Status

- Treat WLED preset success as proof that the strip can be controlled, not proof that full-box workflow target mapping is correct.
- Preserve wall/cell/cart IDs before diagnosing light behavior.
- Treat missing binding/config exports and missing event logs as evidence gaps.
