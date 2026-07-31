# Go-To-Target Send Storm Without Completion

## Symptoms

- M123 / Mini Pro appears to leave a shuttle at or near a station while the application repeatedly emits the same go-to-target command.
- The source may name one physical robot while the repeated command targets its opposite-side peer; identity must be reconciled before diagnosis.
- A target request enters its requesting state but never produces the normal success, state-advance, leave, or arrival sequence.
- The repeated log rate may be high enough to create secondary CPU, I/O, or log-volume pressure.

## Confirmed Evidence Pattern

For m123-pt-0142:

- Current Feishu revision 67 says a branch was updated, reports at 16:30:35 that 11MN received a parcel but did not leave, and separately cites repeated K02A17MN target HT0 offset 3.023 commands.
- The physical image shows a parcel in the source-labeled 11MN bay and 17MN adjacent. It has no timestamp or motion sequence and cannot prove parcel ownership or which robot failed to move.
- The UI image selects K02A11MN and displays six green robot labels plus both robots on the map. It does not display a per-robot command state, error, timestamp, or the archived caption's claimed multi-station stall states.
- The 31,457,288-byte decoded application log contains 229,267 lines from 09:18:47.324 through 16:30:39.048 and includes the reported 16:30:35 window.
- Across the full log, 1,901 begin-go-to-target transactions have 1,900 target-success records. Each robot except K02A17MN has equal begin and success counts.
- K02A17MN has 265 target starts and 264 successes. Its unique incomplete request starts at 16:30:17.860 for HT0@3.023.
- That request produces 34,677 identical send-command lines through log end, about 1,636.63 lines per second over 21.188 seconds, with no set-target success, status 133, or pre-arrive marker.
- An immediate same-robot control at 16:29:02.663 receives target success 13 ms later, advances 131 to 133, leaves, and pre-arrives at 16:29:03.610.
- K02A11MN itself loads at 16:29:38, enters leave handling, accepts a trash-bin target after GRID_IS_FULL, and logs leave site at 16:29:39.323.

## Fault Tree

1. Evidence identity and alignment
   - Reconcile source robot, command-target robot, site pair, track, target offset, parcel UUID, mission UUID, and timestamp.
   - Do not merge 11MN physical evidence with 17MN command evidence without a joining identifier.
2. Mission and dispatch selection
   - Confirm production/test mode, selected waiting set, target robot's origin site, parcel assignment, dispatchShuttleInfo, and target load point.
3. Target-request completion
   - Trace request start, one command submission, scheduler/RCS acceptance or rejection, completion callback, state advance, leave, and arrival.
   - Compare the failed request against an immediate same-robot, same-target successful control.
4. Scheduler/RCS or IPC response
   - Inspect setTarget request/response, correlation ID, rejection, timeout, queue saturation, and callback delivery.
5. Robot or transport response
   - Inspect robot receipt, execution, reply, link continuity, and command sequence. Application repetition alone cannot distinguish these mechanisms.
6. Retry and re-entry
   - Check for missing single-flight guard, synchronous callback re-entry, unresolved promise, zero-delay retry, or idempotency failure.
7. Resource amplification
   - Measure event-loop latency, CPU, disk I/O, queue depth, and dropped logs caused by the command storm; treat these as possible secondary effects.
8. Build and recovery closure
   - Identify exact branch, commit, image, config, process restart, recovery action, and repeated production-mode result.

## Diagnostic Rules

- Separate observed robot identity from command-target identity; join evidence by robot, site, track, offset, parcel, mission, request ID, and time.
- A repeated command string is a symptom, not a root cause. Locate the first missing lifecycle edge.
- The normal target lifecycle is request start -> one submission -> accepted completion -> state advance -> leave -> arrival. Mark the earliest absent edge.
- Use per-robot begin/success counts and an immediate same-robot control to distinguish a one-off transaction stall from a broad robot or station failure.
- A request with one begin, thousands of identical sends, and no completion is a command-lifecycle/retry failure pattern even when the lower-layer cause is unknown.
- Retries must be single-flight, idempotent, bounded, backed off, time-limited, and rate-limited in logs.
- Capture scheduler/RCS and robot-side traces before assigning the fault to network, robot motion, CAN, or firmware.
- A newly deployed branch is only correlated until exact build identity and controlled before/after reproduction connect it to the failure.

## Exclusion Checks

- Do not claim K02A11MN failed to leave from this log; its direct lifecycle ends with target success and leave site.
- Do not infer that the UI shows multiple stalled stations; the original screenshot has no such per-cell stall text.
- Do not use scanner EHOSTUNREACH lines from another time as the cause unless the exact target transaction depends on and aligns with that scanner.
- Do not call this a motor, CAN, network, or robot-controller fault without same-window lower-layer evidence.
- Do not treat missing application success as proof that the command never reached or was never executed by the robot.
- Do not call the source-reported branch update causal without commit/build/config identity and regression evidence.
- Do not claim recovery or full duration: the supplied log ends while the send storm is active.

## Evidence Needed

- Central-control request ID and scheduler/RCS setTarget request, response, callback, timeout, and retry trace.
- K02A17MN robot-side command receipt, execution, response, FSM, motion, CAN, and connectivity logs for 16:30:17-16:30:39.
- Exact deployed branch commit, package/image hash, configuration, and process start identity.
- CPU, event-loop, queue, disk, and log-drop telemetry during the storm.
- Timestamped video or synchronized UI snapshot identifying physical robot, parcel ownership, site, and movement.
- Recovery action and repeated production-mode before/after results.

## Logs And Files To Inspect

- Central-control application log: search robot, mission/parcel IDs, target track/offset, begin go to target, send go to target command, set target success, status 131/133, leave, and pre-arrive.
- Scheduler/RCS or IPC trace: search the same request/correlation ID across setTarget request, acceptance/rejection, callback, timeout, and retry.
- Robot-specific log: search command receipt, sequence, target, motion/FSM transition, reply, and reconnect/restart markers.
- Resource telemetry: event-loop lag, CPU, disk I/O, queue depth, dropped logs, and process health during the duplicate-send window.
- UI/image/video: use only for synchronized robot, parcel, site, and physical-motion identity.

## Likely Causes

- A target request remains pending because scheduler/RCS or IPC never returns an accepted completion.
- A completion exists but central control does not consume it because of callback, promise, correlation, or state mismatch.
- A retry path re-enters without a single-flight guard and emits duplicate commands at zero or near-zero delay.
- Robot or transport non-response is possible, but it is not demonstrated without lower-layer evidence.

## Search Terms

- m123-pt-0142
- K02A17MN send go to target command
- target trackName HT0 target offset 3.023
- begin go to target
- set target success
- status change to 131
- status change to 133
- pre_arrive_load_point
- tryToLetOtherSiteShuttleLeave
- dispatchShuttleInfo
- inTestShuttleMode false
- single-flight retry backoff idempotency

## Confidence And Boundary

- High confidence: one K02A17MN target transaction lacks the normal completion and emits an unbounded duplicate command stream.
- High confidence: direct K02A11MN logs do not support the simple claim that it loaded and never left.
- Medium confidence: the stalled physical station-pair state is related to the incomplete K02A17MN dispatch, because source time and command symptom align.
- Unknown: whether the first failure is in central control, scheduler/RCS, IPC/network transport, robot receiver, or callback consumption.
- Unknown: fix, recovery, recurrence, and production release status.

## Confirmed Examples

- m123-pt-0142 confirms the diagnostic pattern: one K02A17MN target start lacks success while an immediate same-robot/same-target control succeeds; the failed request emits at least 34,677 duplicate sends with no state advance.

## Unresolved Examples

- m123-pt-0142 has no confirmed first failing component, root cause, recovery action, code fix, or post-fix production result.

## Specialist Routing

- Start with scheduler-traffic for mission selection, target request lifecycle, correlation, completion, retry, and state advance.
- Add embedded-software for single-flight, callback/promise, FSM, timeout, retry, and logging behavior.
- Add robot-motion and network-infra only when synchronized lower-layer evidence is available.
- Add vision-media to reconcile robot, parcel, station, and physical movement identity.
