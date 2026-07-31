# Locked Robot Blocks System Shutdown

## Symptoms

- MiniSort Pro / OmniSort runs in self-test or no-scan loading mode.
- One or more robots are locked before shutdown.
- The operator clicks system shutdown, but the system does not complete shutdown.
- UI may remain alive and continue showing robot/system states.

## Fault Tree

1. Confirm this is a shutdown workflow/state issue.
   - Correlate the operator click, UI request/response, backend request ID, and shutdown-state transition.
   - A responsive UI proves only that the frontend/session remains available; it does not prove the backend accepted shutdown.
2. Check robot lock state.
   - Identify locked robot IDs, lock owner/reason, persistence or lease/TTL, and whether the lock is manual, test-mode, reservation, or safety state.
   - Determine whether locked robots are excluded from dispatch but still counted in all-robots-stopped/parked/offline barriers.
3. Check robot state consistency.
   - Compare lock state, registration state, availability, current mission, target, and park/stop acknowledgement for each robot.
   - Treat `初始化`, offline, emergency, mission-held, and locked as separate states until logs show their relationship.
4. Check product behavior policy.
   - Verify the specified behavior: reject with a named blocker, safely release eligible locks and park, or enter a documented safe forced-shutdown path.
   - A silent wait is a product/observability defect even when the lock is a valid safety precondition.
5. Validate the fix by reproduction.
   - Cover no lock, one locked robot, multiple locks, stale lock, initializing robot, offline robot, and repeated/idempotent shutdown requests.
   - Verify terminal state or a bounded, actionable rejection; confirm locks/reservations are neither leaked nor released unsafely.

## Evidence Needed

- Backend shutdown logs from the exact click time.
- UI/API request ID, response, retry, timeout, and operator-visible message.
- Robot lock/unlock event logs, lock owner/reason/lease, locked robot IDs, and caller.
- Robot registration, availability, mission, stop/park acknowledgement, and lock timeline.
- Shutdown state-machine or scheduler barrier logs naming every unmet precondition.
- Product requirement for shutdown behavior when robots are locked.
- Post-fix retest showing either completed shutdown or a clear actionable prompt.

## Logs And Files To Inspect

- Search for `shutdown`, `关机`, `lock`, `locked`, `unlock`, `robot lock`, `M002L`, `parking`, `park`, `disable`, `state`, `barrier`, and `system shutdown`.
- Inspect scheduler/task logs, robot state service logs, lock-state storage, and UI action request logs around the shutdown click.
- Screenshot evidence is useful for visible state; backend logs are required to identify the exact blocking code path.

## Likely Causes

- Locked robot remains counted in an all-robots-stopped/parked/offline barrier while the lock prevents the required transition.
- A stale lock, reservation, mission ownership, or initialization state prevents stop/park acknowledgement and has no bounded timeout/recovery.
- MiniSort Pro does not define or implement lock-aware shutdown behavior for self-test/no-scan mode.
- UI submits shutdown but the backend rejects or waits without surfacing the blocking robot and precondition.

## Exclusion Checks

- Do not exclude power-control failure solely because the UI is responsive; lower its priority until logs prove shutdown reached the power-off command.
- Exclude generic robot offline branch unless the locked robot is also disconnected or heartbeat-lost.
- Exclude CAN/embedded root cause until logs show command delivery, state-machine, heartbeat, or actuator errors.
- Exclude normal shutdown delay only after checking whether the same robot remains locked/initializing across the waiting period.
- Do not remove the lock-state precondition from the diagnosis; this case is about shutdown under locked-robot state.
- Do not infer lock state from a grey `初始化` badge. The case screenshot has no lock indicator and is byte-identical to a separate registration-failure case.
- Do not promote the source title's `代码逻辑问题` or the source analysis to a confirmed code path without shutdown logs, code/diff, and a post-fix retest.

## Confirmed Examples

- `minisort-test-pt-0065`: source says MiniSort Pro self-test mode locked other robots, ran for 2 minutes, then shutdown at `2026-05-06 15:29` failed. Source analysis names `M002L` and unsupported lock handling. The `16:07:55` screenshot separately shows a responsive UI and `M002L` as grey/initializing; it does not show lock state or shutdown acceptance.

## Unresolved Examples

- `minisort-test-pt-0065`: shutdown request/response, lock owner/event, barrier trace, exact code path, intended policy, fix, and post-fix retest are unavailable; the exact screenshot is also used by `m002-pt-0066`, whose separate registration evidence warns against equating `初始化` with lock.

## Specialist Routing

- `scheduler-traffic`: shutdown barriers, lock state, parking/dispatch state, system mode.
- `embedded-software`: only if backend logs show robot state-machine or command execution failure.
- `vision-media`: UI screenshot interpretation and visible robot/system state.
