# OmniStorage Mini Test Fault Taxonomy

- `omnistorage_mini.rcs_work_mode_preset_plan_coupling`
  - Product line: OmniStorage Mini / 慧仓迷你库.
  - Typical symptom: after an operator selects a preset such as `上包不扫码模式[测试模式2]`, a later work-mode command such as `标准模式` changes the final runtime display to `生产模式`.
  - Contract boundary: current-source discussion for `omnistorage-mini-test-pt-0043` reports that `标准模式 -> 生产模式` is an intentional one-operation coupling, not defect proof.
  - Defect branches: wrong version/site coupling policy, partial commit or rollback, stale runtime publication/UI refresh, wrong state-domain label, or undisclosed side effect.
  - Primary evidence: applicable coupling matrix and scope, correlated request/policy/persistence/runtime/UI transaction, before/after state pair, and failure/replay results.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/rcs-work-mode-preset-plan-coupling.md`.
