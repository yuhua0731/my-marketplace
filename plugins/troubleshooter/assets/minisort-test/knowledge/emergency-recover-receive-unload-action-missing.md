# Emergency Recovery Fails On Missing Receive-Unload Action

## Symptoms

- MiniSort robot reports `STATE_EMERGENCY`; central control starts automatic recovery and later logs `handleEmergencyRecover recover success`.
- The robot query has already returned `STATE_IDLE`, but central control immediately raises `Unhandled Rejection: TypeError: Cannot read properties of undefined (reading 'includes')`.
- The deployed stack points to `Shuttle.handleEmergencyRecover`, for example `/app/backend/instance/shuttle.js:6707:75`.
- A source code screenshot highlights `this.targetStatus.receiveUnloadAction.includes(this.status)` in `handleEmergencyRecover`; its line number is 6719, so it is supporting code-review evidence rather than proof that it exactly matches the deployed line-6707 artifact.

## Fault Tree

1. Separate robot recovery from application continuation.
   - If the robot remains in `STATE_EMERGENCY`, inspect safety inputs, firmware state, and recovery-command response.
   - If status becomes `STATE_IDLE` and `recover success` appears, robot-side recovery succeeded; inspect the next central-control statement.
2. Identify the exact undefined `.includes` receiver in the deployed artifact.
   - Inspect deployed `shuttle.js` around the stack line and log the receiver name/type before invoking `.includes`.
   - Source screenshot makes `targetStatus.receiveUnloadAction` the strongest candidate, but the line-number mismatch prevents treating it as independently confirmed deployed code.
3. Validate target-state data shape and compatibility.
   - Check `targetStatus`, `receiveUnloadAction`, `receiveCheckLoadAction`, defaults, enum/status lookup, robot record, and version migration.
   - Treat absent, null, scalar, and stale-version values separately; guard or default only after finding why the data is missing.
4. Audit the version-merge path.
   - Compare v1.0.0, v2.0.0, the deployed version, and the online patch for `handleEmergencyRecover`, target-status schema, defaults, and tests.
5. Verify the business workflow.
   - Exercise emergency enter/recover for legacy and newly added robot records; require no unhandled rejection, resumed dispatch, and successful parcel flow.

## Evidence Needed

- Raw central-control logs from `STATE_EMERGENCY` through `STATE_IDLE`, recovery success, and the first exception.
- Exact deployed `shuttle.js` and source map/version around the stack line.
- Runtime dump of `targetStatus`, `receiveUnloadAction`, `receiveCheckLoadAction`, and `status` at failure.
- Robot/target-state records before and after migration or robot re-add.
- Version manifest, merge diff, online patch, deployment record, and automated regression test.
- Post-fix emergency-recovery and parcel-flow retest.

## Logs And Files To Inspect

- Search `STATE_EMERGENCY`, `STATE_IDLE`, `handleStateEmergency`, `handleEmergencyRecover`, `recover success`, `Unhandled Rejection`, `includes`, `receiveUnloadAction`, `receiveCheckLoadAction`, and the deployed stack line.
- Inspect the exact deployed `/app/backend/instance/shuttle.js`, source map, build/version manifest, target-state schema/defaults, and runtime value dump.

## Diagnostic Rules

- `recover success` plus `STATE_IDLE` does not prove workflow recovery; inspect the immediate continuation.
- A repeated identical post-recovery stack is deterministic central-control/data-shape evidence, not a transient RF/CAN event.
- Do not name the missing field from a TypeError alone. Align deployed line/source first; a later code screenshot is a lead, not deployed-artifact proof.
- Do not patch only the `.includes` call with an empty default until the expected state transition and missing-data origin are understood.
- Validate legacy and newly added records separately after major-version changes.

## Likely Causes

- Missing or malformed target-state action data after a schema/version merge is likely because the same post-recovery stack reproduced twice.
- `targetStatus.receiveUnloadAction` is the strongest source-code candidate, but remains unconfirmed until deployed source and runtime values align.
- Incomplete merge/default/migration logic is source-reported and remains likely until exact diffs and deployment artifacts are inspected.

## Exclusion Checks

- Do not diagnose robot firmware or emergency hardware as the primary continuation failure when the robot returns `STATE_IDLE` before JavaScript throws.
- Do not merge this branch with dirty grid/standby-coordinate mismatch; it occurs in a later retest.
- Do not retain the earlier `revisionLoadableStatuses` label: current original code evidence does not show that field at the failing branch.
- Do not call the source-reported online edit complete without a post-fix emergency/recovery and parcel-flow retest.

## Confirmed Examples

- `minisort-test-pt-0064` reproduces twice:
  - `2026-04-30T15:10:32.819+0800` emergency starts; `15:10:56.411` recovery succeeds; `15:10:56.485` `.includes` TypeError occurs at deployed `shuttle.js:6707:75`.
  - `2026-04-30T16:07:56.244+0800` emergency starts; `16:08:19.832` recovery succeeds; `16:08:19.836` the identical stack recurs.
- The source says code was omitted during the v1.0.0-to-v2.0.0 upgrade and edited online. No local diff, deployment proof, or retest confirms that mechanism or fix.

## Unresolved Examples

- `minisort-test-pt-0064` lacks exact deployed source alignment, runtime target-state values, merge/patch diff, deployment proof, and post-fix business-flow retest.

## Specialist Routing

- `embedded-software`: state timeline, deployed JavaScript, target-state schema/defaults, version compatibility.
- `scheduler-traffic`: resumed loadability, dispatch, and parcel-flow verification.
- `can-bus`: only if emergency command/status transport is missing.
- `vision-media`: code/UI evidence with exact line/version limitations.
