# Startup Power Absent Delayed Prompt

source_set: `problem-tracking-unknown-pt-0172`
case_count: 1 Sort Control System startup precondition case
status: runtime routing rules for startup attempts where动力电源 is already absent
but the system enters `开机中` and only reports a power-state problem later

## Symptoms

- Operator cuts动力电源, then clicks startup.
- Startup action is accepted and the UI enters `开机中`.
- Only after tens of seconds does the system report a generic power-state problem such as `接触急停后启动，该问题发生。请检查机器人电源状态`.
- Expected behavior is immediate startup failure with a specific no-power prompt.

## Fault Tree

1. Confirm power state before startup.
   - In `problem-tracking-unknown-pt-0172`, screenshot time is `2026-06-12 15:15:53`.
   - Sort Control System overview shows station `M137-SITE-1`, `动力电源` red, `启动` green, and command state `开机中`.
2. Check whether invalid startup was accepted.
   - If动力电源 is red, the startup button/API should block immediately or return a specific no-power response.
   - Entering `开机中` means the command likely passed the first gate.
3. Separate precondition failure from downstream timeout.
   - A delayed `请检查机器人电源状态` message is late failure feedback.
   - It does not prove the startup path handled the missing-power precondition correctly.
4. Verify both UI and backend gates.
   - Frontend button disabled state prevents accidental clicks, but backend startup API still needs the same power-state validation.
5. Keep the source of power state explicit.
   - Determine whether `动力电源` comes from IO, CAN/EasyBox/gateway, cached state, or frontend display state before assigning implementation root cause.

## Diagnostic Rules

- If `动力电源` is already red before startup, diagnose startup precondition gating before hardware repair.
- The expected UX is immediate no-power feedback, not a long `开机中` wait.
- Treat delayed generic power-state errors as downstream failure after an invalid command was accepted.
- Inspect frontend button enablement, backend startup API validation, state cache freshness, and the power-status source.
- Require logs/code or a retest before claiming whether the defect is frontend, backend, state-cache, or IO/gateway reporting.

## Evidence Needed

- Frontend event trace around button click and disabled-state calculation.
- Backend startup API request/response and state-machine logs.
- Power-status source trace: IO/CAN/EasyBox/gateway/raw telemetry and cache age.
- Alarm/event table row for the delayed final error.
- Post-fix retest showing immediate failure when动力电源 is absent and normal startup when power is restored.

## Logs And Files To Inspect

- Case body:
  `cases/needs-assets/problem-tracking-unknown/0172-GrLywkNehibKkNkTw5TcQdB1nZe-2026-06-12-在动力电源未恢复时点开机-未及时给出对应提示.md`.
- Screenshot:
  `assets/problem-tracking-unknown-pt-0172/retry-image-001-Et3pbZrLCotpzPxOMgoc1wtPnNd.jpg`.
- Search terms: `动力电源`, `开机中`, `开机按钮`, `无动力电源`, `接触急停后启动`, `请检查机器人电源状态`, `M137-SITE-1`, `2026-06-12 15:15:53`.

## Likely Causes

- Missing or late startup precondition check for absent动力电源.
- Frontend button enablement not bound to power-state readiness.
- Backend startup API accepts command and waits for downstream safety/power state failure.
- Stale or delayed power-state cache between hardware/gateway/backend/frontend.

## Exclusion Checks

- Exclude repeated rail-power alarm lifecycle unless `导轨供电电源1/2异常` event floods are present.
- Exclude robot discovery/MQTT root cause unless startup failure is dominated by missing robot discovery or heartbeat logs.
- Exclude hardware fault as the main issue when the test deliberately cut power and the product expectation is immediate no-power feedback.
- Do not finalize product/project assignment from Sort Control System screenshot alone.

## Confirmed Examples

- `problem-tracking-unknown-pt-0172`: source says startup can be clicked while动力电源 is cut off and only tens of seconds later reports `请检查机器人电源状态`. Screenshot shows `动力电源` red and `开机中` on Sort Control System at `2026-06-12 15:15:53`, station `M137-SITE-1`.

## Unresolved Examples

- `problem-tracking-unknown-pt-0172`: exact implementation root cause is unknown because no frontend/backend logs, startup API trace, power-source telemetry, delayed error screenshot, code diff, or post-fix retest is local.

## Specialist Routing

- Start with `embedded-software` for startup state machine, power-state source, and safety/precondition checks.
- Add `scheduler-traffic` for command lifecycle and long-running startup flow.
- Add `vision-media` for UI screenshot/state confirmation.
- Add `network-infra` only if later evidence shows stale state propagation or service communication delay.
