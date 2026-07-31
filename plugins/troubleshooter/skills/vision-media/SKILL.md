---
name: vision-media
description: Use when diagnosis needs image or video inspection for physical state, robot pose, tote position, indicator light, floor condition, PT/PD interference, obstacle, collision ordering, or monitor timestamp offset.
---

# Vision Media Specialist

## Focus

- physical state in screenshots/videos
- robot pose and movement sequence
- tote seating and PT/PD interference
- indicator light and UI state
- floor-code contamination
- obstacle/collision ordering
- timestamp offset between monitor and real time

## Checks

- Establish observed physical facts only.
- Note timestamp source and offset.
- Separate visible sequence from inferred root cause.
- For shaft or actuator direction, fix the camera at a named shaft end, add a
  visible shaft marker and mechanism datum, synchronize the exact command, and
  keep shaft and output in frame. Upward/downward motion without command intent
  does not prove an error; clockwise/counterclockwise from different viewpoints
  is not comparable, and a visible motor label does not establish CAN-node or
  mechanism identity without topology.
- For a source-claimed collision time, sample the complete clip plus a dense
  event window and record camera field of view and robot-label visibility. No
  visible collision does not disprove an out-of-frame, unlabeled, or
  timestamp-misaligned event; an annotated post-event photo proves final
  identity/geometry only.
- After firmware flashing, visible LED/color/application behavior proves only
  the observed execution path. Record whether the power-cycle is actually in
  frame, and require version/readback evidence before calling flash or external
  memory contents correct.
- For movement-coupled electrical faults, correlate mechanism position with
  original-resolution meter frames and continuity-tone timing. Record probe
  visibility, sample interval, and skipped transitions; media can prove a
  reading changed but cannot identify CANH/CANL pins without a pinout.
- For charging-dock failures, capture measured robot/pile datums, insertion
  depth and pusher travel before adjustment, then keep robot identity, connector,
  breaker reference, indicators, and synchronized current/voltage in frame.
  Proximity, an apparently aligned post-fix still, a green light, or a wide
  monitoring view cannot prove pre-failure contact or charging current.
- For periodic mechanical noise, decode the complete audio track and state the
  window size, then sample video across the complete duration. Map peaks to
  mechanism position, direction, visible load, and gear/rack repeat period. A
  waveform peak is not a named clunk without an audible/annotated event,
  calibrated vibration/audio threshold, or repeatable position match.
- For scanner/station videos, sample the complete clip plus dense windows around
  every trigger, barcode change, `扫码成功`, UI-mode change, and side transition.
  Keep physical scanner identity, barcode, operation pane, and narration as
  separate evidence. An empty `暂无数据` panel does not negate a visible accepted
  scan, and a handheld cannot be assigned a model from appearance alone.
- For feeder/lift parcel-transfer media, decode the complete clip and densely
  sample entry, furthest-forward position, exit, fallback/collection and
  indicator change. Record the monitor clock and camera identity separately
  from robot/station ownership. An annotated forward region is not a centering
  measurement without a fixed datum, calibrated scale, effective stop
  position and known-good comparison.
- A still image showing a parcel on a lift proves location only at its capture
  time. It cannot distinguish no feed command, a false software gate, belt
  non-motion, a failed transfer attempt or later manual movement. Require a
  synchronized clip or actuator/encoder/current timeline before making that
  causal distinction.
- For baffle-robot feeder media, sample every parcel introduction, gate/robot
  interface crossing and final-outlet window across the complete clip. A tray
  visibly reaching an occluded far interface does not prove robot identity,
  gate state or abnormal-outlet delivery without a readable clock/operation
  overlay and endpoint view; preserve the source's outlet statement as a claim
  and use synchronized raw logs for FSM ordering.
- For brake-holding or vertical-drift video, keep a fixed structural reference
  and calibrated scale in frame, record load/power/E-stop state and physical
  side, and compare displacement over time. Handheld camera motion or manual
  pressure without a force gauge can support movement but cannot quantify
  holding force, drift, or a pass/fail threshold.
- For an annotated static photo claiming cover, guard or sheet-metal movement,
  inspect the original pixels and separate the visible scene from arrows,
  lines, captions and alt text. The annotation identifies an inspection region
  but cannot measure displacement or prove contact. Require an unobscured fixed
  datum, calibrated scale, before or same-revision known-good view, consistent
  perspective, and left/middle/right measurements; synchronize audio/video to
  travel position before attributing noise.
- For an overview or topology screenshot, record only rendered robot IDs,
  cells/lanes, timestamp, preset/map revision, and explicit legend meanings.
  Do not treat generated alt text, color, proximity, or UI placement as proof
  of the expected receive slot, physical pose, scheduler eligibility, or
  localization correctness.
- Flag inaccessible media as missing assets.
- Do not use image/video alone to prove log-level causes.

## Output

- physical observation timeline
- confidence and limitations
- missing media requests
- branch support or exclusion from visual evidence
