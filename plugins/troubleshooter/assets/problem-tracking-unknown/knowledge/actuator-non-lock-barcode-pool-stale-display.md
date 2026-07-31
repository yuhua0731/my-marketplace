# M123 Actuator Non-lock Barcode Lifecycle

source_set: `problem-tracking-unknown-pt-0112`
product_line: `omnisort`
project: `M123`
status: runtime diagnostic rules for a consumed barcode that remains visible after actuator-mode delivery

## Symptoms

- M123 / OmniSort is running an actuator-mode operation desk.
- The desk is configured as non-lock / `非锁定`.
- A scan is accepted and a parcel proceeds through the delivery workflow.
- Expected post-delivery state: the desk returns to `未扫条码`.
- Actual state: the consumed barcode, such as `123455`, remains in the desk's result area.

This is a post-scan lifecycle defect. Do not start with scanner focus, serial framing, or barcode format when the same desk has already accepted and displayed the barcode.

## Evidence Boundary

- Direct video evidence shows operation desk 2 changing from `未扫条码` to `123455` between approximately `23.2s` and `23.3s`. A parcel is then visible on the conveyor, and desk 2 still shows `123455` when the camera returns and through `70.0s`. The UI identifies the project as `M123`.
- The source body says the scan and parcel delivery succeeded, calls the issue `代码Bug`, and says only a specific mode should avoid decrementing `qty` to retain the barcode pool. Treat those statements as source claims until correlated with runtime logs.
- A source code screenshot shows an added branch in `tryToPullProductBarcodeFromPool`: when `businessInstance.isActuator && this.productBarcodePool[0].isFromLock`, it logs `not order group mode, skip pull product barcode from pool` and returns before `this.productBarcodePool[0].qty--`.
- The screenshot does not prove that this predicate was true in the failing non-lock run, whether the displayed diff was deployed, or whether the branch caused or fixed the symptom.

## Logs And Files To Inspect

- Correlate accepted-scan, parcel/task completion, pool mutation, and UI-publication records by station ID, barcode, parcel/task ID, and correlation ID.
- Inspect the deployed implementation and branch logs for `tryToPullProductBarcodeFromPool`, `businessInstance.isActuator`, `isFromLock`, `qty`, pool length, and station-scoped UI revision.
- Compare failing and fixed commit/build identities with the running M123 instance and its lock/non-lock/order-group configuration.
- Use UI video or screenshots only to establish visible timing and state; they cannot expose the executed branch or in-memory pool values.

## Fault Tree

1. **Case identity and mode contract**
   - Confirm project, operation-desk ID, actuator mode, configured lock mode, and current mode revision.
   - Keep non-lock one-scan/one-consume behavior separate from lock or order-group barcode retention.
2. **Scan ingestion**
   - Correlate scanner input, accepted-scan event, displayed barcode, and scan record by station and correlation ID.
   - If `123455` appears immediately after scanning, scanner hardware is not the first branch.
3. **Delivery completion**
   - Prove the workflow emitted the successful delivery/consume event for the same station, parcel, and barcode.
   - Physical conveyor movement or a source statement alone does not prove the exact application completion callback ran.
4. **Barcode-pool provenance and mutation**
   - Capture pool length, first entry barcode, `qty`, `isFromLock`, configured mode, and actuator flag immediately before and after completion.
   - Inspect every early return before decrement/removal. A condition is causal only when the failing runtime values prove it was taken.
5. **UI state and rendering**
   - If the pool entry is consumed but the UI remains `123455`, trace store/socket updates, station keying, memoization, and render selectors.
   - If the pool still contains `123455`, remain in workflow/pool lifecycle rather than calling it a rendering-only defect.
6. **Mode transition, station isolation, and deployment**
   - Check whether a previous lock session left `isFromLock`, `qty`, or a station-scoped cache behind.
   - Verify the source commit, build, configuration, and deployed instance before interpreting a screenshot diff as the active fix.

## Likely Causes

- A non-lock entry carries stale lock provenance, so retention logic is entered when it should be consumed.
- Pool decrement/removal is skipped, delayed, or applied to the wrong station after delivery completion.
- The pool is correct but the station-scoped UI store or render selector keeps the previous barcode.
- A previous mode/session or another desk contaminates station 2 state.
- The intended source change is absent from, or mismatched with, the deployed M123 build.

These are diagnostic branches, not confirmed causes for this case.

## Diagnostic Rules

- After accepted scan plus successful delivery, prioritize post-delivery state reconciliation over scanner hardware.
- Log one atomic before/after record containing station ID, barcode, parcel/task ID, mode, `isActuator`, `isFromLock`, pool length, `qty`, delivery result, and UI state revision.
- Non-lock consumption must decrement/remove the used pool entry and publish the resulting state to the same operation desk. Lock-origin retention must be explicitly bounded to its intended mode.
- Never infer that `tryToPullProductBarcodeFromPool` returned from the code screenshot alone. Require branch-entry logging or equivalent runtime values.
- Test the matrix `actuator/non-actuator x lock/non-lock/order-group x isFromLock true/false x qty 1/>1`, including success, retry, duplicate completion, and mode switch.
- Distinguish this case from a scan-success result that never renders: here the barcode renders after scanning but fails to clear after the downstream workflow.

## Exclusion Checks

- Do not diagnose scanner read failure when the barcode is accepted and displayed.
- Do not declare parcel-delivery failure solely because the barcode is stale; correlate the actual completion event first.
- Do not declare the early return, `isFromLock`, or `qty` the root cause without failing-run state evidence.
- Do not treat the source code screenshot as proof of patch direction, deployment, or post-fix success.
- Do not route this M123 / OmniSort case into C134 / OmniFlow merely because its source corpus was initially unknown.
- Do not claim closure without the deployed diff/build identity and a post-fix mode matrix.

## Evidence Needed For Closure

- App/backend logs spanning accepted scan, parcel/task delivery completion, pool mutation, and UI publication.
- Failing-run values for `businessInstance.isActuator`, configured lock mode, `isFromLock`, pool length, `qty`, station ID, barcode, and correlation ID.
- Complete source diff with file, commit, build, patch intent, and deployment evidence.
- Post-fix M123 tests proving non-lock clears the consumed barcode while lock/order-group retention and station isolation remain correct.

## Confirmed Examples

- `problem-tracking-unknown-pt-0112`: M123 operation desk 2 changes from `未扫条码` to `123455`; after the parcel workflow proceeds, `123455` remains visible. This proves stale post-scan state and a strong barcode-lifecycle branch, not the exact executed code cause.

## Unresolved Examples

- `problem-tracking-unknown-pt-0112`: the exact delivery callback, failing pool values, executed branch, deployed diff, and post-fix mode matrix remain unavailable. Keep root-cause and repair status open.

## Specialist Routing

- Start with `scheduler-traffic` for scan-to-delivery workflow, barcode-pool ownership, mode semantics, and station-scoped state.
- Add `vision-media` to reconstruct UI and parcel timing.
- Add `embedded-software` only when device-side scanner or actuator evidence contradicts the accepted-scan/application-state premise.
