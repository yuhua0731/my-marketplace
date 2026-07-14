# Ant Wormhole Runtime Reboot Uptime Drop

source_set: `problem-tracking-unknown-pt-0081`, `problem-tracking-unknown-pt-0115`
case_count: 2 G-building Ant robot wormhole/edge-host runtime reboot cases
status: runtime routing rules for Ant/Wormhole and OrangePi edge-host cases
where robot-side state can look idle/healthy while controller uptime, boot
time, process continuity, or connectivity evidence proves a reboot branch

## Symptoms

- Ant robot in a test environment is reported as having a wormhole reboot.
- Robot application log shows an uptime drop during operation.
- After the reboot, network and MQTT may reconnect normally, so the reboot
  symptom can be hidden if only post-recovery network state is checked.
- Two Ant robots may stop at the same time with solid green indicators, no
  alarm, and final robot state `IDLE` when the shared OrangePi/edge host
  reboots.
- Previously created `screen` sessions disappearing, Pi boot time near the
  event window, repeated no-terminal/no-display failures, and successful
  industrial-PC replacement are edge-host reboot or hardware-reliability
  evidence.

## Fault Tree

1. Prove reboot from robot-side uptime discontinuity.
   - In `problem-tracking-unknown-pt-0081`, source says G building robot
     `A2036` wormhole rebooted around `15:53`.
   - Local log drops from `2026-04-03T07:53:45Z` `UPTIME:7295` to
     `2026-04-03T07:55:43Z` `UPTIME:43`.
   - The gap is about 118 seconds, consistent with reboot/reconnect time.
   - In `problem-tracking-unknown-pt-0115`, the direct proof is not an app
     uptime counter; it is OrangePi boot time `2026-05-07 11:15`, about
     15 minutes clock offset, and lost `screen` processes near the `11:26`
     stop window.
2. Inspect last visible activity before the gap.
   - The last command before reboot is
     `A2036-SET-2026-04-03T15:53:42.043568-0`.
   - It completes with `status:COMPLETE_SUCCESS`, and the main state returns
     to idle.
   - For `problem-tracking-unknown-pt-0115`, source says robot logs showed no
     abnormal error and final state was `IDLE`; that shifts attention from
     robot motion to the shared edge host.
3. Inspect post-reboot recovery.
   - CANopen stack starts, wireless interface initializes, DHCP gives
     `192.168.40.10`, gateway is `192.168.40.1`, MQTT resolves
     `192.168.2.40`, and MQTT connects.
   - This proves post-reboot recovery, not the reboot root cause.
   - If OrangePi cannot be reached later, external display has no signal, and
     terminal access is impossible, treat it as a hardware/board/storage/power
     reliability branch until host logs prove otherwise.
4. Check whether the log contains reset-cause evidence.
   - No local `<err>`, `FATAL`, `watchdog`, `panic`, `HardFault`, or explicit
     reset reason appears around the uptime drop.
   - Application logs alone are insufficient to decide power, watchdog,
     kernel, OpenWrt, or hardware cause.
   - Host boot time and lost sessions prove reboot continuity but do not by
     themselves distinguish brownout, watchdog, kernel panic, SD-card/storage,
     or board failure.
5. Separate from low-temperature LAN detection failures.
   - This branch is runtime reboot with DHCP/MQTT recovery.
   - It is not the low-temperature repeated power-cycle case where
     `192.168.40.1` detection fails.
6. Verify mitigation.
   - Replace the suspect OrangePi with an industrial PC or known-good
     OrangePi.
   - Monitor whether simultaneous Ant stop and host reboot recur.

## Diagnostic Rules

- Search for `UPTIME` discontinuity first when users report wormhole reboot.
- Record the last command/status before the gap and the first boot/recovery
  markers after the gap.
- Treat DHCP/MQTT reconnect as recovery evidence; do not mistake it for root
  cause.
- When robot logs have no error and the final state is `IDLE`, still inspect
  OrangePi/edge-host boot time, uptime, process continuity, and terminal
  access before closing as robot-side normal.
- Treat simultaneous stop of multiple Ant robots plus solid green indicators as
  a shared controller or communication-continuity branch, not a per-robot
  mechanical branch.
- Lost `screen` processes after a suspected stop window are useful reboot
  evidence for OrangePi-style hosts.
- Exclude MQTT-server restart only with same-window evidence; if MQTT is
  excluded, continue with edge-host reset and hardware reliability checks.
- Require OpenWrt/wormhole logs, watchdog/reset reason, dmesg, power telemetry,
  and heartbeat/offline events before claiming reboot mechanism.
- If reset cause is unavailable, train the case as reboot proof plus evidence
  gap, not as a confirmed power/network/software root cause.

## Evidence Needed

- Wormhole/OpenWrt system log, kernel log, dmesg, and reset reason.
- Watchdog, brownout, power rail, or battery voltage evidence around `15:53`.
- Scheduler/heartbeat/offline event log around the same window.
- AP/Wi-Fi/packet-capture evidence if network root cause is suspected.
- Post-fix or repeated-run evidence showing whether reboot recurs.
- OrangePi `last reboot`, boot log, `dmesg`, watchdog, brownout, filesystem,
  SD-card/storage, power-rail, and thermal evidence.
- Process list or session inventory proving which `screen` processes were lost.
- Replacement observation record after industrial-PC or known-good OrangePi
  swap.

## Logs And Files To Inspect

- Case body:
  `cases/needs-assets/problem-tracking-unknown/0081-DYHJwUB1fiTK3MkfqAYcptzKnje-2026-04-03-G楼A2036蚂蚁机器人虫洞重启.md`.
- Robot log:
  `assets/problem-tracking-unknown-pt-0081/001-source-X9MwbQs33oeTGmxx2ZPc1c9xn8b.log`.
- Search terms: `A2036`, `UPTIME:7295`, `UPTIME:43`,
  `A2036-SET-2026-04-03T15:53:42.043568-0`, `COMPLETE_SUCCESS`,
  `CANopenStack starting`, `net_dhcpv4`, `192.168.40.10`,
  `192.168.40.1`, `MQTT client connected`, `robot/commandSet/create/A2036`.
- Case body:
  `cases/accepted/problem-tracking-unknown/0115-EI0uwGjzVinh0zkWuRTcSHFXnxd-2026-05-07-orangepi重启导致蚂蚁停机.md`.
- Video:
  `assets/problem-tracking-unknown-pt-0115/retry-source-TRxgbNfYNoToCexAsUmc3Cgknsi.mp4`.
- Representative frame:
  `training/problem-tracking-unknown/evidence-frames/problem-tracking-unknown-pt-0115/retry-source-TRxgbNfYNoToCexAsUmc3Cgknsi.mp4.png`.
- Search terms: `orangepi重启导致蚂蚁停机`, `OrangePi`, `orangepi重启`,
  `蚂蚁3.0`, `蚂蚁2.5`, `绿色长亮`, `无报警`, `IDLE`, `screen进程丢失`,
  `最后一次pi系统启动时间`, `2026-05-07 11:15`, `2026-05-07 11:26`,
  `外接显示器`, `无信号`, `无法访问Pi终端`, `工控机`.

## Likely Causes

- Unknown runtime reboot of wormhole/robot controller.
- Candidate branches include power interruption/brownout, watchdog/software
  reset, kernel/OpenWrt reboot, manual reset, or hardware instability.
- Available evidence proves reboot occurrence and recovery, but not the cause.
- OrangePi/edge-host reboot or hardware instability causing multiple Ant
  robots to stop while robot-side logs remain normal/IDLE.
- OrangePi board, storage, power, or display/terminal failure when repeated
  no-connect and no-signal symptoms appear after the stop.

## Exclusion Checks

- Exclude low-temperature LAN-detection branch unless cold-cycle conditions and
  repeated `192.168.40.1` detection failure are present.
- Exclude barcode NoRead as root cause unless it aligns directly with reset and
  stops recovering before the gap.
- Exclude command execution failure when the last visible command completed
  successfully before the uptime drop.
- Exclude AP/network outage without pre-reset disconnect evidence; post-reset
  DHCP/MQTT recovery is expected.
- Do not infer watchdog/power/kernel cause from uptime drop alone.
- Exclude workstation/WLED/light-strip root cause when green light is only the
  observed robot state and host reboot evidence exists.
- Exclude per-robot mechanical failure when two robots stop together and both
  lack robot-side alarms.
- Do not infer a confirmed OrangePi hardware root cause from replacement
  success alone; keep board/storage/power as candidates unless host diagnostics
  prove one.

## Confirmed Examples

- `problem-tracking-unknown-pt-0081`: G building robot `A2036` was reported to
  have a wormhole reboot around `15:53`. Local robot log proves uptime drop
  `7295 -> 43` between `15:53:45` and `15:55:43` local time. The last visible
  command completed successfully before the gap; after reboot, DHCP and MQTT
  recovered.
- `problem-tracking-unknown-pt-0115`: G building Ant 3.0 and Ant 2.5 stopped
  together around local `2026-05-07 11:26`; robot logs had no abnormal error
  and final state was `IDLE`. Source excluded MQTT-server restart and confirmed
  OrangePi reboot from Pi boot time `11:15` with about 15 minutes clock offset
  plus lost `screen` processes. Follow-up no-connect/no-display/no-terminal
  symptoms led to replacing OrangePi with an industrial PC; no abnormal reboot
  was observed after replacement at the time of the record.

## Unresolved Examples

- `problem-tracking-unknown-pt-0081`: reset cause is unknown because no
  OpenWrt/dmesg/watchdog/power/scheduler heartbeat evidence is local.
- `problem-tracking-unknown-pt-0115`: raw OrangePi logs, reset reason, power
  rail, storage, thermal, process inventory, robot logs, MQTT logs, and a
  formal post-replacement recurrence window are not local.

## Specialist Routing

- Start with `embedded-software` for uptime, reboot, reset reason, and
  application startup sequence.
- Add `network-infra` for DHCP/MQTT/AP evidence and reconnect timeline.
- Add `robot-motion` only to evaluate the last command and physical state
  before reboot.
- Add `vision-media` only if future UI/video evidence is provided.
