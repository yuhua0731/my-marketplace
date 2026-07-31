---
name: release-deployment
description: Use when diagnosis involves CI or Jenkins jobs, offline update packages, wrong component or project selection, package manifests, deployment targets, update-script success semantics, version provenance, or missing build metadata.
---

# Release And Deployment Specialist

## Focus

- CI job, repository, branch, commit, and build-parameter identity
- WCS/RCS and frontend/backend package separation
- offline package basename, manifest, payload, and target mapping
- transfer, installation, activation, rollback, and success criteria
- component-owned version metadata such as `git_info.json`
- post-deployment route, API, and version verification

## Checks

- Record the intended tuple before building: product, project, component,
  frontend/backend layer, repository, branch/tag, commit, package type, target,
  and deployment directory.
- Compare that tuple with the generated basename, embedded manifest, unpacked
  payload, transfer command, executed filename, update-script component label,
  running process/static bundle, and reported version. Stop before deployment
  on any identity mismatch.
- Treat CI green status and an update script's success line as execution-state
  evidence only. Success for the wrong component is failure for the requested
  deployment.
- Require machine-readable package identity and validate it again on the target
  before activation. Similar WCS/RCS or frontend/backend names must never be
  selected by a loose substring or an unchecked default.
- Establish ownership of every displayed version field before comparing it.
  Compare frontend provenance with frontend bundle metadata and backend
  provenance with backend/API metadata; do not compare unlike components.
- For missing `git_info.json` or equivalent metadata, inspect generation,
  package inclusion, target extraction, permissions/path, API read, and UI
  rendering as separate stages.
- A metadata file visible in one CI workspace does not prove it exists in a
  different component's package or deployed filesystem.
- When one page works and another route is blank, capture the browser network
  request, response/status/body, console error, backend endpoint log, and exact
  deployed metadata. Do not classify it as whole-site or network failure from
  the blank page alone.
- When configuration behavior is tested after an update without restart,
  record installed artifact/commit and running process start time/commit as
  separate identities. A code screenshot or named fix commit is not deployment
  proof. Restart or activate deliberately, read back the effective build and
  config/derived-state versions, and run rollback plus failure-path regression
  before claiming the fix is active.
- Close only after an independent post-deploy check confirms intended package
  identity, running component/version, required routes/APIs, and rollback or
  restart behavior where applicable.

## Output

- intended and observed deployment identity tuples
- first mismatch stage and evidence strength
- package/target/version provenance matrix
- confirmed, claimed, inferred, excluded, and unknown branches
- exact pre-deploy guards and post-deploy acceptance checks
