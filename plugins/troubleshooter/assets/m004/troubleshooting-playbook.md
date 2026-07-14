# M004 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## ALLCANDM Dense Center Offset Causing Shuttle Home Fail

Knowledge file: `docs/m004/knowledge/allcandm-dense-center-offset-shuttle-home-fail.md`

### First Checks

1. Start from the alarm context, not only the alarm label.
   - `回原点时编码器异常` can be a downstream symptom of failed DM/barcode decoding at a special feeder position.
   - If the robot is at a feeder position with lower-than-normal code placement, inspect camera decoding geometry before replacing encoder or drive hardware.
   - Align no-barcode/decode events to the homing alarm timestamp; older rows visible behind the popup are branch support, not automatic causal proof.
2. Compare feeder-position code height with normal track code height.
   - Feeder/conveyor positions can place barcode strips lower than the regular track.
   - If the decode window center line does not cover the bright/valid band of the code, the robot can fail homing/localization.
3. Read ALLCANDM dense-center-offset config.
   - Use `protocol_config.py --key AllCANDM/dense_center_offset`.
   - If the value is `0` and the feeder-position code is lower than normal, record before/after values, adjust the offset, and retest.
   - A zero value alone is not a root cause without station/decode geometry evidence.
4. Verify by repeated startup/homing at the same station.
   - The fix is not proven until the robot can home at the feeder position without `SHUTTLE_HOME_FAIL` / encoder abnormal alarm.

### Evidence

- UI alarm screenshot with robot ID, alarm text, voltage, and exact time.
- Physical photo showing robot position relative to feeder/conveyor code strips.
- Camera decode image with upper/lower bright rows and center line.
- Config readout for `AllCANDM/dense_center_offset` before and after adjustment.
- Retest evidence after adjusting offset.
- Raw robot/NXP logs if the alarm continues after config adjustment.
- Timestamp-aligned `SCAN OUT OF AREA`, no-barcode, decode, and homing-state events for the actual alarm.
- Encoder counts, motor/drive/CANopen state, heartbeat, and mechanical travel evidence if offset adjustment does not resolve the fault.

### Exclusions

- If `AllCANDM/dense_center_offset` is already set correctly and decode images show the code centered, inspect encoder, motor, drive, CAN, and homing state-machine logs.
- If the alarm happens away from feeder/conveyor code strips, do not apply this rule solely from the alarm text.
- If voltage is low or power is unstable, resolve power before interpreting decode behavior.
- If `SCAN OUT OF AREA` or barcode read errors appear in the event list, include the DM decode branch even when the popup says encoder abnormal.
- Do not treat historical no-barcode rows as the current cause unless timestamps and robot/station context align.
- Do not call the offset change verified without its final value and a repeated same-position startup/homing result.

### Examples

- `m004-pt-0071`: MiniSort Pro self-test startup at `2026-05-06 17:05:54`; `M004R` alarmed at `2026-05-06 17:07:03`.
  - UI screenshot shows `SHUTTLE_HOME_FAIL` for `M004R`.
  - UI screenshot also shows `回原点时编码器异常`, `M004R`, voltage `54.74V`, time `2026-05-06 17:07:03`.
  - The screenshot background contains `SCAN OUT OF AREA` / `未扫到条码` around 16:52:36-16:52:39, but this is about 15 minutes earlier and is not treated as a proven causal event for the 17:07 alarm.
  - Physical photo shows the robot at the feeder/conveyor area with dense side barcode strips; source states feeder-position codes are lower than normal track codes.
  - Decode debug image shows `Upper: row 203 (value: 183.6)`, `Lower: row 289 (value: 152.5)`, and a marked center line.
  - Config screenshot shows command `python3 protocol_config.py --key AllCANDM/dense_center_offset`, key `AllCANDM/dense_center_offset`, value `0`.
  - Source resolution: adjust camera horizontal/dense decode center-line offset, then retest.

- `m004-pt-0071`: raw NXP/robot logs and post-adjustment retest logs are not local.
- `m004-pt-0071`: the final adjusted offset value is not visible in local assets.
- `m004-pt-0071`: encoder counts, motor/drive/CANopen evidence, raw timestamped camera frame, and normal-track comparison are absent, so true hardware/CAN/mechanical branches are not fully excluded.

## ALLCANDM Seam-Sensitive Crop And Moving Marker Alarm

Knowledge file: `docs/m004/knowledge/allcandm-seam-crop-marker-detection.md`

### First Checks

- Confirm the UI event first.
  - In `m004-pt-0072`, the popup records M004R, `54.71V`, and
    `2026-05-06 16:11:14`.
- Check an ALLCAN-DM/DataMatrix failure branch, but align it to the UI event.
  - The case's debug screenshot records `datamatrix decode failed` at
    `2026-05-06T08:23:02Z`.
  - Under UTC+8 this is `16:23:02`, 11 minutes 48 seconds after the popup; the
    screenshot has no M004R or event identifier. It proves a later decoder
    failure, not that it caused the 16:11 alarm.
- Check seam-sensitive row selection as a supported mechanism.
  - Source analysis says the M123 ALLCAN-DM horizontal-strip mode folds the
    image and selects the whitest row in each half as the DataMatrix range.
  - An annotated image marks upper row `203` value `183.6`, lower row `289`
    value `152.5`, and a height/brightness transition. The lower boundary is
    below left-side codes but crosses the lower part of right-side codes.
  - The image is untimestamped and lacks robot identity, raw crop parameters,
    and decoder result, so it supports the mechanism but not event attribution.
- Keep physical position open.
  - The source asks whether M004R was at the seam. A fourth 4096x3072 source
    JPEG has an empty media token and cannot be inspected; never infer its
    content from its position or filename.
- Keep alternate vision/config branches open.
  - Illumination, focus, contamination, camera pose, code damage, algorithm
    build, and crop/config version remain possible without a raw event packet.
- Do not make CAN or motor the primary branch without direct evidence.
  - No motor, drive, heartbeat, CANopen, or CAN-frame evidence exists in this case.
- Persistent low supply is lowered, not excluded.
  - One `54.71V` snapshot is not a voltage trace.

### Evidence

- Full UI/robot/NXP/ALLCAN-DM logs around `16:11:14`, with timezone and event ID.
- Raw camera frame, selected rows, crop boundaries, decoder input/result, and
  M004R position from the same event.
- Recovery of the fourth source JPEG if its media token becomes available.
- Exact firmware, decoder algorithm, horizontal-strip parameters, and config build.
- Same-robot seam/transition versus normal-position comparison.
- Before/after crop or row-selection parameters and repeated same-position
  lock/movement retests.
- Motor/CAN/power traces only if the decode branch does not explain the event or
  direct drive/communication evidence appears.

### Exclusions

- Exclude event correlation when the UI and decoder timestamps do not align or
  lack a common robot/event ID.
- Exclude a confirmed seam root cause when position proof or raw event imagery is absent.
- Exclude claims that an annotated image is the raw failing frame unless its
  identity, timestamp, crop, and decoder result are preserved.
- Exclude CAN-first routing based only on stale `system_area: CAN` metadata.
- Exclude scanner replacement until position, image quality, code condition,
  and algorithm/config sensitivity are compared.
- Exclude persistent low voltage only with a trace, not a single snapshot.
- Exclude repair closure when the source solution is blank or lacks a recorded
  change and repeated passing retest.

### Examples

- `m004-pt-0072`: M004R popup `移动时标记点检测异常` at 16:11:14 with
  `54.71V`; a separate 16:23:02-equivalent debug window contains
  `datamatrix decode failed`; an untimestamped annotated image shows rows
  203/289 and a lower boundary crossing right-side code content.

- `m004-pt-0072`: the later decoder error is not proven to be the popup event;
  M004R's seam position, fourth image, raw event frame/crop, algorithm build,
  applied change, and repeated passing retest remain unavailable.
