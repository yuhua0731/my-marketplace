# M123 Troubleshooting Playbook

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

## Long-run Memory-backed Log Growth And Heterogeneous Shuttle Stops

Knowledge file: `docs/m123/knowledge/devtmpfs-daemon-log-leak-shuttle-stop.md`

### First Checks

1. Freeze build, runtime, and event identity.
   - Inventory affected and control robots, package/script/config hashes, activation time, uptime, shuttle workload, first alarm, physical stop, restart/cleanup, and recovery.
   - Source placement can associate a screenshot with a robot, but the pixels may not carry robot ID or synchronized wall time.
2. Prove or exclude memory-backed log growth.
   - Capture `/proc/self/mountinfo` or `mount`, resolved log path, file count/bytes/inodes and growth cadence, `MemAvailable`, shmem/slab, process RSS/FDs, OOM/kmsg, CPU/load, and restart counters.
   - `/dev` being devtmpfs is not itself a defect. The fault requires inappropriate unbounded writes and demonstrated resource pressure.
3. Identify the writer and retention policy.
   - Record daemon/service identity, deployed script hash, command line, open file descriptors, one-second loop evidence, file naming, rotation, caps, cleanup, and write-error behavior.
4. Correlate the first resource threshold to each failure.
   - Align file/memory growth with allocation failures, process stalls/restarts, heartbeat gaps, decoder failures, motion transitions, and RCS alarms.
   - Later screenshots are compatible with a common cause but do not prove initiation.
5. Preserve independent robot branches.
   - M002L: map node 1 and raw CANopen fields, command/actual position, velocity, torque/current, load/obstruction, drive state, and power.
   - M003R: map node 5, heartbeat producer/consumer, CAN/power/process state, decoder input and marker image/quality, then align with `MOVE MARKER ERROR`.
6. Verify the correction and fleet scope.
   - Use an approved bounded log destination, rate/size/inode/retention controls, backpressure, and fail-safe handling.
   - Soak beyond the original failure window with affected/control comparison and post-restart readback.

### Evidence

- Affected/control robot package, firmware, script, config, and deployment hashes plus process start/uptime.
- Mount table and resolved log destination for `/dev`, `/tmp`, overlay, and persistent log storage.
- Timestamped file count/bytes/inodes and memory/process/OOM/resource trajectory before first fault.
- Daemon/watchdog source or deployed script, service unit, open files, write cadence, rotation/retention, cleanup, and failure behavior.
- Raw robot logs aligned to the first M002L and M003R fault, not only later screenshots.
- Node-to-device mapping, CAN trace/object dictionary, motor current/torque/position/load data, and DM heartbeat/image evidence.
- Fix diff, deployed inventory, rollback test, and monitored soak exceeding the original window.

### Exclusions

- Do not call the devtmpfs cause confirmed from source solution text and screenshots alone; require writer, growth, resource, and chronology evidence.
- Do not treat mixed alarms on two robots as proof of one common cause.
- Do not treat devtmpfs or SquashFS itself as defective; prove the writable destination and unbounded behavior.
- Do not label every CAN/motor/heartbeat/decode event secondary before resource correlation excludes independent faults.
- Do not assume node 5 is DM without an authoritative runtime mapping.
- Do not equate generic `NODE402 ERROR` or raw numeric CANopen fields with the separate untimestamped `over current` output without synchronized identity and vendor mapping.
- Do not accept restart, cleanup, or a short run as fix proof for a multi-day accumulation fault.
- Do not claim fleet deployment from “已在M123上线” without artifact identity, activation/readback, scope, and monitored results.

### Examples

- `m123-pt-0013`: revision 263 and six original images show two Sunday alarms: M002L `NODE402 ERROR` at `12:08:33`, and M003R `MOVE MARKER ERROR` at `12:24:35`. Source-associated screenshots show a node-1 CANopen error and motion-to-idle sequence, an untimestamped `IIT over current` protocol result, node-5 heartbeat timeout at `2026-03-23T01:40:46Z`, and `datamatrix decode failed` at `2026-03-22T14:55:56+0800`. Large UPTIME values support long runtime; none of the images shows memory or filesystem state.

- `m123-pt-0013`: the source attributes both stops to one-second daemon logs under `/dev` on a SQUAFS test build and says the fix passed a long test and went live. No mount, file-growth, memory/OOM, writer script, raw fault timeline, exact build, fix diff, deployment, or soak evidence is attached. Keep the common-cause branch high priority but unconfirmed, and retain independent M002L drive/motion and M003R DM/heartbeat branches.

## Dirty DM Code Causing Shuttle Home Fail

Knowledge file: `docs/m123/knowledge/dirty-dm-code-shuttle-home-fail.md`

### First Checks

- **DM/code optical quality - first branch**
  - Dirt, smudge, abrasion, glare, or partial occlusion can destroy DM modules.
  - Lens/window contamination, exposure, illumination, and focus can mimic a dirty code.
- **Camera-to-code geometry**
  - Framing or center-offset problems can produce similar alarms, but require measured geometry or configuration evidence.
- **Encoder/drive/CAN**
  - Investigate when hardware faults persist after optical checks or when logs independently identify encoder/drive errors.
- **Power or mechanical state**
  - A single normal-looking voltage lowers sustained-undervoltage priority but cannot exclude a transient; obstruction and reference-position faults require motion evidence.

### Evidence

- Alarm robot ID and occurrence time, paired across all alarm tabs.
- Overview position and the exact DM camera frame at that position.
- Decoder result/confidence plus exposure, focus, and illumination state.
- Same-view images before and after cleaning.
- Repeated startup/homing results and later recurrence status.
- Hardware logs or voltage waveform only when optical checks do not explain the event.

### Exclusions

- Do not infer encoder hardware failure from the translated alarm alone.
- Do not assert that the most visibly disturbed code is the one that failed without decoder output.
- Do not use one voltage value to exclude transients.
- Do not convert a cleaning recovery into geometry proof or a fleet-wide rule.
- Do not call a recurring issue closed without repeated post-clean homing/startup tests.

### Examples

- `m123-pt-0129`: M003R showed both alarms at the same timestamp; the source attributes the event to dirty DM codes and reports recovery after cleaning.

- `m123-pt-0129`: the exact failed code, optical mechanism, decoder state, and repeat-test durability remain unknown.

## M123 Far-end Boot Homing Status Gate

Knowledge file: `docs/m123/knowledge/far-end-boot-homing-status-gate.md`

### First Checks

### Chain stops before home completion

Investigate robot connectivity, urgent-stop recovery, command acceptance,
motor/drive/CAN, DM/origin sensing, physical obstruction, and direction.

### Application says homing succeeded, but startup-target handling is absent

Prioritize:

- far-end coordinate, sensor, direction, physical-motion, or tolerance
  boundary;
- a homing-success predicate that does not prove calibrated physical arrival;
- same-floor pair coordination or state-machine/event ordering;
- delayed/lost robot-state event or communication timing;
- stale state across shutdown/init.

Do not call any branch confirmed without robot-side traces, state semantics,
physical/coordinate evidence, or a code-level causal link.

### Startup-target handling occurs, but `preStartPoint` or `10 -> 220` is absent

Inspect target acknowledgement, position tolerance, event delivery, status
transition ownership, and timeout/error paths before scheduler dispatch.

### `10 -> 220` succeeds, but no mission starts

Leave this branch and diagnose downstream mission generation, station state,
reservation, or dispatch. For shuttle-test partial auto-run with
`FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` and `has single origin point`, use the
dedicated single-origin/test-mission branch.

### Evidence

- Synchronized application, robot-side, CAN, MQTT, position, sensor, and
  identifiable physical-motion records for one complete startup cycle.
- State-code dictionary and code predicates for homing completion,
  pre-start arrival, status transition, and dispatch eligibility.
- Exact build/config/diff and repeated before/after far-end tests.

### Exclusions

- Gray UI is not proof of `初始化`; interpret the visible legend and logs.
- `不回原点` wording alone is not a motor, DM, sensor, or mechanical diagnosis.
- Do not exclude physical homing failure solely because
  `handleHomingSuccess` exists.
- Do not call the valid-status check the root cause or weaken it without
  upstream completion proof.
- Do not treat a later retry success as proof of recovery, fix, or gate defect.
- Partial command exchange reduces the likelihood of total offline/discovery
  loss but does not exclude event loss or timing faults.
- Video without readable IDs, synchronized time, and visible travel is context,
  not motion proof.

### Examples

- `m123-pt-0140`: two failed startup cycles contain home END and
  application-level homing success but no same-cycle start-target handling,
  `preStartPoint`, or `10 -> 220` before shutdown. A separate retry cycle
  completes the missing stages.

- `m123-pt-0140`: the initiating physical/software cause and the change between
  the failed and successful cycles remain unknown; no fix is independently
  verified.

## M123 Feeder Exception And Lift Recovery Transaction Stall

Knowledge file: `docs/m123/knowledge/feeder-exception-lift-continues-version-skew-recovery-stall.md`

### First Checks

1. True obstruction, multiple package, stuck/noisy/misaligned curtain, or
   package/lift timing conflict.
2. `0X01`/`0X10` mapping, aggregation, debounce, or stale alarm-generation
   error.
3. Feeder, lift, and central control disagree on package ownership, pause
   state, recoverable state, or alarm-clear generation.
4. Recovery request is absent, stale, rejected, or routed into a guard such as
   `isPause == false` without another eligible continuation path.
5. Deployed components disagree on the feeder-abnormal/lift-package
   continuation capability or protocol semantics.
6. Target selection, wrong-time state, site-error empty-loop handling, or
   single-origin constraints block a secondary station/shuttle path.
7. A valid feeder/lift command is not emitted, not acknowledged, rejected, or
   executed without physical movement.
8. Backend and UI state fail to converge after physical or logical recovery.

### Evidence

- Raw central-control all-log around the complete alarm and recovery window.
- Site feeder/lift controller logs, raw and filtered light-curtain values,
  package occupancy, lift position/motion, belt state, and alarm latch/clear.
- Deployed `0X01`/`0X10` enum or configuration mapping.
- Recovery-button request ID, API receipt, every predicate, selected action,
  command/ack, physical movement, terminal reason, and UI update.
- Effective central-control and feeder versions, build hashes, capability
  readback, configuration source, and process identity.
- Old/new code and deployment mapping for the feeder-abnormal lift-continuation
  behavior.
- Station/shuttle/package snapshots for target selection, site errors,
  single-origin state, and ownership.
- Post-change event-order, stale-state, restart/reconnect, repeat, and
  recurrence evidence.

### Exclusions

- Do not replace a light curtain from alarm text without raw signal and
  physical package-position evidence.
- Do not map `0X01` or `0X10` to a named alarm without deployed mapping proof.
- Do not claim version mismatch, missing branch, or fix effectiveness from
  source prose alone.
- Do not equate a recovery entry log with a correlated operator request.
- Do not call one guarded skip the root of the whole recovery transaction.
- Do not blame a robot, target selection, or network solely from no-target or
  wrong-time when later state progress exists.
- Do not merge with first-delivery stale cache, package-length
  undermeasurement, target-reached ACK timeout, or load-no-item routes without
  their signatures.

### Examples

- `m123-pt-0150` confirms the operational signature and a useful diagnostic
  sequence: combined alarm claims, observed `0X01 -> 0X01+0X10`, two
  `isPause == false` skips, a single-origin empty-loop skip, and later shuttle
  arrival. It does not confirm event-bit meaning, version skew, the first
  physical blocker, or a deployed fix.

- `m123-pt-0150`: raw event log, feeder IO/FSM, event map, recovery request,
  effective versions, code/build deployment, synchronized state, physical
  outcome, and post-change recurrence remain unknown.

## Feeder Light Curtain Length Undermeasure Stop Outside

Knowledge file: `docs/m123/knowledge/feeder-light-curtain-length-undermeasure-stop-outside.md`

### First Checks

1. Confirm and time-align the physical symptom before changing scheduler or shuttle logic.
   - In `m123-pt-0031`, full video decode shows the soft package stationary at the right-side outlet/light-curtain boundary from overlay `17:29:53` through the last frame at `17:29:59`.
   - Treat the source's `17:30:35` as a claim because it does not match the direct video/log window.
2. Compare the target package with immediate successful controls, not only a nominal length.
   - Packages 15-19 validate at `0.281372-0.375574m`; each reaches sensor 0 and emits `ready to aboard shuttle`.
   - Source text says target package 20 is physically about `0.30m`, while raw log records `0.186613m`, sensor 2 `0.168598m`, and sensor 1 `0.202229m`.
3. Follow the package to its terminal tracking gate.
   - Package 20 has no sensor-0 passage, `ready to aboard shuttle`, `LOADING_WAITING`, or lift-step completion before the log gap.
   - Package 21 starts at `17:29:58.218384` while package 20 is still visible at the stop position; do not infer successful ownership transfer from the next package starting.
4. Distinguish package-specific trigger evidence from background noise.
   - Package 20 alone in the immediate sequence has `abnormal trigger, sensor_id: 3, pkt len: 0.000000`.
   - `scan_trigger_on/off failed` also appears on packages 15-19, which complete normally; it is not a root cause by itself.
5. Branch on measurement formation before changing downstream behavior.
   - Check package opacity/shape, beam geometry/alignment, edge timing, debounce/filtering, sampling cadence, conveyor speed, and length conversion.
6. Then check how measured length and terminal-gate state drive stopping and handoff.
   - Prove whether stop distance trusts the short length or whether missing sensor-0/ready state leaves the package at the boundary.
7. Preserve the evidence boundary.
   - `sort_conveyor.log` jumps from `17:29:59.071087` to `17:40:14.029448`; no target-window CANopen IO or motor telemetry, raw IO waveform, config, code trace, or reproduction is available.

### Evidence

- Case body and source screenshot showing physical stop position.
- Raw `sort_conveyor.log` lines for the same package number across sensors 3/2/1/0.
- Immediate successful packages through sensor 0 and `ready to aboard shuttle` for comparison.
- Exact stop-time log window covering the moment the package stopped outside the light curtain.
- Light-curtain IO waveform or sampled state transitions for each sensor.
- Conveyor speed, length-calculation parameters, debounce/filter config, and sensor alignment/calibration.
- Full-span video sampling plus original-resolution event/final frames showing package motion and final position.
- Reproduction with the same package and at least one control package of known length.

### Exclusions

- Do not diagnose shuttle dispatch or stale opposite-site state unless logs show parcel already on a shuttle or station reservation/dispatch loop.
- Do not diagnose MOXA, MQTT, or robot network faults without robot disconnect, broker discovery, or ping evidence.
- Do not diagnose CAN/power-cycle recovery from later heartbeat/PDO errors outside the package stop window.
- Do not make `scan_trigger_on/off failed` causal when immediate successful control packages show the same messages.
- Do not search globally for `pack_id: 20` without the target timestamp; package IDs are reused.
- Do not call the light curtain hardware failed from one screenshot; require repeated package-specific trigger evidence, IO waveform, or swap/calibration proof.
- Do not claim root cause from source annotations alone; match the screenshot values with raw log lines when available.

### Examples

- `m123-pt-0031`: source reports a `~30cm` package. Raw log records `0.186613m`, `0.168598m`, and `0.202229m`, then lacks the normal sensor-0/ready endpoint. Full video review shows the soft package stopped from `17:29:53` through `17:29:59`; preceding packages 15-19 reach sensor 0 and ready despite generic scan-trigger errors.

- `m123-pt-0031`: final mechanism remains unresolved because the direct log ends at `17:29:59.071087`, source time differs, and no IO waveform, config, code trace, calibrated geometry, or repeated reproduction is available.

## Feeder Startup Stale Package State And First-package Multi-package Alarm

Knowledge file: `docs/m123/knowledge/feeder-startup-stale-package-cache-multi-package.md`

### First Checks

1. **Identity and restart epoch**
   - Align station, feeder, parcel, last pre-shutdown operation, shutdown type,
     startup/reconnect epoch, first new parcel, and alarm.
2. **Physical occupancy**
   - Feeder empty, one residual parcel, one new parcel, or multiple parcels.
3. **Sensor initial state**
   - Light curtain blocked, stuck, noisy, stale, inverted, misaligned, unmapped,
     or correctly reflecting a physical parcel.
4. **Logical state ownership**
   - Retained package records in central control, feeder controller,
     persistence store, local cache, or an in-flight transport buffer.
5. **Restore and clear policy**
   - Incorrect survival or restoration after clean shutdown, power loss,
     process restart, controller reset, or communication reconnect.
6. **Startup recovery transaction**
   - Intake enabled too early; external-error/reset not sent, sent before the
     feeder is ready, unacknowledged, rejected, retried incorrectly, or lacking
     a proven terminal empty state.
7. **Stale events across epochs**
   - Delayed sensor events, package messages, commands, or acknowledgements from
     the old epoch mutate new state.
8. **First-parcel tracking**
   - Physical sensor edges and logical package-count transitions diverge for
     the first admitted parcel.
9. **Alarm/UI mapping**
   - Backend state differs from a generic or stale UI message.

### Evidence

- Shutdown-to-startup logs covering the last old package and first new package.
- Physical occupancy plus raw light-curtain/sensor snapshots before any reset.
- Central-control and feeder-controller package-state snapshots with stable package and startup-epoch identities.
- External-error/reset/force-discharge payload, send, acknowledgement, terminal state, retry, and rejection evidence.
- Startup intake-inhibit/enable sequence and first-parcel lifecycle.
- Code/config/build/deployment identity and controlled before/after restart tests.

### Exclusions

- Do not replace or tune the light curtain from the generic alarm alone; do not
  exclude it from an uncorroborated claim that it was normal.
- Do not clear logical state blindly while a physical parcel may remain.
- Do not execute force discharge without occupancy, ownership, interlock,
  safety, and destination preconditions.
- Do not use UI clock or occurrence fields as a sequence until their clocks and
  capture context are reconciled.
- Do not bind visible scan records to the alarm without shared identities.
- Route to feeder length-undermeasurement/stop-position analysis only when
  package measurements, sensor sequence, or physical stop evidence supports it.
- Route to helper-robot dispatch recovery only after forced discharge requests
  assistance and candidate/task lifecycle evidence exists.
- Route to CAN/network/robot-motion only when same-epoch IO transport,
  connectivity, or motion evidence points there.

### Examples

- A reviewed M123 report directly confirms a first-post-startup
  `供包机多包` UI symptom and recovery instruction. It does not directly
  confirm physical occupancy, sensor state, retained package records, or the
  proposed startup recovery action.

- The reviewed startup-first-package pattern remains root-cause and fix
  unresolved because shutdown/startup logs, state snapshots, command
  acknowledgements, deployment identity, and post-change restart tests are absent.

## Recovery First-Parcel Scan Gap

Knowledge file: `docs/m123/knowledge/force-discharge-first-parcel-scan-trigger-missing.md`

### First Checks

1. **Identity and time alignment**
   - Join recovery operation/generation, station, feeder, package, trigger,
     image, decode result, and UI result with stable IDs.
   - Preserve order observed within each source. Map source wall time,
     controller monotonic time, scanner time, and video PTS before claiming
     exact cross-source order or latency.
2. **Recovery terminal state**
   - Separate popup cleared, belts stopped, feeder error cleared, package state
     reset, scanner connected, scanner ready, scan window armed, and admission enabled.
3. **Trigger and capture pipeline**
   - Locate the first missing edge:
     `package detected -> trigger created -> trigger sent -> trigger received ->
     scanner armed -> image captured -> decoded/NoRead -> result associated -> UI`.
4. **Physical and decode path**
   - If an image exists, compare first/second package label, pose, illumination,
     focus, exposure, symbology, travel timing, and decode timeout.
5. **Result association**
   - If decode exists, inspect operation/package correlation, stale-generation
     rejection, late results, deduplication, retention, and UI mapping.
6. **Correction and closure**
   - Map the exact code/config change to one failed edge and prove the deployed
     build with repeated recovery tests and negative controls.

### Evidence

- Recovery operation/generation and terminal-state transitions.
- Package admission plus first/second package identities and physical timing.
- Trigger create/send/receive/ack records for both packages.
- Scanner ready/armed, exposure, capture, decode/NoRead, result, and
  acknowledgement records.
- Scanner query filter/sort/retention semantics and clock mapping.
- Same-package or equivalent-label controlled runs to separate sequencing from
  optical/decode causes.
- Exact code/config diff, build, deployment identity, repeated cycle count,
  recurrence window, and rollback or negative-control result.

### Exclusions

- A missing scanner UI row is not proof that the feeder sent no trigger.
- `0 NoRead` in a filtered query is not proof that no image was captured.
- One successful next package does not completely exclude intermittent scanner
  hardware/service readiness.
- Different first and second packages cannot exclude label, pose, focus,
  exposure, or illumination without a controlled comparison.
- Popup clearance and stopped belts are not scanner-ready/armed evidence.
- Source-entered times, video PTS, controller logs, and scanner timestamps are
  not interchangeable until synchronized. Within-source order remains usable,
  but exact cross-source order or latency does not.
- A statement such as `修改代码后已解决` is not root-cause, deployment, or
  regression proof without the change and repeated tests.
- Keep startup stale-package-cache, helper-dispatch failure, and light-curtain
  length/stop-position routes separate unless their defining evidence appears.

### Examples

- Media can confirm the bounded pattern: recovery clears, the first visible
  package produces `未扫到条码`, the next produces a product result, and a
  scanner query has no visible intervening result while reporting `0 NoRead`.
  This confirms the symptom and raises the pre-decode/capture-record branch;
  it does not confirm the failed software edge.

- When raw feeder, trigger, scanner, and association logs are absent, retain
  trigger creation, transport, readiness, capture, decode, and association as
  separate hypotheses. A later code-fix claim does not select among them.

## M123 Forced Discharge Helper Dispatch And Waiting-Point State Compatibility

Knowledge file: `docs/m123/knowledge/forced-discharge-idle-waiting-point-robot-dispatch.md`

### First Checks

1. **Feeder abnormal trigger**
   - Determine whether overlength is genuine, false, or stale. It triggers but
     does not explain helper dispatch failure by itself.
2. **Recovery preconditions**
   - Verify package removal, abnormal clear, ownership, station state, and
     interlocks before helper selection.
3. **Candidate discovery and state compatibility**
   - A new waiting/standby state may be absent from an older helper predicate.
4. **Eligibility and reachability**
   - A discovered robot may be rejected for layer, path, reservation, lock,
     emergency stop, fault, payload, battery, heartbeat, or current task.
5. **Selection and assist-task creation**
   - Eligible candidates may exist while scoring, race, reservation, or
     transaction failure prevents a task.
6. **Command and station arrival**
   - Task may exist while publish, acknowledgement, motion, route reservation,
     or arrival fails.
7. **Forced discharge and feeder home**
   - Robot may arrive while discharge, physical clear, terminal acknowledgement,
     or return-to-origin transition fails.
8. **UI/backend divergence**
   - A generic or stale UI message may not represent current candidate/task state.

### Evidence

- RCS/scheduler robot inventory and per-candidate discovery, eligibility,
  rejection reason, score, selection, reservation, and assist-task trace.
- Stable recovery operation, station, parcel, robot, state, layer, position,
  destination, and task identifiers.
- Robot command publish, acknowledgement, motion, arrival, and terminal state.
- Feeder/conveyor overlength clear, package presence, forced-discharge
  interlocks, command/ack, position, and home feedback.
- Exact old/new robot state enum, helper predicate, code/config diff, commit,
  build, deployment, and post-fix repeated test.
- Labeled, timestamped layout/robot state proving which position is a waiting
  point and which eligible robot occupied it.

### Exclusions

- Do not claim `B0-8` is a waiting point or occupied robot from the layout alone.
- Do not call the layout's emergency-stop legend waiting/stop markers.
- Do not conclude no idle robot exists without full inventory and rejection reasons.
- Do not make every waiting-point robot eligible without safety/reachability gates.
- Do not diagnose feeder motor, CAN, or homing hardware before dispatch reaches
  the corresponding command/feedback edge.
- Do not make overlength sensing the forced-discharge root cause without sensor evidence.
- Do not bind Operation 2 scan records to Operation 1 recovery without shared IDs.
- Do not treat the source solution as deployed or regression-tested.
- Keep separate from shuttle loaded-but-not-leaving, target-reached ack stalls,
  and light-curtain length-undermeasurement cases.

### Examples

- `m123-pt-0017`: direct UI records overlength at `09:50:58` and recovery
  failure waiting for an idle robot at `09:52:33`. A separate layout selects
  `B0-8` but does not show robot or waiting state. Source attributes the problem
  to an unhandled Mini Pro waiting-point state; that mechanism remains unconfirmed.

- `m123-pt-0017`: no candidate ledger, robot-state snapshot, shared incident
  identity, assist-task lifecycle, feeder/controller trace, code/build evidence,
  or post-fix repeated test proves the waiting-point mechanism or closure.

## Go-to-load-point Stale Reached Event Causing Load No Item

Knowledge file: `docs/m123/knowledge/goto-load-point-stale-reached-load-no-item.md`

### First Checks

- Confirmed branch: stale or mismatched reached event was consumed during a go-to-load-point request.
  - In `m123-pt-0016`, M004R was requested to go to `HT3@3.023` at `2026-03-19T16:44:51.158+0800`.
  - Central control changed M004R status to `131` before the scheduler target response was proven accepted.
  - The request produced 43 target responses: 42 `setTargetRes:false` and one `setTargetRes:true`.
  - Event `tsp:1773909873299` was generated for the prior standby target `HT3@1.66` at `16:44:33.299`, 17.859 seconds before the new request, and was sent 36 times before that request.
  - The same event arrived again at `16:44:51.434`, after the one successful target response, with `currentTrackName: HT3` and `currentOffset: 1.6599999999999999`; its age was 18.135 seconds.
  - Central control treated that event as `pre_arrive_load_point`, set mission, marked `true arrive`, and entered load/check-load logic.
  - M004R then reported `SHUTTLE_LOAD_FAIL` and `LOAD_NO_ITEM_DETECTED`.
- Fix branch: split the go-to-load-point state into request-in-progress and request-accepted states.
  - Source screenshot shows the corrected code using `GOTO_LOAD_POINT_REQUESTING` before `goToTarget.send(true)`.
  - It changes to `GOTO_LOAD_POINT_REQUESTED` only after `sendResult.success`.
  - This split is necessary but not sufficient: the consumed stale event arrived after the successful response, so the requested state must still validate target offset and request generation.
- Correlation branch: reached events must match the active accepted target.
  - Match robot, track, requested offset, request lifecycle, and preferably request/event id or target generation.
  - Track-only matching is insufficient when the same robot remains on the same track but at a different offset.
- Event cleanup branch: independently trace reached-event ACK and pending-state cleanup.
  - Event `1773909873299` was sent 141 times in the available trace, received one recorded ACK, and was sent 104 more times after that ACK.
  - This may keep stale events available, but it is not by itself proof of why central control accepted the event as the active arrival.
- Positive-control branch: an operationally successful load does not prove event correlation is correct.
  - The same M004R control at `16:44:25.781` requested `HT3@3.023` but consumed an older reached event for `HT3@2.42` at `16:44:26.015` and still completed loading.

### Evidence

- Case body with robot ID, station, reported time, and visible source analysis.
- App logs around the load-point request:
  - `goto load point`
  - `begin go to loadPoint`
  - status change into go-to-load-point state
  - `begin send check load command`
  - `LOAD_NO_ITEM_DETECTED`
- Dispatch/RCS trace around the same time:
  - `setTarget` requests with `targetIsLoadPoint:1`
  - `setTargetRes:false` / `setTargetRes:true`
  - `target_reached_event` with event ID/time, `currentTrackName`, `currentOffset`, resend count, ACK, and pending-state cleanup
- Code/config evidence showing whether the state machine distinguishes requesting from requested.
- Physical video/image only to confirm the fault window and parcel drop; do not use it alone to prove state-machine root cause.

### Exclusions

- Do not replace robot load sensors solely from `LOAD_NO_ITEM_DETECTED`; first prove the robot was actually at the requested load point when the load command was sent.
- Do not classify this as station light-curtain failure unless station logs show the parcel was incorrectly tracked before the robot command lifecycle.
- Do not merge with target-reached ack-timeout no-pickup. Ack-timeout no-pickup is a previous reached event not cleared; this branch is an old reached event being accepted as a new arrival.
- Do not treat `setTargetRes:true` as sufficient: a stale reached event may arrive afterward and still be accepted unless request generation and target offset are checked.

### Examples

- `m123-pt-0016`: M004R was requested to `HT3@3.023`; 43 responses contained 42 failures and one success, then an 18.135-second-old `target_reached_event` for `HT3@1.66` was accepted as arrival. Central control entered load logic while odometry was still near `HT3@1.66`, then M004R reported `SHUTTLE_LOAD_FAIL` / `LOAD_NO_ITEM_DETECTED`. The source fix split requesting from requested state, but complete protection also requires target-generation and offset correlation.

- `m123-pt-0016`: local evidence does not include the final merged source-code diff, deployed build, post-fix stale-event injection test, scheduler pending-event state, or a synchronized robot-side trace. The 141 sends and 104 post-ACK sends prove a cleanup anomaly in the available trace, not its internal cause or final duration.

## M123 Layered Reset Epoch And Homing Gate Timeout

Knowledge file: `docs/m123/knowledge/layered-reset-homing-gate-timeout.md`

### First Checks

1. Start from the timeout as a downstream lifecycle symptom.
   - Find the preceding command by robot ID, sequence, target, state transition,
     acknowledgement, motion event, and configured timeout interval.
   - A timeout label does not identify whether dispatch, transport, command
     validation, drive execution, or completion reporting failed.
2. Check whether the move prerequisite was valid in the current epoch.
   - Compare the last successful homing receipt with every later host,
     controller, drive, emergency-recovery, and reconnect epoch change.
   - If the current epoch has no valid homing receipt, the robot is not ready
     for motion even when the state machine has returned to `Idle`.
3. Inspect the command gate before motion starts.
   - `Check -> Move`, a homing warning, motion event 12, and `MOVE START` in one
     timestamp show that the prerequisite warning did not prevent the command
     lifecycle from entering its moving state.
   - If no normal completion follows, the later `END CMD TIMEOUT` is an expected
     downstream consequence of a command that should have been rejected early.
4. Identify the exact reset domain.
   - NXP uptime rollback plus `Booting Zephyr` confirms a controller restart.
   - Continuous NXP uptime plus node `bootup` and heartbeat remote-reset status
     confirms a drive-node epoch change, not another controller restart.
   - OpenWrt uptime is only host evidence and requires a dated observation.
5. Investigate the reset initiator separately.
   - For controller `Reset pin`, collect reset-GPIO source, power rails,
     watchdog/panic state, host control action, and operator action.
   - For drive reset, collect bus/power traces, EMCY/statusword, vendor alarm
     table, NMT source, and drive boot reason.

### Evidence

- Timestamped host `boot_id`, `uptime -s`, system/kernel/watchdog logs, and any
  host-to-NXP reset-control audit.
- NXP reset-GPIO source, reset status registers, panic/watchdog record, power
  rail trace, and deployed firmware identity.
- Raw CAN/CANopen trace covering EMCY, heartbeat/NMT, statusword, both node
  bootups, and the exact vendor error/object mapping.
- Scheduler/WCS command logs and MQTT schema showing emergency, exit, move,
  sequence, timeout creation, and result consumption.
- Homing command/sensor/completion evidence bound to controller and drive boot
  identities, followed by a repeated reset/rehome/move regression.

### Exclusions

- Do not call every homing warning a whole-robot or Wormhole reboot. Prove the
  reset domain from its own epoch evidence.
- Do not call a CANopen node bootup an NXP reboot when NXP uptime remains
  continuous.
- Do not name `0x0005`, `0x3121`, `inf:0x12/0x11`, or abort `84148224` without
  the exact drive/vendor mapping.
- Do not call `END CMD TIMEOUT` a scheduler root cause merely because the alarm
  is emitted upstream; first reconstruct the command/prerequisite/completion
  chain.
- Do not diagnose mechanical homing failure when no homing command, sensor
  transition, or physical homing attempt is present.
- Do not route to MOXA switch loss without path/topology, endpoint address,
  packet, link, or switch evidence.
- Do not treat `PHY 0 is down`, SDMMC access failure, or invalid custom TLV at
  boot as the reset trigger without causal evidence.
- Do not claim recovery from `main task recovered` alone when no command
  completion or current-epoch homing receipt follows.

### Examples

- `m123-pt-0102`: before the NXP uptime rollback, 1341 sampled-in-capture move
  starts have 1341 normal motion-event-19 completions and no homing warning.
  After the rollback, the only four move starts each warn that homing is
  required, emit event 12, and have no event-19 completion.
- `m123-pt-0102`: the NXP controller restarts once with a reset-pin reason.
  Later, including immediately before the May 4 source-reported stop, NXP
  uptime remains continuous while both CANopen nodes fault, boot, and report a
  heartbeat remote reset. This proves distinct controller and drive epochs.
- `m123-pt-0102`: after the May 4 drive-node recovery, the state machine returns
  through emergency exit to `Idle`, accepts a move, warns about missing homing,
  logs `MOVE START`, and enters main-task exception behavior. The actionable
  defect branch is stale/missing homing validity plus a non-blocking command
  gate.

- `m123-pt-0102`: the source has no final correction or retest, and the raw NXP
  log contains no literal UI timeout. The exact alarm correlation is inferred
  from source timing and the non-completing move lifecycle.
- `m123-pt-0102`: NXP reports `Reset pin`, but the reset-pin initiator is
  unknown. The two drive reset causes and the binary MQTT emergency command are
  also unresolved.
- `m123-pt-0102`: the OpenWrt screenshot is not independently dated, so host
  uptime corroborates only a source-claimed May 3 boot window and cannot be
  merged automatically with the NXP reset.

## Load Terminal Lifecycle And Lift Feed Gate

Knowledge file: `docs/m123/knowledge/load-end-ack-gate-lift-not-feed.md`

### First Checks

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

### Evidence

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

### Exclusions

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

### Examples

- `m123-pt-0134`: M003R load seq 363926 is sent at 11:50:08.804 and retried
  2.000 s later. A matching terminal event arrives 150 ms after the retry but
  is logged as load-end failure. A status response follows; the hook clears,
  emits application `ack_cmd`, and changes `isWaitForLoadEnd` false before
  `LOAD_NO_ITEM_DETECTED`. A photo 343 s after the reported symptom still shows
  the parcel on the lift/loading belt.
- `m123-pt-0134`: static code requires no errors, valid shuttle/site state,
  arrived parcel, `isWaitForLoadEnd` and non-force mode before enabling feed.
  No incident-time predicate snapshot identifies the first false condition.

- `m123-pt-0134`: the source says robot loading ACK did not respond, while the
  screenshot also contains a failed matching terminal event, `STATE_ACK` and
  application `ack_cmd`. Raw logs and protocol definitions are required to
  name the failed ACK stage.
- `m123-pt-0134`: raw conveyor data, runtime gate values, synchronized physical
  telemetry, deployed build, exact repair and repeated post-fix result are
  absent. The final root cause and fix remain unknown.

## Load Light-curtain Pre-trigger Causing No-item Detection

Knowledge file: `docs/m123/knowledge/load-light-curtain-pretrigger-forward-parcel-no-item.md`

### First Checks

- Initial-state branch: a sensor is already high when Loading starts.
  - Edge-only logic may wait for a rising edge that the same sensor cannot
    generate until it falls and rises again.
  - State-entry initialization may discard a valid occupied state.
- Multi-sensor branch: UID identity and success sequence are misunderstood.
  - UID 1 is high before Loading and then falls.
  - UID 0 separately rises and falls after Loading starts.
  - Without UID-to-curtain and UID-to-sensor-A/B mapping, do not claim that no
    sensor rose or that the visible UID-0 pulse should have meant success.
- Physical-position branch: the parcel is forward before/while loading.
  - Source attributes this to disabled or ineffective lift-module centering.
  - Media supports forward motion/position but lacks a calibrated centerline,
    stop-position value and effective config snapshot.
- Sensor-quality branch: alignment, blockage, contamination, debounce,
  filtering, wiring or stuck/intermittent values.
  - Dynamic high/low transitions weaken a total dead-sensor hypothesis but do
    not exclude these branches.
- Fallback branch: four-second no-item failure leads to abnormal diversion.
  - Treat diversion as downstream until command ordering proves otherwise.

### Evidence

- UI/central-control identity: robot, barcode/task, station, load command,
  no-item event and abnormal-outlet command.
- Complete robot/NXP logs around load start with every sensor UID, raw and
  filtered level, edge, trigger position, FSM state and terminal A/B values.
- Authoritative mapping from UID 0/1 to physical curtains and sensor A/B.
- Load-handling code for state-entry snapshot, edge/level predicate, debounce,
  timeout, event consumption and stuck-high protection.
- Incident effective centering config, stop-position calibration and a
  measured/known-good parcel-position reference.
- Camera-to-station map and clock offsets when media is joined to log events.
- Exact fixed build plus normal, forward/pre-trigger, stuck-high/foreign-object
  and no-parcel regression results.

### Exclusions

- Do not replace the optical curtain from the no-item UI alone.
- Do not call centering disabled confirmed without incident effective config.
- Do not claim no post-start sensor rise; UID 0 rises in the visible excerpt.
- Do not accept any initial high unconditionally.
- Do not infer station, robot or barcode ownership from video alone.
- Do not merge with stale target-reached false arrival or load-command ACK
  timeout unless those request/arrival/ACK failures are present.
- Do not claim source solutions were merged, deployed or release-ready without
  code, build and adversarial retest proof.

### Examples

- `m123-pt-0044`: UID 1 is high 26 ms before Loading, falls 684 ms after entry;
  UID 0 then pulses high for 411 ms; Loading faults at exactly four seconds and
  reports both terminal sensors zero. Media shows the parcel transfer and
  downstream collection, while source attributes the initial high to a
  forward, uncentered parcel. The reusable conclusion is per-UID initial-state
  and edge-sequence handling, not a proven deployed fix.

- `m123-pt-0044`: no raw robot log, sensor mapping, source code, effective centering config,
  calibrated parcel position, central-control join, fixed build or post-fix
  regression is available.
- Camera/log/UI clocks align only to the incident seconds; exact offsets are
  not measured.
- The source hypothesis is strong enough to prioritize and test, but not to
  name the exact code/config root cause or approve release.

## MOXA Switch Robot Link Loss

Knowledge file: `docs/m123/knowledge/moxa-switch-robot-link-loss.md`

### First Checks

- **Global server/site outage:** lower or exclude when the same server continues reaching a control PC on the intended network while only the robot path fails.
- **Robot external path loss:** prioritize switch port, cable, negotiation, VLAN, MAC learning, loop/storm protection, QoS/BSP, and Wormhole WAN state.
- **DHCP lease/address teardown:** confirm with the last request/ACK, lease duration, first missing renewal window, `DELADDR`, route flush, and application disconnect.
- **Physical link transition:** keep separate from lease expiry. `lan2 Link is Down/Up` supports cable/port/negotiation or field manipulation; address deletion without a link-down marker supports an L3/lease branch.
- **MOXA-specific mechanism:** MOXA-to-TP-LINK rollback/reproduction is strong A/B localization, but port/config/firmware/hardware cause still needs switch telemetry or synchronized captures.
- **Dead downstream controller:** lower when the Wormhole `br-lan` capture shows the downstream device continuing to send traffic while no replies return.
- **Scheduler failure:** treat `END CMD TIMEOUT ERROR` as an effect until network reachability and Wormhole addressing are restored or excluded.

### Evidence

- Synchronized `wwan0` and server-facing PCAPs covering the last ACK, expected renewal, T2, expiry, and address deletion.
- MOXA switch model/firmware, config, port mapping, event/MAC logs, and per-port link/error/drop counters.
- Raw long-ping logs and ARP/neighbour state from both robot and server sides.
- Field-action timeline marking every cable move, port swap, reset, and config change.
- Final correction plus an equivalent-duration regression under the corrected topology.

### Exclusions

- Do not call a server-wide outage while the same server reaches the control endpoint.
- Do not treat `END CMD TIMEOUT ERROR` as scheduler root cause while robot networking is down.
- Do not infer a missing `23:55` DHCP frame from a capture ending at `23:52`.
- Do not treat a `br-lan` packet as proof of `wwan0` transmission.
- Do not merge evidence from different robot IP/MAC episodes into one timeline.
- Do not claim MOXA hardware or one feature is defective without switch telemetry or synchronized packet localization.
- Do not treat disabling `qos`/`bsp` as a fix when the issue reproduces afterward.
- Do not call the issue permanently repaired without the source solution and a controlled regression.
- Do not route to workstation/WLED from a stale equipment label when body, network logs, and switch evidence concern a robot Wormhole path.

### Examples

- `m123-pt-0149`: M123 added a MOXA switch. Robot `J42A67MN` stopped with `END CMD TIMEOUT ERROR`, failed ping, and Wormhole disconnect. TP-LINK rollback was stable for 48 hours; moving back to MOXA reproduced the issue even after disabling `qos` and `bsp`.
- `m123-pt-0149`: same-server probes separate robot `103` loss from a global outage because control PC `123` remains reachable.
- `m123-pt-0149`: the `109` evidence confirms regular 600-second DHCP leasing through `23:50:18`, loss of inbound application traffic before teardown, and `DELADDR`/route flush at `00:15:15`.

- `m123-pt-0149`: exact missing DHCP hop is unresolved because the center capture ends before the expected renewal and the Wormhole capture is on `br-lan`, not `wwan0`.
- `m123-pt-0149`: exact MOXA port/config/firmware or hardware cause and permanent correction remain unresolved.

## MQTT Broker Inflight Robot Discovery

Knowledge file: `docs/m123/knowledge/mqtt-broker-inflight-robot-discovery.md`

### First Checks

- Layer-separation branch: independently test DHCP lease, ARP/ICMP, broker TCP, MQTT CONNECT/CONNACK, subscriptions, discovery/state publish, broker delivery, and central-control consumption.
  - In `m123-pt-0136`, source text says two robots could not be found while all Wormhole IP addresses could be entered/viewed in `DHCCP_SERVER`; this is a source claim, not captured reachability evidence.
  - If lower-layer access is confirmed, prioritize MQTT application state before replacing network or power hardware.
- Outgoing QoS flow-control branch: inspect effective `max_inflight_messages`, inflight count, PUBACK/PUBREC progress, retries, queues, drops, and `$SYS` metrics.
  - Mosquitto defines this parameter as the global maximum number of outgoing QoS 1/2 messages simultaneously being transmitted, handshaken, or retried; it is not a robot connection-count limit.
  - Full-fleet startup could create a burst, but `m123-pt-0136` has no broker counters or logs proving saturation.
- Restart-state branch: broker restart can independently clear connections, sessions, retained/transient state, or a stalled delivery path.
  - Source text states: `将调整mosquitoo max_inflight_messages 为300 重启mqtt的broker后恢复`.
  - Because the setting change and restart were combined, the case does not identify which action caused recovery.
- UI-alarm branch: the image confirms generic startup/reset symptoms, not a per-robot power or MQTT cause.
  - Local screenshot shows repeated entries from `2026-05-11 16:57:51` to `18:52:14`.
  - The visible abnormal text is `解除急停后启动，该问题发生。请检查机器人电源状态`; multiple handling rows show `RESET SYSTEM`.
- Central-consumer branch: central discovery state/cache remains open because no consumer log or before/after robot list exists.
- Scheduler branch: deprioritize while robots are absent from discovery; re-enter only after discovery succeeds and task assignment fails.

### Evidence

- Missing robot IDs, Wormhole IP/MAC, MQTT client IDs, expected discovery/state topics, and central-control state transitions.
- DHCP lease, ARP/ICMP, broker TCP, and MQTT CONNECT/CONNACK evidence for each missing robot.
- Mosquitto version and effective configuration before/after changing `max_inflight_messages` to `300`.
- Broker restart log, service name, version, and timestamp matching recovery.
- MQTT broker logs around robot add/startup: client connect/disconnect, outgoing QoS 1/2 inflight count, PUBACK/PUBREC timing, queued/dropped messages, retained/session state, and subscriptions.
- `$SYS` metrics including published, queued, and dropped message counters where enabled.
- Restart-only and setting-change-only comparison when operationally safe.
- Before/after screenshot or API output showing the two robots reappeared after broker change.
- Repeated full-fleet startup or equivalent-duration regression proving recovery is durable.

### Exclusions

- Do not equate `DHCCP_SERVER` access with end-to-end MQTT discovery; verify every layer with the exact missing robot IDs.
- Do not state that IP reachability was observed when only the source claims it.
- Do not treat `max_inflight_messages` as a client/robot-count limit; it controls simultaneous outgoing QoS 1/2 handshakes.
- Do not treat repeated `RESET SYSTEM` as the root cause; it is an operational recovery action or alarm handling symptom unless logs prove reboot causality.
- Do not diagnose physical power failure from the generic UI alarm without robot-specific telemetry.
- Do not route to station dispatch/load-stall knowledge from `M123` alone; require station, parcel, `oppositeShuttle`, or dispatch-loop evidence.
- Do not attribute recovery uniquely to `300`; the broker restart was part of the same intervention.
- Do not claim `max_inflight_messages=300` as universally correct; record robot count, QoS, broker version, acknowledgement behavior, queue limits, and message rate first.
- Do not call the correction durable without broker evidence, before/after discovery proof, and a repeat startup regression.

### Examples

- `m123-pt-0136`: the source reports that M123 Mini Pro could not find two robots, that Wormhole IPs were enterable in `DHCCP_SERVER`, and that operation recovered after adjusting `mosquitoo` / Mosquitto `max_inflight_messages` to `300` plus restarting the broker. The image independently confirms only six generic startup-after-emergency-stop alarm rows and repeated `RESET SYSTEM` handling.

- `m123-pt-0136`: remains evidence-limited because it lacks missing robot/client IDs, independent reachability proof, effective config, broker/central logs and counters, isolated interventions, exact recovery timing, before/after robot lists, and repeat-startup validation. The exact mechanism and permanent fix are unconfirmed.

## M123 No-scan Same-layer Task Misses Other-site Shuttle Trigger

Knowledge file: `docs/m123/knowledge/no-scan-same-layer-task-other-site-trigger-missing.md`

### First Checks

1. Task was absent, duplicated, stale, or assigned to the wrong station,
   layer, track, parcel, or shuttle.
2. No shuttle was eligible because of state, location, reservation, lock,
   mode, station ownership, or stale cache.
3. Task/parcel became ready before a shuttle was present, and the dispatch
   predicate was not reevaluated when the shuttle later arrived.
4. Predicate ran but failed `ARRIVED_SITE`, station UUID, same-layer, track,
   sample-wall, or candidate filters.
5. `tryToLetOtherSiteShuttleLeave` ran but dispatch intent was rejected,
   deduplicated incorrectly, overwritten, or not consumed.
6. Dispatch command was sent but robot motion or arrival failed downstream.
7. UI/task state was stale while backend state differed.
8. Watchdog raised a generic exception without recording the blocker.
9. Claimed same-layer recheck was not deployed, idempotent, or durable.

### Evidence

- Scheduler/RCS logs from task creation through alarm, with stable task,
  parcel, station, track, sample-wall, shuttle, and dispatch-intent IDs.
- Conveyor events proving when the parcel reached the final segment.
- Station/shuttle snapshots at both work-ready and robot-ready transitions.
- Predicate inputs, candidate list, per-candidate exclusion reasons, and
  `tryToLetOtherSiteShuttleLeave` call/result.
- Watchdog configuration and exact blocker recorded at alarm time.
- Old/new code and deployed build mapping for the robot-arrival same-layer
  recheck.
- Post-fix tests for both event orders, simultaneous triggers, no candidate,
  stale state, restart/reconnect, repeated delivery, and recurrence.

### Exclusions

- Do not claim a cyclic deadlock without a wait-for cycle.
- Do not blame scanner/RFID from no-scan mode alone.
- Do not infer M001R offline from non-arrival, or event-time eligibility from a
  later green status.
- Do not infer executed or skipped code from the explanatory flowchart.
- Do not infer a timeout setting from timestamp proximity.
- Do not close from source fix prose or UI screenshots without code/build and
  post-fix event-order tests.
- Do not merge with target-reached ACK timeout, load-no-item, or repeated
  go-to-target routes without their specific signatures.

### Examples

- `m123-pt-0012` confirms the observable pattern: source-stated M001R/B3 task,
  later unknown exception, later all-green robot view, and a source diagram
  whose other-site trigger is guarded by `ARRIVED_SITE` and station UUID.
- It confirms a useful liveness diagnostic route; it does not independently
  confirm that the depicted function was skipped in the event.

- `m123-pt-0012`: exact task/parcel identity, event ordering, current-station
  shuttle state, predicate inputs, candidate exclusions, dispatch-intent
  lifecycle, timeout, deployed fix, and recurrence remain unverified.

## Recover Command Protocol Success Without Operational Recovery Proof

Knowledge file: `docs/m123/knowledge/recover-cmd-ack-success-no-physical-recovery.md`

### First Checks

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

### Evidence

- Raw central-control/zigbee and M003R logs covering the full recovery window.
- Protocol definition for ACK, terminal result, and error-clear semantics.
- Pre/post robot error set, FSM/status, sensor, and motion telemetry.
- Popup request/event mapping and central-control cleanup code path.
- Opened detail for the `11:51:05` unknown exception.
- Synchronized physical video and exact deployed firmware/service builds.
- Fix diff/config change plus repeated positive and negative retests.

### Exclusions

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

### Examples

- `m123-pt-0130`: sequence `363939` receives a matching ACK and a successful
  terminal result. The source says physical recovery failed and the UI later
  shows an unknown exception, but the screenshot does not contain post-END
  robot-state proof. The durable lesson is to require operational
  postconditions after protocol success.

- `m123-pt-0130`: robot post-state, physical behavior, popup correlation,
  unknown-exception linkage, original no-item cause, deployed correction, and
  repeated retest all remain unresolved.

## M123 Self-test No Available Grid Candidate Exhaustion After Forced Discharge

Knowledge file: `docs/m123/knowledge/selftest-no-available-grid-cache-mismatch.md`

### First Checks

1. Confirm the terminal error and generated query.
   - Record site, shuttle, `trackName`, `sampleWallId`, and exact failure time.
2. Account for persistent-grid candidates at that same time.
   - Query `systemId`, `status`, `ban`, `type`, track, wall group, `orderUuids`, and
     stable grid UUIDs.
3. Reconcile active test orders and missions against the candidate UUIDs.
   - A mission reset to `already` is not proof that its order and grid were released.
   - Require `mission-finish`, `takeSingleOrder`, `updateGridWhenOrderFinish`, or an
     equivalent explicit cleanup marker.
4. Only after DB/ownership accounting, inspect runtime cache and box binding.
   - Compare DB candidates with `findGridByGridUuid(...).boxUuid` at the failure
     second and record rejected UUIDs.
5. Inspect WCS/usable-state synchronization if cache entries are missing.
   - Correlate WCS registration, box-binding sync generation, usable changes, and
     process epoch with the same incident window.
6. Keep trigger and recovery separate.
   - Scan timeout may initiate no-scan self-test flow but does not explain why the
     candidate set is empty.
   - A reset that clears orders is operational recovery evidence, not a permanent
     fix without a same-query retest.

### Evidence

- No branch-specific failure payload with DB candidate UUIDs/count and cache
  candidate UUIDs/count at 09:56:53 or 09:58:47.
- No same-second DB snapshot including candidate status and `orderUuids`.
- No same-second runtime cache/`boxUuid`, WCS-enable, or binding-generation snapshot.
- No code diff proving the intended cleanup semantics after forced discharge.
- No same-query post-reset or post-fix successful test-order retest.

### Exclusions

- Do not call persistent DB absence excluded without a failure-time snapshot using
  the exact application query, including `systemId` and ownership fields.
- Do not call cache mismatch confirmed from the code path alone.
- Do not infer incident-time WCS health from a synchronization or registration more
  than an hour later.
- Do not call physical grid shortage when retained software ownership accounts for
  the candidate set.
- Do not diagnose scanner hardware from `scan timeout` plus a downstream no-grid
  return.
- Do not claim permanent correction from forced reset alone.

### Examples

- `m123-pt-0015`: six B0 test missions created between 09:54:17 and 09:56:21
  were reset to `already` after abnormal handling but remained in the active mission
  list. Both later random-order attempts failed against the same query. At 10:03 the
  forced reset removed eight test orders and reset their grids, including the six
  recent B0 grids.

- `m123-pt-0015`: retained test-order ownership is the strongest supported failure
  branch, but the exact internal branch remains unconfirmed because failure-time DB
  and cache candidate lists were not logged and no same-query retest is available.

## Server Status Bit Power-cycle Conveyor Reinit

Knowledge file: `docs/m123/knowledge/server-status-bit-power-cycle-conveyor-reinit.md`

### First Checks

1. Reconstruct the power-cycle timeline before treating the feeder as a standalone motor failure.
   - In `m123-pt-0141`, source text records door-lock drive-power cut at `13:04:19`, successful restart at `13:21:10`, both feeders not homing, station 2 motor error recoverable, and station 1 CAN heartbeat loss not recoverable until `9352` restart.
   - Local log `assets/m123-pt-0141/retry-source-EcmKbfXCyoJe3dxThICcP1pHnUe.log` first shows node 7 heartbeat timeout at `13:04:23.769`, followed by nodes 4/3/2/1 and 110 timeout lines in the inspected power-cut window, then six `PDO disable failed` events and `sys shutdown enter disable state` at `13:05:07`.
2. Check whether central control sent the server power-state transition.
   - Protocol screenshot `retry-image-004-VnDnbZ6KcomnEfxuExacwpbwnvh.png` defines `server status bit1` as power state: `0: 紧急停止`, `1: 良好`.
   - Inspect the original protocol image when generated image descriptions conflict. For this case the original pixels clearly show `0: 紧急停止`, `1: 良好`; a source-generated alt description reverses them and is not evidence.
   - Packet screenshot `retry-image-003-VrhDbGQVao5jV5xtIOvcsAmAnjd.png` shows sent messages `01 02 62 ...` and `01 01 62 ...` at 13:08:59-13:09:00. By the documented byte order, byte 3 is server status; `0x62` has bit1 set, so both messages still report power `良好` after the 13:04 cut.
   - This directly supports one stale-high sample. Request raw packet history before calling every transition frame-confirmed.
   - Source analysis says the missing bit1=0 transition prevented feeder-side peripheral reinitialization.
3. Separate expected power-cut CAN fallout from the recovery blocker.
   - Heartbeat timeouts during the power-loss window can be a consequence of drive-power cut.
   - A persistent unrecoverable `供包机CAN节点心跳丢失` after restart points to stale recovery state or missing reinitialization, not necessarily a broken CAN device.
4. Compare recoverable motor error versus non-recoverable heartbeat loss.
   - UI screenshot `retry-image-002-YQspbLHPGoR17bxqQ84cydaCn2b.jpg` shows `2026-06-05 13:21:10` errors: `供包机电机错误` and `供包机CAN节点心跳丢失`.
   - Source text says station 2 recovered after motor-error recovery, while station 1 heartbeat loss could not recover until `9352` restart.
5. Validate recovery by service restart and subsequent homing.
   - Local log shows `sys running enter enable state` at `2026-06-05T13:21:11`, `homing complete, target reached`, `position origin reached`, then one `SDO response error` / `can_bus_SDO_write()` at `13:21:12`.
   - Screenshot `retry-image-001-JwwVbtBiboOPyjxunsxciEDunLc.jpg` shows the upper system at `13:21:10` entering running, detecting `M123-SITE-1-CONVEYOR: receive-conveyor-error: CONVEYOR_EVENT_0X0F`, `DOOR-B open`, and clearing site package caches.
   - The local feeder log contains no standalone `9352` process/restart record; preserve that link as source-reported operational sequence rather than exact process proof.

### Evidence

- Raw central-control packet/log history proving every `server status bit1` transition before, during, and after the power cut; current screenshot proves a stale-high sample at 13:08:59.
- Exact command/process identity for `9352` and its restart log.
- CAN heartbeat or candump trace showing whether nodes resumed after `9352` restart.
- Confirmation that station 1 and station 2 run the same feeder firmware/config before comparing recovery behavior.
- Target object/index and impact of the immediate post-homing SDO write failure.
- Current-source revision `223` contains exactly four images and one log attachment; all five are acquired. The old queue `asset_count=7` was an intake overcount, not an evidence gap.

### Exclusions

- Do not diagnose a damaged motor or CAN board only from heartbeat loss during the power-cut window.
- Do not treat station 2's recoverable motor error as identical to station 1's unrecoverable heartbeat loss; compare post-recovery behavior.
- Do not claim bit1 root cause as frame-level confirmed unless raw status-write logs or protocol frames are available.
- Do not ignore the screenshot evidence: documented byte order plus `0x62` directly supports bit1=1 at the sampled post-cut time, even though raw history is absent.
- Do not use generated image alt text when it contradicts readable protocol pixels; record the conflict and use the original image as the source of truth.
- Do not equate `position origin reached` with fully clean recovery while the immediate SDO write failure remains unexplained.
- Do not route this to C134/Mantis power knowledge from the word `重启`; this is an OmniSort M123 feeder/conveyor power-state reinit case.

### Examples

- `m123-pt-0141`: source timeline and screenshots show door-lock drive-power interruption, restart at `13:21:10`, feeder motor error plus CAN heartbeat loss, and source-reported recovery after `9352` restart. Local log confirms first heartbeat timeout at 13:04:23.769, repeated nodes 7/4/3/2/1 timeouts, 13:05:07 shutdown-disable, 13:21:11 re-enable, 13:21:12 homing/origin, and an immediate SDO write failure. Protocol screenshots decode sent server-status byte `0x62` with bit1=1 at 13:08:59 after the cut.

- `m123-pt-0141`: raw bit-transition history and `9352` restart logs are missing. The stale-high sample is screenshot-confirmed, but the complete transition sequence, exact service identity, and post-restart CAN health are unresolved.

## M123 Shutdown Stuck At Same-position Destination Correlation Boundary

Knowledge file: `docs/m123/knowledge/shutdown-same-position-destination-message-id-collision.md`

### First Checks

1. Establish the visible state and time boundary.
   - Record the operator request time, UI timestamp, frontend version, system
     ID, shutdown status, and any visible blocker.
   - A persistent spinner proves rendered state, not the backend shutdown
     stage, command delivery, or hardware power state.
2. Separate frontend projection from authoritative backend state.
   - Trace UI request, API receipt, shutdown generation, backend state
     transition, polling or push updates, timeout/cancellation, terminal
     result, and rendered state.
   - Check whether the backend is pending, rejected, failed, complete but
     projected stale, or blocked on a named predicate.
3. Reconstruct persisted state after shuttle mode.
   - Capture the last shuttle command, active destination, pending response,
     task generation, current semantic stage, and shutdown initialization.
   - Test whether a stale generation or pending destination survives into the
     shutdown flow.
4. Reconstruct both destination intents.
   - Preserve each semantic purpose, physical position, request ID, generation,
     send time, sender state, and expected transition.
   - The same coordinate can legitimately represent different semantic stages;
     position equality must not collapse their identities.
5. Reconstruct scheduler `reached` behavior.
   - Determine whether the scheduler returns immediate `reached` because the
     device is already at the physical position.
   - Verify which request and semantic stage the response belongs to, and
     whether the behavior is specified as idempotent.
6. Resolve correlation-ID semantics.
   - A response echoing its request ID is normal in many protocols and is not
     an ID collision by itself.
   - Call an ID collision only when two distinct requests reuse an ID contrary
     to the protocol, or when evidence shows a response was matched to the
     wrong generation or semantic stage.
7. Keep alternate shutdown barriers open.
   - Inventory robot/task locks, active missions, station predicates,
     registration and safety state, backend exceptions, and the final
     power/shutdown command.
   - Visible scanner or wave data does not identify the blocking predicate.

### Evidence

- Frontend request and status-update records around the shutdown window.
- Central-control logs with shutdown generation, pre-state, destination
  creation, semantic stage, physical position, request ID, response handling,
  state transition, timeout, rollback, and terminal result.
- Scheduler/RCS logs with request receipt, dedupe or same-position decision,
  `reached` generation, correlation fields, and send result.
- Exact request/response payloads and the protocol schema defining request-ID,
  response-correlation, timestamp, uniqueness, and idempotency semantics.
- Persisted task/state snapshot before shutdown and after the immediate
  `reached` response.
- Every shutdown blocker predicate and the evidence used to clear or retain it.
- Code diff, build/config identity, deployment record, and migration or state
  cleanup associated with the source-stated abnormal-flow change.
- Controlled post-change replay under the same shuttle-mode precondition,
  including duplicate, delayed, out-of-order, and immediate `reached`
  responses.

### Exclusions

- Do not call equal request/response correlation IDs a collision without the
  protocol contract and at least two distinct request lifecycles.
- Do not call the source-authored message mechanism confirmed without raw
  central-control and scheduler payload or log evidence.
- Do not classify the fault as scanner/RFID from `未扫条码`, scan records, or
  archive metadata.
- Do not infer emergency-stop activation or safety-clear state from indicator
  color without the UI legend and raw producer.
- Do not infer backend shutdown progress, power-command delivery, or hardware
  health from a frontend spinner.
- Do not merge this branch with repeated target-reached ACK timeout unless the
  event shows timeout/retry rather than an immediate response.
- Do not merge it with robot-lock or disabled-grid shutdown without a matching
  blocker predicate.
- Do not call `修复异常流程` a verified fix without a code/deployment identity
  and controlled post-change result.

### Examples

- `m123-pt-0025`: after overnight shuttle mode, the source says shutdown was
  requested at about `09:00`; a `09:20:46` M123 UI screenshot directly shows
  both the shutdown card and footer still in `正在关机`. The screenshot does
  not contain destination, scheduler, message-ID, backend-stage, or repair
  evidence.

- `m123-pt-0025`: the source attributes interruption to same-position
  destinations, an immediate `reached` response using the same message ID or
  timestamp, and missing central-control abnormal-flow handling. Raw requests,
  responses, protocol semantics, state snapshots, code diff, deployment, and
  post-change retest are absent, so exact ID reuse, misassociation, root cause,
  and repair remain unconfirmed.

## Go-To-Target Send Storm Without Completion

Knowledge file: `docs/m123/knowledge/shuttle-load-stall-dispatch-loop.md`

### First Checks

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

### Evidence

- Central-control request ID and scheduler/RCS setTarget request, response, callback, timeout, and retry trace.
- K02A17MN robot-side command receipt, execution, response, FSM, motion, CAN, and connectivity logs for 16:30:17-16:30:39.
- Exact deployed branch commit, package/image hash, configuration, and process start identity.
- CPU, event-loop, queue, disk, and log-drop telemetry during the storm.
- Timestamped video or synchronized UI snapshot identifying physical robot, parcel ownership, site, and movement.
- Recovery action and repeated production-mode before/after results.

### Exclusions

- Do not claim K02A11MN failed to leave from this log; its direct lifecycle ends with target success and leave site.
- Do not infer that the UI shows multiple stalled stations; the original screenshot has no such per-cell stall text.
- Do not use scanner EHOSTUNREACH lines from another time as the cause unless the exact target transaction depends on and aligns with that scanner.
- Do not call this a motor, CAN, network, or robot-controller fault without same-window lower-layer evidence.
- Do not treat missing application success as proof that the command never reached or was never executed by the robot.
- Do not call the source-reported branch update causal without commit/build/config identity and regression evidence.
- Do not claim recovery or full duration: the supplied log ends while the send storm is active.

### Examples

- m123-pt-0142 confirms the diagnostic pattern: one K02A17MN target start lacks success while an immediate same-robot/same-target control succeeds; the failed request emits at least 34,677 duplicate sends with no state advance.

- m123-pt-0142 has no confirmed first failing component, root cause, recovery action, code fix, or post-fix production result.

## M123 Shuttle Test Mode Partial Auto-run: Error Visibility And Config-gated Fake Load

Knowledge file: `docs/m123/knowledge/shuttle-test-mode-partial-auto-run-single-origin-error.md`

### First Checks

1. **Incident identity**
   - Join reset, start, site, robot, mission, config, process/build, and UI time.
2. **Robot availability**
   - Online/idle, offline list, registration, heartbeat, voltage, and command path.
3. **Startup and homing**
   - Homing start/success by track and transition to running.
4. **Initial mission fan-out**
   - First arrival and mission create/set/finish by robot, track, and site.
5. **Station error publication/visibility**
   - Error generation/set, service receipt, state commit, and guard evaluation
     are separate edges.
6. **Single-origin fallback**
   - Empty-loop eligibility, reason-coded rejection, terminal state, wake, and retry.
7. **Config-gated load policy**
   - Effective value, site scope, source, consumer process/build, shutdown/reload,
     and exact predicate.
8. **Recovery and release closure**
   - Error clear, all-shuttle mission cycles, arrival-order permutations,
     exact build/config, and repeated no-recurrence tests.

### Evidence

- Complete per-shuttle startup and mission lifecycle counters.
- Station error set/receive/commit/clear timeline with stable site and operation IDs.
- Exact `single origin` empty-loop predicate, result contract, and retry path.
- Incident-time effective config dump for both sites and every consuming process.
- Config schema, source precedence, edit audit, shutdown/restart evidence, code
  predicate, commit, package/image hash, and deployment identity.
- Repeated all-seven-shuttle tests before and after the claimed change.

### Exclusions

- Do not diagnose offline/registration when all expected robots are online/idle
  and the offline list is empty.
- Do not diagnose homing when every track aligns origin and running is reached.
- Do not infer continuous operation from static UI label colors.
- Do not use a later `isUpLiftDamperWithLoad=是` screenshot as incident config.
- Do not infer config `false` from a fake-load message without code/build mapping.
- Do not call the source proposal applied or fixed without an edit/restart and retest.
- Do not collapse error set, receipt, guard, fallback, and recovery into one event.
- Do not start with network, CAN, motor, or power when a within-log control shows
  all the same shuttles executing missions.
- Keep separate from far-end homing gates, forced-discharge helper dispatch, and
  loaded-shuttle-not-leaving branches.

### Examples

- `m123-pt-0151`: all seven shuttles pass health/homing. K02A11MN and
  J42A58MN continuously run; J42A67MN slips through once before station-error
  receipt; four others immediately hit the error plus single-origin skip.

- `m123-pt-0151`: incident config, exact consumer code/build, intended startup
  error lifecycle, applied config change, restart, and all-seven retest are absent.

## Duplicate Same-Target Reached Event Stuck Without Matching ACK

Knowledge file: `docs/m123/knowledge/target-reached-ack-timeout-global-reached-no-pickup.md`

### First Checks

1. Evidence identity
   - Join source station/robot, UI robot state, track/offset, parcel, mission,
     event ID, connection session, process instance, and timestamp.
2. Station package path
   - Verify package detection, ready state, lift waiting/loading, parcel
     ownership, and mission creation.
3. Duplicate same-target request
   - Compare request IDs, arrival gap, idempotent-hit result, generated event
     IDs, single-flight state, and duplicate-suppression key.
4. Event and ACK transport
   - Trace sender send, receiver receipt, receiver decision, ACK generation,
     ACK send, sender receipt, and session continuity.
5. Sender correlation and cleanup
   - Verify event-ID match, pending-event removal, retry cancellation, state
     clear, and permission to advance.
6. Scheduler mission progression
   - Verify parcel assignment, next-target generation, target acceptance, and
     why no later M003L target reached the sender before reset.
7. Robot physical and local FSM
   - Compare `global_reached`, command acceptance, actual departure, pose,
     motion/CAN/DM evidence, and station position.
8. Recovery and release
   - Identify reset initiator, exact build/config, controlled duplicate-request
     reproduction, post-fix no-scan result, rollback, and recurrence window.

### Evidence

- Receiver/scheduler receipt, duplicate decision, ACK generation/send, and
  rejection logs for the exact event ID.
- Packet capture plus sender/receiver connection, session, process-instance,
  and clock alignment.
- Scheduler task DB and parcel/mission/robot assignment snapshot at the symptom
  time.
- Synchronized robot physical pose, HT coordinate mapping, and UI projection.
- Exact reset initiator, code commit, package/image hash, config, and process
  identity.
- Controlled duplicate same-target test and repeated fixed-build no-scan run.

### Exclusions

- Do not call this a total TCP outage when other inbound messages and ACKs
  continue.
- Do not name scheduler, receiver, network, or robot firmware as root cause
  without the missing receiver/transport edge.
- Do not replace motor, CAN, DM, or mechanical parts without aligned
  lower-layer evidence.
- Do not blame `scan_trigger_on/off() failed` solely from its presence when
  the same package cycle advances to ready/loading.
- Do not infer robot assignment from station readiness or a static layout.
- Do not treat UI `去装货点` as proof of command receipt or physical movement.
- Do not call a restart/reset a permanent fix.

### Examples

- `m123-pt-0030` confirms a sender-observed completion anomaly: two
  idempotent M003L `HT2@3.023` requests arrive 67.308 ms apart; the first
  reached event is ACKed in 2.274 ms, while the second distinct event is sent
  4,507 times without a matching sender-observed ACK before reset.

- `m123-pt-0030` does not identify the receiver decision, selective transport
  behavior, sender correlation defect, scheduler mission gate, reset initiator,
  code fix, recurrence result, or release state.
