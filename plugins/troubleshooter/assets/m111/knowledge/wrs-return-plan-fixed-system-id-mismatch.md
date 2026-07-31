# WRS Return-plan Cross-system Identity Mismatch

source_set: `m111-pt-0038`
case_count: 1 M111 WRS return-plan identity/configuration case
status: runtime rules for return plans created in one site but projected with a different execution-system identity

## Symptoms

- A WRS return plan is accepted through Excel import or an API path.
- The list projects an execution-system identity for another site or project.
- The creation interface or schema does not appear to expose that identity.
- A later activation or state transition fails.
- A source may attribute recovery to changing a fixed code/config value and
  rebuilding the service.

## Evidence Boundaries

- A list row proves a UI/query projection, not the request field, assignment
  branch, database value, or effective runtime configuration.
- A failure toast and selected request URL prove an attempted UI/API operation,
  not its HTTP method, status, response body, backend reason, or causal link to
  the identity mismatch.
- Keep create, persist, list/query, activate, and render operations separate
  until the same stable object ID joins them.
- Treat fixed-value and rebuild statements as source claims until a code/config
  diff, running artifact/config identity, and marked retest corroborate them.

## Fault Tree

1. Correlate one business object.
   - Bind create response ID, list/query row ID, activation path ID, database
     key, service correlation ID, and timestamps.
2. Compare every creation ingress.
   - Capture Excel-derived and direct API payloads separately with caller,
     authenticated tenant/site/project context, response, and object ID.
3. Reconstruct identity/configuration precedence.
   - Check request field -> authenticated context -> site mapping ->
     environment/config -> database setting -> code default/fallback.
   - Read back the winning value from the running service.
4. Trace persistence and projection.
   - Compare service assignment, stored row, cache/event, query API, and UI
     execution-system value for the same object version.
5. Trace activation independently.
   - Capture object owner/state, guard, authorization/validation, mutation,
     emitted event, HTTP result, retry, and rendered message.
   - Keep owner mismatch, independent business rejection, backend exception,
     and transport/request cancellation as separate branches.
6. Bind source to runtime.
   - Record repository/commit, changed key, artifact, deployment target,
     process revision/start, loaded environment, and config/cache generation.
7. Retest and remediate.
   - Create fresh objects through every supported ingress, verify identity and
     transition, then define migration/quarantine/recreation for stale rows.
   - Run a different-site negative test to detect cross-deployment leakage.

## Evidence Needed

- Creation payload, response, object ID, API schema, and authenticated context.
- Query response plus database/cache value for the same object/version.
- Activation method, status, response body, backend guard/log, and correlation.
- Config-precedence trace and effective runtime value.
- Old/new code or config, commit, build, deployment target, process revision,
  and loaded environment/cache generation.
- Fresh Excel/API positive tests, other-site negative test, and stale-row
  handling result.

## Logs And Files To Inspect

- Create and activate API access logs with request, object, tenant/site/project,
  status, response, and service correlation IDs.
- Effective environment/config dump and config-precedence diagnostics from the
  running backend process.
- Service assignment/validation logs plus repository/database and cache/event
  records for the same object version.
- Source diff, config key history, build manifest, deployment record, process
  revision/start time, and rollback record.
- Fresh Excel/API test captures and the query/activation results for each new
  object.

## Diagnostic Rules

- No user-editable identity field makes server-side derivation high priority;
  it does not prove a hard-coded value.
- A create success does not prove correct ownership, persistence, or activation
  eligibility.
- A projected wrong identity and later activation failure remain correlated
  until a guard, response, or log proves the causal edge for the same object.
- Never infer HTTP method, status, or rejection reason from a URL, toast,
  request name, or `Provisional headers are shown`.
- Separate code constants, environment config, deployment config, database
  settings, cached config, and request-derived identity; record which won.
- A code/config edit and rebuild are not runtime-fix proof. Verify the running
  artifact and effective value, then test fresh objects.
- Old rows may retain the old identity; define their lifecycle explicitly.
- Fail closed with a named identity/configuration error instead of silently
  accepting an unknown or cross-site default.

## Likely Causes

- Source-attributed branch: an M111 deployment loaded an `M115` fixed/default
  identity from code or configuration. Treat this as historical guidance until
  runtime precedence and a diff corroborate it.
- Environment or deployment mapping selected another site's identity even
  though source code contained the intended value.
- Database or cached configuration overrode request/authenticated site context.
- Persistence was correct but query/event/UI projection used stale or
  cross-site data.
- The activation failure was independent of the visible identity mismatch:
  business validation, backend exception, authorization, or transport may have
  failed instead.

## Exclusion Checks

- Do not start from robot, feeder, or physical WRS branches when the first
  observed divergence is an application object's execution-system identity.
- Do not classify the activation failure as browser/network or backend business
  rejection without status, response, and correlated logs.
- Do not call the identity mismatch causal without joining the same object and
  activation guard/reason.
- Do not ask an operator to change a field that the supported schema does not
  expose; first identify the authoritative derivation layer.
- Do not treat a source fix note as deployed proof without running identity and
  a marked post-change test.

## Search Terms

- `WRS 退货计划`
- `执行系统`
- `系统编号`
- `M115`
- `未激活`
- `激活失败`
- `/api/return-plans/{id}/activate`
- `return-plans`
- `Provisional headers are shown`
- `systemId`
- `executionSystem`
- `tenant`
- `site`
- `project`
- `固定值`
- `config precedence`
- `重新构建服务`

## Confirmed Examples

- `m111-pt-0038`: an M111-source screenshot shows one `未激活` row whose
  `执行系统` projection is `M115`; another screenshot shows `激活失败` and
  URL `/api/return-plans/1/activate`. These are confirmed observations only.

## Unresolved Examples

- `m111-pt-0038`: the source attributes the incident to a fixed code/config
  value and says rebuild resolved it. Missing object correlation, request and
  response evidence, persistence, activation reason, code/config diff, running
  identity, and retest prevent confirmation of the causal chain or fix.

## Specialist Routing

- Start with `backend-application` for request identity, configuration
  precedence, persistence, activation guards, and response evidence.
- Add `scheduler-traffic` for WRS return-plan lifecycle and state transitions.
- Add `release-deployment` for build, target, process, and effective-config
  identity.
- Add `vision-media` for exact UI and browser screenshot observations.
