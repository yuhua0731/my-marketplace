# Baffle Raise Pause Completion Ownership And Recovery

source_case: `component-test-pt-0117`
status: runtime diagnostic knowledge for unload-recovery, pause/late gate completion, stale completion state, and next-Move baffle re-raise

## Symptoms

- A baffle robot unload/throw operation fails; after recovery, the next loading/receiving attempt fails because the gate is raised or rises again.
- Failure UI may report `ROBOT_UNLOAD_ERROR`; logs may show unload fault, `Fault -> Recover`, a new Move, then `BeltGateFSM::Up` and `Gate status set to: UP`.
- Source analysis may say pause occurred before gate-up completed and a movement-state-only completion flag was never set.

## Evidence Boundary From `component-test-pt-0117`

- Current source revision 144 reports `2026-05-07 17:21:19`, attributes the defect to pause before gate-up completion, proposes setting completion in the gate-up state, and says `已验证修复`.
- Failure video directly shows D002, M111-WALL-A-2, Location 3-4, `ROBOT_UNLOAD_ERROR`, and `2026-05-07 17:21:37`.
- NXP log at `09:21:09Z` records unload fault reason 3 with sensors A/B 0; at `09:21:19Z`, `Fault -> Recover` seq 541; at `09:21:20Z`, seq 543 starts Move and gate-up.
- Gate-up starts at inner `00:03:20.759`, completes at `00:03:21.462`, and Move exits at `00:03:21.866`. This proves the next Move re-raised the gate and the gate FSM reported completion.
- The log has no readable pause/resume command and no completion-flag value. Binary MQTT payloads are undecoded. It does not independently prove that pause dropped the completion event or that the flag was owned by Move.
- Attached valid Intel HEX embeds commit `952ee812a9db` and build time `May 7 2026 06:53:16`, matching the log, but embeds `V2.0.9-15` while the log prints App version `2.0.8`. It does not prove pre/post-fix role, code structure, or deployment.
- Follow-up video under source heading `已验证修复` shows one D004 test on `2026-05-08 15:42:05` that continues after operator interaction. It is not a same-D002, version-identified, repeated before/after regression.
- The log contains 15,097 `0x6064` SDO upload errors. They are a separate health branch until aligned with gate command/feedback or completion loss.

## Fault Tree

1. Reconcile identity, clocks, and build.
   - Capture robot, wall/grid, error code, local/source time, controller time, seq, App version/commit/build, firmware hash and configuration.
   - Do not merge D002 failure evidence with D004 follow-up evidence without proving binary/config and fixture equivalence.
2. Reconstruct the operational chain.
   - `unload -> unload fault -> pause/recover -> next Move -> gate-up -> receive/load result`.
   - Preserve upstream command ownership and retry/duplicate behavior, not only embedded state transitions.
3. Split actuator state from parent workflow state.
   - Record gate command start, drive/physical completion, `BeltGateFSM::Up` completion, gate event 20, durable completion-flag write, parent state at delivery, and next command decision.
   - `Gate status set to: UP` proves the gate FSM's reported state; it does not prove a separate parent flag was persisted or consumed.
4. Test pause and late-event handling.
   - Pause before, during, and immediately after gate-up completion.
   - Record event enqueue and execution timestamps, state at delivery, old/new flag values, and reconciliation on resume/recover.
   - Late completion must be consumed idempotently or reconciled from durable actuator state before another gate-up is issued.
5. Check stale-state retry.
   - If the next Move raises an already-raised gate, determine whether the gate's physical state, gate FSM state and workflow flag disagree.
   - Verify whether recovery clears, preserves, or recomputes each state and whether duplicate retries are safe.
6. Preserve communication and physical branches.
   - Check gate node 3 command, feedback, heartbeat, position/current, timeout, sensors A/B, product obstruction, belt/gate geometry and mechanical interference.
   - Correlate `0x6064` errors with the event window before making them causal.
7. Reconcile firmware and deployment.
   - A HEX hash or embedded string is build identity evidence, not proof that a robot ran it or that it contains the claimed fix.
   - Require exact diff/commit, build artifact hash, deployment target/time and runtime readback.

## Diagnostic Rules

- Route baffle unload recovery followed by raised-baffle receiving failure, pause during gate-up, missing completion flag, next-Move re-raise, `ROBOT_UNLOAD_ERROR`, or `BeltGateFSM::Up` after recovery here.
- Search for `SortHandlingFSM::Unloading`, `handling error`, `MainController::Fault`, `Fault -> Recover`, `MainController::Idle -> Move`, `BeltGateFSM::Up`, `Gate status set to: UP`, `got gate evt 20`, decoded pause/resume, and the exact seq/build identity.
- Treat gate physical completion, gate-FSM completion, event delivery, durable flag update, parent-state consumption and next-command decision as different checkpoints.
- Prefer actuator-owned durable state: update completion at actuator-state completion and make pause/recovery reconcile late events before retrying.
- Prove the race with enqueue/execute timestamps and flag values. State order and source prose are not runtime chronology.
- A new Move re-raising the gate confirms stale or mismatched state somewhere in the chain; it does not by itself identify which flag or owner is wrong.
- Equal commit/build strings between log and HEX increase association confidence but do not resolve conflicting version labels or deployment role.
- Do not make frequent CANopen position-read errors causal unless they coincide with gate command/feedback loss or alter the completion decision.

## Source-Supported Fix Pattern

- Source proposal: set completion when `BeltGateFSM::Up` completes instead of relying on the parent movement state to receive the event.
- General form: actuator FSM owns durable terminal state; parent workflows observe it rather than owning it.
- Pause/resume and recovery must be idempotent: a late complete event is consumed once, an already-complete actuator is not commanded again unnecessarily, and stale parent flags are reconciled before the next action.
- This packet does not contain the code diff or flag trace, so apply the pattern only after confirming the local implementation has the same ownership defect.

## Competing Branches

- Recovery/task branch: duplicate, stale or out-of-order Move after unload failure.
- Gate CAN/feedback branch: command absent, feedback delayed/lost, heartbeat fault, object read error, or gate event not delivered.
- Sensor/product branch: reason-3 sensors A/B 0, product obstruction or geometry causes unload/reload failure independent of completion ownership.
- Mechanical branch: gate/belt interference or position mismatch leaves the physical gate raised despite logical state.
- Deployment branch: failure and follow-up use different robot, firmware, config or wall geometry.

## Likely Causes

- Source-supported primary branch: pause/recovery crosses the gate-up completion boundary while completion ownership remains in the parent Move state, leaving durable workflow state stale.
- Closely related branch: late gate event is delivered but not reconciled idempotently before the next Move.
- Competing branch: recovery/task logic issues a duplicate or stale Move independently of the completion flag.
- Competing branch: gate command/feedback, sensor/product obstruction, or mechanical state disagrees with the logical gate state.
- Deployment branch: failure and follow-up devices run different binary/config behavior.

## Exclusion Checks

- Do not call pause/completion ownership a log-proven root cause when pause and flag values are absent.
- Do not equate event 20 with a parent completion flag write.
- Do not infer source logic from printable HEX strings or call the attached HEX fixed firmware without deployment evidence.
- Do not treat `已验证修复` or one D004 clip as repeated same-D002 validation.
- Do not infer internal flag state, command ordering or calibrated gate completion from video alone.
- Do not diagnose CAN loss solely from repeated `0x6064` upload errors.
- Do not exclude sensor, product, mechanical, recovery-command or feedback branches without aligned evidence.
- Do not assign this source to OmniFlow/C134 without product evidence.

## Evidence Needed

- Complete pre-fault through next-load controller logs with decoded command payloads and authoritative clock mapping.
- Flag symbol/owner, gate event enqueue/execute trace, old/new values, parent state, physical/drive completion and next-command decision.
- Exact source diff/commit, build log, artifact hash, deployment target/time, runtime version/commit readback and rollback artifact.
- Gate node 3 command/feedback/heartbeat, position/current, sensor A/B and product/geometry evidence.
- Same-device repeated tests at pause offsets before/during/after gate-up plus normal load/unload, duplicate recovery, restart and communication-delay cases.

## Logs And Files To Inspect

- Controller/NXP logs around `SortHandlingFSM::Unloading`, `handling error`, `Fault -> Recover`, seq 541/543, `BeltGateFSM::Up`, event 20 and the next receive attempt.
- Decoded pause/resume or recovery commands with authoritative clock mapping.
- Gate node 3 CAN/drive feedback, heartbeat, position/current and object-read results aligned to the same seq.
- Source diff and trace around gate-up completion, parent Move exit, pause/recovery entry, durable flag write/read and retry decision.
- Firmware artifact hash plus runtime App version/commit/build readback on each failure/follow-up robot.
- Original failure/follow-up videos with robot/wall/time identity and synchronized controller evidence.

## Closure Criteria

- Reproduce the pre-fix failure with one identified robot/build and capture the dropped/misowned completion transition, not only the raised baffle.
- Deploy an identified artifact containing the exact change and prove runtime identity on the target.
- Repeat same-device unload-failure recovery at multiple pause offsets; gate state, durable flag and next-command decision must remain consistent.
- Regress normal unload/load, no-pause, pause after completion, repeated recover, duplicate/late commands, sensor/product error, restart and other robots/walls.
- Execute and verify rollback to the identified prior artifact/config, then redeploy the fixed artifact successfully.
- Keep the conclusion source-supported rather than code-proven until the missing diff/trace/deployment evidence exists.

## Confirmed Examples

- `component-test-pt-0117`: D002 `ROBOT_UNLOAD_ERROR` is followed by recovery and a new Move that starts and completes gate-up. The source attributes this to pause/late completion ownership and provides a separate D004 follow-up clip.

## Unresolved Examples

- `component-test-pt-0117`: pause and completion-flag values are absent from readable logs; attached HEX role/version and D002/D004 deployment equivalence are unresolved; repeated same-device regression and rollback are missing.

## Specialist Routing

- `embedded-software`: primary for actuator/parent FSM ownership, flag lifecycle, event queue and pause/recovery interleaving.
- `vision-media`: failure/follow-up UI identity and visible gate/robot sequence within media limits.
- `scheduler-traffic`: recovery command ownership, duplicate/late Move and retry semantics.
- `can-bus`: node 3 command/feedback, heartbeat and `0x6064` correlation when aligned evidence exists.
