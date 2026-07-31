# Recover Command Protocol Success Without Operational Recovery Proof

source_set: `m123-pt-0130`
case_count: 1 M123 Pro recovery-transaction mismatch case
status: runtime rules for a successful `recover_cmd` ACK/terminal result whose
device, business, and physical postconditions are not proven

## Symptoms

- An operator starts recovery after a loading/no-item fault.
- The UI reports recovery success, but the source says the equipment does not
  recover and a later event reports `系统检测到未知异常`.
- Central-control logs show a matching command ACK and
  `END_COMMAND_EVENT.result:true`.
- The available transaction log does not show the post-recovery robot status,
  cleared error set, resumed task, or physical behavior.

## Evidence Boundary

For `m123-pt-0130`, current-source revision 53 and the original image pixels
support this sequence:

1. At `11:50:15.819-15.820`, M003R reports
   `LOAD_NO_ITEM_DETECTED`, `check load fail`, and status `81 -> 81`.
2. At `11:50:15.822`, central control sends recovery sequence `363939` for
   `LOAD_NO_ITEM_DETECTED`; M003R is logged as `STATUS_FAULT`.
3. Another already-arriving error event is processed at
   `11:50:15.824-15.825`, again leaving status `81 -> 81`.
4. At `11:50:15.831-15.832`, a matching command ACK with
   `reply_seq:363939` clears the ACK timer.
5. At `11:50:16.135-16.136`, a matching `END_COMMAND_EVENT` carries
   `result:true`; the framework logs `M003R recover result: success`.
6. At `11:50:16.138`, a manual-error/status handler is called with key
   `M003R-LOAD_NO_ITEM_DETECTED`. Its name alone does not prove whether the
   fault was cleared, retained, or merely projected.
7. At UI time `11:51:05`, the event page shows
   `系统检测到未知异常`.

The `check load fail` and `81 -> 81` lines precede the successful terminal
event. Do not rewrite them as a fresh post-END failure. The source statement
that the equipment did not recover is a field claim; no synchronized physical
media or robot-side postcondition log is attached.

The first UI image's generated caption says `机器人复位失败`, but the original
pixels show `机器人装货失败`. Pixel evidence takes precedence over the caption.

## Fault Tree

1. **Wrong transaction or stale event**
   - Correlate operator action, robot, site, original error, recovery
     generation, `seq`, `reply_seq`, and timestamps.
   - Separate the pre-command error events from events generated after the
     terminal result.
2. **Transport/protocol succeeds, device postcondition fails**
   - ACK proves receipt/correlation.
   - `END_COMMAND_EVENT.result:true` proves the endpoint's declared terminal
     result under an unknown protocol contract.
   - Require robot error-set and FSM transition evidence before calling the
     device recovered.
3. **Device recovers, central-control business state remains stale**
   - Inspect error registry, task/queue ownership, parcel/load transaction,
     reservations, and alarm projection under one recovery generation.
4. **Backend state converges, UI projects premature success**
   - Trace the exact backend event used by the popup and require it to depend
     on operational postconditions, not only ACK or terminal result.
5. **Original load/no-item condition remains**
   - Diagnose package presence, load sensors, light curtain, lift feed, and
     robot load FSM only when incident-specific evidence supports that branch.
   - Recovery failure alone does not identify the original fault's root cause.
6. **Later unknown exception is a separate event**
   - Link it to M003R, sequence `363939`, and the same recovery generation
     before using it as causal proof.

## Diagnostic Rules

- Model recovery as distinct checkpoints: request acceptance, command ACK,
  terminal result, device error clear, device FSM/telemetry transition,
  central-control state convergence, physical behavior, and UI projection.
- A matching ACK and successful terminal event exclude a narrow
  no-response path; they do not prove operational recovery.
- Never use pre-command fault lines as proof that a fault persisted after a
  successful terminal event. Require post-END timestamps and state values.
- A handler/function name is not a state transition. Record its input, branch,
  state mutation, persisted result, and emitted event.
- Match recovery by site, robot, original error, recovery generation,
  `seq`/`reply_seq`, and monotonic event order.
- Treat UI handling values such as `IGNORE` as event-record actions unless code
  proves they represent device recovery.
- Keep the original `LOAD_NO_ITEM_DETECTED` investigation separate from the
  recovery-contract investigation.
- Compare with a successful same-robot recovery using the same firmware,
  central-control build, error code, and physical starting condition.
- Accept recovery only when the original error is absent, robot state has left
  fault, the business transaction has converged, physical behavior is
  consistent, the UI reflects authoritative state, and repeated retests pass.

## Ordered Checks

1. Export raw central-control and robot logs from before the operator action
   through the later unknown exception.
2. Identify the popup request/correlation ID and map it to recovery generation
   and sequence `363939`.
3. Decode ACK and `END_COMMAND_EVENT.result:true` semantics from the exact
   deployed protocol/firmware.
4. Capture pre/post robot error set, FSM/status, sensor inputs, and motion.
5. Capture central-control error registry, task/queue/parcel state, cleanup
   mutations, and emitted UI events.
6. Open the `11:51:05` event detail and prove or disprove same-transaction
   linkage.
7. Inspect popup success code and require the operational postcondition.
8. Reproduce with synchronized logs/video, then validate the exact deployed
   change with repeated success and failure-path tests.

## Logs And Files To Inspect

- Current-source revision 53 and its three image tokens.
- `assets/m123-pt-0130/retry-image-001-NODIbKEckol9wixpVfwcbj3anZg.png`
- `assets/m123-pt-0130/retry-image-002-SlK4bBLfSogH9uxEEvocvPXCnSh.png`
- `assets/m123-pt-0130/retry-image-003-MXRPb8vi6ooiwTxMqZJcmekynDh.png`
- Raw replacements should cover `M003R`, `seq:363939`,
  `reply_seq:363939`, `recover_cmd`, `END_COMMAND_EVENT`,
  `LOAD_NO_ITEM_DETECTED`, error-set/FSM changes, task/queue cleanup, popup
  correlation, and the `11:51:05` unknown exception.

## Likely Causes

These are diagnostic branches, not confirmed causes:

- Protocol terminal success is weaker than the operational postcondition.
- Robot error/FSM state does not clear even though the endpoint returns
  success.
- Robot state clears but central-control task/error/parcel state remains stale.
- UI renders success from ACK/terminal completion before authoritative state
  converges.
- The later unknown exception is a separate transaction.

## Exclusion Checks

- Do not diagnose a total M003R communication outage in the narrow command
  window when matching ACK and terminal messages are present.
- Do not claim the load fault persisted after END from the pre-END
  `check load fail` and `81 -> 81` lines.
- Do not claim the robot internally recovered from
  `END_COMMAND_EVENT.result:true` without a defined contract and post-state.
- Do not call this a pure UI bug without the popup request/event mapping and
  authoritative backend state.
- Do not infer a load sensor, light-curtain, feed, or mechanical root cause
  from `LOAD_NO_ITEM_DETECTED` alone.
- Do not link the later unknown exception causally without its detail and
  transaction identity.
- Do not use the later wall/grid watcher change or the M004L timeout notice as
  M003R recovery proof.
- Do not use the generated caption's `机器人复位失败`; the pixels show
  `机器人装货失败`.

## Evidence Needed

- Raw central-control/zigbee and M003R logs covering the full recovery window.
- Protocol definition for ACK, terminal result, and error-clear semantics.
- Pre/post robot error set, FSM/status, sensor, and motion telemetry.
- Popup request/event mapping and central-control cleanup code path.
- Opened detail for the `11:51:05` unknown exception.
- Synchronized physical video and exact deployed firmware/service builds.
- Fix diff/config change plus repeated positive and negative retests.

## Confirmed Examples

- `m123-pt-0130`: sequence `363939` receives a matching ACK and a successful
  terminal result. The source says physical recovery failed and the UI later
  shows an unknown exception, but the screenshot does not contain post-END
  robot-state proof. The durable lesson is to require operational
  postconditions after protocol success.

## Unresolved Examples

- `m123-pt-0130`: robot post-state, physical behavior, popup correlation,
  unknown-exception linkage, original no-item cause, deployed correction, and
  repeated retest all remain unresolved.

## Specialist Routing

- Start with `scheduler-traffic` for recovery generation, business-state
  cleanup, task/queue convergence, and UI projection.
- Add `embedded-software` for protocol semantics, robot fault/FSM transitions,
  and postcondition reporting.
- Add `vision-media` to read UI/log pixels and synchronized physical media
  without promoting generated captions or still images beyond their evidence.
