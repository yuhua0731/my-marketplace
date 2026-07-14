# OmniStorage Mini Test Fault Taxonomy

- `omnistorage_mini.rcs_mode_switch_preset_to_work_mode_display_mismatch`
  - Product line: OmniStorage Mini / 慧仓迷你库.
  - Typical symptom: RCS preset plan switches from `外部任务测试模式[测试模式3]` to `上包不扫码模式[测试模式2]`, work mode switches from `预设执行器模式` to `标准模式`, but UI displays production mode instead of no-scan feeding mode.
  - Primary evidence: `omnistorage-mini-test-pt-0043` source text and local video frames showing the mode switch workflow and success toast.
  - Primary specialists: `scheduler-traffic`, then `embedded-software` for mode enum/display mapping, plus `vision-media` for UI frame confirmation.
  - Knowledge: `knowledge/rcs-mode-switch-preset-to-work-mode-display-mismatch.md`.
