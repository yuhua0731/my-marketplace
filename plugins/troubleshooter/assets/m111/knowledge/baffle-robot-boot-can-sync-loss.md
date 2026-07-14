# M111 Baffle Robot Emergency-Transition CAN Loss After Firmware Update

source_set: `m111-pt-0116`
case_count: 1 M111 baffle-robot case
status: runtime diagnosis for orange flashing and motor-node loss around emergency transition after firmware update

## Symptoms

- Operator report: after firmware update, the M111 baffle robot probabilistically fails to start.
- The robot light bar alternates green/orange; the indicator table maps orange flashing to `CAN同步帧丢失` and manual handling.
- UI shows robot `D002`, `ACK TIMEOUT ERROR`, type `reset`, and asks to check robot power after the emergency-stop/start sequence.
- NXP logs repeatedly show node-1 SDO upload timeout for object `0x6064:00`, followed by nodes 1/2/3 heartbeat timeout and reboot/recovery attempts.

## Fault Tree

1. Emergency-stop motor-power or recovery path.
   - In seven complete failures, the controller enters and acknowledges `Emergency`; within about 0.3-0.5 seconds nodes 1/2/3 report CAN errors and all three CiA-402 state machines change `operation enabled -> fault`.
   - Node-1 `0x6064:00` polling then times out at roughly 100-ms intervals; nodes 1/2/3 heartbeat timeouts follow about 9-10 seconds later.
   - Measure contactor, servo/motor-node supply, enable, and controller supply on both emergency entry and release. The log alone cannot distinguish intended power removal from failed restoration or an unintended drop.
2. Firmware emergency-state timing/recovery regression.
   - The case is reported after update, the failure chain repeats around Emergency, and reset reports include software-reset and CPU-lockup flags.
   - Test the observed build against a known-good build on identical hardware/configuration; preserve reset registers before issuing another software reset.
3. Shared CAN/SYNC/controller path.
   - Nodes 1/2/3 fail together and orange indicates SYNC loss. Capture raw SYNC, heartbeat, SDO, NMT, and CAN error frames before deciding whether missing SYNC is the initiating event or a consequence of node power/state loss.
4. Shared wiring, termination, or node-group supply.
   - Inspect the physical segment and supply common to nodes 1/2/3 and compare nodes that remain present. A single high-rate node-1 poll does not prove node 1 is the origin.
5. Upper-layer ACK timeout.
   - The UI ACK timeout is visually confirmed, while the NXP emergency-entry ACK succeeds. Correlate protocol layer, sequence number, and timestamp before treating them as one failed acknowledgment.

## Evidence Needed

- Raw CAN/candump/pcap from before emergency entry/release through node error, SDO timeout, heartbeat loss, and recovery.
- Synchronized contactor, motor-node/servo supply, controller supply, enable, CANH, and CANL measurements.
- Node-ID/topology/power-domain map, bitrate, SYNC producer/settings, heartbeat configuration, and EDS/object dictionary.
- Known-good and failing firmware runs on the same robot with identical configuration and repeated emergency/cold-start cycles.
- Runtime image hash and build manifest; reconcile logged app version with the image build string.
- UI request/ACK trace aligned with NXP log and video.

## Logs And Files To Inspect

- Search `IntoEmergency`, `Ack -> MainController::Emergency`, `err:0x0005 reg:0x43 bit:0x3121`, `operation enabled -> fault`, `CO_SDOclientUpload error`, `0x6064`, `0x05040000`, and node 1/2/3 heartbeat timeout.
- Preserve every MCUboot marker, `system will reboot after 100ms`, reset-reason flag, application version, commit, and build time.
- Inspect the full indicator/UI video, not only its first frame; record the sampling interval and whether power-on/emergency actuation is visible.
- Parse the Intel HEX rather than searching its text encoding. Validate checksums, reconstruct address ranges, and compare embedded commit/build metadata with runtime logs.

## Likely Causes

- Emergency-state power/enable sequencing leaves the motor-node group unavailable or fails to restore it.
- Firmware state-machine/timing regression around Emergency or recovery.
- Shared CAN controller/SYNC producer, wiring, termination, or node-group supply instability.
- Reset/lockup handling that reboots instead of recovering the CANopen node group.

## Diagnostic Rules

- Treat `开机失败` as an operator symptom until MCU boot, CANopen initialization, and operational emergency recovery are separated.
- Do not diagnose node-1 position feedback from repeated `0x6064` timeouts when nodes 1/2/3 fault and lose heartbeat together; the first high-rate poll may only expose a shared outage.
- Build the temporal chain: emergency command/edge -> internal ACK -> node error -> CiA-402 fault -> SDO timeout -> heartbeat timeout -> LED/UI -> reset.
- Orange flashing is an indicator mapping, not root-cause proof. Require raw CAN to classify SYNC loss as cause or consequence.
- Compare shared power and CAN paths whenever multiple motor nodes fail together.
- Match firmware with commit, build time, and runtime hash. In this case, commit `952ee812a9db` and build time match the attached image, but logged `App version 2.0.8` conflicts with embedded `V2.0.9-15`.
- Multiple reset-reason flags are observations, not mutually exclusive root-cause labels.
- Do not make MQTT/AP the primary branch when MQTT connects and the failure remains motor-node/CANopen-specific.

## Exclusion Checks

- Exclude a pure position-sensor value fault when SDO transport times out and three nodes lose heartbeat.
- Exclude an isolated node-1 fault only after raw frames and shared power prove nodes 2/3 are independently healthy.
- Exclude firmware regression only with an A/B test on the same hardware/configuration and synchronized evidence.
- Exclude electrical/power loss only with dynamic rail/contactor/CAN measurements through both emergency edges.
- Do not equate the UI `ACK TIMEOUT ERROR` with NXP emergency ACK without sequence/protocol correlation.
- Do not treat the attached HEX as byte-for-byte flashed solely because commit/build time match; require runtime image hash.

## Confirmed Examples

- `m111-pt-0116`: eight node-1 `0x6064:00` SDO-timeout episodes contain 15,097 failures with abort `0x05040000`; seven complete episodes begin around Emergency and later include node 1/2/3 heartbeat timeouts.
- `m111-pt-0116`: nine boot sequences show nodes 1/2/3 reaching operational state before later failure, so available evidence does not show simple CANopen initialization failure at every boot.
- `m111-pt-0116`: video confirms alternating green/orange indication and D002 `ACK TIMEOUT ERROR`; the status table maps orange flashing to CAN SYNC loss.
- `m111-pt-0116`: attached HEX and runtime log share commit/build time while exposing a version-label mismatch.

## Unresolved Examples

- `m111-pt-0116`: no raw CAN or dynamic power evidence identifies missing SYNC, node power, wiring, controller state, or firmware timing as root cause.
- `m111-pt-0116`: no runtime image hash, known-good A/B run, final fix, or recurrence test is available.
- `m111-pt-0116`: the video does not show the complete power-on/emergency sequence and UI/NXP clocks are not directly aligned.

## Specialist Routing

- `embedded-software`: emergency/recovery state machine, version/build mismatch, reset/lockup registers, and A/B firmware test.
- `can-bus`: SYNC, heartbeat, SDO request/response, NMT, error frames, topology, and timing.
- `hardware`: emergency contactor/enable, motor-node supply, controller supply, wiring, termination, and dynamic measurement.
- `vision-media`: indicator sequence, UI error, timestamp, and evidence-window limitations.
