# OmniSort Startup Power Precondition And Delayed Feedback

source_set: `problem-tracking-unknown-pt-0172`
case_count: 1
product_context: OmniSort / M137 / M137-SITE-1
status: runtime guidance for startup requests issued while required动力电源 is
absent, stale, unknown, or changes during startup

## Symptoms

- Source says动力电源 was intentionally cut before startup.
- Source says startup remained clickable and a generic power-state message
  appeared only after tens of seconds.
- A Sort Control System frame shows red动力电源 and `开机中`
  simultaneously.
- Displayed page time and `开始时间` may be far apart while robots remain
  initializing.
- Other UI power-related fields can look nonzero or green, so signal identity
  and freshness are not self-evident.

## Fault Tree

1. **Define the startup contract.**
   - Name every required predicate, authoritative producer, acceptable age,
     unknown-state policy, blocker priority, response code/message, and timing
     SLO.
   - “Immediate” is a requirement intent until the product SLO is explicit.
2. **Capture one state vector.**
   - Record raw动力电源, rail voltage/current, controller, feeder, E-stop,
     robot readiness, mode, sample timestamps/versions, quality, and expected
     state on one clock.
   - A red UI indicator is display evidence, not raw IO proof.
3. **Trace the transaction.**
   - Correlate UI intent, request ID, API receipt, authoritative snapshot,
     guard evaluation, acceptance/rejection, state transition, side effects,
     timeout/cancellation, terminal response, and rendered state.
   - A screenshot of `开机中` does not prove clickability or backend
     acceptance.
4. **Separate UI and backend gates.**
   - UI disabled state reduces operator error.
   - The backend is authoritative and must reject direct, replayed, or stale
     requests before entering STARTING or issuing effects when a required
     predicate is absent/unknown.
5. **Test freshness and TOCTOU.**
   - Validate from one fresh/versioned snapshot rather than a previously
     rendered value.
   - Distinguish power absent before request from power lost after acceptance.
     The latter requires a safe abort and a different terminal reason.
6. **Test reason selection.**
   - When power, E-stop, controller, feeder, or robot readiness are invalid
     together, return a deterministic primary reason or complete blocker set.
   - Do not allow a downstream generic timeout to mask an already-known
     precondition.
7. **Localize state incoherence.**
   - Red动力电源 together with nonzero rail V/I or green controller/feeder may
     represent different power domains, stale samples, mapping defects, or
     valid independent signals.
   - Prove topology, source, sample time, and consumer before assigning
     frontend, backend, cache, gateway, PLC/EasyBox, wiring, or hardware cause.
8. **Close with a matrix, not one happy path.**
   - Prove fail-fast rejection, safe mid-start abort, restored-power startup,
     repeatability, idempotency, and rendered/backend convergence.

## Diagnostic Rules

- Model startup as a reason-coded transaction, not a button animation.
- Evaluate all required predicates from one authoritative fresh snapshot.
- Fail closed on absent, stale, unknown, or contradictory safety-critical
  state according to the documented product contract.
- Backend rejection must precede STARTING state and side effects when the
  invalid predicate is already known.
- Never infer command acceptance from `开机中`; require API response and the
  first durable transition.
- Never infer click-to-error latency from page time minus `开始时间` until the
  field semantics and request identity are proved.
- Treat a delayed generic power message as downstream feedback until the exact
  guard/timeout path is traced.
- Do not equate动力电源, rail voltage/current, controller power, feeder power,
  and E-stop without a power-domain/signal map.
- Use a specified latency SLO; do not invent a numeric definition of
  “immediate.”

## Evidence Needed

- UI event/disabled-state trace with click time, request ID, rendered state, and
  source build.
- Startup API request/response and backend guard/state-machine logs.
- Raw动力电源 and related PLC/EasyBox/IO/CAN/gateway samples with timestamp,
  version, quality, cache age, and topology.
- Orchestrator timer, cancellation, side-effect, terminal-reason, and
  idempotency records.
- Event/popup record for the reported generic message.
- Product requirement for predicates, reason priority, exact response, and
  latency SLO.
- Code diff, deployed identity, configuration, and repeated acceptance results.

## Logs And Files To Inspect

- Search UI/backend logs for `request_id`, `startup`, `开机中`,
  `动力电源`, `power_state`, `sample_time`, `version`, `quality`,
  `guard`, `reject`, `timeout`, `cancel`, `side_effect`, and
  `terminal_reason`.
- Search power/safety telemetry for source channel, expected state, rail
  voltage/current, controller, feeder, E-stop, freshness, and contradictory
  snapshots.
- Search operator-visible output for `无动力电源`, `接触急停后启动`,
  `请检查机器人电源状态`, and stale `开机中`.

## Likely Causes

- Missing, late, or wrongly ordered backend startup precondition guard.
- UI enablement not synchronized with the required state.
- Stale/unknown/incorrectly mapped power-state sample.
- A race between render, request validation, state transition, and power loss.
- Downstream timeout or blocker-priority logic masking the first violated
  predicate.

These are branches, not confirmed causes.

## Exclusion Checks

- Do not claim the control was clicked/clickable or the API accepted from a
  screenshot alone.
- Do not claim a 606-second click or error delay from page time and
  `开始时间` alone.
- Do not treat a red indicator as raw IO or identify implementation ownership
  from color.
- Do not treat nonzero rail V/I as proof that the required动力电源 predicate
  was valid; first map the domains.
- Do not diagnose intentional power absence as a spontaneous hardware failure.
- Do not exclude signal-acquisition hardware, wiring, PLC/EasyBox, or gateway
  until raw samples and topology are available.
- Keep repeated rail-power alarm lifecycle, pause/reboot readiness, door-lock
  E-stop divergence, and shutdown completion gates on separate routes.
- Do not claim a fix without deployed identity and the full acceptance matrix.

## Confirmed Examples

- **pt-0172:** current source says startup remained clickable after an
  intentional动力电源 cut and later produced a generic power-state message.
  The M137 Sort Control System frame at `15:15:53` shows red动力电源,
  green `启动`, `开机中`, displayed `开始时间 15:05:47`,
  `57.71V/4.9A`, and four gray/`初始化` robots.

## Unresolved Examples

- **pt-0172:** the click/API path, exact timing, `开始时间` semantics, raw
  power signal, state freshness, power-domain mapping, side effects, blocker
  priority, implementation, repair, and retest are unavailable.

## Acceptance Matrix

1. **Power absent before request:** UI prevents accidental startup and a direct
   API request returns the specified no-power reason within the product SLO;
   no STARTING state or startup side effect occurs.
2. **Power stale/unknown/disconnected:** fail closed with a distinct
   reason/quality record; do not reuse an old good sample.
3. **Power lost during startup:** safe abort, cancel outstanding effects/timers,
   converge to a terminal state, and report the mid-start loss rather than the
   pre-request reason.
4. **Power restored:** require a fresh valid snapshot, then complete normal
   startup and readiness without stale rejection.
5. **Multiple blockers:** deterministic reason priority or complete blocker set
   across power, E-stop, controller, feeder, and robot readiness.
6. **Direct/replayed/concurrent requests:** backend enforcement, idempotent
   outcome, no duplicate effects, and no orphan `开机中`.
7. **Repeated cycles:** UI, API, backend state, telemetry, and terminal message
   converge on every absent/restore/drop cycle.

## Specialist Routing

- Start with `embedded-software` for authoritative state, guard order,
  safety predicates, freshness, and state-machine behavior.
- Add `scheduler-traffic` for request lifecycle, timers, cancellation,
  idempotency, blocker reason, and terminal outcome.
- Add `hardware` for power-domain topology and raw IO/PLC/EasyBox signal
  provenance.
- Add `vision-media` for original UI state.
- Add `network-infra` only when transport or state-propagation evidence
  identifies that branch.
