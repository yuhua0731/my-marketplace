---
name: backend-application
description: Use when diagnosis involves backend APIs or services, request/response evidence, tenant/site/project identity, service defaults or hard-coded configuration, database/cache persistence, business-object ownership, state-transition validation, idempotency, or source-build-runtime divergence.
---

# Backend Application Specialist

## Focus

- request schema, authenticated identity, and operation correlation
- tenant, site, project, system, and business-object ownership
- configuration precedence and effective runtime values
- controller, service, repository, database, cache, and projection boundaries
- state-transition guards, authorization, validation, and idempotency
- HTTP status, response body, application logs, and error propagation
- source, build, deployment, process, and runtime configuration identity

## Investigation

1. Bind one transaction to stable IDs and timestamps.
   - Record request ID, object ID, caller, tenant/site/project, endpoint,
     payload, response status/body, service log correlation, and UI operation.
   - Keep create, persist, query, activate/update, and render operations
     separate even when the UI presents them as one workflow.
2. Reconstruct identity and configuration precedence.
   - Compare request fields, authenticated context, tenant/site mapping,
     environment variables, config files, database settings, code defaults,
     cached values, and fallback branches.
   - Name the authoritative owner and read back the effective runtime value.
     A source file or intended environment value is not runtime proof.
3. Trace the business object end to end.
   - Follow normalized request -> validation -> service assignment ->
     persistence -> cache/event -> query API -> UI projection.
   - Compare the same stable object ID at each boundary. A UI row proves a
     projection, not the stored row or the assignment branch that produced it.
4. Trace the failing state transition independently.
   - Capture transition preconditions, current object version/owner/state,
     guard result, database mutation, emitted event, response, retry, and
     rendered outcome.
   - A wrong field and a later failed transition are correlated until the
     response, guard, or log proves the causal link.
5. Verify source-build-runtime identity.
   - Record repository, branch, commit, config revision, artifact, target,
     process start, loaded environment, cache generation, and rollback path.
   - Treat rebuild/restart/deploy statements as claims until the running
     process and effective config are read back.
6. Close with positive and negative tests.
   - Create a fresh object through every supported ingress path.
   - Verify persisted identity, query projection, intended transition, retries,
     and cleanup.
   - Test another tenant/site/project to prove that the correction does not
     leak a new fixed value across deployments.

## Diagnostic Rules

- Absence of a user-editable field raises the priority of service-side
  defaults and identity derivation; it does not prove a hard-coded value.
- A successful create call proves acceptance only after the response and
  resulting object ID are correlated. It does not prove correct ownership,
  persistence, or later transition eligibility.
- Do not infer an HTTP method, status, or backend rejection reason from a URL,
  toast, request name, or `Provisional headers are shown`.
- Do not call an owner/system mismatch the cause of activation or update
  failure until the same object ID and a guard, response, or log connect them.
- Separate code constants, environment config, deployment config, database
  settings, cached config, and per-request derivation. Record which layer won.
- Treat source conclusions and repair notes as claims unless code/config diffs,
  running identity, and post-change tests corroborate them.
- Existing objects may preserve stale ownership after a fix. Test a fresh
  object and define explicit migration, quarantine, or cleanup for old rows.
- Prefer fail-closed validation with a named identity mismatch over silently
  accepting an unknown/default owner.

## Output

- transaction and object-identity timeline
- configuration-precedence matrix with effective values
- first divergent boundary and evidence strength
- confirmed facts, source claims, inferences, exclusions, and unknowns
- exact corrective scope, migration handling, and rollback conditions
- positive/negative runtime acceptance checks
