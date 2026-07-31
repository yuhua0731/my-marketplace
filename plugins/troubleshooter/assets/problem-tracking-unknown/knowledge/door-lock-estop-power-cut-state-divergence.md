# Door Lock E-stop Power-cut State Divergence

source_set: `problem-tracking-unknown-pt-0175`
product_context: OmniSort, M141 Sort Control System
status: reproducible command/result/physical-state pattern; root cause and fix unconfirmed

## Symptoms

- A class-1 emergency stop remains active and动力电源 is cut or red.
- The page still exposes or executes a C-door close operation.
- The UI reports `电磁锁上锁失败`.
- A local indicator or operator report says the door/lock is already closed.
- Repeated attempts may generate distinct failure timestamps while the visible
  safety state remains unchanged.

This is a state-layer divergence pattern. It is not, by itself, proof of lock
hardware failure, a stale feedback bit, a timeout, or an EasyBox defect.

## Fault Tree

1. Establish one synchronized timeline.
   - Capture E-stop transition,动力电源 transition, command ID, command
     admission, result code, lock output, physical latch, feedback with
     quality/freshness, local indicator, and UI toast.
   - A command-to-toast interval is only a timeout clue until matched to an
     explicit timer or trace.
2. Validate the safety-state contract.
   - If C-door close is prohibited under E-stop, reject or disable it with the
     interlock reason before reporting hardware failure.
   - If it is permitted, prove the required output and feedback paths remain
     powered and sampled.
3. Split the five state layers.
   - User command admitted or rejected.
   - Lock output energized, blocked, or unavailable.
   - Physical latch open or closed.
   - Controller feedback value plus validity, freshness, timestamp, and epoch.
   - Backend/frontend alarm classification and wording.
4. Map the local indicator.
   - Green can represent local power, output, sensor feedback, or latch state.
   - Do not use color as backend or mechanical truth without a signal map.
5. Inspect feedback acquisition.
   - Check PLC/safety-controller/EasyBox/CAN input, power domain, subscription
     readiness, boot epoch, sequence, and stale-value handling.
   - Power loss should produce `unknown/unavailable` when validity is lost,
     rather than a trustworthy-looking retained value.
6. Inspect timeout, retry, and alarm mapping.
   - Distinguish `interlock_blocked`, `output_unavailable`,
     `feedback_unavailable`, `feedback_timeout`, `feedback_mismatch`, and
     `lock_hardware_failed`.
   - Bind each toast to the command ID and result code that created it.
7. Load the adjacent M141 EasyBox branch only when supported.
   - `m141/knowledge/easybox-power-cycle-safety-state-stale.md` applies when a
     gateway power transition or stale imported-node startup snapshot is
     evidenced.
   - Station similarity alone does not transfer that case's cause or
     `V3.1.4` fix.
8. Close with a safety-state matrix.
   - Test E-stop restored/not restored x动力电源 on/off x door open/closed.
   - For each row, align command, output, physical latch, feedback validity,
     result code, and user-facing wording.

## Evidence Needed

- Frontend event log with exact button, command ID, local gate, and toast
  creation.
- Backend request/result trace with admission, timeout, retry, idempotency, and
  result code.
- PLC/safety-controller/EasyBox/CAN timeline for E-stop, safety relay, lock
  output, lock feedback, door sensor, validity, sequence, and source epoch.
- Wiring and power-domain map for lock actuator, feedback, indicator, and
  safety controller while动力电源 is cut.
- Mechanical latch verification independent of the local light.
- Deployed frontend/backend/PLC/EasyBox versions and alarm-code mapping.
- Written requirement for C-door behavior under active class-1 E-stop.
- Same-condition post-fix matrix and regression result.

## Logs And Files To Inspect

- Search the event window for `一类急停`, `动力电源`, `C门关`,
  `电磁锁上锁失败`, `interlock_blocked`, `feedback_unavailable`,
  `feedback_timeout`, and `feedback_mismatch`.
- Correlate command ID, request ID, result code, retry count, and toast
  timestamp.
- Inspect raw output/feedback values together with validity, freshness,
  timestamp, sequence, and boot epoch.
- Inspect EasyBox/CAN Gateway startup snapshots only when the gateway or safety
  IO domain power-cycled.
- Check whether a retained or delayed old state overwrote a current state after
  subscriptions became ready.

## Diagnostic Rules

- Under active E-stop or动力电源 cut, check safety preconditions and power
  domains before lock hardware.
- Split command admission, output, physical latch, feedback, and alarm wording
  before localizing the fault.
- A steady green local indicator is not equivalent to controller feedback.
- Repeated failure timestamps prove reproducibility, not cause.
- Treat delay as a timeout only after matching it to an explicit timer/trace.
- Invalid feedback must be represented as unknown/unavailable, not as a
  trustworthy stale boolean.
- If the command is prohibited, explain the interlock; if it is permitted,
  preserve and verify the required output/feedback path.
- Do not inherit an adjacent M141 EasyBox fix without matching gateway version,
  power-transition, and startup-state evidence.

## Likely Causes

These are ordered hypotheses, not confirmed causes:

1. UI/backend admits a command that the active safety interlock cannot execute.
2. Lock output and feedback live in different power domains during动力电源 cut.
3. Feedback is unavailable, stale, or invalid but mapped to a generic failure.
4. A command or feedback timer expires and the UI collapses timeout into
   hardware wording.
5. Physical latch, local indicator, and controller feedback represent different
   states.
6. EasyBox/CAN Gateway startup-state reporting is stale, but only if a matching
   power transition or missing startup snapshot is present.
7. Actual lock, sensor, wiring, or mechanical failure after the higher-value
   state-contract branches are excluded.

## Exclusion Checks

- Do not replace the lock from the toast alone.
- Do not call the lock healthy from a green light alone.
- Do not promote narration to raw feedback evidence.
- Do not infer the exact second command from a cropped control.
- Do not call a visible delay a confirmed timeout.
- Do not diagnose network/API without request or transport evidence.
- Do not classify a sorting station as an operator workstation from the word
  `station`.
- Do not apply M141 EasyBox `V3.1.4` as this pattern's fix without matching
  causal evidence.
- Do not claim closure without synchronized same-condition retest evidence.

## Confirmed Examples

- `problem-tracking-unknown-pt-0175`: current source and a fully reviewed
  `18.600s` video show OmniSort/M141 context,动力电源 red, class-1 E-stop
  pink/red, and two `电磁锁上锁失败` notifications at `14:16:37` and
  `14:16:44`. A bright green local indicator and operator/source statements
  say the door is already closed. This confirms the divergence pattern only.

## Unresolved Examples

- `problem-tracking-unknown-pt-0175`: command/output/feedback logs, signal map,
  requirements, versions, root cause, fix, and same-condition acceptance are
  absent. The ten-second interval to the first toast remains a timeout
  hypothesis, and the M141 EasyBox branch remains evidence-conditional.

## Specialist Routing

- `embedded-software`: state machine, command admission, timeout, feedback
  validity/freshness, and alarm semantics.
- `can-bus`: EasyBox/CAN Gateway acquisition when raw gateway/CAN evidence or a
  power transition exists.
- `hardware`: lock/feedback power domains, wiring, local indicator, and latch
  sensor.
- `frontend-application`: exact control, client gate, toast binding, and
  rendered state.
- `backend-application`: request/result correlation, admission, timeout,
  retry, and idempotency.
- `alarm-lifecycle`: distinct toast timestamps, alarm key, repeated
  create/update behavior, and condition-versus-popup state.
- `vision-media`: visible safety state, toast timestamps, local indicator, and
  the limits of camera evidence.
- Add `scheduler-traffic` only if task/reservation evidence appears, and add
  `workstation` only if later evidence proves operator picking-workstation
  integration.
