# WRS Return-plan Fixed System ID Mismatch

source_set: `m111-pt-0038`
case_count: 1 M111 WRS return-plan system-id mismatch case
status: runtime routing rules for WRS return plans created in one system but persisted with a different fixed execution system ID

## Symptoms

- In M111 WRS, a return plan is created by Excel import or by calling the WRS create-return-plan API.
- Creation succeeds, but the return-plan list shows execution system ID `M115` instead of M111.
- The user cannot input or override system ID during plan creation.
- The return plan remains `未激活`, and activation fails.
- Source resolution says the fixed value in code configuration was modified and the service was rebuilt.

## Fault Tree

1. Confirm the business object and site.
   - The case is about WRS return plans, not robot movement or feeder hardware.
   - Preserve the current site/corpus: M111.
2. Confirm the wrong execution system ID.
   - Screenshot shows return-plan list at `2026/04/13 10:32:23`.
   - The selected plan is `未激活` and execution system is `M115`.
3. Confirm activation failure.
   - Screenshot at `2026/04/13 10:29:09` shows activation failed.
   - Browser network panel shows request `POST /api/return-plans/1/activate`.
4. Inspect creation-time system ID assignment.
   - If API/import payload does not allow custom system ID, inspect service configuration or hard-coded default.
   - In this case, source resolution says a fixed code configuration value was corrected and service rebuilt.
5. Verify after fix.
   - Create a new return plan in M111 by both Excel and API if both paths are supported.
   - Confirm execution system ID is M111, activation succeeds, and no M115 records remain active for the M111 site.

## Evidence Needed

- Return-plan list screenshot or DB row showing `执行系统` / system ID.
- Create-return-plan request payload and service logs showing whether system ID was absent or overridden.
- Activation request/response body for `/api/return-plans/{id}/activate`.
- Config/code location of the fixed system ID.
- Post-rebuild retest proving new plans use the correct M111 system ID and activate.

## Logs And Files To Inspect

- Case body:
  `cases/accepted/m111/0038-DzndwRdjcimQYCkJMlcc0pHZnGg-2026-04-13-M111创建退货计划时系统id为M115导致退货计划激活失败.md`.
- UI screenshot:
  `assets/m111-pt-0038/001-image-24c4fc171f1d.jpg`.
- Activation screenshot:
  `assets/m111-pt-0038/002-image-7765a8b40003.jpg`.
- Search terms: `m111-pt-0038`, `M111创建退货计划`, `系统id为M115`,
  `执行系统`, `M115`, `未激活`, `激活失败`, `/api/return-plans/activate`,
  `return-plans`, `固定值`, `重新构建服务`.

## Diagnostic Rules

- If a WRS return plan is created successfully but appears under another system ID, inspect service configuration/defaults before debugging activation UI.
- Treat activation failure as a downstream symptom when the plan belongs to the wrong execution system.
- Check both Excel import and API creation paths; if neither carries system ID, the service-side fixed/default value is suspect.
- After changing fixed config/code, rebuild and redeploy the service before retesting.
- Validate by creating a fresh plan; old wrong-system records may remain wrong and should not be used as proof that the fix failed.

## Likely Causes

- Hard-coded or fixed service configuration value set to `M115` in an M111 deployment.
- Environment/config migration copied from another site without updating execution system ID.
- Create-return-plan path derives system ID from service config instead of request input.

## Exclusion Checks

- Do not start from robot, feeder, or WRS physical workflow when the plan system ID is wrong before activation.
- Do not classify as browser/network failure solely because `/activate` fails; inspect the return-plan system ID first.
- Do not ask operators to input system ID if the create flow intentionally does not expose that field.
- Do not treat import success as plan correctness; verify persisted execution system ID before activation.

## Confirmed Examples

- `m111-pt-0038`: M111 WRS return plan created successfully, but the list showed `执行系统` as `M115`, status `未激活`, and activation failed through `/api/return-plans/1/activate`. Source resolution was to change the fixed value in code configuration and rebuild the service.

## Unresolved Examples

- `m111-pt-0038`: raw API payload/response, backend logs, DB row, code diff, deployment config, and post-rebuild retest record are not local. Root cause confidence is medium-high because source resolution directly names fixed-value config/code correction.

## Specialist Routing

- Start with `scheduler-traffic` for WRS return-plan lifecycle and activation.
- Add `embedded-software` for service config, code fixed values, deployment, and rebuild.
- Add `vision-media` for UI and network screenshot evidence.
