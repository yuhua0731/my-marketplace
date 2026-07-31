# Full-Box Recovery Slow Move And Effective-Parameter Ordering

## Symptoms

- Mini Plus locked-sowing workflow encounters a full target grid; after check-complete/recover, the robot travels toward the exception mouth at an abnormally low effective speed.
- Central command fields look plausible, yet robot `MOVE_EVENT` position/speed and completion duration indicate slow motion.
- The anomaly follows a previous move's pre-arrival/terminate/ACK transition and immediate start of a new move.

## Evidence Boundary From minisort-test-pt-0052

- Direct command screenshot: `M004L`, `seq 984`, target `2.42`, `speed 4`, `acc 3.2`, `dec 3.2` at `14:28:42.675+0800`; ACK at `42.681`.
- Direct robot screenshots: initial position about `4.997`; sustained `MOVE_EVENT` speed near `-0.055/-0.056`; a 4.364-to-4.189 change over 3.117 seconds is approximately `0.0562` units/s.
- Direct state screenshot: new `Move`, `cmd_pos 2420000mm`, `seq 984`, target `2420mm`; inner move-start-to-terminate interval is approximately 45.715 seconds. A 2.577 m path over that interval is approximately `0.0564 m/s`, consistent with `MOVE_EVENT`.
- Direct profile screenshot: PDO and SDO entries are both `4753`, 41.467 ms apart. It does not expose timezone, object/index, write result, readback, conversion, or later overwrite.
- Source-authored whiteboard claims that pre-arrival leaves a stopping slow speed, and parameter update/movement-start ordering lets that slow value remain effective for the next move. Source solution says delayed-call `move` parameters should apply after movement-start.
- The whiteboard/solution are hypotheses, not captured runtime chronology. No raw full logs, code diff/build, deployment, or post-fix test confirms cause or repair.
- The 27.84-second video was fully decoded, but camera pan/tracking, no robot label/timestamp/scale and no known-good comparison prevent independent speed measurement.

## Fault Tree

1. Reconcile workflow, identity and clocks.
   - Record station/library, full-box mission, operator recovery action, robot ID, move sequence and target.
   - Align central `+0800`, profile timestamp, robot inner clock, uptime and video; do not assume an eight-hour offset without proof.
2. Quantify effective movement.
   - Use position delta and duration, then compare with `MOVE_EVENT` speed and target completion.
   - Do not compare command `speed 4` and event `0.056` numerically until units/scaling are documented.
3. Trace the command end to end.
   - `business recovery -> central command/seq -> ACK -> robot parse/queue -> state entry -> parameter update -> drive write/readback -> movement-start consumption -> effective velocity -> progress -> completion`.
   - One plausible payload and ACK do not prove robot effective state.
4. Reconstruct prior-terminate/new-move ordering.
   - Preserve preceding event 19, terminate, ACK, idle, new move call, position update, speed write, movement-start enqueue/consume and first progress sample.
   - Instrument enqueue and execution times, not only log-print order.
5. Prove or reject stopping-speed overwrite.
   - Capture effective speed before/after pre-arrival, new parameter application and movement-start.
   - Compare event-order permutations or add an A/B guard that applies parameters after movement-start without changing values.
6. Validate PDO/SDO semantics.
   - Record object/index/sub-index, source writer, units/conversion, write result, readback and subsequent writers.
   - Equal numeric values exclude only a visible value mismatch in the captured pair.
7. Check competing speed-limit branches.
   - Safety/obstacle/limit state, localization quality, current/torque limit, brake behavior, drag and mechanical constraint.
8. Close with deployed evidence.
   - Tie exact code/commit/build/firmware and deployment to repeated before/after full-box recovery.
   - Regress normal moves, pre-arrival transitions, other exception-mouth routes and unaffected robots/sites.

## Diagnostic Rules

- Use distance/duration plus `MOVE_EVENT` to confirm effective speed independently of command labels.
- Preserve move sequence and prior-state transitions; timing bugs often cross a terminate/new-start boundary.
- A normal-looking central payload lowers central-generation priority but does not prove transport, units, parsing or effective motion parameters.
- Equal PDO/SDO values do not disprove ordering, overwrite, wrong object, conversion, failed write/readback or another writer.
- Source diagrams and red screenshot annotations are claims; raw timestamped events and effective readback outrank them.
- Video without fixed reference, identity, clock and scale cannot quantify robot speed or correlate the event.
- A fix is only proven by exact deployed code/build plus cause-directed post-fix and regression evidence.

## Evidence Needed

- Raw central/Zigbee, robot, motion-module, PDO/SDO and analyzer logs for the complete window with authoritative clock mapping.
- Command and event units/scaling/sign semantics; move target and effective velocity readback.
- Prior terminate, new move, callback enqueue/execution, parameter update, drive write/readback and movement-start consumption timeline.
- PDO/SDO object/index/sub-index, writer, return status, readback and subsequent overwrites.
- Safety, obstacle/limit, localization, current, torque, brake and mechanical-state telemetry.
- Exact module path, code diff/commit, firmware/build, deployment target and rollback.
- Repeated before/after full-box recovery plus normal-route regressions with calibrated speed/target acceptance.

## Logs And Files To Inspect

- Central/Zigbee: `move_cmd payload`, `seq`, `position`, `speed`, `acc`, `dec`, ACK and exception-mouth mission ownership.
- Robot/motion: `MOVE_EVENT`, `MovementProgress`, `Move::Exit`, `MainController::Idle -> Move`, `cmd_pos`, `MOVE START`, events 2/15/19, parameter callbacks and effective-speed state.
- Drive: `pdo profile velocity`, `sdo profile velocity`, object/index, write ACK, readback and later writers.
- Search terms: `Mini Plus`, `M004L`, `格口满箱`, `检查完成并恢复`, `异常口`, `seq 984`, `seq 982`, `14:28:42`, `14:29:28`, `target 2420mm`, `-0.056`, `4753`, `位置预到达`, `移动开始事件`, `停止时的慢速`, `延时调用move`, `event ordering`, `parameter overwrite`, `effective velocity`, `readback`.

## Likely Causes

- High priority: prior stopping/deceleration speed overwrites or outlives the new move's requested speed because parameter update and movement-start events execute in the wrong order.
- High priority: delayed callback or event queue applies the correct value to the wrong lifecycle phase, then another state transition supersedes it.
- Possible: PDO/SDO target object, conversion, write acceptance/readback or later writer differs despite two equal displayed 4753 entries.
- Possible: safety/localization/current/torque/mechanical limiting creates the same effective-speed symptom.
- Possible: central/robot unit or parse semantics differ even though the visible payload fields look plausible.

## Exclusion Checks

- Do not use generated alt-text year or caption `机器人速度为5`; direct pixels show approximately -0.055/-0.056.
- Do not declare central control fully correct from one truncated command screenshot.
- Do not compare command 4 and event 0.056 as the same unit without documented conversion.
- Do not treat equal PDO/SDO 4753 values as effective-state or timing proof.
- Do not treat the whiteboard as raw chronology or confirmed root cause.
- Do not quantify M004L speed from the panning video alone.
- Do not exclude safety/localization/current/torque/mechanical limiting without telemetry.
- Do not merge with full-box trigger-count CAN mapping or locked-sowing quantity branches when the symptom is physical movement speed.
- Do not call delayed parameter application a verified fix without exact deployment and post-fix acceptance.

## Confirmed Examples

- `minisort-test-pt-0052` confirms a `seq 984` path with effective motion around 0.056 units/s for approximately 45.715 seconds after a prior terminate/new-move transition. It confirms the diagnostic pattern, not the source-proposed ordering root cause.

## Unresolved Examples

- `minisort-test-pt-0052` lacks raw complete chronology, units, effective readback, drive-object identity, code/build/deployment proof, competing-limit telemetry and post-fix regression.

## Specialist Routing

- `embedded-software`: state/event ordering, parameter overwrite, PDO/SDO mapping/write/readback and effective motion state.
- `scheduler-traffic`: full-box recovery mission, command/target/seq/ACK and central-to-robot ownership timeline.
- `vision-media`: identity/clock/scale limits and calibrated before/after visual acceptance.
