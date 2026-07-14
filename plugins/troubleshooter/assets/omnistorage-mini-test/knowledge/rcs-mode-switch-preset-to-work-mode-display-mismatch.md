# RCS Mode Switch Preset To Work Mode Display Mismatch

source_set: `omnistorage-mini-test-pt-0043`
case_count: 1 OmniStorage Mini RCS mode-switch display mismatch case
status: runtime routing rules for OmniStorage Mini RCS preset-plan/work-mode switching where UI displays production mode instead of no-scan feeding mode

## Symptoms

- OmniStorage Mini / 慧仓迷你库 RCS mode-switch workflow is used.
- Preset plan changes from `外部任务测试模式[测试模式3]` to `上包不扫码模式[测试模式2]`.
- Work mode changes from `预设执行器模式` to `标准模式`.
- UI reports switch success.
- After switching, UI displays production mode rather than no-scan feeding mode.

## Fault Tree

1. Confirm both mode domains.
   - Preset plan and work mode are separate inputs.
   - In `omnistorage-mini-test-pt-0043`, the preset plan should become `上包不扫码模式[测试模式2]`, while work mode becomes `标准模式`.
2. Check display mapping.
   - If UI maps `标准模式` directly to production mode, it may ignore the preset plan's no-scan/test-mode context.
   - If UI cache is stale, it may show the previous or default display label after a successful switch.
3. Check runtime persistence.
   - Compare API response, persisted config, runtime execution mode, and UI label.
   - A success toast only proves the switch command completed; it does not prove all displayed mode fields refreshed correctly.
4. Fix branch.
   - Display mode should derive from the correct combined state or authoritative runtime field, not from work-mode enum alone.
   - Regression must cover preset-plan test mode 3 -> test mode 2 and work-mode preset actuator -> standard.

## Evidence Needed

- Frontend/backend logs for preset-plan switch, work-mode switch, API response, and UI refresh.
- DB/config snapshots for preset plan, work mode, display mode, and runtime execution mode before/after switch.
- Source code/diff for mode mapping and display label calculation.
- Post-fix retest proving the UI displays `上包不扫码模式[测试模式2]` or the correct no-scan feeding label after switch.

## Logs And Files To Inspect

- Case body: `cases/needs-assets/omnistorage-mini-test/0043-J70kwGWZaiFnnrk2nyUc4LgPnZg-2026-04-13-迷你库RCS工作模式-切换异常.md`.
- Local video: `assets/omnistorage-mini-test-pt-0043/001-source-QK93bUHACoPbhcxW3nscW7Aynvb.mp4`.
- Extracted frames:
  - `training/omnistorage-mini-test/evidence-frames/omnistorage-mini-test-pt-0043/frame-00.0s.png`
  - `training/omnistorage-mini-test/evidence-frames/omnistorage-mini-test-pt-0043/frame-05.0s.png`
  - `training/omnistorage-mini-test/evidence-frames/omnistorage-mini-test-pt-0043/frame-10.0s.png`
  - `training/omnistorage-mini-test/evidence-frames/omnistorage-mini-test-pt-0043/frame-15.0s.png`
  - `training/omnistorage-mini-test/evidence-frames/omnistorage-mini-test-pt-0043/frame-20.0s.png`
  - `training/omnistorage-mini-test/evidence-frames/omnistorage-mini-test-pt-0043/frame-25.0s.png`
- Search terms: `外部任务测试模式`, `测试模式3`, `上包不扫码模式`, `测试模式2`, `预设执行器模式`, `标准模式`, `生产模式`, `预设方案`, `工作模式`.

## Likely Causes

- Frontend display label is derived from work-mode enum `标准模式` rather than the combined preset-plan/runtime mode.
- Runtime mode cache is not refreshed after successful preset-plan/work-mode switch.
- Backend response or persisted state exposes multiple mode fields, and the UI reads the wrong one after switching.

## Exclusion Checks

- Do not diagnose scanner/RFID first; the source symptom is mode label mismatch after RCS configuration switch.
- Do not treat success toast as complete verification; check the post-switch displayed mode and persisted runtime mode.
- Do not collapse `标准模式` into `生产模式` without checking the active preset plan.
- Exclude this branch only after proving preset plan, work mode, runtime mode, and UI label are all consistent.

## Confirmed Examples

- `omnistorage-mini-test-pt-0043`: source says preset plan switches from external-task test mode 3 to no-scan feeding test mode 2, and work mode switches from preset actuator mode to standard mode. After switch, UI displays production mode rather than no-scan feeding mode. Local video frames show the switch workflow and success toast.

## Unresolved Examples

- `omnistorage-mini-test-pt-0043`: no raw logs, DB/config snapshots, source diff, or post-fix retest are local. Video confirms the UI workflow context but not the internal mapping source.

## Specialist Routing

- Start with `scheduler-traffic` for RCS mode/preset-plan state and runtime execution mode.
- Add `embedded-software` for mode enum mapping, persistence, and frontend/backend state synchronization.
- Add `vision-media` for UI video/frame confirmation only.
