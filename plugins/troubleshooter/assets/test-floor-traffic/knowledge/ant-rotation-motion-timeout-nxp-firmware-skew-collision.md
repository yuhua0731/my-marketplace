# Ant Rotation Motion Timeout NXP Firmware Skew Collision

source_set: `test-floor-traffic-pt-0007`
case_count: 1 OmniFlow second-floor Ant collision case
status: runtime routing rules for Ant rotation motion timeout, local packet-loss clues, NXP firmware skew, and multi-robot collision

## Symptoms

- In the OmniFlow second-floor dispatch test area, at local `2026-03-25 10:16`, Ant collision involved `A2048`, `A3778`, and `A2044`.
- Source reports `A2044` stalled because of rotation timeout, was hit by a following robot, and its front-side robot `A2048` also collided after rotation.
- `A2044` rotation command `A2044-S42323-2026-03-25T02:11:58.570Z-command-label-3` completed with `COMPLETE_FAILURE`.
- Failure reason is `[WARNING]1202#DIFF402_ERROR#MOVER_MOTOR#motion timeout`.
- Source action/resolution updated two Ant NXP firmwares to `v0.7.0-22-g4268900`.

## Fault Tree

1. Start from the first stopped robot and command failure.
   - The initiating evidence is `A2044` rotation timeout, not only "撞车".
   - Pull the failed command label, robot task, command type, target angle/pose, planned duration, motor state, and DIFF402/MOVER_MOTOR detail.
2. Separate motion-control timeout from network visibility.
   - `DIFF402_ERROR#MOVER_MOTOR#motion timeout` points to robot-side motion/drive/firmware branch.
   - Ping loss on `A2044` and `A3778` IP pairs is a supporting network-quality clue, but source also says IPC-to-Wormhole/AP network had no packet loss in the same window.
   - Do not diagnose AP backbone/topology first unless shared AP/switch/router loss or MQTT latency is proven.
3. Check NXP firmware/version skew.
   - Screenshot evidence highlights `A2044` and `A2046` with older NXP version `v0.7.0-20-ga0d677d` while surrounding robots show `v0.7.0-22-g4268900`.
   - Source resolution updates two Ant NXP firmwares to `v0.7.0-22-g4268900`.
   - Treat firmware update as a strong mitigation/resolution clue, but still require retest or firmware diff to call root cause confirmed.
4. Check traffic protection after the first robot stalls.
   - Once `A2044` is motion-timeout/stalled, scheduler should hold its occupied/conflict segment and prevent following or front-side robots from entering collision space.
   - Review heartbeat, reservation, occupied segment, command status propagation, and route-release policy.
5. Keep neighboring collision order explicit.
   - `A2048` and `A3778` are affected collision participants; do not assume they initiated the fault unless their logs show an earlier timeout, reboot, DM loss, or route violation.

## Evidence Needed

- A2044 NXP/drive log around `2026-03-25T02:11:58Z` to `02:12:20Z`: command receive, rotation start, DIFF402 state, MOVER_MOTOR status, encoder/angle, current/torque, motor alarm, and timeout threshold.
- A2044, A2048, and A3778 scheduler/RMS logs around local `10:11:58` to `10:16:30`: command status propagation, heartbeat, route reservation, occupied/conflict segment, and collision/safety-stop events.
- Robot-side ping/MQTT/heartbeat evidence for both wireless interfaces; distinguish robot-link packet loss from AP/backbone loss.
- NXP firmware inventory before and after update, plus firmware changelog or diff for rotation timeout / motor control fixes.
- Post-update retest under the same 2F dense-traffic rotation scenario.
- Label-readable video or synchronized event reconstruction proving collision order.

## Logs And Files To Inspect

- `cases/accepted/test-floor-traffic/0007-PKMpwAgtLi6JokkdeJOcYCiwnNe-2026-03-25-二楼调度的蚂蚁机器人撞车.md`
- `assets/test-floor-traffic-pt-0007/001-image-5ceb24a23878.jpg`
  - JPEG, `1753 x 828`.
  - Device-list screenshot from `2026/3/25 14:10:16`; highlights `A2044` and `A2046`, with `A2044` IPs `10.0.64.122/10.0.64.123` and NXP version `v0.7.0-20-ga0d677d`.
- `assets/test-floor-traffic-pt-0007/002-source-KhkCbFwrToFTNtxlDercWEXxnFh.mp4`
  - MP4, H.264/AAC, `47.13s`, `1588 x 720`.
  - Inspected representative frames at `0s`, `8s`, `16s`, `24s`, `32s`, `40s`, and `46.9s`.
  - Frames show second-floor dense Ant traffic and monitoring timeline context around camera times `10:11:56` to `10:12:42`; labels are not readable and the sampled video does not prove the local `10:16` collision sequence.
- Source text includes ping snippets:
  - `A2048` IPs `10.0.64.126/127`: about `2% loss`.
  - `A3778` IPs `10.0.64.142/143`: about `44% loss`.
  - `A2044` IPs `10.0.64.122/123`: about `44% loss`.
  - AP `10.0.64.51`: `0% loss`.
- Search terms: `test-floor-traffic-pt-0007`, `A2044`, `A2048`, `A3778`, `A2044-S42323-2026-03-25T02:11:58.570Z-command-label-3`, `DIFF402_ERROR`, `MOVER_MOTOR`, `motion timeout`, `v0.7.0-20-ga0d677d`, `v0.7.0-22-g4268900`, `10.0.64.122`, `10.0.64.123`, `10.0.64.142`, `10.0.64.143`.

## Likely Causes

- A2044 robot-side motion controller or NXP firmware path failed to complete a rotation command, producing `DIFF402_ERROR#MOVER_MOTOR#motion timeout`.
- NXP firmware skew or an older firmware defect is a likely contributing branch because the highlighted robots used `v0.7.0-20-ga0d677d` and source resolution updated two Ant NXP firmwares to `v0.7.0-22-g4268900`.
- Robot-local wireless/interface loss may have worsened state visibility for A2044/A3778, but AP/backbone loss is not proven from the visible ping snippets.
- Traffic protection after A2044 stalled may have failed to prevent the rear/front collision chain.

## Exclusion Checks

- Do not route to AP topology rollback unless there is AP relocation, router/switch topology change, shared synchronized outage, or source resolution says topology rollback fixed recurrence.
- Do not route to reboot branch unless UPTIME reset, `Rebooted`, heartbeat disappearance/reconnect, or Wormhole startup logs are present.
- Do not route to DM camera/link-loss collision unless `DM LOST`, `FUTURE_STATE_NOT_MATCH`, GVSP/GVCP, or camera link-flap evidence appears before the collision.
- Do not call packet loss the root cause from ping alone; the command failure is a robot-side motion timeout and the AP ping is clean.
- Do not call NXP firmware root cause confirmed without post-update retest, firmware diff, or repeated timeout disappearance under the same scenario.
- Do not use unlabeled monitoring video as proof of which robot hit first.

## Confirmed Examples

- None. `test-floor-traffic-pt-0007` confirms a reusable diagnostic pattern and source mitigation, but local evidence does not prove the exact firmware defect or post-update recurrence result.

## Unresolved Examples

- `test-floor-traffic-pt-0007`: A2044 failed rotation command `A2044-S42323-2026-03-25T02:11:58.570Z-command-label-3` at `2026-03-25T02:12:19.720Z` with `DIFF402_ERROR#MOVER_MOTOR#motion timeout`; A2048/A3778/A2044 collision followed in 2F dense traffic. Ping snippets show 44% loss on A2044/A3778 IP pairs but clean AP ping, and device-list screenshot highlights older NXP version on A2044/A2046. Source resolution updated two Ant NXP firmwares to `v0.7.0-22-g4268900`. Missing drive logs, scheduler reservations, firmware diff, label-readable collision video, and retest keep root cause partially unresolved.

## Specialist Routing

- Start with `robot-motion` and `embedded-software` for A2044 rotation command, DIFF402/MOVER_MOTOR state, NXP firmware behavior, motor/encoder/current evidence, and timeout threshold.
- Add `scheduler-traffic` for occupied-segment retention and route admission after A2044 stalled.
- Add `network-infra` for robot-local packet loss versus AP/backbone evidence; do not treat clean AP ping as excluding robot-link loss.
- Add `vision-media` for dense-traffic context and collision order only when labels/timestamps are readable.
- Add `can-bus` only if CANopen motor state, drive heartbeat, or NXP/CAN logs are available.
