# Robot Direction Configuration Migration And Collision

source_set: `m111-pt-0057`
case_count: 1 M111 / M123Pro cross-project robot migration incident report
status: runtime rules for direction semantics, configuration provenance,
fail-closed traffic release, causal discrimination, and two-layer verification

## Symptoms

- A robot moved from another project, layer, or central-control environment
  collides or moves in an unexpected direction after add/import/replacement or
  startup.
- Walking direction or receiving/throwing orientation is reported opposite to
  the destination expectation.
- The destination control version may not expose the same direction fields as
  the source environment.
- A power cycle or robot re-add does not clearly reconcile persisted direction
  state.

## Evidence Boundary

- A source statement that direction was reversed and caused a collision
  prioritizes this branch; it does not prove incident-time values, trajectory,
  causal order, or root cause.
- `Direction` is not one field. Walking forward/reverse,
  receiving/throwing orientation, physical heading, map/lane direction,
  station-side convention, command sign, and motor polarity require explicit
  names and reference frames.
- Add-robot UI wording does not identify the authoritative owner or storage
  location. Direction may be stored in central control, robot nonvolatile
  state, another service, or more than one layer.
- Missing UI/API capability proves an observability/control gap, not an actual
  mismatch.
- Damaged anti-collision hardware is reported impact consequence, not evidence
  of the initiating configuration or software mechanism.

## First Response

1. Stop shared traffic and preserve robot identity, source/destination project,
   layer/station, map/config revision, pose/heading, current task, reservations,
   command, expected/current direction fields, control builds, and event time.
2. Read back each required direction field from its authoritative consumer;
   do not trust default UI display, shipment label, reboot, or source-project
   configuration alone.
3. If any value is missing, stale, unreadable, ambiguous, or mismatched, inhibit
   motion with a named error. Do not silently apply a default.
4. Under an approved isolated or restrained procedure, test walking and
   receiving/throwing semantics separately at low speed with explicit expected
   physical motion.

## Fault Tree

1. **Incident identity and timeline**
   - Correlate robot IDs, source/target environment, add/import/replacement,
     restart, traffic release, command, localization, physical motion,
     collision, emergency stop, and damage.
2. **Direction semantics/reference frame**
   - Normalize every direction field, coordinate frame, station side, robot
     heading, command sign, and physical output before comparing values.
3. **Configuration provenance and persistence**
   - Record source value, destination expectation, current robot value,
     authoritative owner, write/readback path, persistence, revision, and any
     migration transformation.
4. **Version/schema/feature skew**
   - Compare central-control builds and all add/import/replace paths.
   - Determine how missing fields, defaults, unsupported schemas, stale values,
     and downgrade/upgrade are handled.
5. **Fail-closed release barrier**
   - Central control must expose/set/read back the required fields.
   - The robot or authoritative runtime must independently compare current and
     expected direction before motion and stop with an explicit error on
     mismatch or unknown state.
6. **Alternative collision branches**
   - Keep map/heading transform, localization pose, scheduler path/reservation,
     obstacle handling, command interpretation, embedded output, motor/wiring
     polarity, and mechanical interference open until one timeline
     discriminates them.
7. **Durable closure**
   - Verify both barriers separately with valid match, each mismatch,
     missing/stale/unreadable value, restart, add/import/replace, and
     downgrade/upgrade tests.
   - Then run approved isolated motion, staged shared traffic, repeated
     collision-free cycles, stop-behavior checks, and recurrence monitoring.

## Likely Causes

Use these as candidate branches only:

- A migrated robot carries a persisted direction value incompatible with the
  destination expectation.
- Source and destination central-control versions expose or default direction
  fields differently.
- Add/import/replace workflows do not perform authoritative readback and
  expected/current reconciliation.
- Commissioning releases traffic without an isolated direction and
  receiving/throwing sanity test.
- A different map, localization, scheduler, command, drive, or mechanical
  mechanism creates the same symptom.

## Diagnostic Rules

- Treat robot migration as a versioned configuration migration, not only a
  hardware replacement.
- Preserve each direction semantic and reference frame explicitly.
- A reported power-loss-persistent value remains live until authoritative
  readback proves otherwise; reboot is not reset proof.
- Only an exact, fresh, validated expected/current match may pass the traffic
  release gate.
- Central-control configuration/readback and robot-side mismatch-stop are
  independent defenses; test both.
- Source analysis may prioritize the branch but cannot exclude alternatives.
- Use an approved isolated low-speed test before shared traffic after any
  migration, replacement, configuration write, version change, or restore.
- Close only with exact builds/configs, fault-injection results, staged motion,
  collision-free cycles, explicit stop behavior, and recurrence evidence.

## Evidence Needed

- Robot IDs, source/target project/layer/station, map/config revisions,
  physical pose/heading, and timestamped collision geometry.
- Before/after authoritative exports for walking direction,
  receiving/throwing orientation, expected value, current value, owner,
  persistence, and readback.
- M123/Mini Pro and M111/Mini Plus central-control build identifiers,
  schema/default rules, UI/API captures, and add/import/replace transaction
  records.
- Scheduler/RCS reservations/path, robot command, localization/pose,
  robot-motion, obstacle, emergency-stop, and collision-window logs.
- Original collision/damage media and approved isolated direction-test media.
- UI/API barrier and robot-side mismatch-stop implementation, negative tests,
  staged traffic test, repeated cycles, and recurrence window.

## Logs And Files To Inspect

- Central-control add/import/replace audit records and direction-field
  set/readback payloads.
- Robot persisted configuration and runtime effective-configuration dumps
  before migration, after add, after restart, and after version change.
- Map/layer/station configuration and expected direction/reference-frame
  definition.
- Scheduler/RCS command, reservation, occupancy, path, and release records.
- Localization, pose/heading, robot-motion command/actual, safety-stop, and
  obstacle/collision logs.
- Original scene/video/damage evidence and staged commissioning/retest record.

## Exclusion Checks

- Do not call direction mismatch the confirmed root cause from a source
  narrative alone.
- Do not blame field operation alone when the system can silently accept
  hidden, missing, incompatible, or unreadable direction state.
- Do not call embedded motion control defective until expected, configured,
  commanded, and actual directions are compared in one frame.
- Do not exclude map/heading, localization, scheduler, command, motor/wiring,
  obstacle, or mechanical branches merely because direction is named.
- Do not infer storage ownership from an add-robot UI.
- Do not treat reboot, re-add, or a default display as proof of state change.
- Do not call UI parity or a proposed mismatch check a fix without independent
  readback, fault injection, safe stop, staged traffic, and recurrence proof.

## Confirmed Examples

- `m111-pt-0057`: revision `365` confirms that the source reports an M111
  startup collision after M123Pro robot migration, damage to two
  anti-collision posts, reversed walking/receiving-throwing direction, a
  source-side add-robot/persistence analysis, and two proposed barriers:
  Mini Plus add-robot direction configuration and robot-side
  current-versus-expected mismatch stop.

## Unresolved Examples

- `m111-pt-0057`: no robot IDs, event geometry, direction exports, authoritative
  owner, control builds, incident logs/media, implementation, fault injection,
  staged retest, or recurrence evidence confirms the mismatch, collision
  mechanism, or either proposal as a deployed fix.

## Search Terms

`M111`, `M123Pro`, `Mini Plus`, `Mini Pro`, `跨项目换车`, `机器人迁移`,
`行走方向`, `接抛货方向`, `运行方向相反`, `方向配置不一致`,
`中控添加机器人`, `断电保存`, `当前运行方向`, `预期运行方向`,
`报错停止`, `防撞柱撞坏`, `traffic release`, `direction readback`,
`configuration migration`, `fail closed`.

## Specialist Routing

- Start with `scheduler-traffic` for identity/config versions, add/import
  records, expected/current reconciliation, release gate, reservations, and
  incident timeline.
- Add `robot-motion` for direction/reference-frame normalization and
  expected/configured/commanded/actual physical motion comparison.
- Add `embedded-software` only when the configuration and command are correct
  but actual motion or robot-side mismatch-stop behavior is wrong.
- Add `vision-media` only when original collision, damage, or controlled
  direction-test media exists.
