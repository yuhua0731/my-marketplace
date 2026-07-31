# RCS Work-Mode And Preset-Plan Coupling

source_set: `omnistorage-mini-test-pt-0043`
case_count: 1 OmniStorage Mini RCS coupled-mode case
status: runtime knowledge for contract-first diagnosis of work-mode commands that intentionally select a preset/runtime mode

## Symptoms

- OmniStorage Mini / 慧仓迷你库 RCS exposes both a preset plan and a work mode.
- An operator manually selects `上包不扫码模式[测试模式2]`.
- The operator then changes work mode from `预设执行器模式` to `标准模式`.
- The work-mode page reports success and shows `标准模式`.
- Runtime overview later displays `当前模式: 生产模式`.
- The operator may report a display or overwrite defect because the confirmation did not disclose the linked preset/runtime-mode change.

## Fault Tree

1. Establish the exact sequence and state domains.
   - Record the old and requested work mode, manually selected preset, final persisted preset, runtime mode, and every displayed label.
   - Do not treat the work-mode page and runtime overview as the same state domain without field/API evidence.
2. Load the applicable coupling contract before diagnosing a defect.
   - In `omnistorage-mini-test-pt-0043`, the source discussion says this behavior is an intentional customer-requested feature.
   - It explicitly confirms that selecting `标准模式` automatically selects `生产模式`.
   - Bind that mapping to product build, site/customer configuration, and feature flag; do not assume it is universal.
3. Correlate the coupled transition.
   - Preserve site, version, feature flag, user command, transaction/config revision, policy decision, old pair, persisted pair, runtime pair, UI refresh, and final labels.
   - A success toast proves only command/workflow completion.
4. Check atomicity and rollback.
   - Both state domains must commit together or both return to the previous consistent pair.
   - Partial persistence, delayed publication, stale cache, or one-field rollback is a defect even when the intended mapping is correct.
5. Check operator disclosure.
   - Confirmation should state the resulting preset/runtime mode before commit.
   - Ambiguous `当前模式` labels should identify their state domain.
6. Enter the display/state defect branch only after contract comparison.
   - If authoritative policy, persisted state, runtime state, and displayed labels disagree, inspect wrong enum mapping, stale refresh, cache/version drift, and cross-service publication.

## Evidence Needed

- Authoritative work-mode-to-preset-plan mapping table with product version, site/customer scope, and feature flag.
- RCS request/response and one correlated transaction/config revision across policy selection, persistence, runtime application, publication, and UI refresh.
- Before/after snapshots for work mode, preset plan, runtime mode, and each UI field.
- Failure and rollback evidence when either state-domain update fails.
- Source code/change record, deployed build identity, and exact post-deployment replay.
- Matrix tests for every mapping plus refresh, restart, duplicate command, delayed event, stale cache, partial failure, and rollback.

## Logs And Files To Inspect

- RCS API gateway, frontend action/refresh, backend mode-policy, persistence, and runtime event logs.
- Site configuration, customer feature flags, product build metadata, and mode-coupling table.
- DB/config snapshots carrying work-mode and preset/runtime-mode revisions.
- Case search terms: `工作模式切换后自动切换预设方案`, `标准模式`, `生产模式`, `上包不扫码模式`, `预设执行器模式`, `并不是Bug`, `mode coupling`, `coupling matrix`, `atomic transition`.
- Case evidence boundary: the reviewed video shows the UI sequence and final labels; the discussion image supplies source-reported intent. Neither proves implementation, version scope, atomic persistence, or deployment.

## Likely Causes

- Expected behavior under an intentional work-mode-to-preset-plan coupling, misunderstood because the UI does not disclose the side effect.
- Version, customer, site, or feature-flag drift causes a different coupling contract to be applied.
- Coupled fields commit or publish partially, leaving persisted, runtime, and displayed states inconsistent.
- UI refresh reads a stale or wrong state domain after a correct backend transition.
- Confirmation and overview labels are semantically ambiguous even though the underlying state is correct.

## Exclusion Checks

- Do not diagnose scanner/RFID first merely because the selected preset contains `不扫码`.
- Do not call `生产模式` a display defect solely because `上包不扫码模式[测试模式2]` was selected earlier; a later work-mode command may intentionally replace it.
- Do not collapse work mode, preset plan, runtime mode, and display label into one field; model them separately, then apply the verified coupling.
- Do not generalize the source discussion to every product version, site, or feature flag.
- Do not treat success messages as proof of atomic persistence, runtime application, or UI consistency.
- Do not claim a fix: no implementation change, deployment identity, or exact replay is available.

## Confirmed Examples

- `omnistorage-mini-test-pt-0043`: a 27.19-second recording directly shows successful selection of no-scan test mode 2, successful work-mode selection of standard mode, and a later runtime overview showing production mode. The current-source solution image says the result is not a bug, confirms that standard mode automatically selects production mode, and explains that two operations were merged into one.

## Unresolved Examples

- `omnistorage-mini-test-pt-0043`: the complete coupling matrix, product/version/site scope, authoritative runtime field meanings, API/state trace, failure/rollback behavior, implementation, deployment, and exact replay remain unavailable. The standard-mode confirmation does not disclose the production-mode side effect.

## Specialist Routing

- Start with `scheduler-traffic` for RCS mode-policy, coupled-state lifecycle, persistence, and runtime publication.
- Add `embedded-software` for enum/state-domain boundaries, atomic commit/rollback, cache/version behavior, and idempotent replay.
- Add `vision-media` to establish the UI sequence, confirmation text, final labels, and evidence limits.
- Do not add a new specialist for this case: the reusable domain is fully represented by existing scheduler/state-machine/media responsibilities.
