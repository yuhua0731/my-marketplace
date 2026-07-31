# Robot-Body Status Light Strip Harness Heat-shrink Warp

source_set: `m145-pt-0161`
case_count: 1 M145 robot-body status indicator assembly-deformation case
status: runtime rules for end-bead geometry, harness-load and sleeve-overlap diagnosis

## Symptoms

- M145 robot-body status indicator strip first/last `1-3` LED beads are offset
  or not straight.
- The powered strip can still show a continuous multi-color/off sequence.
- The distinguishing symptom is physical end geometry, not workstation WLED,
  missing color, or absent control response.

## Evidence-Supported Pattern

- Source analysis names two combined assembly contributors: harness bending
  directly under the flexible strip, and transparent heat-shrink extending too
  far over the strip ends.
- Current-source A01 shows sleeve coverage across end LED packages and adjacent
  harness geometry; A02 shows the harness rerouted into a broad lower-cavity
  loop; A03 shows reduced sleeve overlap and centered visible LEDs.
- The 12.467-second symptom video samples blue, green, red, amber and off with
  no sampled dark segment. The 5.27-second post-rework video samples repeated
  off/continuous straight amber states.
- Because rerouting and sleeve resizing occurred together, evidence supports a
  combined assembly root-cause family but not each change's separate causal
  contribution.

## Fault Tree

1. Classify the equipment.
   - Robot body status indicators belong to robot device/mechanical diagnosis.
   - Workstation WLED/HLED routing requires explicit workstation evidence.
2. Separate geometry from electrical/control behavior.
   - End-only skew with complete sampled color/continuity prioritizes strip
     seating, harness load, and sleeve overlap.
   - Dead, dim, flickering, wrong-color, intermittent, or command-insensitive
     behavior opens hardware/driver/control branches.
3. Inspect both end assemblies.
   - Record strip seating and retention, channel/diffuser clearance, sleeve
     boundary relative to solder and first LED, harness contact, bend radius,
     slack, and strain relief.
4. Bound rework attribution.
   - Rerouting plus sleeve resizing followed by a straight powered band supports
     the combined remedy.
   - Two simultaneous changes cannot prove which was necessary or sufficient.
5. Close the process.
   - Define measurable dimensions and controlled work instructions.
   - Verify both ends at macro scale, multiple colors, repeated power cycles,
     and representative vibration/temperature before fleet closure.

## Diagnostic Rules

- Use title, device context, and physical evidence over stale module labels:
  robot-body status lights are not workstation WLED/HLED.
- For end-bead offset, first preserve complete color/off response and inspect
  both unpowered end assemblies before replacing electronics.
- Harness routing must not bend directly under or transfer load into the
  flexible strip; record minimum bend radius, slack, strain relief, and contact.
- Transparent sleeve should protect the solder/harness transition without
  creating a stiff lever over LED packages or lifting the strip from its
  channel.
- Treat simultaneous reroute/sleeve changes as a combined remedy; require
  one-factor evidence for separate root attribution.
- Close only with approved dimensions, both-end powered macro evidence,
  multi-color continuity/straightness, power-cycle and environmental/endurance
  results.

## Evidence Needed

- Both-end before/after macro images under identical orientation and scale.
- Sleeve length and boundary, harness bend radius, strip seating depth,
  retention, clearance, slack, and strain-relief measurements.
- Exact strip/harness part numbers, drawing/BOM, work instruction, ECN/process
  revision, assembly record, lot/serial scope, and known-good comparator.
- Powered macro sequence for each color; voltage/current/control evidence only
  if electrical behavior is abnormal.
- Representative vibration, temperature, power-cycle, operational-duration,
  and recurrence test.

## Logs And Files To Inspect

- Original close-up photos and complete videos, not generated descriptions.
- Assembly drawings, process standards, sleeve cutting/placement fixtures,
  routing and strain-relief criteria, QA acceptance records, and lot history.
- WLED/driver/power/control logs only when a powered symptom remains after
  geometry is separated.

## Likely Causes

- Harness bends under the strip and transfers upward load into one or both ends.
- Overlong/stiff transparent sleeve overlaps LED packages or binds against the
  channel/diffuser.
- Strip seating/retention and assembly acceptance lack measurable controls.
- Exact individual contribution remains unresolved because both source changes
  were applied together.

## Exclusion Checks

- Do not classify this robot-body indicator as workstation WLED/HLED.
- Do not route physical bead alignment to CAN gateway function-code or overview
  button compatibility.
- Do not call WLED software, driver, or LED electrical failure from geometric
  skew when sampled color/continuity responds.
- Do not infer each LED's health or exact displacement from a wide diffuser
  video.
- Do not claim separate harness-versus-sleeve causality without one-factor
  evidence.
- Do not treat a 5.27-second powered video as vibration/thermal/fleet closure.

## Confirmed Examples

- `m145-pt-0161`: current revision `183` exposes five hash-matched originals.
  Source text names harness-under-strip bending stress and overlong transparent
  heat-shrink; original images show the before/rework assembly differences;
  sampled powered videos show multi-color continuity before and a continuous
  straight amber band after the combined rework.

## Unresolved Examples

- `m145-pt-0161`: exact dimensions/specification, separate contribution,
  powered per-bead macro behavior, lot scope, and endurance/recurrence are
  unavailable. Audio tracks were not transcribed and support no conclusion.

## Search Terms

- `M145机器人状态指示灯异常`
- `机器人状态指示灯`
- `首尾 1-3 颗灯珠`
- `灯珠偏移`
- `排列不直`
- `线束折弯应力`
- `灯带正下方`
- `透明热缩管包覆过长`
- `调整灯带走线`
- `robot body status light strip`
- `harness bend load`
- `heat-shrink overlap`
- `strip end warp`

## Specialist Routing

- Start with `mechanical-structure` for strip seating, harness load path,
  sleeve geometry, retention, tolerances, process controls, and endurance.
- Add `hardware` when dead/flickering/wrong-color/intermittent or electrical
  connector/power evidence exists, and to preserve the electrical boundary.
- Add `vision-media` for original close-up comparison, video sampling, powered
  continuity, and both-end geometry.
- Do not route to `workstation` without explicit workstation WLED/HLED context.
