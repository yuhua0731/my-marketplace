# M123 Shutdown Stuck From Same-position Destination Message-id Collision

source_set: `m123-pt-0025`
case_count: 1 M123 shutdown-flow messaging case
status: runtime routing rules for M123 shutdown stuck cases where central control and scheduler reuse or conflate reached responses for semantically different destinations at the same physical position

## Symptoms

- M123 / Mini Pro has run shuttle mode for a long time, then the operator clicks shutdown.
- The UI remains in `正在关机`; the shutdown button or shutdown card keeps spinning.
- The source reports no system error before shutdown.
- A station UI may still show scan records, wave summaries, and supply state while shutdown is stuck.

## Fault Tree

1. Confirm shutdown state.
   - In `m123-pt-0025`, the local screenshot timestamp is `2026-04-14 09:20:46`.
   - The right-side shutdown card and bottom status both show `正在关机`.
   - Source says shutdown was clicked at about `09:00`, so the UI had remained in shutdown for roughly twenty minutes.
2. Inspect pre-shutdown alarms.
   - Source says there were no errors before shutdown.
   - Do not start from hardware/power/scanner branches unless logs at the same timestamp add those alarms.
3. Reconstruct central-control destination commands.
   - Source analysis says central control sent the scheduler the same physical position as destinations with different meanings.
   - This is a semantic-correlation problem: one coordinate/location can represent different stages in the shutdown or shuttle flow.
4. Reconstruct scheduler reached responses.
   - Source analysis says the scheduler immediately returned reached and used the same message id / timestamp.
   - Verify whether the response was associated with the wrong semantic destination or treated as a duplicate of an earlier step.
5. Inspect central-control abnormal-flow handling.
   - Source analysis says central control did not handle the same-id reached response correctly.
   - The result was shutdown-flow interruption rather than a visible robot/station alarm.

## Evidence Needed

- Central-control logs around the shutdown click time, especially destination-send, shutdown-state transition, and response-handling lines.
- Scheduler/RCS logs showing destination payloads, semantic fields, physical position, reached response, and message id / timestamp.
- Request/response payloads or TCP traces if log lines do not include correlation ids.
- Task/state DB snapshot showing pending shutdown stage, current destination, and whether a prior destination remained active.
- Code diff for the abnormal-flow fix: id generation, semantic keying, duplicate reached handling, or shutdown rollback.
- Post-fix retest showing shutdown succeeds after the same shuttle-mode precondition.

## Logs And Files To Inspect

- Case body: `cases/accepted/m123/0025-Tz1Vw3PoViVFdqkb3c6cTmENnze-2026-04-14-M123关机失败.md`.
- Local screenshot: `assets/m123-pt-0025/001-image-a1b2243c4b76.png`.
- Search central-control logs for `关机`, `正在关机`, `shutdown`, `目的地`, `destination`, `target`, `同一个位置`, `消息id`, `message id`, `timestamp`, `reached`, `到达`.
- Search scheduler/RCS logs for the same destination position, immediate reached response, and duplicated id/timestamp.
- Compare each destination command by both physical position and semantic purpose; identical position alone is not enough to prove the same command.

## Likely Causes

- Central control sends semantically different destination requests that share one physical position.
- Scheduler returns immediate reached because the robot/system is already at that physical position.
- Message id / timestamp is reused, so central control correlates or de-duplicates the reached response incorrectly.
- Shutdown state-machine lacks an abnormal-flow branch for immediate same-position reached responses.

## Exclusion Checks

- Do not classify this as scanner/RFID from the `未扫条码` UI or archive metadata unless scanner trigger/log evidence lines up with shutdown failure.
- Do not replace power or shutdown hardware unless power-control logs show shutdown command delivery failure.
- Do not route to target-reached ACK timeout unless logs show repeated `ack timeout` or repeated sends of one `target_reached_event`.
- Do not route to locked-robot shutdown unless the UI/logs show a locked robot, manual lock, or explicit shutdown barrier.
- Do not call the message-id mechanism confirmed without raw central-control/scheduler payload or log evidence.

## Confirmed Examples

- `m123-pt-0025`: M123 ran shuttle mode overnight. At about `2026-04-14 09:00`, shutdown was clicked; by `09:20:46`, the UI still showed `正在关机`. Source analysis says central control sent same-position destinations with different meanings, scheduler immediately returned reached using the same message id / timestamp, and central control did not handle that abnormal flow, interrupting shutdown. Source resolution says the abnormal flow was fixed.

## Unresolved Examples

- `m123-pt-0025`: raw central-control logs, scheduler logs, payloads, code diff, and post-fix retest are not local. The durable lesson is the destination semantics / message-correlation branch, with the exact implementation fix still evidence-limited.

## Specialist Routing

- Start with `scheduler-traffic` for destination semantics, scheduler reached responses, command correlation, and shutdown-flow task state.
- Add `embedded-software` for central-control state-machine handling, id generation, duplicate-response handling, and process logs.
- Add `network-infra` only if message delivery or transport duplication/loss is shown.
- Add `vision-media` only to confirm the UI shutdown state and absence/presence of visible alarms.
