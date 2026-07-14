# Ant Reboot Command Cancel Collision Chain

## Symptoms

- In OmniFlow dense traffic, one Ant disappears or restarts while a motion command is active; a later command record may be `CANCELLED` with `failureReason: Rebooted`, and a collision is reported nearby.
- `test-floor-traffic-pt-0108`: source reports A3766 heartbeat loss at local `16:55:52` and collision at `16:56:44`; command history later records `Rebooted`.
- `test-floor-traffic-pt-0009`: source reports A3767 constant blue light/stoppage and following A3769 impact; Wormhole recovery evidence shows low uptime and runtime/network/CAN-capture reinitialization.

## First Checks

1. Bound runtime continuity before assigning cause.
   - Compare last robot log record, first low-uptime record, boot/reset reason, heartbeat disappearance/recovery, and command status.
   - An uptime drop across a log gap proves restart/discontinuity between segments; it does not identify exact reset time, trigger, or whether impact came first.
2. Preserve the active command edge.
   - Record command set/label, target, speed/acceleration, obstacle-avoidance flag, last pose/reference/velocity, and completion state.
   - A delayed `CANCELLED / Rebooted` record is an outcome, not reset-cause evidence.
3. Verify traffic safety after visibility loss.
   - Check whether the last occupied/conflict segment remains conservatively blocked as ghost occupancy until physical state is confirmed.
   - Inspect heartbeat timeout, reservation hold, route release, follower admission, and manual recovery.
4. Reconstruct physical order with synchronized identities.
   - Map dynamic robot labels to physical serials/annotations and align robot, scheduler, command-history, and CCTV clocks.
   - Monitoring video ending before the reported collision is pre-event context; a post-event whiteboard/photo does not establish first contact.
5. Localize the reset initiator.
   - Preserve reset registers, watchdog/hard-fault/core dump, brownout/rail/boost/battery data, operator actions, network state, and event-local CAN evidence.
   - Keep collision-induced reset open until reboot-before-impact is independently proven.

## test-floor-traffic-pt-0108 Evidence

- Current Feishu revision `76` exposes five assets: NXP log, post-event whiteboard, MP4, and two command-history screenshots.
- At `08:55:19Z`, A3766 command-label-3 MOVE targets `(102000,108000)`, max velocity 2000, max acceleration 400, and `obstacleAvoidance: false`.
- At `08:55:21Z`, A3766 remains in motion near `(101998.016,106574.625)` with `v=677.393799` and reference near `y=106578`.
- The 84,069-line log then jumps 1,305 seconds to `09:17:06Z`; uptime drops `13523 -> 53`, followed by CANopen startup and later MQTT recovery.
- The full log contains no event-local `DM LOST`, `FUTURE_STATE_NOT_MATCH`, interface link transition, CAN heartbeat timeout, SDO error, bus-off, motor fault, MCUboot, reset reason, watchdog, hard fault, or brownout evidence.
- Command history shows command-label-9 `PROCESSING` at `08:55:52.516Z` and command-label-10 `CANCELLED / Rebooted` only at `09:30:29.427Z`.
- CCTV overlay covers approximately local `16:55:58-16:56:30`; multiple Ant units move in dense traffic, but labels and first contact are unreadable and the clip ends before the source's `16:56:44` collision time.
- The post-event whiteboard annotates `J20A44AN`, `J20A48AN`, `J37A71AN`, and `J37A66AN`; no supplied mapping connects those identities to A3766 or collision order.

## Fault Tree

- Robot-controller/NXP restart while the command set was active.
- Reset initiator: firmware/watchdog/hard fault, battery/boost/power, controller hardware, operator action, or impact-induced reset.
- Scheduler stale-occupancy/reservation handling after heartbeat loss.
- Physical participant mapping, clock alignment, and first-contact order.
- Network visibility loss versus actual controller reset.
- DM/localization and CAN branches only when event-local evidence appears.

## Logs And Files To Inspect

- Robot/NXP log: command receive/status, last pose/reference/velocity, wall-clock gaps, UPTIME drops, boot/reset reason, crash/watchdog, CANopen, DM, interface, and MQTT recovery markers.
- Command history: payload timestamp, command set/label, `PROCESSING`, `CANCELLED`, `failureReason`, and whether the record is robot-originated or upstream reconciliation.
- Heartbeat and scheduler logs: last heartbeat, timeout policy, ghost occupancy, reservations, route release, follower admission, reconnect, and manual recovery.
- Media: full timestamp bounds, readable identity, camera/robot clock offset, first stop/contact, and post-event participant mapping.
- Power/CAN evidence when present: controller/boost/battery rails, reset inputs, raw CAN, CANopen state, node heartbeat, motor faults, and bus state.

## Likely Causes

- Robot-controller runtime restart during an active move, with firmware/watchdog/hard-fault, power/brownout, controller hardware, operator action, and impact-induced reset still competing initiators.
- Traffic protection that released or failed to preserve stale occupied/conflict space after heartbeat loss.
- Network visibility loss masquerading as restart only when raw heartbeat/interface/MQTT chronology contradicts the uptime evidence.

## Exclusion Checks

- Do not infer reset time or cause from delayed `CANCELLED / Rebooted` alone.
- Do not call reboot the proven collision initiator until heartbeat/reset and collision clocks establish order; impact-induced reset remains possible.
- Do not classify DM camera/link loss from recurrent NoRead warnings or unrelated earlier GVCP timeouts without event-local `DM LOST`, future-state mismatch, or link evidence.
- Do not classify CAN root cause from archive metadata or post-restart `CANopenStack starting`; require raw frames, CANopen errors, node heartbeat loss, motor faults, or power evidence.
- Do not identify A3766 or first contact from unlabeled video or an unmapped post-event whiteboard.
- Do not call scheduler fault confirmed without reservation/occupied-segment/route-release evidence.
- Do not claim a fix without corrective action and recurrence-free replay.

## Evidence Needed

- Raw heartbeat and reconnect history for the affected robot.
- Continuous robot logs through reset, reset reason/registers, crash dump, watchdog, brownout, rail/boost/battery telemetry, and operator actions.
- RCS/RMS/SAS reservation, occupied/conflict-segment, route-release, follower-admission, and collision-event logs.
- Dynamic-label-to-physical-serial mapping and synchronized robot/scheduler/CCTV clocks.
- Video covering the complete impact window with readable identities or independently aligned positions.
- Event-local interface, MQTT, raw CAN, CANopen/motor, and controller-power evidence.
- Corrective action plus repeated dense-traffic replay and recurrence duration.

## Confirmed Examples

- `test-floor-traffic-pt-0108`: active A3766 command plus a later uptime reset/log discontinuity and delayed `CANCELLED / Rebooted` outcome. This proves restart during a missing interval, not reset cause or collision direction.
- `test-floor-traffic-pt-0009`: low-uptime Wormhole startup, MQTT/control resubscription, CAN/BRLAN capture restart, and A3767 label recovery support a robot-runtime restart family; reset cause and collision order remain open.

## Unresolved Examples

- `test-floor-traffic-pt-0108`: exact reset time/cause, raw heartbeat edge, participant mapping, scheduler reservation behavior, impact order, corrective action, and recurrence result remain unavailable.
- `test-floor-traffic-pt-0009`: no reset reason, raw scheduler reservations, label-readable synchronized collision sequence, component fix, or recurrence acceptance is available.

## Specialist Routing

- `embedded-software`: runtime continuity, reset reason, watchdog/hard fault, firmware, and startup/recovery sequence.
- `robot-motion`: active command geometry, last pose/velocity, stoppage, and physical collision order.
- `scheduler-traffic`: heartbeat-loss handling, ghost occupancy, reservation retention, route release, and follower admission.
- `vision-media`: clock bounds, label visibility, post-event positions, and first-contact reconstruction.
- Add `network-infra` for shared/interface/MQTT outage evidence and `can-bus` only for event-local CAN/CANopen/motor evidence.
