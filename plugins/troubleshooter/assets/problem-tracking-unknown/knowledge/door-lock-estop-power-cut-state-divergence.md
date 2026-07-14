# Door Lock E-stop Power-cut State Divergence

source_set: `problem-tracking-unknown-pt-0175`
case_count: 1 C-door lock command/result divergence case
status: runtime routing rules for door-lock failures reported while class-1 emergency stop and动力电源 cut are active

## Symptoms

- A class-1 emergency stop is pressed.
-动力电源 is cut/red on the Sort Control System page.
- The door lock opens automatically and the lock green light blinks.
- Before restoring the class-1 emergency stop, the operator sends a C-door close command.
- The UI reports `电磁锁上锁失败` or door-lock close failure.
- The source says the physical door lock actually locked successfully and the green light became steady.

## Fault Tree

1. Confirm safety-state context first.
   - Class-1 emergency stop is active.
   -动力电源 is cut or red.
   - Controller may still be online enough to display UI state and accept some page operations.
2. Split command result from physical lock state.
   - UI failure can mean command rejected by safety precondition, output unavailable, feedback timeout, or true lock failure.
   - Physical green steady can mean latch state is closed, but it does not prove the controller accepted or sampled the feedback bit.
3. Check whether C-door close is allowed under E-stop.
   - If the operation is not allowed, the alarm should identify the E-stop/power precondition instead of reporting lock hardware failure.
   - If the operation is allowed, the lock output and feedback input must remain valid in the E-stop power domain.
4. Verify feedback mapping.
   - Compare popup timestamp, command timestamp, door-lock output, feedback input, safety relay state, and indicator-light state.
   - Do not use the UI message alone to decide whether the electromagnetic lock failed.
5. Fix wording or state reconciliation.
   - The UI should distinguish command rejected, command timeout, output failure, feedback mismatch, and physical lock failure.

## Evidence Needed

- UI screenshot/video showing E-stop,动力电源, C-door command, and popup.
- Backend/frontend event log for the close-door command and the failure code.
- PLC/safety-controller IO record: emergency stop,动力电源, lock output, lock feedback, and door sensor state.
- Door-lock wiring/power-domain description for E-stop state.
- Post-fix validation showing correct UI wording and state reconciliation.

## Logs And Files To Inspect

- Case body:
  `cases/needs-assets/problem-tracking-unknown/0175-BK30w0PWfiLICnkx7PAc6tsKnae-2026-06-16-一类急停被拍下时-进行关门操作-中控上报提示与实际门锁状态不一致.md`.
- Local video:
  `assets/problem-tracking-unknown-pt-0175/retry-source-GDI1bDLDzoLAlsxMua9cHSfMnTb.mp4`.
- Extracted frames:
  `training/problem-tracking-unknown/evidence-frames/problem-tracking-unknown-pt-0175/frame-000.0s.png`,
  `frame-003.0s.png`,
  `frame-006.0s.png`,
  `frame-009.0s.png`,
  `frame-012.0s.png`,
  `frame-015.0s.png`,
  `frame-018.0s.png`.
- Search terms: `problem-tracking-unknown-pt-0175`, `一类急停`, `动力电源`, `C门关`, `电磁锁上锁失败`, `门锁上锁失败`, `绿灯闪烁`, `绿灯常亮`, `门锁状态不一致`, `Sort Control System`, `2026-06-16 14:16:44`.

## Diagnostic Rules

- Under active class-1 emergency stop or动力电源 cut, start from safety preconditions and power-domain validity before replacing a door lock.
- Treat `电磁锁上锁失败` as an ambiguous UI message until command acceptance, output, feedback, and physical indicator are separated.
- If physical lock indication and UI result disagree, inspect feedback sampling and error mapping in the same timestamp window.
- A correct UI should not collapse command rejection, feedback timeout, and physical lock failure into one hardware-sounding alarm.
- Door-lock behavior under E-stop must be verified against the safety design; do not infer it from normal-power behavior.

## Likely Causes

- Door close command is accepted from the UI while the safety state prevents a normal lock/feedback transaction.
- UI maps an E-stop/power-domain or feedback-unavailable condition to a generic electromagnetic-lock failure.
- Physical lock/latch state and controller feedback state are not reconciled after an E-stop-induced automatic unlock/close sequence.
- Lock feedback is stale, unavailable, or ignored while动力电源 is cut.

## Exclusion Checks

- Do not diagnose lock hardware first when the physical indicator is steady green and the dominant context is active E-stop/power cut.
- Do not diagnose network/API failure without request timeout, disconnected service, or transport evidence.
- Do not use the physical green light alone as backend proof; require IO feedback or controller logs.
- Do not merge with generic startup-power precondition failures unless the symptom is system startup, not C-door lock command/readback divergence.

## Confirmed Examples

- `problem-tracking-unknown-pt-0175`: after class-1 E-stop and动力电源 cut, a C-door close operation was issued before E-stop recovery. Video frames show Sort Control System with动力电源 red and class-1 E-stop pink/red; later frames show popup `电磁锁上锁失败`, timestamp `2026-06-16 14:16:44`. Source says the physical lock had succeeded and green light was steady.

## Unresolved Examples

- `problem-tracking-unknown-pt-0175`: missing backend command log, PLC/safety IO record, lock wiring/power-domain description, raw feedback bit, and post-fix retest.

## Specialist Routing

- Start with `embedded-software` for safety-state, IO, lock output/feedback, and power-domain analysis.
- Add `scheduler-traffic` for command lifecycle, UI operation gating, and alarm semantics.
- Add `vision-media` for video/UI state confirmation.
- Add `workstation` only if later evidence proves this is a workstation door/sensor integration issue.
