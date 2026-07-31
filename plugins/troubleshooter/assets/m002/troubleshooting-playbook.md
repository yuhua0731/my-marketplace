# M002 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## M002 ALLCAN Node Reboot And SDO Timeout Knowledge

Knowledge file: `docs/m002/knowledge/allcan-node-reboot-sdo-timeout.md`

### First Checks

1. Align NXP SDO failure time with CAN node state.
   - `m002-pt-0131`: source says NXP SDO send failed at `2026-05-12T15:25:09Z`.
   - CAN log starts around `2026-05-12T15:25:07Z`; node 16 has no visible
     heartbeat before the SDO failure, and its first visible heartbeat at
     `15:25:32.083Z` is `0x710=7f` pre-operational.
   - Proof pack `training/m002/case-packs/m002-pt-0131.md` reviewed two local NXP logs and six local pcapng captures. `LmFs...log` shows the first window enters `FutureCheck`, then three `failed to sdo client upload (sdo_ret -9)` lines at `2026-05-12T02:56:21Z` to `02:56:23Z`, followed by `failed to verify gpio pin 0x2` and `FaultReaction -> Fault`. `Smr0...log` repeats the same pattern at `2026-05-12T15:25:10Z` to `15:25:11Z`.
   - Pcapng metadata identifies the failing interface as `can2`. In both fault windows, three `0x610 4000600100000000` upload requests for object `0x6000:01` receive no `0x590` response and are followed by three `0x610 8000600100000405` client aborts. The little-endian abort code is `0x05040000` (SDO protocol timed out), matching the three application `sdo_ret -9` failures.
   - `can2` heartbeat is `0x710=7f` (pre-operational). Before the second fault, `Obe...pcap` contains 2,388 successful request/response pairs and `Xy7...pcap` contains 942 successes followed by two timeouts; in `RgMs...pcap`, responses disappear during the fault and the first visible `0x710=7f` heartbeat is at `15:25:32.083Z`.
   - Therefore `0x710=7f` is not sufficient proof of SDO failure: 3,330 successful `can2` uploads occur while that same heartbeat state is present. Diagnose the event from the request/no-`0x590`/timeout-abort sequence, not heartbeat state alone.
   - The simultaneous `can1` comparison is healthy: `ENY...pcap` has six immediate `0x590 4f00600100000000` responses and 60 `0x710=05` operational heartbeats. `VFQ...pcap` likewise has 60 operational heartbeats. Preserve the interface split rather than treating the two captures as contradictory node state.
2. Treat missing heartbeat as a node-health signal, not only a bus-noise signal.
   - If a single node has no heartbeat while adjacent nodes continue, inspect that ALLCAN board, its 24V supply, connector, and reset history.
3. If PDO is invalid after reboot, expect SDO fallback or stale upper state.
   - Visible source conclusion for `m002-pt-0131`: node had likely rebooted earlier, PDO was invalid, and state could only be read through SDO.
   - This is a likely branch, not a fully confirmed root cause: local captures start near the event and do not include the exact reset trigger, board boot trace, or power/connector evidence.
   - Current source revision `132` reports no open circuit or poor contact in a static CAN2-loop check and terminal resistance of `59.2Ω`. Treat these as source claims, not closure: no meter capture, movement/vibration check, board-rail trace, or post-repair retest is attached.
4. Compare repeated events.
   - Multiple recurrence windows in the same day should be treated as board/power/wiring instability until proven otherwise.

### Evidence

- NXP logs covering SDO timeout and node402/CANopen state.
- CAN pcap/candump covering at least 30 seconds before and after the first SDO timeout.
- Heartbeat sequence for node 16 and adjacent nodes, plus `0x610` request, `0x590` response, and SDO abort payloads for object `0x6000:01`.
- Reset/boot frame or board log immediately before the first missing SDO response.
- ALLCAN board power input and 24V rail measurement during initialization and movement.
- Connector photos and board mounting/wiring inspection under movement or vibration; record raw meter values rather than only a pass/fail statement.

### Exclusions

- If all nodes lose heartbeat together, inspect shared bus/power before blaming node 16.
- If node 16 heartbeat is normal before and after the event, do not use the reboot/PDO branch.
- If SDO timeout appears before CAN capture starts, mark exact reboot timing as unknown.
- If `0x610` upload requests have no `0x590` response and end with abort `0x05040000`, classify the immediate mechanism as node-response timeout; do not infer the electrical or firmware trigger without reset evidence.
- Do not use `0x710=7f` alone as the timeout cause. This case has long pre-operational periods with 2,388 and 942 successful SDO uploads before response loss.
- Do not treat a normal static termination reading (`59.2Ω` here) or a static no-open-circuit check as proof against transient board-power, connector/harness, reset/watchdog, or firmware-state faults.
- Do not treat pre-operational state as root cause by itself; determine why the node rebooted or failed to enter operational.
- Do not merge pcap interfaces. This case resolves them through pcapng metadata: `can2` is pre-operational/failing, while `can1` remains operational and answers SDO requests. The source maps `can2` node 16 to ALLCAN-4; physical wiring should still be checked when hardware identity matters.
- Do not diagnose mechanical obstruction from `m002-pt-0131` alone; both reviewed windows show motor actual position close to demand before post-motion SDO/GPIO verification fails.

### Examples

- `m002-pt-0131`: both fault windows show `FutureCheck -> three failed SDO uploads -> failed gpio pin 0x2 -> FaultReaction/Fault`. On `can2`, each `0x610` upload request lacks a `0x590` response and ends in abort `0x05040000`, while `0x710=7f` marks pre-operational state. The companion `can1` capture answers the same object successfully and remains `0x710=05` operational.
- `m002-pt-0131`: before the second fault, `can2` remains `0x710=7f` while 3,330 uploads succeed across two captures; pre-operational state is context, not a sufficient explanation for the later missing responses.

- `m002-pt-0131`: exact reboot trigger is unresolved because the capture starts near the event and does not show the full reset cause.
- `m002-pt-0131`: the trigger behind the `can2` node-response loss/pre-operational state remains unresolved; no board reset reason, boot trace, power measurement, connector result, or replacement retest is available.

## M002 Finger Motor Target Miss With Low Output And Live CAN

Knowledge file: `docs/m002/knowledge/finger-motor-target-miss-low-output-live-can.md`

### First Checks

1. Command and lifecycle mismatch.
   - Verify commanded target, control mode, scaling, timeout, and whether the application terminates its move before the physical response settles.
   - In this case, node-2 position continues changing slowly after the application terminates the move and reports failure, until about `07:26:03.535Z`.
2. Single-channel drive, power, or wiring weakness.
   - Compare command and feedback for motor 2 against motors 1, 3, and 4.
   - Measure motor-2 driver output, local supply, current, and voltage dynamically at the driver and motor terminals while the action runs.
   - Inspect connector pin fit, crimp, harness strain, and CAN/power/GND separation; use an A/B swap only with identity and safety controls.
3. Mechanical resistance or transmission interference.
   - Inspect the finger linkage, end stop, mounting, collision marks, and no-load movement.
   - Low current and torque do not prove a jam; a hard jam often raises current/torque, while weak drive or command limiting can keep them low.
4. Intermittent electrical short.
   - The source claims the right communication-belt CAN line was shorted to GND, but gives no CANH/CANL identity, instrument reading, power state, photograph, repair, or recurrence retest. Keep this as an unconfirmed source claim.
5. Separate earlier communication instability.
   - Investigate the earlier 11 SDO failures independently. Do not use them as the immediate explanation for the later target miss without a synchronized capture.

### Evidence

- Synchronized NXP log, raw CAN, and motor-terminal voltage/current capture from before command through settle or failure.
- Node-by-node command, position, velocity, current, torque, status, and driver-output comparison.
- Dynamic CANH/CANL-to-GND and local-power measurements with instrument, endpoints, power state, and movement condition.
- Physical linkage and connector/harness inspection, controlled A/B substitution, repair record, and same-load recurrence retest.
- Firmware/object dictionary for raw fields when their semantic names affect diagnosis.

### Exclusions

- No broad node-2 CAN outage, reboot, CAN error-frame burst, EMCY burst, or SDO timeout is present at the target-miss event.
- The pcap does not cover the earlier SDO failures and cannot exclude intermittent communication faults outside its time range.
- The source's CAN-to-GND short statement is not a confirmed root cause without raw measurement and repair/retest evidence.
- No final fix is documented. Motor, driver, harness, connector, local supply, command scaling, control timing, and mechanical load remain open branches.
- Do not interpret temperature raw `285`, error code raw `192`, or object `0x6101:01` without the firmware/object dictionary.

### Examples

- `m002-pt-0133`: motor 2 is commanded to `9000` and reports actual `1810`; three peers complete the action.
- `m002-pt-0133`: node-2 operational heartbeat, both PDO streams, and all 98 SDO responses remain live; no immediate CAN outage or SDO timeout accompanies the target miss.
- `m002-pt-0133`: node-2 position continues changing after the application terminates and reports failure.

- `m002-pt-0133`: the source-reported CAN-to-GND short has no raw measurement, repair, or retest proof.
- `m002-pt-0133`: motor, driver, command lifecycle, local supply, harness/connector, and mechanism branches remain unresolved.
- `m002-pt-0133`: the 11 earlier SDO failures precede the pcap and are not explained by the target-miss evidence window.

## Shuttle Registration Offset Outside Track Bounds

Knowledge file: `docs/m002/knowledge/register-offset-out-of-track-bounds.md`

### First Checks

1. Identity and effective configuration
   - robot, track, layer, side, site/project, map/config hash and consumer build
2. Discovery, power and transport
   - RF discovery, voltage, health/status/home command lifecycle, CAN/network
3. Raw position source
   - physical placement, DM/tooth decoding, zero datum and calibration
4. Coordinate conversion
   - track assignment, side/orientation transform, units, normalization and
     rounding
5. Bounds guard
   - effective track length, inclusive/exclusive comparison, request/response
   correlation and failure projection
6. Track/map consistency
   - physical safe extent, tooth/wall/grid endpoint, stale or wrong project
   configuration
7. Recovery validity
   - physical/manual/external movement, reset/home, re-registration, target
     acceptance, real motion and recurrence

### Evidence

- Event-time tooth/wall/grid map, HT1 endpoint and effective source of
  `track_len`, with map/config hash and consumer build.
- Raw position provenance: physical datum, DM/tooth decode, side/orientation
  transform, calibration and boundary comparison implementation.
- Synchronized robot status, registration request/response and per-robot state
  for the affected robot and a same-track peer.
- Video, command audit and actuator/position telemetry when the coordinate
  changes without a matching move or home command.
- Before/after configuration identity plus repeated cold-start, target and
  motion results before calling a later registration a repair.

### Exclusions

- UI `初始化` is a downstream state, not a root cause.
- Discovery, voltage and successful status/home commands exclude broad
  absence only; they do not validate coordinate semantics.
- Same-track peer success excludes broad track/dispatcher failure in the
  observed window, not a robot-specific map or physical issue.
- A later `registerRes:true` proves only that the later request is accepted.
- Runtime names that resemble another project/site are evidence to reconcile,
  not automatic proof of configuration leakage.
- An unrelated peer homing error may trigger a reset but is not the initiating
  cause of earlier registration failures.

### Examples

- M002L repeatedly reports 5.415999889 m and is rejected at serialized 5.42
  against HT1 length 5.403 while M002R succeeds. Later M002L reports 3.014,
  registers as 3.01 and leaves status 10. The coordinate-change source,
  effective map, exact repair and sustained recovery remain unknown.

- The exact map entry and authoritative source of HT1 length 5.403 were not
  supplied, so the field claim `齿图还是不对` remains unconfirmed.
- M002L changes from 5.416 m to 3.014 m while in emergency state without a
  captured move/home command; physical/manual/external movement and reporting
  change remain unresolved.
- A later accepted registration and status 220 do not establish sustained
  repair because no affected-robot target/motion or recurrence-free restart is
  present, and an unrelated M004R homing fault interrupts system recovery.
