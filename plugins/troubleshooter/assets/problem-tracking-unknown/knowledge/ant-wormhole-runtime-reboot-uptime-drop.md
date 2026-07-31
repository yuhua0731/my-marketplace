# Ant Wormhole Reset-Epoch And Recovery Boundaries

source_set: `problem-tracking-unknown-pt-0081`,
`problem-tracking-unknown-pt-0115`
case_count: 2
status: runtime diagnostic knowledge for Ant/Wormhole application-runtime and
shared OrangePi/edge-host reboot reports

## Symptoms

- An Ant robot is reported to have rebooted during normal operation.
- An application log has a large timestamp gap and an `UPTIME` rollback,
  followed by startup and reconnect markers.
- Several Ant robots may stop together while robot logs remain `IDLE` and a
  shared OrangePi loses process sessions or shows a new boot time.
- A short surveillance clip may show one robot transition from motion to a
  stationary green-lit state while providing no host, broker, robot-log, or
  second-robot evidence.
- DHCP or MQTT may recover while robot pose, readiness, command acceptance, and
  task availability remain unproved.

## Reset-Scope Model

Track these epochs separately:

1. edge host or OpenWrt boot epoch;
2. embedded-controller boot epoch;
3. application/logging-process epoch;
4. downstream CAN-node epoch;
5. scheduler/broker session epoch.

One counter rollback names only the layer that owns that counter. Correlate
independent clocks, startup markers, boot reasons, process/session continuity,
and upstream offline/online events before extending the conclusion to another
layer.

## Fault Tree

1. **Prove a new reset epoch.**
   - Prefer two independent monotonic signals or one rollback plus a complete
     startup sequence.
   - For A2036, wall-clock records jump from `07:53:45Z` to
     `07:55:43Z`; `UPTIME` rolls `7295 -> 43`; the internal timer rolls
     `02:01:13.653 -> 00:00:26.585`; CANopen and network startup follow.
   - This proves a new logging-runtime epoch, not by itself a whole-host,
     whole-robot, controller-only, or process-only reset.
2. **Inspect the last complete operation.**
   - A2036's final visible spin command reports `COMPLETE_SUCCESS` and
     returns `MainTop::Idle`.
   - That excludes a visible command timeout/failure. It does not exclude
     motion/load, delayed power, watchdog, or hardware triggering.
3. **Separate service recovery from operational recovery.**
   - CANopen startup, DHCP `192.168.40.10`, gateway `192.168.40.1`, MQTT
     resolution/connection, config receipt, and barcode startup prove
     transport/service initialization.
   - For A2036, the remaining capture has no later command status; MainTop
     enters `Unknown`; position and motor state remain zero. Pose,
     readiness, homing, task availability, command acceptance, and return to
     service are therefore not proved.
4. **Assess evidence completeness before using negative searches.**
   - Zero hits for watchdog, panic, HardFault, brownout, reset reason, and
     kernel errors are weak when early boot/event blocks are missing.
   - `Missing block(s): previous block_id 0, current block_id 376` immediately
     after startup means a reset reason could be outside the capture.
5. **Test shared-host scope.**
   - Simultaneous robot stops, normalized host boot time near the event, lost
     `screen` sessions, and no host terminal/display favor a shared edge-host
     branch.
   - First record each clock's timezone, offset magnitude, offset direction,
     and measurement time. In pt-0115, the source says the Pi clock differed by
     about 15 minutes but does not give the direction, so `11:15` cannot be
     placed reliably against the `11:26` event.
   - A missing interactive `screen` session is process-continuity evidence, not
     standalone proof of a host reboot. Check boot ID/uptime and the supervisor
     or service restart record independently.
   - They still do not distinguish board, storage, power, watchdog, kernel, or
     manual reset without host evidence.
6. **Inspect process supervision and recovery.**
   - Identify every robot-facing process previously launched under `screen`,
     its service owner, restart policy, readiness probe, dependency ordering,
     and post-boot session/task restoration.
   - A host reboot is not operationally sufficient as the stop cause unless
     the missing process or session is tied to both robots' command path.
7. **Keep neighboring branches distinct.**
   - Low-temperature repeated power-cycle failure to detect
     `192.168.40.1` is a network-boot branch, not this normal-operation
     reset-epoch branch.
   - A manual robot reboot while a system is paused followed by heartbeat-gate
     failure is an upper-session/readiness branch.
8. **Close with cause-specific proof.**
   - A replacement observation is useful mitigation evidence, not exact
     component causality.
   - Require the suspected cause, deployed change, and repeated same-condition
     tests that prove both connectivity and operational recovery.

## Diagnostic Rules

- First align UTC and local time, then find the last good record and first
  startup record.
- Never compare a host boot timestamp with an event until clock offset
  direction and measurement time are known; retain an interval when only an
  approximate magnitude is available.
- Confirm reset epoch with a second monotonic clock or startup sequence; never
  infer the reset layer from `UPTIME` alone.
- Keep host, controller, process, downstream node, and scheduler session epochs
  separate.
- Treat `screen` loss as a process/session-continuity clue. Corroborate a host
  reboot with boot ID, monotonic uptime, `last reboot`, journal or kernel
  startup markers, then inspect supervisor/autostart behavior.
- Record the final command and state before the gap. A successful command only
  excludes visible command failure.
- Treat DHCP/MQTT reconnect as transport recovery, not root cause and not full
  robot recovery.
- Search the entire remaining capture for pose restoration, readiness/homing,
  command status, task receipt, and state-machine closure.
- If a logger reports missing blocks, explicitly downgrade absence-of-error
  evidence and request an uninterrupted boot/reset-reason capture.
- Reconcile host `last reboot`, dmesg/watchdog/power, controller reset reason,
  logger block continuity, downstream bootup frames, and scheduler
  offline/online plus task availability on one timeline.
- For multiple robots stopping together, prioritize shared host,
  communication, or upper-session continuity before independent mechanical
  causes.
- Treat a green indicator and robot `IDLE` as local-state observations, not
  proof that the shared command path, task session, or recovery handshake is
  available.

## Evidence Needed

- Edge-host/OpenWrt `last reboot`, boot log, dmesg, kernel panic, watchdog,
  supervisor, filesystem/storage, thermal, and reset reason.
- Controller reset-cause register, boot banner, reset input, brownout, rail
  voltage/current, and battery voltage waveform.
- Complete logger sequence covering early startup without missing blocks.
- Scheduler/broker heartbeat, offline/online, session, task, and command
  availability around the same UTC window.
- AP/switch, ping/ARP, packet capture, and broker-side ingress if network cause
  is suspected.
- Post-reset pose, homing/readiness, task receipt, command result, and physical
  transition.
- Deployed hardware/software identity plus repeated idle, motion/load,
  reconnect, and restart acceptance tests.

## Logs And Files To Inspect

- Search application/controller logs for `UPTIME rollback`, `UPTIME:7295`,
  `UPTIME:43`, `02:01:13.653`, `00:00:26.585`,
  `CANopenStack starting`, `MainTop::StartState -> MainTop::Unknown`,
  `Missing block(s)`, `net_dhcpv4`, and `MQTT client connected`.
- Search host and scheduler records for `last reboot`, `boot time`,
  `boot_id`, `screen process`, `systemd`, `supervisor`, `restart policy`,
  `watchdog`, `brownout`, `reset reason`,
  `scheduler offline online`, `pose restore`, and `command availability`.

## Likely Causes

- Confirmed category for pt-0081: application/logging runtime entered a new
  reset epoch; exact scope and initiator are unknown.
- Candidate pt-0081 branches: edge-host/OpenWrt reset, embedded-controller
  reset, process restart, power interruption/brownout, watchdog, kernel fault,
  manual reset, or hardware instability.
- Source-supported pt-0115 branch: shared OrangePi/edge-host reboot and lost
  robot-facing process continuity. The local video proves a physical stop
  window only; raw host and robot records are unavailable.
- Candidate pt-0115 mechanisms: board, storage, power, watchdog, kernel, or
  thermal instability; replacement success narrows mitigation but does not
  identify the exact failed mechanism.

## Exclusion Checks

- Do not turn a runtime counter rollback into a whole-device or Wormhole-host
  reboot claim without cross-layer evidence.
- Do not infer watchdog, brownout, kernel, manual reset, or hardware cause from
  uptime and startup markers alone.
- Do not infer AP/MQTT root cause from successful reconnect; require pre-event
  path failure.
- Do not infer barcode NoRead cause when warnings repeatedly recover and no
  causal transition aligns with the reset.
- Do not infer full recovery from CAN/DHCP/MQTT startup alone.
- Do not infer low-temperature LAN failure without cold-cycle recurrence and
  repeated gateway-detection failure.
- Do not transfer pt-0115's shared OrangePi/replacement evidence to a
  single-robot case without matching host evidence.
- Do not treat one surveillance video as proof that two robots stopped, that
  robot logs ended `IDLE`, or that a shared host rebooted.
- Do not align pt-0115's Pi `11:15` boot time to the `11:26` stop until the
  approximately 15-minute offset direction is known.
- Do not treat a missing `screen` session as host-reboot proof without an
  independent boot-epoch marker.
- Do not call replacement success an exact board, storage, or power root cause.

## Confirmed Examples

- **pt-0081:** source reports A2036 Wormhole reboot around local `15:53`.
  Dual monotonic rollback and startup markers prove a new logging-runtime
  epoch. Final pre-gap command succeeds and transport initializes afterward.
- **pt-0115:** two Ant robots stop together; robot-side records remain normal
  or `IDLE` according to the source. A reviewed 22.684-second clip directly
  shows one robot move into view and then remain stationary with green
  illumination during the `11:26` window. The source excludes an MQTT-server
  restart and correlates OrangePi boot time plus lost `screen` sessions; later
  no-terminal/no-display symptoms and industrial-PC replacement support a
  shared-host reliability branch and mitigation, not exact mechanism.

## Unresolved Examples

- **pt-0081:** the captured interval does not prove operational re-entry.
  Reset layer, initiator, cause, fix, and retest remain unknown.
- **pt-0115:** raw host cause, exact failed component/mechanism, and formal
  post-replacement recurrence closure remain unavailable.

## Specialist Routing

- Start with `embedded-software` for clock continuity, boot markers, reset
  scope, logger completeness, and state-machine recovery.
- Add `network-infra` for host/AP/DHCP/MQTT/session timelines.
- Add `hardware` when brownout, rail, board, storage, thermal, or replacement
  evidence exists.
- Add `robot-motion` only for last-command/load and post-reset
  pose/readiness evidence.
- Add `vision-media` only when display, indicator, or physical-state media is
  supplied.
