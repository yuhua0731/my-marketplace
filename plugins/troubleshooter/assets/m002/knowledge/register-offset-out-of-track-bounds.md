# M002 Register Offset Out Of Track Bounds

source_set: `m002-pt-0066`
case_count: 1 Mini Pro startup registration case
status: runtime routing rules for robot registration offset outside configured track length

## Symptoms

- Mini Pro / OmniSort boots in no-scan feeding test mode.
- One robot remains in `初始化` while peer robots are running or have reached the picking station.
- UI may show `M002L` on `水平第2层` with normal voltage but abnormal state.
- Dispatch/RCS log rejects robot registration with `register offset out of track bounds`.

## Fault Tree

1. Start from registration, not hardware replacement.
   - `M002L` is discovered and has voltage in UI.
   - The rejection is explicit: `registerRes:false`, `success:"0"`.
2. Compare reported/register offset to track length.
   - `m002-pt-0066`: `M002L` registers on `HT1` with offset `5.42`.
   - RCS rejects it because `track_len` is `5.403`.
3. Check tooth map / coordinate-map consistency.
   - Source analysis says `齿图还是不对`.
   - A near-endpoint value over max length points to map endpoint, zero point, rounding, or project/site config mismatch.
4. Compare peer robots.
   - `M002R` on the same `HT1` registration path succeeds in the same windows.
   - Other robots register and receive `setTarget`, so the whole dispatcher is not down.
5. Verify recovery.
   - Correct map/config, then confirm `registerRes:true`, robot leaves `初始化`, and `setTarget` can be issued.

## Evidence Needed

- UI robot-state screenshot with robot ID, level/track, voltage, and state.
- `dispatchSocket` log around startup/register events.
- `registerRobot` request and response for the failing robot and at least one peer robot.
- Track length, tooth map, track endpoint/grid offset table, and site/project config used at startup.
- Post-fix boot log showing successful registration and normal robot status.

## Logs And Files To Inspect

- `cases/accepted/m002/0066-KZ7nwAZPAiHKwIkio6XcWtzRnsb-2026-05-06-迷你播Pro开机M002L机器人状态异常.md`
- `assets/m002-pt-0066/001-image-5ae431234378.png`
  - Shows `M002L` grey/initializing in the robot-state strip at `2026-05-06 16:07:55`.
- `assets/m002-pt-0066/002-image-599613b25da2.png`
  - Shows `M002L`, RF address `02049F4DC192`, `水平第2层`, area `A0, B0, A1, B1`, voltage `56.4`, state `初始化`.
- `assets/m002-pt-0066/003-link-afd7c595f411.png`
  - Screenshot highlights `M002L register offset out of track bounds: 5.420000 track_len: 5.403000`.
- `assets/m002-pt-0066/004-source-LPjgbCL7goGz1Rx6CIBcS3aRnac.zip`
  - `dispatchSocket/dispatchSocket-2026-05-06.log.17` lines 165018-165020: request `robotName:"M002L"`, `t:"HT1"`, `o":5.42`, response `registerRes:"false"`, error `track_len: 5.403000`.
  - Same error appears at lines 158250-158253, 164171-164173, 164967-164969, and 188242-188244.
- Search terms: `registerRobot`, `registerRes`, `register offset out of track bounds`, `M002L`, `HT1`, `5.420000`, `track_len: 5.403000`, `齿图`, `初始化`.

## Likely Causes

- Tooth map / coordinate-map endpoint for M002L exceeds configured HT1 track length.
- Track-length configuration and grid/wall endpoint offsets are inconsistent.
- Robot initial position or side/orientation conversion maps to a coordinate slightly beyond max track.
- Project/site configuration mismatch may exist because UI strings show `M123-SITE-1` while the corpus/case is M002.

## Exclusion Checks

- Do not route to CAN/ALLCAN without heartbeat, SDO timeout, pre-operational state, or NXP communication evidence.
- Do not route to feeder/scanner; no-scan mode is context and registration fails before handling.
- Do not treat `初始化` as a generic startup failure when registration logs contain the exact out-of-bounds reason.
- Do not fix by repeated reboot alone; registration will continue failing until map/config or reported offset is corrected.
- Do not collapse M002/M123 identity; keep the mixed evidence visible during configuration review.

## Confirmed Examples

- `m002-pt-0066`: after boot at `2026-05-06 16:05:13`, `M002L` remains `初始化`. Dispatch log at `16:06:58` shows `registerRobot` request `M002L`, `HT1`, offset `5.42`, rejected as `M002L register offset out of track bounds: 5.420000 track_len: 5.403000`. Source analysis says scheduler reports the registered position is out of range and the tooth map is still wrong.

## Unresolved Examples

- `m002-pt-0066`: actual tooth-map/config file, correction diff, robot-side position source, and post-fix boot log are not local.

## Specialist Routing

- Start with `scheduler-traffic` for registration, dispatcher/RCS track config, and startup robot state.
- Add `robot-motion` for coordinate/map/track endpoint calibration.
- Add `embedded-software` only if robot-side position reporting or firmware conversion is implicated.
- Add `vision-media` for UI screenshot confirmation.
