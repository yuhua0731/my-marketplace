---
name: embedded-software
description: Use when diagnosis involves embedded logs, NXP logs, firmware startup, reboot markers, uptime resets, state-machine transitions, MQTT client behavior, overlay/SD-card issues, IO, sensors, or module logs.
---

# Embedded Software Specialist

## Focus

- NXP logs
- firmware startup/self-check
- `UPTIME` reset and reboot markers
- HSM/node402/state-machine transitions
- overlay/SD-card/logging failures
- MQTT client behavior on robot
- sensor and actuator state from robot-side logs
- host-side firmware utilities, packaged runtimes, subprocesses, and native exits

## Checks

- Identify last log before fault and first log after recovery.
- Confirm a reset epoch with two independent monotonic clocks or one rollback
  plus startup markers; do not infer the owning layer or initiator from a
  counter name.
- Keep host, embedded-controller, downstream-node, and upper-session reset
  epochs separate. A controller uptime rollback plus boot banner proves that
  controller restarted; `Reset pin` does not name the initiator, and a CANopen
  node bootup with continuous controller uptime is a downstream-node reset.
- Treat logger `Missing block(s)`, sequence gaps, or a capture beginning after
  startup as an explicit completeness limit. Absence of watchdog, panic,
  brownout, or reset-reason text cannot exclude those causes when early blocks
  are missing.
- Split service recovery from operational recovery. CAN, DHCP, MQTT, config,
  and heartbeat recovery do not prove pose restoration, homing/readiness,
  scheduler task availability, command acceptance, or physical transition.
- For registration-boundary faults, retain the raw floating-point position,
  transformed value, serialized/rounded request, effective bound, response and
  per-robot state transition with one correlation ID or tight timestamp window.
  A later accepted registration proves guard input sensitivity, not the
  deployed map, coordinate source or root-cause fix; retain reset/home order and
  exact build/config identity for that distinction.
- Bind retained readiness such as homing to the current dependent reset epoch.
  Reject motion before entering its moving state when the receipt is absent or
  stale; a warning followed by `MOVE START` and a later timeout is a failed
  prerequisite gate, not successful command acceptance.
- If logs start after the event, mark pre-event evidence missing.
- For OpenWrt images that forbid config migration, inspect compatibility
  metadata, overlay preservation, first-boot markers, and the exact initializer
  before trusting the generated network config. A retained marker can skip an
  initializer, but it is only a hypothesis until failed-device state proves it.
- For startup disconnect alarms, align process start/restart, config load,
  listener bind, each client connect/handshake, readiness publication, and UI
  aggregation. A `tail -f` view that begins after the alarm cannot prove the
  initiating sequence, even if later initialization looks normal.
- For startup under power or safety preconditions, trace UI intent, request ID,
  API receipt, one authoritative versioned state snapshot, every guard result,
  acceptance/rejection, state transition, side effects, cancellation, terminal
  reason, and rendered state. UI button disablement is not the safety boundary:
  the backend must fail closed on absent/stale/unknown required state before
  entering STARTING or issuing effects.
- Keep a predicate that is absent before request separate from one that becomes
  invalid during startup. The latter needs a safe abort and distinct reason.
  Map each UI indicator to its raw producer, sample time, quality, cache age,
  power domain, and expected state; page colors or unrelated rail voltage do
  not prove the guard input.
- For an embedded `net iface` or equivalent MAC readout, record the exact
  interface name, its IP/L2 segment, physical board/robot identity, outer access
  endpoint, and timestamp. Do not equate that internal interface with an
  upstream DHCP/ARP endpoint without an authoritative topology or derivation.
- Separate robot-side MQTT loss from AP/server path loss.
- Record separate timestamps for local status generation, MQTT enqueue,
  publish/QoS acknowledgement, broker ingress, and RCS/RMS consumption. A
  robot-local `COMPLETE_FAILURE` proves generation, not delivery.
- When recovery is claimed, search the remaining log for the matching episode
  closure. MQTT reconnect, heartbeat response, or missing packets can coexist
  with a continuously increasing `NoRead status ongoing` counter.
- For self-check failures, identify module and firmware/config context.
- For charging-pile depletion, keep coordinate arrival, mechanical contact,
  charger delivery, and BMS acceptance as separate states. Align final command,
  pose, motor velocity, battery/pack current, contact/relay state, uptime, and
  heartbeat; `bat_percentage = 0` is not a physical shutdown edge while logs
  continue, and motor-drive `PowerFsm` initialization is not charger evidence.
  Add a bounded no-charge watchdog after arrival instead of allowing indefinite
  stationary battery drain.
- For cross-device recovery races, trace event generation, transport receipt,
  state commit, guard evaluation, command emission, acknowledgement, and
  physical transition separately. A missing visible error must not be treated
  as success while the paired transaction is pending or unknown. Require the
  exact code diff and repeated event-order permutations before naming a guard
  or state variable as the fixed root cause.
- For a feeder/lift parcel handler that receives an expected resource
  rejection after begin-leave, treat the rejection and physical-flow
  compensation as separate transitions. Preserve parcel ownership and handler
  generation until exactly one rollback, retry, quarantine, safe return or
  fallback command reaches acknowledged terminal state. Clear the feeder error
  latch only from that same committed outcome; resource release and unrelated
  recovery callbacks are not substitutes. Inject duplicate, delayed, missing
  and out-of-order leave, release, fallback and acknowledgement events, and
  require idempotent convergence across service restart.
- For safety-sensor recovery, preserve raw input, debounce, alarm latch,
  acknowledgement/clear, obstruction state, homing/readiness, motion permit,
  and recovery generation as distinct transitions. Alarm clear is not
  functional readiness. Make replay idempotent, reject stale generations, and
  prove the controller and scheduler converge after duplicate callbacks,
  partial state commits, and process restart.
- For feeder recovery with forward and backward force-discharge, treat
  direction as an explicit branch and regression dimension. Compare
  product-specific handler selection, guards, cleanup, callbacks, and terminal
  contracts in both directions; forward success does not prove backward
  coverage. A source-named missing branch or commit is a strong lead, but the
  exact diff, deployed build, and one-/two-station retest remain required.
- For retried load commands, log command-receipt ACK, terminal event,
  application ACK, timeout and hook cleanup as separately directed stages. A
  matching `reply_seq` can carry failure, and an application `ack_cmd` is not
  automatically the robot command ACK. Treat names such as
  `ACK_TIMEOUT_ERROR` inside a hook/config object as configured outcomes until
  timer expiry or the actual terminal reason proves which path fired.
- For a recovery command with matching ACK and a successful terminal result,
  define what each stage guarantees and emit the post-recovery error set, FSM,
  telemetry and physical-readiness result. Do not infer fault persistence from
  lines that precede the terminal event or infer state mutation from a handler
  name. A protocol-success callback must not become UI operational success
  until the specified postconditions and central-control convergence pass.
- For behavior-changing service or device configuration, capture the effective
  value at event time for every site/process, config source and precedence,
  read timestamp, consuming predicate/build, mutability rule, and required
  reload or restart. A later UI value or a branch-flavored log message such as
  `fake load success` does not prove the incident value. Require an edit audit,
  exact code mapping, deployed identity, and repeated before/after behavior.
- For edge-driven load or presence sensors, snapshot each UID's raw and
  filtered level at FSM entry and preserve its own edge history, trigger
  position and terminal mapping. Do not claim "no rise" when another UID
  rises, and do not equate any initial high with success. A safe initial-high
  path needs an active transaction, debounced occupancy, plausible
  direction/second-sensor sequence, one-shot consumption and a stuck-high or
  foreign-object watchdog. Verify normal, pre-triggered, stuck-high, no-item
  and incomplete/reversed sequences on the exact deployed build.
- For baffle-robot loads that lower a gate before arming Loading, compare every
  failed and successful session relative to FSM entry. A repeated UID edge
  during GateDown before Loading, followed by the same UID edge after Loading
  in controls, isolates an arm-ordering race; final A/B zero does not erase
  earlier pulses. Verify empty-move gate policy, gate-down/load-arm barrier and
  pre-entry occupancy handling independently, because suppressing gate-up may
  remove one setup without making edge consumption generally safe.
- For firmware flashing failures, classify the exact stage before diagnosing:
  host/DLL load, target connect, erase, program, verify/readback, reset/boot, or
  runtime. Map a verify address to the exact image and memory target, preserve
  expected/actual bytes and image/readback hashes, and treat visible runtime
  behavior as execution evidence rather than bit-exact flash proof.
- When power or reset may interrupt flashing, align rail/reset/boot-reason and
  power-controller state with bootloader entry, erase, program, verify/readback,
  and first boot. Require a stable no-reset window; after interruption, enter a
  supported recovery path, cleanly rewrite, verify image/hash/version, cold
  boot, test communication/function, and repeat the update before closure.
- For a Windows/PyInstaller flash-tool exit, preserve the signed, unsigned, and
  hexadecimal process status before interpreting the last child-tool line.
  `0xC0000374` is native heap corruption, so capture WER and a full dump, inspect
  the faulting module/stack/heap, and compare packaged GUI versus direct CLI with
  the same board, image hash, port, version, baud, reset mode, and environment.
  Do not name a visible DLL as root cause without stack evidence, and do not
  treat direct CLI success as proof that the GUI or post-flash firmware works.
- For actuator profile configuration, validate motor-specific unit and
  gear-ratio conversion before writing acceleration/deceleration objects. If a
  required write aborts, latch initialization failure and do not continue with
  stale/default values; prove successful write and readback before enabling
  motion.
- For an actuator direction mismatch, trace operation intent through the NXP
  logical axis, command sign/scaling, homing/move convention, CAN target, drive
  polarity, and physical output. Preserve the NXP branch/commit/binary hash,
  deployed readback, and direction-related diff. A drive software-version field
  or source-reported firmware update does not prove NXP identity, causality, or
  closure.
- For a vertical axis that descends after emergency stop, align E-stop input,
  drive enable/STO, commanded and actual velocity, brake command, contactor or
  coil state, and mechanical engagement. Treat power-off manual backdrive as a
  separate static brake/reducer test, not proof of a software sequence fault.
- For storage issues, check overlay usage, mount failure, missing rotated logs, and recurrence.
- For long-run mixed robot failures attributed to logs under `/dev`, resolve
  the effective mount and writer before accepting the attribution. Preserve
  file count/bytes/inodes, mountinfo, `MemAvailable`, shmem/slab, process
  RSS/FDs, OOM/kmsg, uptime, and restart counters at fixed intervals; align the
  first resource threshold to each heartbeat, decoder, motion, and alarm event.
  Devtmpfs or SquashFS alone is not the defect, and mixed alarms do not prove
  one cause. Keep independent motor/CAN/DM branches open, deploy bounded
  logging with rotation/backpressure, and soak beyond the original window with
  affected/control and post-restart readback before closure.

## Output

- exact log lines and timestamps
- firmware/state-machine branch status
- excluded branches
- required firmware/config/logging follow-up
