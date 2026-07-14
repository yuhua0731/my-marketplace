# M123 Shuttle Test Mode Partial Auto-run With Single-origin Empty-loop Skip

source_set: `m123-pt-0151`
case_count: 1 M123 Mini Pro shuttle test-mode partial auto-run case
status: runtime routing rules for shuttle test mode where all shuttles pass startup health/homing, but continuous test missions only run on part of the fleet because station errors trigger single-origin empty-loop skip behavior

## Symptoms

- M123 / Mini Pro is started in `穿梭车测试模式`.
- Operator starts the system at `06-08 17:52:18`.
- There are 7 shuttles in the robot list, but only 2 are observed to run automatically.
- Robot list/status appears normal and startup has no visible alarm.
- Screenshot may show multiple shuttle IDs present in the test-mode layout while only some tracks/cells are active.

## Fault Tree

1. Exclude robot offline, low voltage, and startup health failure first.
   - In `m123-pt-0151`, `2026-06-08T17:53:28.566` logs all seven shuttles online and `STATE_IDLE`; `offlineShuttles` is empty.
   - All seven shuttles enter `handleHomingStart` from `2026-06-08T17:53:28.619` to `17:53:28.623`.
2. Confirm homing and test-mode transition before diagnosing dispatch.
   - HT2 has `K02A11MN` and `J42A60MN`.
   - HT0 has `K02A17MN` and `J42A67MN`.
   - HT1 has `K02A19MN` and `J42A59MN`.
   - HT3 has `J42A58MN`.
   - System reaches `running` at `2026-06-08T17:53:34`.
3. Check whether mission generation is concentrated on a subset of shuttles/tracks.
   - From `17:53:34` to `18:49:34`, continuous `auto create mission` appears for `K02A11MN` 491 times and `J42A58MN` 487 times.
   - `J42A67MN` gets only 1 generated mission; `K02A17MN`, `K02A19MN`, `J42A60MN`, and `J42A59MN` do not enter continuous mission generation.
4. Inspect site/conveyor error state at first load-point arrival.
   - `M123-SITE-2-CONVEYOR` and `M123-SITE-1-CONVEYOR` set/receive `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` at `17:53:34`.
   - Non-continuous shuttles hit `dispatchingShuttleOnShuttleArrive, site has errors: ["FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS"], try empty loop`.
   - The next line is `has single origin point, skip send empty loop`, followed by `shuttle errorReturn: , data: {}`.
5. Treat the UI "robot list normal, no startup alarm" as compatible with a dispatch/test-order branch.
   - Health and homing can be successful while station error recovery/test-mode empty-loop logic prevents some shuttles from receiving new missions.

## Diagnostic Rules

- For `穿梭车测试模式` where only part of the shuttles auto-run, do not stop at robot list status. Compare per-shuttle mission-generation counts after startup.
- Search the startup window for `system/start`, `reset-system-force`, `health check success`, `handleHomingStart`, `System transitioned to state: "running"`, and `checkAllTargetWallBound`.
- After the system reaches running, count `auto create mission`, `set mission successfully`, `finish mission with result`, and `pre_arrive_load_point` by shuttle ID and track.
- If the non-running shuttles show `site has errors` plus `has single origin point, skip send empty loop`, route to station error recovery and test-mode dispatch logic before replacing robot hardware.
- Treat `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` on `M123-SITE-1-CONVEYOR` / `M123-SITE-2-CONVEYOR` as a high-value clue when it appears at the same second as first load-point arrival.
- In broad M123 test-mode triage, distinguish "no mission generated for the shuttle" from "mission generated but robot failed to execute".

## Evidence Needed

- Raw RCS/scheduler logs around the exact startup and first load-point arrivals.
- Per-shuttle mission-generation counts over the test window.
- Station/conveyor error lifecycle for `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS`, including whether the error is expected after force clear and when it should be destroyed.
- Configuration/source code for shuttle test-mode random order generation, `single origin point` empty-loop handling, and site error gating.
- Post-fix or workaround retest proving all expected shuttles/tracks enter continuous automatic missions.

## Logs And Files To Inspect

- Case body: `cases/needs-assets/m123/0151-NJfwwcJgIiE3djkRaqUchVbKn7f-2026-06-09-M123-迷你播Pro-穿梭车测试模式-部分机器人没有自动运行.md`.
- Local image: `assets/m123-pt-0151/retry-image-001-AIqZbDfxmobryYx0ylucJIP8nXd.jpg`.
  - 2360 x 1314 JPEG.
  - UI timestamp `2026-06-09 08:45:28`.
  - Shows M123 shuttle test-mode layout, legend states, visible shuttle IDs including `J42A58MN`, `J42A60MN`, `K02A11MN`, `J42A59MN`, `K02A19MN`, `J42A67MN`, and `K02A17MN`.
- Local log bundle: `assets/m123-pt-0151/retry-source-I0cKbUEGKopurIxfgB9c35Y3nBf.gz`.
  - Gzip uncompressed size 31,457,389 bytes, 196,533 lines.
  - Relevant timestamp window starts at `2026-06-08T17:52:18.917` for `POST /api//system/start`.
- Search terms: `m123-pt-0151`, `穿梭车测试模式`, `部分机器人没有自动运行`, `7台机器人只有2台`, `机器人列表状态正常`, `开机无报错`, `reset-system-force`, `system/start`, `health check success`, `handleHomingStart`, `checkAllTargetWallBound`, `auto create mission`, `set mission successfully`, `finish mission with result`, `pre_arrive_load_point`, `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS`, `has single origin point`, `skip send empty loop`, `site has errors`.

## Likely Causes

- Test-mode mission generation and station error recovery interact badly after forced system reset/start.
- Site/conveyor error `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` remains active when several shuttles arrive at the load point.
- The recovery path attempts an empty loop, but the shuttle has a single origin point, so the empty-loop command is skipped and that shuttle does not enter the continuous automatic test loop.
- Continuous test-order generation therefore concentrates on the tracks/shuttles that avoid the skip path.

## Exclusion Checks

- Do not diagnose robot offline or power failure if health check shows all seven shuttles online, `STATE_IDLE`, and `offlineShuttles: []`.
- Do not diagnose homing failure if all track pairs trigger same-floor homing success before `running`.
- Do not diagnose generic network disconnect without `END CMD TIMEOUT`, ping loss, wormhole disconnect, or command timeout evidence.
- Do not merge with forced-discharge helper dispatch: this case is test-mode automatic mission generation after startup, not feeder abnormal forced discharge.
- Do not close from screenshot alone; require log counts proving which shuttles received missions and which hit the empty-loop skip.

## Confirmed Examples

- `m123-pt-0151`: At `2026-06-08T17:52:18.917`, M123 was started in shuttle test mode after `reset-system-force`. At `17:53:28.566`, all seven shuttles were online and idle; all entered homing. From `17:53:34` to `18:49:34`, `K02A11MN` and `J42A58MN` dominated continuous auto mission generation, while `K02A17MN`, `K02A19MN`, `J42A60MN`, `J42A59MN`, and later `J42A67MN` hit `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` plus `has single origin point, skip send empty loop`.

## Unresolved Examples

- `m123-pt-0151`: local evidence lacks final fix, source/code/config diff, station error lifecycle design intent, and post-fix retest. The screenshot timestamp is `2026-06-09 08:45:28`, while the attached log evidence covers the reported `2026-06-08 17:52` startup.

## Specialist Routing

- Start with `scheduler-traffic` for test-order generation, shuttle candidate selection, track coverage, and mission loop continuation.
- Add `embedded-software` for station/conveyor error lifecycle and `FORCE_CLEAR_WHEN_SYSTEM_START_SUCCESS` handling.
- Add `vision-media` for screenshot confirmation of test-mode UI state and visible shuttle IDs.
