# Ant 3.0 Lift Direction-Sign Chain And NXP Mapping

## Symptoms

- Ant 3.0 lift output or motor shaft moves opposite to the named initialization, homing, lift-up, or lift-down intent.
- A drive polarity/reverse setting appears correct but direction still differs across firmware, robot, node, or mechanism versions.
- Clockwise/counterclockwise claims, NXP axis mapping, CANopen `0x607E`, wiring, or transmission orientation may conflict.

Treat unexpected vertical motion as a safety risk. Use approved restrained or no-load jog procedures with travel limits and E-stop ready; do not discover sign by an unrestricted full-stroke move.

## Direction-Sign Chain

Trace one command through every layer:

1. operation intent and expected lift output (`init`, homing, lift-up, lift-down);
2. NXP logical axis, command sign, units/scaling, homing/move convention, and build;
3. CANopen node plus target position/velocity sign and mapped objects;
4. event-time drive state, especially `polarity(0x607E)`, write/readback, save, reset persistence, and overrides;
5. drive serial, motor identity, phase order, connector, and mounting orientation;
6. gearbox, belt, screw, coupling, and mechanism transmission parity;
7. shaft direction from one explicitly named viewing end with a marker;
8. measured lift output direction against a fixed datum.

Each inversion multiplies the sign. Two wrong inversions can cancel, so a final correct move does not prove every layer is correct, and `polarity=reversed` alone is neither correct nor incorrect.

## First Checks

1. Define the observation.
   - Record exact command, phase, expected output, actual output, load, limits, and timestamp.
   - Define clockwise/counterclockwise from a fixed shaft end; keep camera and output datum fixed.
2. Prove identity before values.
   - Map command axis -> NXP axis -> CAN node -> drive serial -> harness -> motor label -> mechanism.
   - Do not equate screenshot `Nodeid 3` with a video label such as `Drive Motor / 0X02` without authoritative topology.
3. Capture effective state at the event.
   - Upload/read back `0x607E` and direction-related objects from the intended node.
   - Preserve write response, `Save To Servo` or equivalent action, reset/power-cycle persistence, runtime override, and parameter export hash.
   - A UI field can be edited, stale, unsaved, or read from the wrong node.
4. Trace NXP sign handling.
   - Preserve firmware branch/commit/binary hash and deployed readback.
   - Inspect axis mapping, target sign/scaling, homing direction, duplicate inversions, product-version conditionals, and parameter application order.
   - Drive `softwareVersion(0x100A)` is not NXP firmware identity.
5. Check electromechanical parity.
   - Verify phase order, connector/pinout, motor orientation, gearbox/belt/screw direction, coupling, and assembly revision.
6. Run a controlled comparison.
   - Hold robot, node, parameter export, wiring, load, command, viewpoint, and measurement constant.
   - Change one variable only: NXP build, drive parameter, motor/wiring, or mechanism.
7. Close quantitatively.
   - Repeat initialization, lift-up, and lift-down; preserve command/actual traces, limits, shaft/output direction, deployed identities, and acceptance results.

## Fault Tree

- `semantic/reference`: expected operation, homing phase, or shaft viewing end is wrong or ambiguous.
- `NXP axis sign`: command sign, axis map, version migration, homing/move convention, or duplicate inversion differs.
- `CANopen effective state`: target sign/scaling, `0x607E`, save/persistence, wrong node, or runtime override differs from displayed UI.
- `identity/topology`: command, node, drive serial, visible motor label, harness, or mechanism is misidentified.
- `electromechanical parity`: phase/wiring, mounting, gearbox, belt, screw, coupling, or assembly reverses the sign.
- `visual ambiguity`: camera motion/viewpoint or missing shaft marker/output datum prevents a valid direction comparison.
- `intervention attribution`: firmware, parameters, wiring, and mechanism changed together or lack deployed-identity and post-fix proof.

## Likely Causes

- A direction sign differs in NXP axis mapping, command scaling, homing/move convention, or version-specific logic.
- The event-time CANopen target or persisted drive polarity differs from the displayed configuration.
- The compared command, node, drive, motor, or mechanism identity is not the same.
- Wiring, motor orientation, or transmission parity reverses the physical sign.
- The apparent difference is an observation-reference error rather than a behavior change.

## Evidence Needed

- Exact command, expected/actual output, time, motion phase, load, and limit state.
- NXP log and CAN trace with target position/velocity sign, units/scaling, node, and response.
- Event-time SDO upload/download and reset-persistent readback for `0x607E` and related objects.
- NXP branch/commit/binary hash, deployed identity, and direction-related diff.
- Authoritative axis/node/drive/motor/mechanism map and drive serials.
- Fixed-viewpoint shaft-marker and lift-output video synchronized to the command.
- Wiring/pinout and transmission-parity record.
- One-variable before/after comparison and repeated acceptance under bounded conditions.

## Logs And Files To Inspect

- NXP command/state logs around initialization, homing, lift-up, and lift-down.
- CAN traces containing target position/velocity, status, SDO upload/download, and object mapping.
- Drive parameter exports and reset-persistent readbacks, including `0x607E`, node, serial, and hashes.
- NXP source diff, branch/commit, binary hash, deployment record, and runtime version readback.
- Axis/node/drive/motor topology, wiring/pinout, and gearbox/belt/screw/coupling sign map.
- Fixed-viewpoint shaft-marker and lift-output recordings synchronized to the exact command.

## Exclusion Checks

- Do not treat a displayed `polarity=reversed` value as proof of effective incident state or correct end-to-end sign.
- Do not treat drive `softwareVersion(0x100A)` as NXP firmware identity.
- Do not call upward or downward motion wrong without the command expectation and clip phase.
- Do not compare clockwise/counterclockwise across different shaft ends or moving camera viewpoints.
- Do not map a visible component label to a CAN node without topology.
- Do not confirm an NXP root cause or fix from a source resolution statement without diff, deployment identity, controlled retest, and acceptance evidence.
- Do not repeatedly toggle polarity, swap phases/connectors, or add firmware inversions before tracing the chain; masked double inversion can make homing unsafe.
- Keep lift-origin sensor geometry, chassis traction, and ALLCAN power faults separate unless their own evidence is present.

## Confirmed Examples

`ant-3-test-pt-0123` contributes the method, not a confirmed root cause:

- Current source says direction was opposite after initialization, compares lift-up shaft direction between `Bate` and `3.0.0`, and says an NXP update solved it.
- Two original configuration screenshots visibly show different drive serials but matching `Nodeid 3`, `polarity reversed`, `softwareVersion 26031501`, and `homingMethod 35`.
- One fully decoded clip directly shows upward lift output around `13-15s`, but no command or expected sign.
- Another fully decoded clip shows `Drive Motor / 0X02`; it does not prove `Nodeid 3`, lift-axis identity, or version-dependent shaft direction.

## Unresolved Examples

- `ant-3-test-pt-0123` lacks command/CAN/NXP traces, event-time readback, topology, fixed shaft reference, firmware diff/deployment, and controlled post-fix results; firmware causality and closure remain unknown.

## Search Terms

`举升电机方向`, `运行方向相反`, `初始化命令`, `Bate版本`, `3.0.0版本`, `顺时针`, `逆时针`, `NXP axis sign`, `direction mapping`, `polarity(0x607E)`, `softwareVersion(0x100A)`, `Nodeid`, `Drive Motor`, `0X02`, `homingMethod(0x6098)`, `Save To Servo`, SDO upload, SDO download, target position, target velocity, homing direction.

## Specialist Routing

- `embedded-software`: NXP axis/sign semantics, build identity, direction code path, and deployment proof.
- `can-bus`: node/component mapping, target sign/scaling, SDO readback/write/persistence, and event-time drive state.
- `robot-motion`: operation intent, shaft-to-lift parity, limits, restrained tests, and output acceptance.
- `vision-media`: fixed viewpoint/marker, synchronized shaft/output observation, identity limits, and sampled-media boundaries.
