---
name: frontend-application
description: Use when diagnosis involves operator-console or web UI state, conditional rendering, mode-specific visibility, stale or missing panels, frontend stores/selectors, socket events, or a code diff whose runtime and deployed behavior must be proven.
---

# Frontend Application Specialist

## Focus

- event receipt versus client state versus rendered projection
- mode- and role-specific render predicates
- sibling panels that show different views of the same operation
- stale, hidden, empty, or uncleared UI state
- source/build/runtime identity for frontend changes

## Checks

1. Name the exact missing or stale surface. Do not collapse toast, history,
   result, quantity, status, and detail panels into one "UI display."
2. Trace one stable operation ID through backend acceptance, transport/socket
   receipt, normalization, store mutation, selector/derived value, render
   predicate, component props, DOM output, and reset/cleanup.
3. Snapshot every predicate input at event time with type and source. For
   mode-dependent JSX, build a truth table for values such as `autoScan`,
   `isPackage`, `currentModeInfo.type`, `modeType`, `locked`, and data presence.
4. Read static diffs directionally. A new conjunct narrows a predicate; it
   cannot by itself prove that a previously excluded case became enabled.
   Require surrounding branches, exact base/head revisions, runtime values,
   and the deployed bundle before assigning cause or fix.
5. Keep shared data visibility separate from mode-specific semantics. Reusing
   a barcode/result component does not justify showing order-group-only lock
   quantity or mutating another mode's state.
6. Treat success toasts and visible history as evidence that a client path ran,
   not proof of backend persistence or every downstream projection. Compare the
   exact data source and correlation ID used by each surface.
7. Verify the effective frontend artifact: source commit, build manifest,
   chunk/hash, service worker/cache state, load time, and runtime revision.
8. Retest a mode matrix with positive and negative controls, refresh/reconnect,
   repeated operations, two panes/stations when relevant, and reset/cleanup.

## Evidence Boundaries

- A screenshot is one rendered state at one time; it does not prove the prior
  failure or post-change behavior unless those phases are identified.
- Generated captions and source titles are claims when they name root cause or
  repair.
- A code screenshot proves visible text only, not file identity, execution,
  runtime values, deployment, or causal effect.
- Do not exclude backend or device branches merely because one frontend
  surface updated; another surface may use a different event or data source.

## Output

- exact failing surface and operation identity
- frontend data/render pipeline with first missing transition
- predicate truth table and mode-semantic boundary
- source/build/runtime identity
- evidence-separated conclusion, exclusions, and unknowns
- focused mode-matrix and cache/deployment acceptance tests
