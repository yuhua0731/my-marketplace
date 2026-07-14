# ALLCANDM Seam-Sensitive Crop And Moving Marker Alarm

## Symptoms

- MiniSort Pro no-scan loading mode reports `移动时标记点检测异常`
  immediately after locking robot `M004R`.
- The popup may show a normal-looking voltage snapshot, such as `54.71V`.
- A nearby debug window may show `dmenc: datamatrix decode failed`.
- Decode visualization may show selected upper/lower bright rows crossing code
  bands whose heights differ across a seam or surface transition.

## Fault Tree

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

## Evidence Needed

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

## Logs And Files To Inspect

- UI alarms: robot ID, event time, screenshot time, voltage, marker state.
- Decoder logs: `dmenc`, `datamatrix decode failed`, uptime, wall clock, event ID.
- Decode packet: raw frame, upper/lower row values, crop rectangle, center line,
  algorithm/config build, result.
- Position packet: exact lock position, seam/code-height transition, normal-position comparison.
- Search terms: `移动时标记点检测异常`, `datamatrix decode failed`, `dmenc`,
  `M004R`, `横条解码`, `对折图片`, `最白的两行`, `接缝`, `码高度不统一`,
  `裁到码`, `Upper: row 203`, `Lower: row 289`, `中心线`, ALLCAN-DM.

## Likely Causes

- Seam or code-height transition causes a half-image bright-row boundary to
  cut into one code band even though it is safe for another band.
- Camera pose, illumination, focus, contamination, or code condition changes
  which row appears whitest.
- Decoder/crop parameters are not robust to transition geometry.
- A different localization state produced the UI alarm; this remains open
  until decoder and UI events are joined.

## Diagnostic Rules

1. Treat `移动时标记点检测异常` as a localization symptom, not proof of seam,
   CAN, motor, or scanner hardware failure.
2. Join UI and decoder evidence only after clock, timezone, robot, and event ID
   alignment. Same-document proximity is not event correlation.
3. Capture raw frame, selected rows, crop boundaries, decoder result, robot
   position, and algorithm/config build together.
4. Compare each selected boundary against every visible code band; a row that
   clears one half can cross another half when code heights differ.
5. Reproduce at the same seam/lock position and compare with a normal position.
6. Verify any row/crop change with recorded before/after values and repeated
   same-position lock/movement passes.
7. Escalate to motor, CAN, or power only when direct evidence exists or the
   event-aligned decode branch is excluded.

## Exclusion Checks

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

## Confirmed Examples

- `m004-pt-0072`: M004R popup `移动时标记点检测异常` at 16:11:14 with
  `54.71V`; a separate 16:23:02-equivalent debug window contains
  `datamatrix decode failed`; an untimestamped annotated image shows rows
  203/289 and a lower boundary crossing right-side code content.

## Unresolved Examples

- `m004-pt-0072`: the later decoder error is not proven to be the popup event;
  M004R's seam position, fourth image, raw event frame/crop, algorithm build,
  applied change, and repeated passing retest remain unavailable.

## Specialist Routing

- Start with `vision-media` for raw camera frame, seam position, code heights,
  illumination, selected rows, and crop boundaries.
- Add `embedded-software` for ALLCAN-DM decoder logic, clock alignment, build,
  parameters, and result state.
- Add `robot-motion` for exact lock/movement position and same-position reproduction.
- Add `can-bus` only after direct drive/CAN evidence appears or event-aligned
  vision/decode evidence excludes the primary branch.
