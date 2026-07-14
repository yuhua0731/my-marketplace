# M123 Wormhole Reboot Homing Before Moving Timeout

source_set: `m123-pt-0102`
case_count: 1 M123 Mini drag-chain shuttle test-mode timeout case
status: runtime routing rules for M123 `END CMD TIMEOUT ERROR` cases where
robot-side logs prove a wormhole/NXP reboot and lost homing state before move
commands continue

## Symptoms

- M123 Mini drag-chain shuttle test mode reports `END CMD TIMEOUT ERROR`.
- Robot logs show `Please execute homing before moving` during normal operation.
- The issue may be described as a command timeout, but local evidence points to
  a robot-side reboot followed by movement without a fresh homing gate.
- Wormhole/OpenWrt uptime can be used to cross-check the reboot window.

## Fault Tree

1. Start from the timeout symptom.
   - In `m123-pt-0102`, the source title reports M123 Mini drag-chain shuttle
     test-mode `END CMD TIMEOUT ERROR`.
   - The raw robot log does not contain the literal timeout string, so the
     timeout is source/UI symptom evidence, not local log text.
2. Check robot uptime continuity before diagnosing scheduler timeout.
   - Local log drops from `2026-05-03T01:58:21Z` uptime `247597` to
     `2026-05-03T02:00:29Z` uptime `25`.
   - The same post-drop window prints `*** Booting Zephyr OS build v4.0.0 ***`.
3. Inspect post-boot bring-up evidence.
   - Boot context includes `PHY 0 is down`, `eth_nxp_enet_mac: Link is down`,
     LittleFS mount, `fatfs: SDMMC disk access init ERROR!`,
     `cfg: Failed to read custom TLV or invalid magic`, CANopen initialization,
     and MQTT interface-not-ready messages before link readiness.
4. Check motion commands after reboot.
   - At uptime `88`, the controller accepts `cmd_pos 1660000mm`, transitions
     through `MovementProgress::Check -> MovementProgress::Move`, then warns
     `Please execute homing before moving`.
   - Similar warnings repeat at uptime `155`, `224`, and much later at
     `93551`.
5. Separate root cause from operational branch.
   - Confirmed operational branch: reboot cleared homing state and move
     commands were still attempted.
   - Unknown reboot trigger: no reset reason, watchdog, power, kernel, dmesg,
     or central-control dispatch log is local.

## Diagnostic Rules

- For M123 `END CMD TIMEOUT ERROR`, search robot/NXP logs for an uptime reset
  and `Booting Zephyr OS` before treating it as a pure scheduler timeout.
- If `Please execute homing before moving` appears soon after a reboot, require
  a post-reboot homing cycle or command gate before accepting further move
  commands.
- Use OpenWrt `uptime` only as corroboration; prefer robot-side uptime drop and
  boot markers for the hard reboot proof.
- Treat `PHY 0 is down` during boot as link bring-up context. It is not enough
  to claim an external switch/network root cause without pre-reboot link loss,
  peer-side ping/ARP evidence, or switch logs.
- Collect reset reason, watchdog/power trace, OpenWrt logs, NXP boot reason,
  and central-control dispatch logs before claiming the reboot cause.

## Search Terms

- `m123-pt-0102`
- `END CMD TIMEOUT ERROR`
- `Please execute homing before moving`
- `Booting Zephyr OS build v4.0.0`
- `UPTIME:247597`
- `UPTIME:25`
- `PHY 0 is down`
- `eth_nxp_enet_mac: Link is down`
- `OpenWrt 24.10.2`
- `Wormhole login: root`
- `cmd_pos 1660000mm`
- `MovementProgress::Check -> MovementProgress::Move`
- `MOVE START: target: 1660mm`
- `main task exception`
- `fatfs: SDMMC disk access init ERROR!`
- `Failed to read custom TLV or invalid magic`
- `CANopen stack initialized`

## Exclusion Checks

- Do not route to MOXA switch robot link loss unless the case has MOXA/TP-LINK
  topology comparison, server-to-robot ping loss, and control endpoint evidence.
- Do not route to test-mode partial auto-run unless the case has
  `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS`, `has single origin point`, or
  per-shuttle mission-generation imbalance.
- Do not route to far-end boot homing status gate unless logs show homing
  success followed by `status: 10, validStatus: 20,200,220`.
- Do not treat `fatfs` or `cfg` boot errors as root cause without evidence that
  configuration/storage failure caused the reboot or blocked homing.

## Confirmed Examples

- `m123-pt-0102`: M123 Mini drag-chain shuttle test mode reported
  `END CMD TIMEOUT ERROR`. Local logs prove one robot-side uptime reset and
  Zephyr boot at `2026-05-03T02:00:29Z`, followed by move commands that warn
  `Please execute homing before moving`. The reusable branch is reboot-induced
  homing-state loss plus missing post-reboot movement gate, not confirmed MOXA
  link loss or station-error dispatch imbalance.

## Unresolved Examples

- `m123-pt-0102`: no final source resolution, reset reason, power/watchdog
  evidence, central-control dispatch log, or post-fix retest is local. The
  case can support the diagnostic branch, but not the exact reboot trigger.

## Logs And Files To Inspect

- Case body:
  `cases/accepted/m123/0102-GJhDwEQvhiwFnFk9gnFcuLG8nxe-2026-05-06-M123-Mini拖链机器人穿梭车测试模式告警END-CMD-TIMEOUT-ERROR.md`.
- Runtime screenshot:
  `assets/m123-pt-0102/001-image-5cc27cf08d2b.png`.
- Wormhole/OpenWrt uptime screenshot:
  `assets/m123-pt-0102/002-image-defacbb5e7ea.jpg`.
- Reboot-window screenshot:
  `assets/m123-pt-0102/003-image-2e4a2af8c796.png`.
- Raw robot log:
  `assets/m123-pt-0102/004-source-KO4ObPO0roAL5lx0ardclKginqd.log`.

## Likely Causes

- Wormhole/NXP reboot clears robot-side homing state while upstream movement
  dispatch still attempts test-mode move commands.
- Missing reboot-detection or post-reboot homing gate allows
  `MovementProgress::Move` to run before homing is restored.
- Reboot trigger remains unknown; candidate branches include power/reset,
  watchdog/software fault, OpenWrt/NXP restart, storage/config read problem, or
  an external action not preserved in local evidence.

## Evidence Needed

- OpenWrt system/kernel logs and raw uptime capture with timestamp.
- NXP reset reason, watchdog/panic reason, power/voltage history, and dmesg or
  boot reason.
- Central-control/scheduler logs around post-reboot move commands showing why
  move dispatch was allowed before homing was restored.
- Post-fix retest proving reboot detection forces re-homing or blocks move
  commands until homing is complete.

## Specialist Routing

- Start with `embedded-software` for uptime reset, Zephyr boot, homing-state
  lifecycle, reset reason, and boot-time storage/config errors.
- Add `robot-motion` for homing prerequisite and move command gating.
- Add `network-infra` for wormhole/OpenWrt uptime and link bring-up evidence.
- Add `can-bus` for CANopen reinitialization and node-state impact after boot.
- Add `scheduler-traffic` only after central-control dispatch logs are
  available to inspect why move commands continued after reboot.
