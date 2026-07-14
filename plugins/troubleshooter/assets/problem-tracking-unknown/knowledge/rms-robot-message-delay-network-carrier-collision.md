# RMS Robot Message Delay And Carrier-Loss Collision

source_set: `problem-tracking-unknown-pt-0105`
case_count: 1 collision case with RMS/robot command delay and host carrier loss
status: runtime routing rules for collision or rear-bumper safety-stop cases where command execution/feedback is delayed and shared communication latency is visible

Runtime area: `problem_tracking_unknown.rms_robot_message_delay_network_carrier_collision`

## Symptoms

- Robot collision or chained collision is reported around a precise timestamp.
- Case names nearby robot/grid positions such as `J37A78`, `J37A75`, and `J37A72`.
- RMS sends a short move command, but the robot reports `PROCESSING` only several seconds later.
- Robot quickly reports `COMPLETE_FAILURE` with `MOVE_SAFETY_STOP`, `REAR_BUMPER`, or `ESTOP_TRIGGERED`.
- Other robots in the same time window may report `command leave time is too long`.
- Host or communication-path logs may show NIC carrier loss and later recovery.

## Fault Tree

1. Physical collision branch.
   - Confirm collision from source report, video, position map, bumper, or E-stop evidence.
   - In `pt-0105`, source reports `J37A78` collision followed by `J37A75` hitting `J37A72`.
2. Robot safety-reaction branch.
   - `MOVE_SAFETY_STOP#REAR_BUMPER` and `ESTOP_TRIGGERED` confirm a safety stop, but do not explain why the robot reached the conflict state.
3. Scheduler/command-latency branch.
   - Compare RMS command send time with robot `PROCESSING` and failure time.
   - If the send-to-processing gap exceeds the expected move duration, treat stale/delayed command execution or delayed feedback as a primary branch.
4. Shared communication branch.
   - If several robots show `command leave time is too long`, widen from one robot to RMS processing, broker/transport, host NIC, switch/AP, and robot gateway.
5. Network carrier branch.
   - If `Lost carrier` / `Gained carrier` brackets the command-delay window, keep network-infra high priority until logs prove that link is unrelated.
6. Path planning branch.
   - Investigate reservations, locks, and geometry after latency evidence is accounted for; do not start with path tuning when the main anomaly is delayed command processing.

## Diagnostic Rules

- Align RMS send time, robot `PROCESSING`, failure time, video overlay time, and host network carrier events before assigning root cause.
- Treat `MOVE_SAFETY_STOP#REAR_BUMPER` as contact/safety evidence, not as the complete diagnosis.
- Treat multi-robot `command leave time is too long` as shared latency evidence.
- Compare theoretical movement time to the observed send-to-processing gap.
- Use video frames only for physical context unless robot labels and positions are readable.
- Preserve robot ID, command label, task label, expected/future state, warning thread, host name, NIC name, and carrier timestamps in notes.

## Evidence Needed

- Full RMS/task logs for all involved robots from at least 30 s before to 60 s after collision.
- Robot-side logs for command receive time, motion start, bumper, E-stop, localization, and cancellation state.
- Network path logs for RMS host, robot AP/switch, broker, and robot gateway.
- Position/traffic reservations around the named collision points.
- Video or whiteboard export with readable robot IDs/positions.
- Post-fix retest or network remediation record.

## Logs And Files To Inspect

- Case body: `cases/accepted/problem-tracking-unknown/0105-ZJA3w4zS9irC2FksjGZcCbfZnib-2026-04-19-J37A78撞击J37A75问题.md`.
- Local image: `assets/problem-tracking-unknown-pt-0105/001-image-253c8dce3cd4.png`.
  - 1592 x 1336 PNG.
  - Shows `A3772` `PROCESSING` at `14:27:43` and `COMPLETE_FAILURE` at `14:27:44`.
  - Failure reason includes `[ERROR]2002#MOVE_SAFETY_STOP#REAR_BUMPER#NODE_ID:1` and `[ERROR]1011#ESTOP_TRIGGERED`.
- Local image: `assets/problem-tracking-unknown-pt-0105/002-image-ace249c30894.png`.
  - 1648 x 243 PNG.
  - Shows multiple `command leave time is too long` warnings for robots including `A2055`, `A2046`, `A2044`, and `A3769`.
- Local video: `assets/problem-tracking-unknown-pt-0105/003-source-EzsgbyYoNoOKEax1A4DcolfXnlb.mp4`.
  - 81.834 s, 1584 x 720, H.264/AAC.
  - Reviewed QuickLook frames around overlay times `14:27:28`, `14:27:32`, `14:27:36`, `14:27:40`, `14:27:42`, `14:27:46`, and `14:27:50`.
  - Frames show dense multi-robot floor traffic, but robot labels are not readable.
- Search terms: `problem-tracking-unknown-pt-0105`, `J37A78`, `J37A75`, `J37A72`, `A3772`, `command send to robot`, `robotCommandLabel`, `expectedState`, `futureState`, `PROCESSING`, `COMPLETE_FAILURE`, `MOVE_SAFETY_STOP`, `REAR_BUMPER`, `ESTOP_TRIGGERED`, `command leave time is too long`, `Lost carrier`, `DHCPv6 lease lost`, `Gained carrier`, `enp2s0`, `C111`, `7000,12000`, `8000,12000`.

## Likely Causes

- RMS-to-robot command delivery, execution acknowledgement, or feedback path was delayed enough that traffic state became stale.
- Shared scheduler/communication latency affected multiple robots, not only the collided robot.
- Host/network carrier loss may have interrupted or delayed the command/status path.
- Reservation/cancellation updates may have arrived too late after the delayed command path, allowing robots to enter a conflict window.

## Exclusion Checks

- Do not diagnose bumper hardware first when command delay and multi-robot leave-time warnings are visible.
- Do not diagnose one robot controller first when several robots show command leave-time warnings in the same interval.
- Do not diagnose path geometry first when the command is short and the main anomaly is delayed execution/feedback.
- Do not infer robot IDs from unlabeled video frames.
- Do not ignore `Lost carrier` as unrelated until network path evidence proves it is outside the command route or outside the delay window.

## Confirmed Examples

- `problem-tracking-unknown-pt-0105`: RMS sends `A3772` from `(7000,12000)` to `(8000,12000)` at `14:27:34.767`; source says the 1000 mm move should take about `3.162s`. Robot status appears as `PROCESSING` around `14:27:43` and `COMPLETE_FAILURE` around `14:27:44` with rear-bumper safety stop and E-stop. Same-window screenshot shows multiple robots with `command leave time is too long`; host `C111` logs `enp2s0` carrier loss at `14:27:28`, DHCPv6 lease loss at `14:27:29`, and carrier recovery at `14:27:38`.

## Unresolved Examples

- `problem-tracking-unknown-pt-0105`: no raw RMS bundle, robot-side A3772 motion/bumper logs, AP/switch/broker logs, whiteboard export, decoded position map, or post-fix retest is local. The exact component causing the delay remains unproven.

## Specialist Routing

- Start with `scheduler-traffic` for RMS command lifecycle, traffic reservations, expected/future state, and stale command effects.
- Add `network-infra` immediately when `Lost carrier`, broker delay, AP/switch, MQTT, or multi-robot command latency appears.
- Add `robot-motion` for collision geometry, bumper direction, and localization/path state after latency is characterized.
- Add `embedded-software` for robot-side command receive, safety stop, E-stop, and controller logs.
- Add `vision-media` for video frames, floor context, and position/whiteboard interpretation.

