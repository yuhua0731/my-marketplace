# Locked-sowing Trash-bin Query Policy And Identity Scope

source_set: `minisort-test-pt-0029`
case_count: 1 Mini Plus cross-barcode abnormal-mouth guard case
status: runtime guidance for configuration-driven trash-bin mission queries that lose current-scan identity scope

## Symptoms

- In locked-sowing mode, the current barcode has no unhandled abnormal-mouth goods, but scanning it is rejected with `有多件投递未处理的异常口任务，请先处理再开启投递`.
- A different barcode has active abnormal-mouth goods or trash-bin missions.
- The query helper is configuration-driven, and the current scan may be keyed by barcode, product UUID, package/second-match identity, or another documented mode.
- A later scan may succeed only after a delivery-mode toggle or restart; that is not same-state repair proof.

## Evidence Boundary

- UI counts can establish a useful cross-barcode negative control, but they do not identify the generated backend predicate or matched mission rows.
- A code diff in this case shows the old call passing literal `'missionCardScanQueryType'` to `createMissionQuery`; the changed call first resolves `modifiableConfigModel.get('missionCardScanQueryType')` and passes the resulting value.
- The source says the old code queried every barcode. Treat that as a source claim until runtime logs, the generated predicate, and matched rows corroborate it.
- Do not reduce this pattern to “a `productBarcode` field is missing.” The stronger demonstrated delta is configuration key versus resolved query-policy value.

## Fault Tree

1. Bind the rejection to one scan transaction.
   - Capture barcode/product/package identity, operation desk, site/side, order group, tenant, mode, request ID, and state generation.
2. Establish ownership using a negative control.
   - Current identity: zero relevant abnormal-mouth tasks.
   - Unrelated identity: one or more active tasks.
   - Obtain authoritative mission rows, not only UI totals.
3. Resolve the effective query policy.
   - Record the configured `missionCardScanQueryType` value and type.
   - Confirm the value, not its key-name literal, reaches `createMissionQuery`.
4. Inspect query construction.
   - Record helper inputs, selected branch, generated predicate, and matched row IDs.
   - Verify identity fields match the selected policy: barcode, product UUID, package/second-match key, or another documented identifier.
5. Inspect operational scope.
   - Keep identity, `orderGroupUuid`, site/side, tenant, `isTrashBin: true`, and policy-relevant active statuses such as `BUSY`/`READY` in one state generation.
6. Separate query correction from state reset.
   - Replay without mode toggle, after mode toggle, and after process restart.
7. Close with deployed evidence.
   - Require source/build/deployment identity, generated predicates and matched rows, and a cross-mode/context/concurrency regression matrix.

## Diagnostic Rules

- A configuration-driven query helper must receive the resolved configuration value with its expected type. Passing the key-name literal is a separate and testable defect class.
- Diagnose effective predicate and matched rows; source text containing `productBarcode` does not prove correct runtime scope.
- Scope identity according to the configured query mode. Do not force all modes into a barcode-only predicate.
- An unrelated barcode with active trash-bin work is the primary negative control. Its rows must not block the current empty identity unless an explicit group/global policy requires it.
- UI `异常口未处理商品(0)` versus a peer barcode's positive count is triage evidence, not causal closure.
- Preserve request identity, effective config, query-helper branch, full predicate, matched IDs, lifecycle status, and state generation in one trace.
- Later success after mode toggle/restart proves only that behavior changed after a state transition.
- Scanner hardware is low priority when the UI recognizes the current barcode and opens its SKU detail.

## Query-scope Matrix

Test at least these rows on the deployed build:

| Current identity | Unrelated identity | Query mode/context | Expected guard |
| --- | --- | --- | --- |
| 0 active trash tasks | `>0` active trash tasks | same order group/site, barcode mode | allow current; keep unrelated blocked |
| 0 | `>0` | product-UUID mode | follow documented product identity, no accidental cross-product match |
| 0 | `>0` | package/second-match mode | follow documented package identity |
| 0 | `>0` | different order group/site/side/tenant | no cross-context leakage |
| 0 | terminal-only unrelated tasks | every mode | ignore statuses outside the active policy |
| 0 | concurrent task create/complete | every mode | one consistent generation; no stale mixed predicate/count |

Run the matrix without a mode toggle first, then repeat after mode toggle and restart to expose cache or lifecycle coupling.

## Evidence Needed

- Frontend/backend transaction logs linking the warning to one barcode/product/package identity and operation context.
- Event-time `missionCardScanQueryType` value/type and the selected `createMissionQuery` branch.
- Generated query predicate plus all matched mission rows and their identity/context/status fields.
- Complete source diff, commit, build, deployment, and effective configuration.
- Same-state post-change replay proving the current empty identity is allowed while the unrelated active identity remains blocked.
- Query-mode, context-boundary, lifecycle, concurrency, mode-toggle, and restart regressions.

## Logs And Files To Inspect

- Scan API/frontend records containing request ID, barcode/product/package identity, operation desk, mode, site/side, order group, tenant, and warning code.
- Effective configuration dump for `missionCardScanQueryType`, including value type and source layer.
- `createMissionQuery` implementation, caller, selected branch, generated predicate, and query parameters.
- Mission DB/cache rows returned by that predicate, including identity, context, `isTrashBin`, lifecycle status, and state generation.
- Source diff, commit, build manifest, deployment record, and post-change replay output.

## Likely Causes

- Highest priority: the query helper receives the configuration key-name literal instead of the resolved policy value, selects an unintended/fallback branch, and creates an over-broad identity predicate.
- Also test: the resolved mode is correct but the selected branch omits or mis-types its identity key.
- Also test: identity is correct but order-group/site/side/tenant/status values come from a stale or mixed state generation.
- Lower priority: scanner recognition, when the UI already parses the identity and opens its detail view.

## Exclusion Checks

- Do not blame scanner recognition when the entered identity is parsed and its detail view opens.
- Do not claim direct `productBarcode` omission solely from this pattern; first verify the configured identity mode and generated predicate.
- Do not treat visible `orderGroupUuid`, `isTrashBin`, or `BUSY`/`READY` text as proof that their runtime values and generation are correct.
- Do not accept a later success after mode toggling as a fix verification.
- Do not accept `查询了所有条码` as runtime proof without query and row evidence.

## Confirmed Examples

- One Mini Plus case directly contrasts another barcode with four unhandled abnormal-mouth goods against the current barcode with zero. Its code image directly contrasts a query-policy key literal with a resolved configuration value. The warning-to-current-barcode correlation, effective predicate, matched rows, deployed fix, and same-state retest remain unproven.

## Unresolved Examples

- The Mini Plus example has no correlated request log, event-time configuration, generated predicate, matched mission rows, complete source/build/deployment evidence, or same-state post-change matrix. Keep the mechanism bounded until those links are supplied.

## Specialist Routing

- Start with `scheduler-traffic` for mission ownership, query identity, context, lifecycle, and negative-control design.
- Add `embedded-software` for configuration type/value provenance, helper branch, generated predicate, and regression implementation.
- Add `vision-media` for UI chronology and for separating direct observations from source claims.

## Search Terms

- `锁定播种`, `异常口未处理商品`, `有多件投递未处理的异常口任务`
- `MISSION_IN_TRASH_BIN`, `countTrashBinMission`, `missionModel.count`, `createMissionQuery`
- `'missionCardScanQueryType'`, `modifiableConfigModel.get('missionCardScanQueryType')`
- `productBarcode`, `productUuid`, `orderGroupUuid`, `siteUuid`, `isTrashBin`
- `BUSY`, `READY`, `查询了所有条码`, `config key vs value`, `query scope`, `matched rows`
