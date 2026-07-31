# Leisai Lift Homing SDO/PDO Retry

source_set: `m141-pt-0073`
case_count: 1 M141 lift-homing case
status: operational guidance for separating PDO state control, SDO parameter
writes, local transport, physical homing, alarm propagation, and safe retry

## Symptoms

- M141 startup leaves one lift module homed and another unable to home.
- The UI may report no alarm even when lower-layer logs contain fatal motor
  control or communication errors.
- Restart may not recover.
- Logs may contain node-specific `PDO disable failed`, `PDO enable failed`,
  `can_bus_SDO_write()` timeout, or `base_motor_SDO_set_homing_speed()` failure.

## Safety Boundary

- Clear and isolate the lift path; retain E-stop and prevent automatic motion
  while node state, physical position, or homing completion is unknown.
- Never retry motion blindly. Retry only a proven idempotent operation from a
  known safe state.
- A retry must remain bounded, preserve the first error, revalidate drive/node
  state, and surface a terminal failure instead of masking it.

## Fault Tree

1. Establish identity before diagnosis:
   - feeder/site and host/process;
   - physical lift side;
   - controller/CAN channel;
   - node ID, drive identity, firmware;
   - startup request and attempt ID.
2. Rebuild one attempt without collapsing layers:
   - startup request;
   - PDO disable request/result/state;
   - PDO enable request/result/state;
   - SDO object/index/subindex/value and response;
   - homing command, physical movement, sensor/encoder transition, target;
   - completion event, alarm event, and UI display.
3. For PDO disable/enable failure, inspect node state, NMT/statusword,
   heartbeat/EMCY, CAN errors/load, drive readiness, local UDP/parser
   availability, command overlap, and stale response ownership.
4. For SDO timeout, determine whether the request was sent and whether the
   result was a response, abort, late response, no response, bus fault, drive
   state rejection, or software timeout/order defect.
5. If communication/configuration succeeds but physical homing does not,
   inspect direction, obstruction, current/torque, origin sensor, encoder,
   target tolerance, and healthy-side controls.
6. Trace UI silence independently from lower-layer failure: error generation,
   mapping, transport, service commit, alarm creation, and rendering.
7. Assess retry only after the exact failed operation and safe starting state
   are known; close with synchronized failure/recovery evidence and repeated
   identified-build tests.

## Diagnostic Rules

- Preserve the first failed operation. `PDO disable`, `PDO enable`, local UDP,
  physical homing, and SDO parameter write are not interchangeable evidence.
- Scope node IDs by feeder/controller/host; node `15` alone does not identify a
  physical side when separate controllers can reuse IDs.
- Bind each retry to operation, request/attempt ID, state predicate, timeout,
  backoff, and terminal result.
- `Max retries reached: 5` proves exhaustion only for that visible retry site;
  it does not prove process exit, whole-startup failure, or the scope of a later
  retry change.
- `homing complete, target reached` does not clear earlier PDO failures or prove
  that a later SDO setup write succeeded.
- An SDO timeout proves no completion within the software window, not whether
  the request was absent, the frame was lost, the drive rejected it, or the
  response arrived late.
- Compare failed and healthy sides within the same startup using synchronized
  application, CAN, drive, sensor/encoder, and physical-motion evidence.
- Non-recurrence after retry is supporting evidence, not root-cause proof.
  Preserve build/config, raw results, denominator, and induced exhaustion.
- Lower-layer fatal errors plus no UI alarm require a separate alarm-lifecycle
  investigation even when motion later succeeds.

## Evidence Needed

- Raw unfiltered logs from startup request through terminal result for both
  lift sides, with feeder/host/process and attempt identity.
- Physical-side to controller/channel/node/drive mapping.
- CANopen request/response frames, SDO object/index/subindex/value/abort,
  NMT, heartbeat, EMCY, statusword, and bus counters.
- Synchronized encoder/current/torque, origin sensor, target tolerance, and
  identifiable physical motion.
- Exact retry code/config diff, operation scope, safe-state predicate,
  timeout/backoff, deployed build, and terminal alarm behavior.
- Raw repeated before/after tests, including timeout/retry-exhaustion injection.
- Lower-layer event to UI-alarm mapping and delivery trace.

## Logs And Files To Inspect

- `PDO disable failed`, `base_motor_PDO_disable`
- `PDO enable failed`, `base_motor_PDO_enable`
- `incoming UDP connection lost`, `incoming UDP connection recovered`
- `Max retries reached`
- `node_id`, `homing complete, target reached`
- `timeout in can_bus_SDO_write`, `base_motor_SDO_set_homing_speed`
- CANopen NMT, heartbeat, EMCY, statusword, SDO request/response/abort
- origin sensor, encoder, current/torque, target reached, UI alarm event
- Treat `LENGTH_SENSOR_ERROR` and `LOADING_ERROR` as concurrent/cascade clues
  until a causal path is demonstrated.

## Likely Causes

These are open branches, not confirmed causes:

- node/drive readiness or CANopen state-transition timing;
- missing, late, aborted, or unconsumed SDO response;
- CAN physical/load/power/termination or drive communication instability;
- local UDP/parser/process interruption or command/retry ordering defect;
- stale response or attempt ownership across startup transitions;
- physical homing, sensor, encoder, direction, obstruction, or tolerance fault;
- lower-layer error not mapped or delivered to the UI alarm lifecycle.

## Exclusion Checks

- Do not map node `15` to a physical side without feeder/controller scope.
- Do not treat one UDP disconnect as a complete feeder app-layer disconnect or
  as the cause of all PDO/SDO failures.
- Do not infer one causal chain when a screenshot contains PDO failure,
  `homing complete`, and a later SDO timeout without attempt/side boundaries.
- Do not assume a source-reported new five-attempt retry is the existing
  five-attempt PDO-enable loop; require the exact diff and operation.
- Do not call retry an independently verified fix from non-recurrence text
  alone.
- Do not exclude physical/sensor failure solely because communication errors
  exist or `homing complete` appears.
- Do not replace the motor, drive, or CAN hardware from a screenshot alone.
- Do not promote `LENGTH_SENSOR_ERROR` or `LOADING_ERROR` to root cause without
  persistence and causal evidence.
- Exclude the EasyBox stale-safety branch unless emergency, safety-lock,
  rail-power, EasyBox, or gateway state is the stale signal.
- Exclude the M129 torque/physical-limit branch unless torque, obstruction,
  physical-limit, current, or motion evidence exists.

## Confirmed Examples

- `m141-pt-0073`: the source reports one-side homing failure and no UI alarm.
  The reviewed screenshot directly shows node-15 PDO disable failure, five PDO
  enable failures, one UDP loss/recovery pair, `homing complete`, and a later
  SDO homing-speed write timeout. These are confirmed visible records, not a
  confirmed single causal chain.

## Unresolved Examples

- `m141-pt-0073`: the source reports adding five retries and twenty total
  non-reproducing homing tests. Retry target, diff, build, raw retest, failed
  side/node mapping, CAN mechanism, physical state, UI mapping, and root cause
  remain unverified.

## Acceptance Test

On an identified build, test both lift sides repeatedly from controlled initial
states. Preserve one-attempt application/CAN/drive/sensor/motion/alarm traces.
Pass only when normal attempts complete, injected timeouts produce bounded
operation-specific retries and a visible terminal error after exhaustion, no
unsafe duplicate motion occurs, and the healthy side and unrelated M141
startup paths retain their behavior.

## Specialist Routing

- Start with `can-bus` for CANopen request/response, node state, drive response,
  and physical bus evidence.
- Add `embedded-software` for operation ownership, retry semantics, UDP/parser,
  state ordering, and alarm propagation.
- Add `robot-motion` for lift direction, physical homing, sensor/encoder,
  current/torque, and healthy-side comparison.
- Use `vision-media` only for identifiable, synchronized physical/UI evidence;
  an unlabeled static photo is context, not root-cause proof.
