# M111 Gate Alarm Mapping And Offset-Homing Completion

## Symptoms

- A deliberate gate-up or gate-down failure reaches RCS as `未知错误` or only
  as `END_CMD_TIMEOUT_ERROR`, instead of the direction-specific gate alarm.
- A stalled gate is declared homed during startup and downstream MOVE is
  released without the expected home-gate alarm.
- The expected source-specified leaf codes are `GATE_UP_FAILED=0x0A02`,
  `GATE_DOWN_FAILED=0x0A01`, and `HOME_GATE_ERROR=0x0506`.

## Fault Tree

1. Contain motion and make fault injection safe: clear the travel corridor and
   retain E-stop access before removing motor power or blocking an actuator.
2. Determine the active gate phase: homing, up, down, recovery, or a downstream
   command that is merely reporting a timeout.
3. Recover the low-level gate-node event and trace its identity through event
   generation, transport, backend mapping, and RCS rendering.
4. Establish the node map from the same boot. In the reviewed run,
   `GATE=node 3` and `MOVE=node 1`; node-1 `0x6064` failures therefore do not
   establish a gate fault.
5. For offset homing, verify origin input, offset command, target position
   within tolerance, and a fault-free hold. Origin input is only a phase
   boundary.
6. Keep startup and MOVE inhibited if the gate has not reached the offset
   target or faults before downstream release.

## Diagnostic Rules

- `未知错误` is an alarm-presentation symptom, not a physical root cause.
  Recover the expected leaf code before selecting a hardware or control branch.
- Verify the same code at every boundary. A low-level fault followed by
  `END_CMD_TIMEOUT_ERROR` does not prove that the leaf error was mapped or
  rendered correctly.
- Map node identity from the current boot before interpreting CANopen records.
  Do not assign node-1 position-object failures to the gate when GATE is node 3.
- For offset homing, require target reached within tolerance. Never declare
  homing complete from origin trigger alone.
- Homing success also requires a fault-free hold window. A gate-node fault
  before MOVE invalidates completion and must block downstream motion.
- Keep a recovery/init popup separate from the initiating gate alarm. A
  readable recovery popup from the same pre-fix sequence is not post-fix proof.
- Align RCS, embedded-log, and camera clocks. When clocks differ, correlate the
  sequence and record the offset instead of claiming frame-level simultaneity.
- Accept the fix only after independent home/up/down fault injections produce
  the exact expected leaf codes and readable popups, unsafe motion stays
  inhibited, recovery succeeds, and repeated normal cycles pass on an
  identified build.

## Evidence Needed

- Error enum, event payload, backend/RCS mapping table, source diff, deployed
  build identity, and exact code observed at each transport boundary.
- Same-run node map, gate-node state/fault records, heartbeat, raw CAN capture,
  and object dictionary or vendor fault interpretation.
- Homing configuration and trace containing origin edge, offset, target,
  tolerance, target-reached state, node fault state, and downstream release.
- Clock-aligned fault-injection results for home, up, and down, plus repeated
  normal homing and recovery cycles.

## Logs And Files To Inspect

- Search RCS/backend logs for `未知错误`, `END_CMD_TIMEOUT_ERROR`, exact event
  IDs, robot ID, phase, command sequence, and popup timestamp.
- Search embedded logs for `GATE node-id 3`, `node 3 heartbeat timeout`,
  `BeltGateFSM::Homing`, `Gate status set to: DOWN`, `HomeComplete`, gate-node
  fault transitions, and downstream MOVE release.
- Inspect mapping/config/code for `GATE_UP_FAILED`, `GATE_DOWN_FAILED`,
  `HOME_GATE_ERROR`, offset handling, target tolerance, and the success guard.
- Inspect original screenshots and video for the displayed alarm and physical
  motion, while preserving camera-to-controller clock offsets.

## Likely Causes

- Newly added gate-motor leaf errors are absent from an event or RCS mapping
  table, so the user sees `未知错误` or a later generic timeout.
- Offset homing closes on origin input before the offset target is reached.
- Startup releases downstream motion without checking a fault-free gate state.
- A separate gate communication, power, drive, or mechanical fault generates
  the event; mapping quality and physical cause remain different layers.

## Exclusion Checks

- Do not use `未知错误` as the root cause or
  `END_CMD_TIMEOUT_ERROR` as an automatic substitute for an up/down leaf code.
- Do not attribute node-1 `0x6064` failures to GATE when the current node map
  identifies node 1 as MOVE.
- Do not treat a recovery-time initialization popup as proof of the mapping fix
  unless its timestamp, build, and test run are demonstrably post-fix.
- Do not accept origin-sensor-only completion when a gate offset is configured.
- Do not claim a hardware root cause from short homing duration alone; require
  gate identity, target-state, fault, and release evidence.
- Do not claim post-fix closure from a source statement without code/build and
  attached retest evidence.

## Confirmed Examples

- In `m111-pt-0101`, two directional fault injections displayed `未知错误`;
  generic command timeout and urgent-stop retries followed instead of the
  expected `0x0A02`/`0x0A01` leaf alarms.
- In the same reviewed run, GATE mapped to node 3 and MOVE to node 1. The
  gate-down popup aligned with node-3 heartbeat loss. Two late homing cycles
  completed in `0.368 s` and `0.228 s`, node 3 faulted shortly afterward, and
  downstream MOVE followed the final cycle.
- The attached recovery initialization popup belongs to that pre-fix recovery
  sequence. It does not prove the source-reported mapping update.

## Unresolved Examples

- The source reports that adding mappings and changing the homing-arrival guard
  fixed all three tests, but no mapping diff, commit/build linkage, exact
  post-fix event trace, or repeated post-fix evidence is attached.
- The reviewed log lacks target position/tolerance/reached fields and raw CAN,
  so it does not identify the node-3 physical fault or expose the exact bad
  homing predicate.
- Camera and controller clocks differ; visible movement supports sequence-level
  correlation only.

## Specialist Routing

- Start with `embedded-software` for error enums, mapping boundaries, homing
  state, target-reached logic, and downstream release guards.
- Add `robot-motion` for offset-homing completion and motion inhibition.
- Add `can-bus` for node-3 heartbeat, drive state, raw frames, and same-run node
  identity.
- Add `vision-media` for original popup and physical-motion inspection with
  explicit clock limitations.
