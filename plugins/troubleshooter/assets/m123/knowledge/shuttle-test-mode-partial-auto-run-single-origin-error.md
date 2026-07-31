# M123 Shuttle Test Mode Partial Auto-run: Error Visibility And Config-gated Fake Load

source_set: `m123-pt-0151`
case_count: 1 reviewed M123 Mini Pro shuttle test-mode startup case
status: runtime diagnostic rules for per-station first-arrival fan-out, station-error visibility, single-origin fallback, and effective configuration provenance

## Symptoms

- M123 / Mini Pro starts in `穿梭车测试模式`.
- Seven shuttles appear normal and startup reports no visible error, but only a
  subset continuously runs automatic test missions.
- The symptom may begin after force reset/start even when health and homing pass.
- Source may attribute the behavior to `isUpLiftDamperWithLoad`, fake loading,
  or an M123-only configuration difference.

The discriminating question is not whether robot labels are visible. It is
where each shuttle first diverges across startup, station error visibility,
test-order creation, fake/real load, mission completion, and next arrival.

## Reviewed Evidence Pattern

- Relevant run:
  - force reset at `2026-06-08 17:52:10.042 +08:00`;
  - system start at `17:52:18.917`, HTTP 200 at `17:52:18.928`;
  - all seven online/idle and none offline at `17:53:28.566`;
  - all seven start and complete homing; system reaches running at `17:53:34.621`.
- Post-start mission counts through `18:49:34`:
  - `K02A11MN`: 491 pre-arrivals, mission creates, and mission sets;
  - `J42A58MN`: 487 pre-arrivals, mission creates, and mission sets;
  - `J42A67MN`: two pre-arrivals and one successful mission;
  - `K02A17MN`, `K02A19MN`, `J42A60MN`, `J42A59MN`: one pre-arrival and no mission.
- Site-2 ordering:
  - error set at `17:53:34.674`;
  - K02A11MN creates a mission at `.675`;
  - service receives the error at `.679`;
  - K02A17MN sees it and skips at `.755`.
- Site-1 ordering:
  - error set and J42A58MN mission create at `.767`;
  - J42A67MN creates a mission at `.783`;
  - service receives the error at `.785`;
  - K02A19MN, J42A60MN, and J42A59MN see the error and skip at
    `.841`, `.851`, and `.904`;
  - J42A67MN completes its one mission at `17:53:39.957`, then sees the error
    and skips on its next arrival at `17:53:41.057`.
- Every stopped branch records
  `site has errors: ["FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS"], try empty loop`,
  then `has single origin point, skip send empty loop`, then an empty
  `shuttle errorReturn`.
- A pre-reset control window shows all seven shuttles creating and completing
  fake load/unload mission cycles before all seven later hit the same error/skip.
  This excludes static robot or track capability as the primary differentiator.

## Configuration Evidence Boundary

- Current source says `isUpLiftDamperWithLoad=false` is required to pretend
  loading and estimates M123 had been changed to `true` for testing.
- A later UI image directly shows `M123-SITE-1`, timestamp
  `2026-06-22 20:01:57`, key `isUpLiftDamperWithLoad`, value `是`, and a notice
  that system parameters can only be edited while shut down.
- The incident log contains zero occurrences of the key. It does contain fake
  load/unload messages, but no code/build proves which predicate produced them.
- Therefore the June 22 value, source estimate, and fake-load log text must not
  be combined into a confirmed June 8 config root cause or verified fix.

## Fault Tree

1. **Incident identity**
   - Join reset, start, site, robot, mission, config, process/build, and UI time.
2. **Robot availability**
   - Online/idle, offline list, registration, heartbeat, voltage, and command path.
3. **Startup and homing**
   - Homing start/success by track and transition to running.
4. **Initial mission fan-out**
   - First arrival and mission create/set/finish by robot, track, and site.
5. **Station error publication/visibility**
   - Error generation/set, service receipt, state commit, and guard evaluation
     are separate edges.
6. **Single-origin fallback**
   - Empty-loop eligibility, reason-coded rejection, terminal state, wake, and retry.
7. **Config-gated load policy**
   - Effective value, site scope, source, consumer process/build, shutdown/reload,
     and exact predicate.
8. **Recovery and release closure**
   - Error clear, all-shuttle mission cycles, arrival-order permutations,
     exact build/config, and repeated no-recurrence tests.

## Diagnostic Rules

- Compare every shuttle across `online -> homed -> first arrival -> station
  error visible -> mission created -> mission set -> load -> mission finish ->
  next arrival`. Fleet-level health cannot prove mission-loop participation.
- Preserve millisecond ordering between conveyor error `set`, upstream/service
  `receive`, and each arrival guard. Producer state is not automatically
  consumer-visible state.
- A shuttle that gets exactly one mission between error set and receipt is a
  race/control witness, not an exception to ignore.
- If one shuttle per site continuously runs, test site-local first-arrival and
  state ownership before robot hardware, track, network, or random selection.
- `single origin` fallback must return a named outcome and bounded recovery. It
  must not silently remove the shuttle from future test missions.
- Record error owner, scope, reason, creation, receipt, clear condition,
  terminal result, and wake/retry behavior.
- For `isUpLiftDamperWithLoad` or any behavior-changing config, record the
  effective value at event time for every site, config source, read time,
  process/build, mutability, restart/reload, and consuming predicate.
- Do not infer config value from `fake load success` text or a later UI image.
  Require exact code/build mapping plus effective config and before/after run.
- Close with per-shuttle counts after repeated force-reset/start tests under
  relevant config values and arrival-order permutations.

## Evidence Needed

- Complete per-shuttle startup and mission lifecycle counters.
- Station error set/receive/commit/clear timeline with stable site and operation IDs.
- Exact `single origin` empty-loop predicate, result contract, and retry path.
- Incident-time effective config dump for both sites and every consuming process.
- Config schema, source precedence, edit audit, shutdown/restart evidence, code
  predicate, commit, package/image hash, and deployment identity.
- Repeated all-seven-shuttle tests before and after the claimed change.

## Logs And Files To Inspect

- Startup: `reset-system-force`, `system/start`, `health check success`,
  `offlineShuttles`, `handleHomingStart`, `handleHomingSuccess`,
  `isAllShuttleHomingSuccess`, `System transitioned to state: "running"`.
- Fan-out: `pre_arrive_load_point`, `auto create mission`,
  `set mission successfully`, `finish mission with result`, robot ID, track,
  site, mission ID, and first/last occurrence.
- Error lifecycle: `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS`,
  `set errorCode by server`, `receive-conveyor-error`, `site has errors`,
  `has single origin point`, `skip send empty loop`, `shuttle errorReturn`.
- Config/load: `isUpLiftDamperWithLoad`, `fake load success`,
  `fake send load success command`, `effective config`, config source, process,
  build, shutdown, restart, and reload.

## Likely Causes

- A startup force-clear station error becomes visible after initial arrivals,
  splitting otherwise healthy shuttles by site-local ordering.
- The error branch attempts an empty loop, then single-origin eligibility rejects
  it without a path that returns the shuttle to automatic mission generation.
- A config-gated fake-load policy may alter this branch, but its incident-time
  value and causal predicate remain unconfirmed.

These are separate layers. The runtime starvation mechanism is directly
evidenced; the upstream configuration cause is not.

## Exclusion Checks

- Do not diagnose offline/registration when all expected robots are online/idle
  and the offline list is empty.
- Do not diagnose homing when every track aligns origin and running is reached.
- Do not infer continuous operation from static UI label colors.
- Do not use a later `isUpLiftDamperWithLoad=是` screenshot as incident config.
- Do not infer config `false` from a fake-load message without code/build mapping.
- Do not call the source proposal applied or fixed without an edit/restart and retest.
- Do not collapse error set, receipt, guard, fallback, and recovery into one event.
- Do not start with network, CAN, motor, or power when a within-log control shows
  all the same shuttles executing missions.
- Keep separate from far-end homing gates, forced-discharge helper dispatch, and
  loaded-shuttle-not-leaving branches.

## Confirmed Examples

- `m123-pt-0151`: all seven shuttles pass health/homing. K02A11MN and
  J42A58MN continuously run; J42A67MN slips through once before station-error
  receipt; four others immediately hit the error plus single-origin skip.

## Unresolved Examples

- `m123-pt-0151`: incident config, exact consumer code/build, intended startup
  error lifecycle, applied config change, restart, and all-seven retest are absent.

## Specialist Routing

- Start with `scheduler-traffic` for startup fan-out, station error visibility,
  mission counters, single-origin fallback, and retry/wake behavior.
- Add `embedded-software` for effective config, process/build identity, config
  consumption, restart/reload, and station state-machine transitions.
- Add `vision-media` to preserve exact UI timestamps/values while preventing
  later screenshots and label colors from becoming incident-state proof.
