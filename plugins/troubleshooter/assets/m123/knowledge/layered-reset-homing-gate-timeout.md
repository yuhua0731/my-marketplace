# M123 Layered Reset Epoch And Homing Gate Timeout

source_set: `m123-pt-0102`
case_count: 1 M123 Mini drag-chain shuttle test-mode timeout case
status: runtime rules for separating host, controller, and CANopen-drive reset
epochs before diagnosing a post-reset homing prerequisite and downstream
command timeout

## Symptoms

- M123 Mini drag-chain shuttle test mode reports `END CMD TIMEOUT ERROR`.
- A move reaches `MovementProgress::Move` or logs `MOVE START`, but the robot
  logs `Please execute homing before moving` and never reports the normal
  motion-completion event.
- The same evidence bundle may contain an OpenWrt uptime screenshot, an NXP
  uptime rollback/Zephyr boot, and CANopen node bootups. These are independent
  reset domains until timestamps and boot identities prove otherwise.

## Reset Domain Model

| Domain | Positive reset evidence | What it does not prove |
| --- | --- | --- |
| Wormhole/OpenWrt host | dated `boot_id`, `uptime -s`, kernel/system boot log, or a timestamped uptime observation | NXP reset, drive reset, or who initiated either reset |
| NXP/Zephyr controller | monotonic `UPTIME` rollback plus boot banner; reset-reason register after boot | the external initiator of `Reset pin`, or a Wormhole host reboot |
| CANopen drive/node | controller uptime remains continuous while heartbeat consumer reports node state 0/`bootup`/`CO_EM_HB_CONSUMER_REMOTE_RESET` | NXP or host reboot, or the vendor-specific cause of the drive reset |
| Scheduler/transport session | reconnect/session/sequence change in upper-level logs | physical device reboot without matching device-side evidence |

Treat each domain as a separate epoch. Record `{host boot identity, controller
boot identity/uptime, drive node boot counters, upper session/sequence}` on one
timeline. Never use the generic word `重启` to merge them.

## Fault Tree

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

## Diagnostic Rules

- Maintain a homing receipt bound to a reset epoch, not a process-global
  boolean. A dependent controller/drive epoch change invalidates the receipt
  until homing succeeds again in that epoch.
- Before `MainController::Idle -> Move`, hard-reject a move whose homing receipt
  is absent or stale. Return a specific `REHOME_REQUIRED` result; do not enter
  `MovementProgress::Move`, emit `MOVE START`, or wait for the generic end-command
  timeout.
- Emergency recovery and CANopen node re-enable do not by themselves restore
  positioning validity. Keep the robot non-ready until node identity/state,
  position reference, and current-epoch homing are proven.
- Correlate timeout UI time to the originating move. In long timeout paths, the
  alarm may occur tens of seconds after the prerequisite warning; search the
  earlier command window rather than only the alarm timestamp.
- Compare pre/post epoch behavior. A sequence of normal event-19 completions
  before reset and only event-12/no-completion attempts after reset strongly
  localizes the failure to reset-state recovery or gating, not ordinary route
  geometry.
- Preserve raw CANopen codes (`err`, `reg`, `bit`, `inf`, abort code) when the
  exact vendor table/object dictionary is absent. Their chronology is usable;
  their semantic name is not.
- `Reset reason: Reset pin` names the hardware reset input observed by the
  controller. It does not identify power, watchdog, host, cabling, EMI, or an
  operator as root cause.
- Treat boot-time PHY, filesystem, or config errors as context unless their
  effect on reset initiation, homing state, or command gating is proven.

## Search Terms

- `m123-pt-0102`
- `END CMD TIMEOUT ERROR`
- `Please execute homing before moving`
- `MovementProgress::Check -> MovementProgress::Move`
- `got motion evt 12`
- `got motion evt 19`
- `MOVE START: target: 1660mm`
- `main task exception`
- `UPTIME:247597`
- `UPTIME:25`
- `Booting Zephyr OS build v4.0.0`
- `Reset reason: Reset pin`
- `operation enabled -> fault`
- `NodeMGR: node 1 bootup`
- `NodeMGR: node 2 bootup`
- `CO_EM_HB_CONSUMER_REMOTE_RESET`
- `CO_SDOclientUpload error`
- `OpenWrt 24.10.2`
- `uptime`

## Exclusion Checks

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

## Confirmed Examples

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

## Unresolved Examples

- `m123-pt-0102`: the source has no final correction or retest, and the raw NXP
  log contains no literal UI timeout. The exact alarm correlation is inferred
  from source timing and the non-completing move lifecycle.
- `m123-pt-0102`: NXP reports `Reset pin`, but the reset-pin initiator is
  unknown. The two drive reset causes and the binary MQTT emergency command are
  also unresolved.
- `m123-pt-0102`: the OpenWrt screenshot is not independently dated, so host
  uptime corroborates only a source-claimed May 3 boot window and cannot be
  merged automatically with the NXP reset.

## Logs And Files To Inspect

- NXP logs spanning the last normal move, every uptime rollback/boot marker,
  reset reason, homing receipt, Move state transition, motion event, and command
  completion or timeout.
- Raw CAN/CANopen capture and controller logs for node heartbeat/NMT state,
  EMCY, statusword, SDO request/response, node bootup, remote-reset status, and
  the controller uptime at each node event.
- Scheduler/WCS command and result logs with robot ID, sequence, target,
  validation result, dispatch time, ACK, completion, and timeout creation.
- Timestamped Wormhole/OpenWrt `boot_id`, `uptime -s`, system/kernel/watchdog
  logs, and any host-to-controller reset-control audit.
- Homing command, sensor transitions, physical completion, stored receipt,
  controller/drive boot identities, and the pre-Move gate decision.

## Likely Causes

- High-confidence operational mechanism: homing validity is absent or stale
  after a dependent controller/drive epoch change, while the pre-Move check
  logs a warning but still enters the moving command lifecycle.
- Likely state-contract defect: emergency/node recovery exposes `Idle` or
  command readiness before current-epoch position reference and homing receipt
  are established.
- Likely timeout mechanism: the non-completing move remains pending until an
  upper layer emits a generic end-command timeout rather than receiving an
  immediate `REHOME_REQUIRED` rejection.
- Unknown initiating causes: who asserted the NXP reset pin and why both drives
  reset cannot be named from the available evidence.

## Evidence Needed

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

## Specialist Routing

- Start with `embedded-software` for controller epoch, reset reason, state
  machine, homing receipt, and pre-move hard gate.
- Add `can-bus` for drive-node epoch, heartbeat remote reset, EMCY/statusword,
  NMT, SDO, and vendor-code evidence.
- Add `robot-motion` for homing reference validity and post-reset motion safety.
- Add `scheduler-traffic` for command sequence, timeout ownership, and explicit
  `REHOME_REQUIRED` propagation.
- Add `network-infra` only for independently timestamped Wormhole/OpenWrt host
  epoch or transport evidence.
