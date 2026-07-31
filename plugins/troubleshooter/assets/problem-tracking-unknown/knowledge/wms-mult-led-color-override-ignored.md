# WMS mult-led Color Accepted But Not Applied

source_set: `problem-tracking-unknown-pt-0026`
case_count: 1
status: runtime guidance for accepted `/wms/common/mult-led` requests whose physical wall-light color does not follow the requested value

## Symptoms

- WMS/WCS sends `POST /wms/common/mult-led` with a wall target, index, `color`, and `isTwinkle`.
- HTTP/API response is successful.
- Two distinct requested color values can leave the same predominantly green wall-light pattern.
- The affected lights remain illuminated; this is a wrong-state problem, not a total power-loss symptom.

## Evidence Boundary

- Directly observed: one request cycle uses `index: 4, color: 4`, another uses `index: 4, color: 1`, both return HTTP 200/`success: true`, and the later physical observations remain predominantly green.
- Directly observed: a supplied code comparison changes both visible actuator-branch assignments from `color = ...` to `_color_ = color = ...`; expressions and conditions do not change.
- Source claim: M123 installed an M131 version, the defect was a code bug, and the action was to modify code.
- Not proven: actual resolved target IDs, enum meanings, downstream field consumption, emitted controller payload, exact deployed root cause, and post-fix success.

## Fault Tree

1. Resolve request identity and target semantics.
   - Record actual `systemId`, `wallId`, `index`, color enum, `isTwinkle`, and target physical segment.
   - Do not use unresolved client templates as final request evidence.
2. Separate API acceptance from output correctness.
   - HTTP 200 and `success: true` show handler acceptance only.
   - Continue through runtime resolution, command generation, controller acknowledgement, and physical output.
3. Compare input and parallel color-state fields.
   - Capture request `color`, `isColorByWms`, resolved `color`, and `_color_`, including type and value.
   - Identify which field the downstream WLED/HLED command actually consumes.
4. Traverse every actuator override branch.
   - Inspect `businessInstance.isActuator`, `throwFail`, `colorInfo.DOWN`, `isFull`, `isCoverFullBoxColorWhenActuatorMode`, and `colorInfo.FULL`.
   - Confirm `color` and `_color_` remain equal after each applicable branch.
5. Verify emitted command and target mapping.
   - Capture the exact WLED/HLED payload, controller acknowledgement, index-to-segment mapping, and observed target color in one window.
6. Bound version and configuration differences.
   - Compare exact M123/M131 build identity, color constants, feature flags, wall layout, and actuator/full-box settings.
7. Close with a regression matrix.
   - Exercise colors `1` and `4`, multiple indices, default/down/full-box conditions, normal operation, and restart/reload boundaries.

## Diagnostic Rules

- Pair each request with resolved runtime fields, emitted payload, acknowledgement, and physical target color; an API response alone is not closure.
- When `color` and `_color_` coexist, log both before and after every assignment branch and locate the downstream consumer.
- Treat the supplied `_color_ = color = ...` change as a strong state-synchronization candidate, not a confirmed root cause or verified repair.
- Preserve actual target IDs and enum meanings. A visible red or green segment cannot be mapped to `index` or `color` without the product mapping.
- Prioritize server-side mapping/state/command generation when active lights retain one state after two distinct accepted colors.
- Treat cross-project version installation as a branch to verify, not proof of incompatibility.

## Evidence Needed

- Backend logs covering request resolution, color-state assignments, branch conditions, and command generation.
- Runtime values and types for `isColorByWms`, `color`, `_color_`, `colorInfo.DOWN`, `colorInfo.FULL`, `isFull`, `isCoverFullBoxColorWhenActuatorMode`, `businessInstance.isActuator`, and `throwFail`.
- Actual `systemId`, `wallId`, `index`, color-enum mapping, and target-segment mapping.
- Exact emitted WLED/HLED payload, controller acknowledgement, and device-side log.
- Repository/commit/full diff, deployed build identity, and automated tests for all assignment branches.
- Post-fix physical retest for colors `1` and `4`, multiple indices, full-box/default paths, normal path, and restart/reload.

## Logs And Files To Inspect

- WMS/WCS access and application logs for `/wms/common/mult-led`, including resolved request variables and response correlation ID.
- Debug snapshots around `isColorByWms`, `color`, `_color_`, actuator/full-box conditions, and the command-builder input.
- WLED/HLED outbound command logs, controller acknowledgement, target wall/index map, and device-side state logs.
- Exact service build metadata, configuration/color-enum tables, source commit/diff, and branch-level tests.
- Timestamp-aligned video or现场记录 showing the requested value and intended physical segment before and after the correction.

## Likely Causes

- Strong candidate: the command path consumes a parallel color-state field that was not synchronized when the visible local `color` changed.
- Competing branch: input color enum, wall/index, or target-segment mapping resolves differently from the operator's expectation.
- Competing branch: default/down/full-box logic changes the resolved color on a branch not visible in the limited image.
- Competing branch: M123/M131 build or configuration changes color constants or actuator/full-box behavior.
- Lower-priority branch: the emitted payload is correct but the intended controller/segment does not apply it.

## Exclusion Checks

- Do not route wall/workstation light strips to robot-body `ALLCAN-LED` state-color diagnosis.
- Do not diagnose total WLED/HLED power loss while the strips remain illuminated.
- Do not call default/full-box overwrite confirmed from the presence of those expressions alone.
- Do not assume `_color_` is the downstream command field without runtime or source context.
- Do not treat a persistent red segment as proof that either requested color worked until target mapping is known.
- Do not replace hardware until a correct payload is proven to reach the intended controller/segment without expected output.
- Do not close on the supplied code image or source `修改代码` statement without deployed-code and post-fix evidence.

## Confirmed Examples

- An accepted batch-light request used `index: 4` with `color: 4`, then `color: 1`; both physical checks remained predominantly green. The supplied code image synchronized `_color_` with `color` in two actuator branches, making parallel state divergence the first code-level check while leaving root cause and repair unconfirmed.

## Unresolved Examples

- The actual target IDs, enum mapping, target segment, runtime values, downstream consumer, emitted payload, exact build/commit, and post-fix result remain unknown.

## Specialist Routing

- Start with `workstation` for wall WLED/HLED target and physical-state validation.
- Add `embedded-software` for request-to-runtime state and command-generation analysis.
- Add `scheduler-traffic` for WMS/WCS endpoint and target-identity correlation.
- Add `vision-media` when physical segment/color evidence must be read from video.
