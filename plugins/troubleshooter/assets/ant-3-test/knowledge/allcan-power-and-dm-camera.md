# Ant 3.0 ALLCAN Power And DM Camera Knowledge

source_set: `ant-3-test-pt-0127`, `ant-3-test-pt-0082`, `ant-3-test-pt-0083`
case_count: 3 focused Ant 3.0 ALLCAN/DM camera/power cases
status: runtime routing rules for ALLCAN board reboot and DM camera decode symptoms

## Symptoms

- Ant 3.0 stops abnormally while using ALLCAN-DM camera.
- ALLCAN-4 and camera report communication errors during initialization.
- ALLCAN-4 power indicator briefly drops/restarts; camera bottom fill light turns off.
- DM decode or scan rate is unstable at high speed.
- ALLCAN/camera 24V power rail abnormality appears during initialization.

## Fault Tree

1. Separate DM decode performance from ALLCAN power reset.
   - `ant-3-test-pt-0082` / `0083` contain DM camera stop/decode investigation. Case `0083` supplies the screenshot statistics near `25 ms` for ALLCAN-DM and `22 ms` for Huaray. Case `0082` supplies a separate raw 3 m no-read event and only a qualitative Huaray comparison; do not transfer `0083` timing statistics into `0082`.
   - `ant-3-test-pt-0127` is a power/reset case, not a decode-speed case.
2. For ALLCAN/camera simultaneous communication errors, inspect 24V rail first.
   - `ant-3-test-pt-0127`: oscilloscope captured CAN1 24V output dropping from `24.4V` to `8.8V` for `10ms` during initialization.
   - Power board reboot was mostly excluded by comparison. Full SocketCAN
     decode proves ALLCAN node `0x10` emitted boot-up heartbeat `00`, then
     returned to operational `05`, while the wider bus remained continuous.
3. Inspect mechanical mounting and exposed copper before replacing software.
   - `ant-3-test-pt-0127` final cause: ALLCAN-4 mounting-area trace/exposed copper shorted to vehicle body through a copper standoff.
   - Fix: replace ALLCAN-4.
4. For DM camera stop, inspect both decode timing and robot-motion command context.
   - If DM no-read occurs at high speed, compare scan result count, `decode_time`, speed, command path, and braking route.
   - Do not blame ALLCAN-DM solely from one no-read unless Huaray/other camera comparison and CAN timing support it.
5. Decode CAN before separating no-read from power/reset.
   - `ant-3-test-pt-0083` pcapng is SocketCAN link type `227`, not unusable
     data. Full decode covers `1,389,854` `can1` frames.
   - In the DM-lost +/-5 s window, `23,133` frames remain continuous with a
     maximum `6.305 ms` gap, no CAN error frame, and only operational `05`
     heartbeats. This excludes broad CAN outage and node reboot in that
     window, but does not define every PDO/status signal.
   - In the separate `pt-0127` power case, node `0x10` boot-up during a
     pending firmware SDO, followed by timeout/NMT/recovery, is positive local
     reset evidence rather than broad-bus outage evidence.

## Evidence Needed

- Oscilloscope capture of CAN/ALLCAN 24V rail during initialization and movement.
- ALLCAN board mounting photos, screw/standoff contact points, and exposed copper inspection.
- NXP log around ALLCAN/camera communication errors and reset markers.
- CAN pcap showing heartbeat/state before and after ALLCAN reboot.
- Camera decode-time statistics, scan-result counts per DM code, robot speed, and route context.

## Logs And Files To Inspect

- `assets/ant-3-test-pt-0127/` board photos, oscilloscope screenshot, two
  fully decoded videos, 720-line NXP log, and 73,472-frame SocketCAN capture.
- `assets/ant-3-test-pt-0082/`: two original photos, full 3,495-line NXP log, and full 973,368-frame SocketCAN capture.
- `assets/ant-3-test-pt-0083/`: six screenshots/photos, NXP log, and SocketCAN capture. Neither case contains a source-visible video.

## Likely Causes

- Exposed copper or mounting/standoff short causing ALLCAN-4 power drop and reboot.
- 24V rail transient dip during ALLCAN initialization.
- Route/speed interaction with intermittent DM no-read; camera decode timing,
  exposure, illumination, mounting, and algorithm stability remain possible,
  but average decode time alone is not root-cause proof.
- Camera fill-light/power loss caused by ALLCAN/24V instability, not camera decode itself.

## Exclusion Checks

- If 24V stays stable during initialization, do not use the ALLCAN mounting-short branch.
- If ALLCAN-4 and camera both reset together, inspect shared power/board first before decode algorithm.
- If only scan count drops while power and heartbeat are stable, route to vision/media + robot-motion decode branch.
- If Huaray camera works at the same DM code and speed, treat ALLCAN-DM performance or integration as higher probability.
- Do not treat `tcpdump: UNSUPPORTED` as evidence that pcapng is unusable;
  decode SocketCAN link type `227` structurally.
- In a scan table for an aborted command, distinguish missed, traversed codes
  from later untraversed zero rows before blaming every zero-count floor code.
- Continuous traffic and operational heartbeats exclude broad outage/reboot
  only. Keep `0x190` 06/07/06 and other undefined fields unnamed without a
  producer dictionary.
- Conversely, a node-specific heartbeat `00` boot-up amid continuous wider
  traffic positively supports that node's local reset. Do not generalize it
  into a whole-bus failure.

## Confirmed Examples

- `ant-3-test-pt-0127`: ALLCAN-4 and Huaray camera communication errors during
  initialization; CAN1 24V dropped from `24.4V` to `8.8V` for `10ms`;
  SocketCAN proves node `0x10` boot-up and recovery without a broad bus outage;
  video proves camera fill-light state loss. The source final cause was exposed
  copper near the ALLCAN-4 mounting area shorting through a copper standoff.
  ALLCAN-4 and nylon-standoff replacement are recorded actions, but post-fix
  acceptance evidence is missing.
- `ant-3-test-pt-0083`: high-speed ALLCAN-DM investigation records decode-time statistics and missing scan results in MOVE windows; source does not reduce it to board power failure.

## Case Evidence: ant-3-test-pt-0082

- Case pack: `training/ant-3-test/case-packs/ant-3-test-pt-0082.md`.
- NXP command `SMOOTH-2026-04-09T17:53:06.351875-7` runs at
  `2002.031738 mm/s` with `1000 mm/s^2` acceleration/deceleration. It reports
  `DM LOST, distance without barcode update: 3019.625180 mm`, then ends
  `COMPLETE_FAILURE ... 1202 ... DM code lost`; commands `-8..-15` cancel.
- Last pre-fault barcode is x=`100011.5`, y=`115965.9`. The fault is raised
  with previous target y=`112939.867187`, about `3026.033 mm` downstream.
  Reads resume during braking at y=`112040.0`, then continue through
  y=`111995.2`, `111951.7`, `111046.6`, `111029.8`, and `111013.9`.
- The photographed code `100010GG111000` is visibly dirty and scratched, but
  it lies after raw barcode reads resume. It is stop-area evidence, not proof
  that this code initiated the no-read guard.
- The full linktype-227 `can1` capture contains `973,368` frames from
  `09:51:20.135834Z..09:58:20.972223Z`. Fault +/-5 s has `23,122` frames,
  maximum inter-frame gap `5.986 ms`, no CAN error frame, and operational
  state-`05` heartbeats for all eight observed nodes. This excludes broad CAN
  outage/error burst/node reboot only.
- `0x190` changes `06 -> 07 -> 06` near the event, but the full capture has 12
  value-`07` occurrences and 24 transitions. Keep it unnamed and non-causal
  without producer semantics.
- Source says dirty codes were replaced, no temporary recurrence was seen,
  scan rate still needed optimization, and Huaray did not stop on the same
  codes. Missing matched conditions and long-run statistics prevent calling
  this a confirmed floor-code or camera fix.

## Case Evidence: ant-3-test-pt-0083

- Case pack: `training/ant-3-test/case-packs/ant-3-test-pt-0083.md`.
- Source motion envelope: Ant 3.0 ALLCAN-DM, max velocity `2000 mm/s`,
  acceleration `500 mm/s^2`, deceleration `500 mm/s^2`; DM-lost trigger is
  described as moving at least `3000 mm` without scanning a DM code.
- NXP log: command `SMOOTH-2026-04-10T14:36:17.756994-7` moved from
  `(100010,138000)` toward `(100010,100000)`. It reported `DM LOST, distance
  without barcode update: 3000.983246 mm`, then completed with
  `[WARNING]1202#DIFF_DRIVE_ERROR#MOVER_MOTOR#DM code lost`; commands `-8`
  through `-15` were cancelled.
- Read sequence: before the loss, the last visible barcode update in the
  source analysis was around `(100010,115000)`. The robot then missed expected
  results around `(100010,114000)` and `(100010,113000)`, and during braking
  read `(100010,112000)` / around `100014.7,112005.6`.
- Visual evidence: local photos show the stop position and floor code
  `100010GG110000`; screenshots show the NXP braking/scan window, MOVE scan
  count table with highlighted zero reads, a near-straight trajectory plot, and
  a decode-time histogram.
- Scan-table boundary: in the failed `-7` command, `115000` still has one read,
  `114000` and `113000` are zero, while `112000` and later rows occur after the
  command abort and cannot all be counted as traversed failures. Raw NXP
  chronology is the authoritative interval boundary.
- Decode chart: source screenshot records ALLCAN-DM average decode time near
  `25.036 ms`, max `34.0 ms`, min `16.0 ms`, mode `27.0 ms`; the source
  compares this to Huaray camera average near `22 ms`.
- Evidence boundary: local NXP log has no `decode_time` text field, so decode
  statistics come from the screenshot/source analysis. Full SocketCAN decode
  excludes broad CAN outage, error-frame burst, and node reboot at the fault;
  a brief `0x190` 06/07/06 transition remains unnamed. Follow-up only says no
  abnormal stop found; it does not provide a final fix or long-run retest.

## Unresolved Examples

- `ant-3-test-pt-0082`: the abnormal stop is directly proven by NXP. What
  remains unresolved is the initiating physical/integration cause and durable
  closure; scan-rate optimization and controlled comparison are still open.

## Specialist Routing

- `can-bus`: ALLCAN heartbeat/state, 24V rail, and pcap timing.
- `embedded-software`: NXP reset and camera/ALLCAN communication state.
- `vision-media`: DM decode statistics, scan result count, camera comparison.
- `robot-motion`: speed/path/braking context around DM no-read.
