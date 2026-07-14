# Baffle And Throw Motor Shared 7.5A Fuse Overload

source_set: `component-test-pt-0042`
case_count: 1 baffle/throw motor fuse-overload case
status: runtime routing rules for baffle robot abnormal stop after `7.5A` fuse blow from shared motor branch load

## Symptoms

- CS002 `71S/45S` medium baffle robot stops abnormally during operation.
- Teardown finds a blown `7.5A` fuse.
- The throwing motor and later-added baffle motor share the same `7.5A` fuse.
- When both motors work at the same time, combined load can exceed fuse capacity.
- Resolution is to split power branches and add independent `7.5A` fuses for the throwing motor and baffle motor.

## Fault Tree

1. Treat shared fuse overload as the first branch.
   - Earlier fuse-modification test installed a `7.5A` fuse on the throwing-motor supply.
   - Later addition of the baffle motor reused that same fused branch.
   - Simultaneous motor operation can exceed the fuse rating and blow the fuse.
2. Check design/change-control.
   - Adding a second motor to a fused branch requires recalculating total steady current, inrush current, stall current, and safety margin.
   - If the branch was not recalculated, the fuse blow is a power-distribution design defect.
3. Check real overcurrent contributors.
   - Confirm whether either motor stalls, starts at the same time, has high inrush, or has wiring/harness short risk.
   - Source favors load overload, but lack of measurements keeps short/stall as secondary branches.
4. Keep software/CAN downstream.
   - CAN/controller logs may record the stop after power loss.
   - Do not route abnormal stop to CAN first when teardown found a blown fuse and wiring topology explains it.

## Evidence Needed

- Photo of blown fuse, fuse holder, wiring harness, and before/after branch split.
- Wiring schematic showing throwing motor and baffle motor supply path before and after modification.
- Current measurements for each motor: idle, motion, simultaneous operation, startup/inrush, and blocked/stall conditions.
- Fuse type/time-current curve, derating environment, wire gauge, connector rating, PCB trace capacity, and driver current limit.
- Shutdown timestamp, voltage-drop/current logs, driver alarms, and CAN/controller logs around the stop.
- Post-modification endurance test proving independent `7.5A` fuses do not blow during simultaneous operation or fault isolation tests.

## Logs And Files To Inspect

- `cases/accepted/component-test/0042-TqHEwV4o4iHFCdkU2b8c4qEonR9-2026-04-08-中版挡板机器人-7.5A保险丝熔断.md`
- No local assets are present under `assets/component-test-pt-0042/`.
- Search terms: `component-test-pt-0042`, `CS002`, `71S`, `45S`, `中版挡板机器人`, `7.5A保险丝`, `保险丝熔断`, `抛物电机`, `挡板电机`, `共用保险丝`, `两个电机同时工作`, `总用电负荷`, `负荷过载`, `分路供电`, `独立加装7.5A保险丝`.

## Likely Causes

- Combined throwing-motor plus baffle-motor load exceeds a single shared `7.5A` fuse.
- Earlier fuse modification did not account for the later baffle-motor load.
- Branch protection topology groups two independent actuator loads under one fuse, so one branch overload stops the robot.

## Exclusion Checks

- Do not diagnose CAN communication fault from abnormal stop alone when the physical evidence is a blown fuse.
- Do not diagnose motor-parameter/batch failure unless motor short, stall, no-load abnormal noise, parameter mismatch, or vendor teardown evidence appears.
- Do not fix by increasing fuse rating until wire, connector, PCB trace, motor driver, and safety margin are verified.
- Do not treat a single replaced fuse as repair; verify branch split, load margin, and recurrence testing.
- Do not assume all CS002 baffle robots have the same issue unless wiring topology matches this test configuration.

## Confirmed Examples

- `component-test-pt-0042`: CS002 `71S/45S` medium baffle robot stopped abnormally; teardown found a blown `7.5A` fuse. Source analysis says throwing motor and newly added baffle motor shared the same fuse, and simultaneous operation exceeded fuse capacity. Source resolution split power branches and added independent `7.5A` fuses for the two motors.

## Unresolved Examples

- `component-test-pt-0042`: missing fuse/wiring photos, current measurements, fuse derating calculation, wiring schematic, logs around shutdown, and post-change endurance retest.

## Specialist Routing

- Start with `hardware` for fuse sizing, wire/connector/trace capacity, branch protection topology, and harness inspection.
- Add `embedded-software` for motor command concurrency, current-limit settings, and shutdown timing if logs exist.
- Add `can-bus` only when CAN logs provide aligned motor-state or shutdown-consequence evidence.
- Add `vision-media` when fuse, wiring, or branch-split photos/videos are available.
