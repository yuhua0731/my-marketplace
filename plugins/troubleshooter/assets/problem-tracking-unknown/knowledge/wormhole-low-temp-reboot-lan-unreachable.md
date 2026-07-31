# Wormhole Low-temperature Reboot LAN Unreachable

## Symptoms

- Wormhole board 1.1 or MT7621-based Wormhole board is repeatedly power-cycled under low temperature.
- Test script sends CAN commands successfully, waits for the device to reboot, then tests management address `192.168.40.1`.
- After some reboot cycles, `192.168.40.1` connectivity fails three times and the test flow terminates.
- The case may include OpenWrt/Wormhole firmware images rather than runtime logs.

## Fault Tree

1. Separate CAN fixture success from LAN boot failure.
   - If CAN command send succeeds before the wait period, do not diagnose CAN first.
   - Focus on the post-reboot LAN bring-up window.
2. Confirm expected network target.
   - The reviewed candidate image's S21 `hc_firstint` explicitly sets `network.lan.ipaddr=192.168.40.1`, `/24`, and DSA ports `lan1` through `lan5` on first boot.
   - This proves image intent, not failed-device runtime state. Check active UCI, bridge, interface, DSA port, and management route before accepting or rejecting the target.
3. Inspect firmware/config migration risk.
   - For OpenWrt images, inspect metadata before testing.
   - If the image reports `image 1.1, device 1.0` or `Config cannot be migrated from swconfig to DSA`, wipe/rebuild config or explicitly verify the migrated network config.
   - Check `/etc/config/first_boot_flag`: in the reviewed image an existing flag makes `hc_firstint` skip `set_network`, so a retained stale overlay can prevent the intended DSA/IP setup from being regenerated. Treat this as a branch until the failed device proves it.
4. Compare successful and failed cold boots.
   - Capture serial console, kernel `dmesg`, `logread`, netifd, PHY/link, and DSA switch logs from a successful cycle and a failed cycle.
   - Find the first divergence before deciding hardware or software root cause.
5. Only then inspect low-temperature hardware branches.
   - Check PHY/switch cold start, MT7621 reset/clock, power rails, flash/config read, connector/interface board, and cable/link LEDs.
   - Low temperature is a stress condition, not a root cause by itself.

## Evidence Needed

- Temperature chamber setpoint and actual board temperature for successful and failed cycles.
- Reboot cycle number, command sent, wait time, and exact connectivity-check timestamps.
- Serial console logs from successful and failed cycles.
- OpenWrt `dmesg`, `logread`, netifd, `/etc/config/network`, `ip addr`, `bridge link`, `ethtool` or equivalent PHY/link status.
- Installed-image identity, `/etc/config/first_boot_flag`, `ubus call system board`, active UCI, `hc_firstint` output, overlay-preservation decision, and whether the DSA network initializer completed.
- ARP/ping/packet capture from the test PC side.
- Firmware image metadata and whether config was wiped or migrated.
- Power rail, reset, and clock measurements under low temperature if logs point to hardware boot instability.

## Logs And Files To Inspect

- Search test logs for `192.168.40.1`, `网络检测`, `连续 3 次失败`, `冷重启`, `第 42 轮`, `第 24 轮`, `第 20 轮`.
- Search firmware metadata and scripts for `OpenWrt`, `ramips/mt7621`, `wormhole_mt7621`, `image 1.1, device 1.0`, `swconfig`, `DSA`, `hc_firstint`, `first_boot_flag`, and `set_network`.
- Search device logs for `br-lan`, `netifd`, `lan`, `eth`, `mt7530`, `mt7621`, `link up`, `link down`, `DSA`, `PHY`, `reset`, `watchdog`, and `No IP on br-lan`.

## Likely Causes

- Stale or incompatible LAN/switch configuration after swconfig-to-DSA migration.
- Retained incompatible network overlay or first-boot marker that skips the intended DSA/IP setup.
- Applied management IP or bridge differs from the reviewed image's intended first-boot state.
- Netifd or DSA switch/PHY initialization race during cold boot.
- Hardware cold-start sensitivity in PHY/switch, reset/clock, power rail, or flash/config read path.
- Test fixture timing too short only if device eventually becomes reachable after the 90-second window.

## Exclusion Checks

- Do not classify as CAN bus failure when the visible test shows CAN command success and the failure is in LAN connectivity.
- Do not claim hardware low-temperature defect without failed-cycle boot/link/power evidence.
- Do not claim OpenWrt firmware defect from image metadata alone; treat it as a high-priority branch requiring config and boot-log verification.
- Do not equate package intent with runtime fact: `192.168.40.1`, DSA ports, and `hc_firstint` in the image do not prove the failed board applied them.
- Do not promote a retained `first_boot_flag` to root cause without the failed device's overlay, active UCI, and boot evidence.
- Do not accept a single successful ping before the next reboot as proof that failed cycles have no issue.
- Do not keep using `192.168.40.1` as target without confirming expected IP after firmware/config changes.

## Confirmed Examples

- `problem-tracking-unknown-pt-0090`: Wormhole baseboard `P2672-A2-WORMHOLE1-1` with interface board `P2674-A1-MANTIS-LINK`.
  - Source reports `-15°` repeated power-cycle testing: the 42nd reboot failed, then the 24th reboot after another power-on failed again.
  - Source reports `-5°` cold reboot testing: the 20th reboot also failed.
  - Screenshot at `2026-05-19 20:51:20` starts checking `192.168.40.1`; three failures occur by `20:51:35`, then the script terminates.
  - Screenshot at `2026-05-20 16:48:13` starts checking `192.168.40.1`; three failures occur by `16:48:28`, then the script terminates.
  - Screenshot at `2026-05-21 15:29:03` starts checking `192.168.40.1`; three failures occur by `15:29:18`, then the script terminates.
  - Attached firmware is `u-boot legacy uImage, MIPS OpenWrt Linux-6.12.74`, OpenWrt `25.12.2`, target `ramips/mt7621`, board `wormhole_mt7621`.
  - Header and kernel-payload CRCs are valid; the image contains SquashFS 4.0 with 2,853 inodes and Wormhole version `v2.0.0-rc1-1-g68f2658-local`.
  - Firmware metadata warns `image 1.1, device 1.0`, force/wipe required, and config cannot migrate from `swconfig` to `DSA`.
  - S21 `hc_firstint` sets `192.168.40.1/24` and DSA ports `lan1` through `lan5` only when `/etc/config/first_boot_flag` is absent; current evidence does not show the failed board's marker or applied config.

## Unresolved Examples

- `problem-tracking-unknown-pt-0090` lacks failed-cycle serial logs, installed-image proof, active UCI/first-boot marker, netifd/DSA/PHY status, PC-side packet capture, chamber telemetry, and hardware measurements. Use it as a diagnostic pattern, not a confirmed root cause.

## Specialist Routing

- `network-infra`: LAN reachability, management IP, bridge/switch/DSA state, ARP, packet capture, test PC path.
- `embedded-software`: OpenWrt boot, firmware compatibility, netifd, DSA migration, kernel/PHY logs.
- `can-bus`: test command fixture only after LAN branch is understood.
- `vision-media`: screenshot transcription and test-sequence confirmation.
