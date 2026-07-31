# M141 Motor Alarm Lifecycle Residue After Restart

source_set: `m141-pt-0074`
case_count: 1
status: runtime diagnostic rules for an old-timestamp motor alarm that remains visible after reset/restart

## Symptoms

Use this branch when an M141/M141-2 UI shows an alarm whose occurrence time
predates a reset or restart, especially when the source describes `处理中`,
failed forced close, or an old notification surviving into a later operating
context.

Do not start by assuming either a fresh motor fault or a harmless stale popup.
Answer two questions independently:

1. Is the physical motor/controller condition still active?
2. Is the same logical alarm correctly represented across storage, API, and UI?

## Confirmed Examples

For `m141-pt-0074`, the current source says drive power was cut around `13:42`
and the system restarted at `14:19:03`. At UI time `2026-06-09 14:30:40`, the
original screenshot still shows:

- `异常：电机报错`;
- robot `K22A89MN`;
- voltage `56.88V`;
- occurrence time `2026-06-09 13:42:48`;
- wave `141testgroup02` displayed as `进行中` and older `141testgroup` as
  `ending`.

The source also calls the issue known, says an error in `处理中` cannot be
processed away even by forced close, and says a newer version fixes it. Those
are source claims. No backend row, operation log, code diff, build identity,
motor telemetry, or post-fix retest independently proves the mechanism or
closure.

## Fault Tree

1. **Physical condition remains active**
   - Correlate motor/controller telemetry, expected power state, and commanded
     state before and after the restart.
   - An old occurrence timestamp and one voltage value do not decide this
     branch.
2. **Backend alarm lifecycle remains non-terminal**
   - Follow the stable alarm key and event ID through create, acknowledge,
     processing, recovery-pending, clear, and history state.
   - If the row is still `处理中`, inspect the first failed transition before
     blaming UI cache.
3. **Restart reconciliation is wrong**
   - Determine whether startup restored the same event, recreated it, duplicated
     it, or resurrected a terminal event.
   - Preserve one active event when the condition is still active or unknown;
     clear only after the documented recovery condition.
4. **Acknowledge/force-close semantics are conflated**
   - Separate popup dismissal, acknowledgement, business processing, forced
     close, and physical clear.
   - Record request, response, stored mutation, emitted event, API result, and
     render refresh for each action.
5. **Backend/API/UI divergence**
   - Compare the same event in storage, API response, notification list, and
     popup.
   - Backend terminal with stale API/UI points downstream; backend processing
     points upstream.
6. **Wave/session association leaks**
   - Require a task/wave identifier in the alarm record before assigning the
     alarm to an old or new wave. Simultaneous rows are context, not binding
     proof.

## Likely Causes

Treat these as ordered investigation branches, not confirmed mechanisms:

- backend alarm remains non-terminal across restart;
- startup restores, recreates, duplicates, drops, or resurrects an event
  incorrectly;
- acknowledge/force-close semantics fail to drive the documented transition;
- storage is terminal but API, notification cache, or rendering remains stale;
- task/wave scoping leaks only when an explicit binding field confirms it.

## Diagnostic Sequence

1. Freeze one timeline: physical event, alarm occurrence, reset request, boot
   epoch, startup ready, operator actions, backend transitions, API reads, and
   UI renders.
2. Capture the alarm key and event ID. If either changes across restart, decide
   whether recreation is specified or is a duplicate.
3. Capture current physical state separately from alarm state. Do not clear a
   genuine active fault merely because the process restarted.
4. Exercise close, acknowledge, force-close, and recovery independently; label
   the intended terminal state for each action.
5. Compare storage -> API -> notification list -> popup after every transition
   to find the first divergence.
6. Check wave/session linkage only when an explicit identifier exists.
7. Record software version and fix diff, then repeat the same restart condition
   with both recovered and still-active faults.

## Rules

- An occurrence time older than restart/current time prioritizes lifecycle
  residue; it does not prove physical recovery.
- Restart reconciliation must be idempotent for one stable alarm key/event ID:
  no duplicate, silent disappearance, or resurrection of a terminal event.
- Popup close, acknowledgement, forced close, and physical clear are different
  state transitions unless the product contract explicitly joins them.
- A displayed active wave does not prove the equipment is physically operating
  or that the alarm belongs to that wave.
- Success means the requested transition occurred in storage and propagated to
  API and UI, not merely that an action returned success.

## Evidence Needed

- motor/controller telemetry and expected/commanded power state;
- reset/startup logs with boot epoch and readiness;
- alarm key, event ID, status/history rows, and lifecycle evaluator logs;
- close/acknowledge/force-close request and response plus audit records;
- API payload and frontend request/render trace for the same event;
- task/wave association fields when session leakage is suspected;
- fix diff, release/build identity, deployment proof, and same-condition retest.

## Logs And Files To Inspect

- alarm lifecycle evaluator and service restart logs around occurrence, reset,
  boot-ready, force-close, and current UI times;
- alarm/event database rows and history for one stable key/event ID;
- close/acknowledge/force-close API request and response plus audit records;
- frontend network/polling trace and rendered notification state;
- motor/controller telemetry and expected/commanded power-state records;
- release diff, build manifest, deployment record, and regression report.

Search for `电机报错`, `K22A89MN`, `13:42:48`, `14:19:03`, `处理中`,
`强制关闭`, `关闭告警`, `继续运行`, alarm key, event ID, boot epoch, and
`141testgroup02`.

## Exclusion Checks

- Do not diagnose a fresh motor fault from alarm text or an old timestamp alone.
- Do not treat `56.88V` as proof of health or recovery without limits and
  telemetry context.
- Do not treat `继续运行`, popup close, acknowledgement, or forced close as a
  physical clear.
- Do not infer wave ownership from the visible old/new wave rows.
- Do not claim persistence-store, state-machine, cache, or wave-binding root
  cause without locating the first wrong transition.
- Route to Leisai homing, EasyBox stale safety state, or feeder disconnect only
  when their branch-specific logs or signals are present.

## Unresolved Examples

- `m141-pt-0074`: current motor state, event identity, stored/API lifecycle,
  force-close result, wave association, exact code defect, fixed build, and
  post-fix closure remain unavailable.

## Acceptance Matrix

Prove all of these on the identified fixed build:

1. Recovered condition across restart: one event reaches the specified terminal
   state and disappears from active API/UI without duplication.
2. Still-active condition across restart: one event remains active and is not
   falsely cleared.
3. Acknowledge/dismiss: presentation changes without fabricating recovery.
4. Forced close: documented transition occurs once and propagates through
   storage, API, and UI.
5. Repeated restart/reconnect: no duplicate or resurrection for the same key.
6. New wave/session: no leakage unless an explicit alarm binding requires it.

## Specialist Routing

- Start with `alarm-lifecycle` for state and transition ownership.
- Add `embedded-software` for restart cleanup, persistence, and service logic.
- Add `scheduler-traffic` only for proven task/wave association.
- Add `vision-media` for timestamp and rendered-state evidence.
- Add `robot-motion` only when fresh telemetry indicates an active motor fault.
