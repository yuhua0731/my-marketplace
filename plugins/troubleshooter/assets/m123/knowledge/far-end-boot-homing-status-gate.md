# M123 Far-end Boot Homing Status Gate

source_set: `m123-pt-0140`
case_count: 1 M123 Mini Pro far-end startup case
status: runtime routing rules for cases where far-side shuttles appear not to
auto-run after startup, but logs prove homing success followed by a scheduler
status eligibility gate

## Symptoms

- M123 / Mini Pro starts successfully from the frontend perspective.
- Shuttles placed at the farthest track side from the feeder do not auto-run or
  are shown as initializing/idle.
- The visible robots can include `J42A59MN` and `J42A60MN`.
- Operators may describe the issue as "不回原点", but logs can show homing
  actually completed.

## Fault Tree

1. Confirm the reported startup mode and physical placement.
   - In `m123-pt-0140`, the source reports a `17:54:00` shuttle-test-mode
     startup and an `18:39:11` production-mode startup with four left-side
     robots placed at the farthest track side.
   - Local UI image timestamp `2026-05-28 17:54:07` shows `J42A59MN` and
     `J42A60MN` highlighted gray/idle while other shuttles are green/orange/blue.
2. Reconstruct far-end position before homing.
   - `logShuttlesPosition` at `2026-05-28T18:37:28.738+0800` records
     `J42A59MN: HT1@5.41` and `J42A60MN: HT2@5.42`.
3. Check whether homing really failed.
   - Both shuttles recover from urgent stop and enter `handleHomingStart`.
   - `J42A60MN` logs `handleHomingSuccess align origin successfully` at
     `18:38:50.904`.
   - `J42A59MN` logs `handleHomingSuccess align origin successfully` at
     `18:38:55.360`.
4. Inspect the post-homing eligibility gate.
   - Immediately after homing success, logs report:
     - `shuttle J42A59MN status: 10, validStatus: 20,200,220`.
     - `shuttle J42A60MN status: 10, validStatus: 20,200,220`.
   - This means the startup/dispatch path expected a valid running/booting
     status but the shuttle was still in status `10`.
5. Check whether the system later recovers or progresses.
   - In the same run, `J42A60MN` later changes `10 -> 220 -> 131` at
     `18:41:27` to `18:41:32`.
   - `J42A59MN` changes `10 -> 220 -> 131` at `18:41:32` and begins
     `go to loadPoint`.

## Diagnostic Rules

- Do not classify far-end startup "不回原点" as a motor/DM/homing fault until
  `handleHomingSuccess align origin successfully` has been searched for the
  affected shuttle IDs.
- If homing success exists and the next blocker is
  `status: 10, validStatus: 20,200,220`, route to scheduler/startup status
  sequencing before replacing robot hardware.
- Search terms:
  - `logShuttlesPosition`
  - `J42A59MN`
  - `J42A60MN`
  - `status change to :10, prev status: 0`
  - `recover from urgent stop result`
  - `handleHomingStart`
  - `homingFinishedCommandHandler`
  - `handleHomingSuccess align origin successfully`
  - `validStatus: 20,200,220`
  - `status change to :220, prev status: 10`
  - `begin go to loadPoint`
- Distinguish this branch from `shuttle_test_mode_partial_auto_run_single_origin_error`:
  - That branch centers on `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS`,
    `has single origin point`, and mission-generation imbalance.
  - This branch centers on far-end startup, successful homing, and a status
    `10` eligibility gate.

## Evidence Needed

- State-code dictionary for shuttle statuses `10`, `20`, `200`, `220`, `131`,
  and `133`.
- Startup state-machine source or logs showing why homing success did not
  immediately make the shuttle eligible for the valid status set.
- Full robot-side/NXP/CAN/MQTT logs for the same timestamps.
- Code/config diff and post-fix retest proving the far-end startup case no
  longer stalls after homing.

## Logs And Files To Inspect

- Case body:
  `cases/needs-assets/m123/0140-FLRCw8Oxdid48FkAhNmcksunn5e-2026-05-28-M123-迷你播Pro-在轨道最远端的机器人开机时不回原点问题.md`.
- UI image:
  `assets/m123-pt-0140/retry-image-001-TkLfb2hHyovvygxJtu5cCZFmnqb.png`.
- Log bundle:
  `assets/m123-pt-0140/retry-source-FLV1b0pLUoMb5kx88vScBiZ7nDe.zip`.
- Video:
  `assets/m123-pt-0140/retry-source-JzTSbFyCJoimZZx4mKbcLhyan3A.mov`.

## Likely Causes

- Startup/homing state machine marks the shuttle homed but does not advance the
  scheduler-visible status before eligibility checks run.
- Far-end placement exposes a sequencing race between urgent-stop recovery,
  homing success, same-floor coordination, and dispatch/load-point assignment.
- Status-gate logic checks only `20,200,220` and ignores a shuttle that has
  physically homed but is still reported as `10`.

## Exclusion Checks

- Exclude primary homing failure when `handleHomingSuccess align origin
  successfully` exists for the affected shuttle and timestamp.
- Exclude offline/network discovery when urgent-stop recovery, home command,
  and later load-point commands succeed.
- Exclude dirty DM code unless logs show DM decode/home failure, UI alarm text
  such as `SHUTTLE_HOME_FAIL`, or physical barcode evidence.
- Exclude test-mode single-origin empty-loop skip unless
  `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` and `has single origin point` appear
  in the same branch.

## Confirmed Examples

- `m123-pt-0140`: `J42A59MN` and `J42A60MN` were reported as not auto-running
  after startup. Logs show both shuttles recovered from urgent stop and homed
  successfully, but immediately after homing they were still `status: 10` while
  the startup path required `validStatus: 20,200,220`. The issue is therefore
  a startup/status-gate branch, not a confirmed primary homing hardware fault.

## Unresolved Examples

- `m123-pt-0140`: no final source root cause, state-code dictionary, code diff,
  robot-side logs, or post-fix retest is local.

## Specialist Routing

- Start with `scheduler-traffic` for status eligibility, startup sequencing,
  same-floor coordination, and load-point assignment.
- Add `robot-motion` for far-end position, homing success, and track/offset
  evidence.
- Add `embedded-software` for shuttle state-machine transitions and command
  acknowledgement.
- Use `vision-media` for UI screenshot and physical video context only.
