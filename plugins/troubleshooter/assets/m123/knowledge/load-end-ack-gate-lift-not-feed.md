# Load Terminal Lifecycle And Lift Feed Gate

source_set: `m123-pt-0134`
case_count: 1 OmniSort M123 Pro lift-to-shuttle load case
status: runtime rule for physical no-feed followed by shuttle no-item

## Symptoms

- A shuttle reports loading failure or `LOAD_NO_ITEM_DETECTED`, but the parcel
  remains physically on the lift/loading conveyor.
- One `load_cmd` sequence is retried, receives a terminal event classified as
  failure, clears the load-wait state, and is followed by no-item handling.
- Feed permission depends on `isWaitForLoadEnd` or an equivalent transaction
  state together with parcel, shuttle/site, error and force-mode predicates.

## Fault Tree

1. Transaction identity
   - robot, site, parcel, active generation, command seq and terminal reply seq
2. Protocol lifecycle
   - command send/retry, command receipt ACK, execution, terminal load-end
     event, application ACK of that event, timeout and hook cleanup
3. Feed permission
   - error list, selected shuttle, site/track validity, parcel arrival,
     `isWaitForLoadEnd`, force mode and evaluated allow result
4. Physical transfer
   - conveyor command, actuator/belt motion, sensor sequence, parcel path and
     robot receipt
5. Downstream projection
   - load failure, no-item error and application/UI status
6. Recovery
   - deployed change, successful transaction, physical transfer and recurrence

## Evidence Needed

- Raw application and robot logs for the same load generation, including every
  send, ACK direction, terminal payload, timeout and cleanup event.
- Protocol schema distinguishing command receipt ACK, terminal load-end event,
  application acknowledgement and robot state values such as `STATE_ACK`.
- One atomic runtime snapshot of every feed predicate, evaluated result,
  selected robot/parcel/site/track and deployed build.
- Conveyor command/response, belt encoder/current and parcel sensor or light-
  curtain timeline synchronized with video.
- A successful same-robot control plus exact code/config identity and repeated
  post-fix transfers.

## Logs And Files To Inspect

- Application/Zigbee: `load_cmd`, robot ID, command `seq`, `reply_seq`, retry
  interval, `END_COMMAND_EVENT`, terminal success/failure, status query,
  `ack_cmd`, hook cleanup and `isWaitForLoadEnd` transition.
- Robot/NXP: command receipt, execution state, load-end reason, packet direction
  and physical load sensor state.
- Conveyor/lift: parcel arrival, selected shuttle, current errors,
  `isShuttleAtSite`, `isWaitForLoadEnd`, force throw,
  `nextAllowConveyorThrowStatus`, feed command and actuator result.
- Media/telemetry: parcel position before command, attempted transfer, robot
  receipt and final state with a readable synchronized clock.
- Deployment: exact `ConveyorV2ForSite` commit/build/config and runtime logs
  proving that version consumed the event.

## Diagnostic Rules

- Model command send, command receipt ACK, robot execution, terminal event,
  application ACK, feed permission and physical transfer as separate stages.
- Correlate every stage by robot, parcel, site, generation, command seq and
  terminal reply seq. A matching `reply_seq` does not imply success when the
  terminal payload is handled as failure.
- Do not relabel an application `ack_cmd` as the missing robot command ACK
  without direction and protocol schema.
- A field named `ACK_TIMEOUT_ERROR` inside a hook/config dump is not an observed
  timeout. Require timer expiry or the actual terminal reason and timestamps.
- Snapshot every feed predicate and result atomically. Static code proves a
  possible gate, not which predicate failed at event time.
- If the parcel remains upstream, treat `LOAD_NO_ITEM_DETECTED` as downstream
  until feed permission, command issuance and physical transfer are proven.
- A same-window status/error response lowers broad robot disconnect, but does
  not prove the load transaction was accepted.
- A later still image proves parcel location only at that timestamp. Use video
  and actuator telemetry to separate no command, gate block, mechanical
  non-motion and attempted transfer failure.

## Likely Causes

- The active load transaction ended with failure and its wait state cleared
  before a physical supply transaction completed.
- One of several feed predicates was false or stale, or the command lifecycle
  and conveyor evaluation used different generations.
- Robot/application message-stage semantics or correlation mishandled a failed
  terminal result, late event or state cleanup.
- Conveyor command or physical transfer failed after permission; this remains
  open when runtime gate and actuator evidence are absent.

## Exclusion Checks

- Do not claim that no ACK of any kind arrived when a matching terminal event,
  status response and application ACK are visible; identify each message role.
- Do not claim ACK timeout from a configured error-name field alone.
- Do not treat `END_COMMAND_EVENT` as successful load completion without its
  success/result payload and physical completion.
- Do not assign `isWaitForLoadEnd` as the first failed gate from static code and
  a post-failure false value alone.
- Do not replace load/no-item sensors solely from `LOAD_NO_ITEM_DETECTED` when
  the parcel remained upstream.
- Do not claim a belt jam from a later still photo without command and motion
  evidence.
- Do not infer recovery from a later overview or robot marker.

## Confirmed Examples

- `m123-pt-0134`: M003R load seq 363926 is sent at 11:50:08.804 and retried
  2.000 s later. A matching terminal event arrives 150 ms after the retry but
  is logged as load-end failure. A status response follows; the hook clears,
  emits application `ack_cmd`, and changes `isWaitForLoadEnd` false before
  `LOAD_NO_ITEM_DETECTED`. A photo 343 s after the reported symptom still shows
  the parcel on the lift/loading belt.
- `m123-pt-0134`: static code requires no errors, valid shuttle/site state,
  arrived parcel, `isWaitForLoadEnd` and non-force mode before enabling feed.
  No incident-time predicate snapshot identifies the first false condition.

## Unresolved Examples

- `m123-pt-0134`: the source says robot loading ACK did not respond, while the
  screenshot also contains a failed matching terminal event, `STATE_ACK` and
  application `ack_cmd`. Raw logs and protocol definitions are required to
  name the failed ACK stage.
- `m123-pt-0134`: raw conveyor data, runtime gate values, synchronized physical
  telemetry, deployed build, exact repair and repeated post-fix result are
  absent. The final root cause and fix remain unknown.

## Specialist Routing

- `scheduler-traffic`: generation/correlation, feed predicate snapshot,
  parcel/shuttle/site ownership and downstream state projection
- `embedded-software`: ACK direction, retry/terminal semantics, hook cleanup,
  timeout evidence and deployed build
- `vision-media`: physical parcel path, transfer attempt and still/video
  timestamp boundary
