# Overview Robot Width Geometry And Config Provenance

## Symptoms

- An OmniSort overview map draws the robot glyph wider or narrower than a
  slot/grid cell.
- The page may otherwise show robots online/running with no alarm or physical
  motion symptom.
- A table or config screenshot may appear numerically plausible but belong to
  a different model, project, process, revision, or runtime snapshot.

## Fault Tree

1. Separate display geometry from runtime/physical geometry.
   - Reproduce at a recorded map zoom and capture robot and slot dimensions in
     the same rendered frame.
   - Check physical clearance, station alignment, path execution, and
     reservation behavior. If those are normal, prioritize the overview data
     and rendering chain.
2. Prove configuration provenance before comparing values.
   - Identify the target project/site, robot model, running process/container,
     effective config path/hash, and loaded revision.
   - Capture the API/WebSocket payload used by the same frontend snapshot.
   - A screenshot whose path names another project is an evidence mismatch,
     even when its value looks plausible.
3. Reconcile model width.
   - Compare drawing/physical width, selected model preset, parameter-table
     value, and approved overrides.
   - If the selected value differs from preset notes, require an explicit
     model or customization rationale.
4. Trace the full geometry chain.
   - Compare physical/model width -> effective runtime width -> slot/grid
     geometry -> rendered pixels.
   - Verify units (`mm`, `m`, pixels), orientation/axis, coordinate system,
     map scale, page/map zoom, and device pixel ratio.
   - Check stale payload/cache, fixed CSS dimensions, double conversion, wrong
     axis, and separate scale functions for robots and cells.
5. Close the fault with controlled before/after proof.
   - Record the exact config/payload/code change.
   - Reproduce at the same zoom and verify both visual geometry and any
     scheduler/motion geometry that was in scope.

## Evidence Needed

- Target process-effective config, path, hash/revision, and load provenance.
- Exact robot model/preset, physical width, and approved override.
- Runtime/API geometry payload consumed by the overview page.
- Slot/grid logical dimensions and the renderer's unit/axis/pixel formula.
- Map/page zoom and device-pixel-ratio state from the same rendered frame.
- Before/after screenshot plus config/code diff and operational validation.

## Logs And Files To Inspect

- Effective `rcs_config.json` or equivalent runtime geometry source.
- Process startup logs that identify config path and revision.
- API/WebSocket payload containing `shuttleWidth`, slot/grid dimensions, track
  geometry, model identity, and zoom/scale inputs.
- Frontend canvas/SVG/CSS geometry code and model/preset mapping.
- Search terms: `shuttleWidth`, `positionMap`, `gridCountInOneTrackSide`,
  `horizontalTrackLength`, `verticalTrackLength`, `机器人宽`, `格口宽度`,
  `map scale`, `zoom`, `runtime geometry payload`, `config provenance`.

## Likely Causes

- Robot and slot geometry are converted through different units, axes, or
  coordinate systems.
- The frontend uses stale/cached geometry or a fixed pixel width.
- The wrong model/preset or a stale custom override supplies robot width.
- Investigation compares a config from another project or non-effective path.
- Scale or zoom is applied twice to one glyph type or omitted for another.

These are branches to test, not root-cause claims.

## Exclusion Checks

- Do not call a width config correct or incorrect until project, model,
  process, path, revision, and runtime payload provenance match.
- Numeric equivalence such as `674 mm == 0.674 m` proves only unit conversion;
  it does not prove that either value belongs to the target runtime.
- Do not claim a frontend defect without the consumed payload and rendering
  calculation.
- Do not route to CAN, IO, mechanics, or motion control without physical,
  command, reservation, collision, or alignment evidence.
- Do not compare pixel widths from screenshots captured at different zoom or
  scale states.

## Confirmed Examples

- None. No reviewed case currently proves the initiating component and fix.

## Unresolved Examples

- `m145-pt-0156`: the M145 overview at `2026-06-11 18:01:15` visibly draws
  `M001/M002/M003` wider than adjacent slot cells. A parameter table shows
  `674 mm` while its note lists `480/549/655`; a separate screenshot shows
  `shuttleWidth: 0.674` but visibly comes from
  `Downloads/M147/rcs_config.json`. Therefore the M145 effective width,
  renderer input, root cause, and fix remain unknown.

## Specialist Routing

- Start with `scheduler-traffic` for project/site geometry, effective config,
  runtime payload, slot definitions, and reservation scope.
- Add `vision-media` to verify same-frame glyph/cell geometry and zoom state.
- Add `embedded-software` when process config loading, model mapping, or
  geometry publication is implicated.
- Escalate to `robot-motion` or mechanical investigation only when physical or
  scheduler geometry is also abnormal.
