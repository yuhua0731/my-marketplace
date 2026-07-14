# Status Light Strip Harness Heat-shrink Warp

source_set: `m145-pt-0161`
case_count: 1 M145 robot status indicator light-strip assembly deformation case
status: runtime routing rules for M145 status light-strip end LED bead offset caused by harness bend stress and overlong transparent heat-shrink

## Symptoms

- M145 robot status indicator light strip has abnormal first/last `1-3` LED beads.
- LED beads are offset or not arranged straight.
- Light strip can still power on; the visible fault is geometric alignment, not necessarily color/brightness.
- Source analysis names harness bend under the strip and overlong transparent heat-shrink as causes.

## Fault Tree

1. Separate geometry from control/electrical symptoms.
   - If LEDs are dead, flickering, wrong color, or do not respond to control, inspect WLED/driver/power first.
   - If the strip lights normally but the ends are offset, prioritize assembly geometry.
2. Inspect harness routing.
   - Check whether the harness bends directly under the strip or exits with too small a bend radius.
   - Harness bend stress can lift both strip ends and make the first/last beads appear skewed.
3. Inspect heat-shrink length and stiffness.
   - Transparent heat-shrink should protect solder/harness transitions without extending far enough to lift or constrain LED bead sections.
   - Overlong heat-shrink creates a stiff segment at the strip end and can push the strip out of the channel.
4. Rework and verify.
   - Re-route harness away from the strip underside.
   - Resize/shorten heat-shrink.
   - Power on and check that the light band is continuous and straight.
5. Add process controls.
   - Define harness bend radius, heat-shrink length, strip seating, and final visual acceptance criteria for the first/last LED beads.

## Evidence Needed

- Before/after close-up photos of both strip ends.
- Heat-shrink length and harness bend radius measurements.
- Assembly drawing or work instruction for strip routing and heat-shrink size.
- Power-on video after rework showing normal color/brightness and straight light band.
- Vibration or repeated power-cycle retest if the strip may move during operation.

## Logs And Files To Inspect

- Photos/videos of strip end geometry, harness route, and heat-shrink coverage.
- Assembly process files for status light strip routing, heat-shrink length, and acceptance criteria.
- WLED/control logs only if electrical symptoms appear after mechanical rework.

## Likely Causes

- Harness bending directly under the strip applies upward force to both strip ends.
- Transparent heat-shrink is too long and stiff at the strip end.
- Assembly process lacks final visual control for first/last LED bead straightness.

## Exclusion Checks

- Do not route to CAN gateway function-code compatibility when the visible issue is physical LED strip geometry.
- Do not route to WLED/software unless color, brightness, command response, or power behavior is abnormal.
- Do not replace the LED strip before checking harness bend stress and heat-shrink length.
- Do not close from static rework photos alone; require power-on visual verification.

## Confirmed Examples

- `m145-pt-0161`: M145 status indicator light strip first/last `1-3` LEDs were offset and not straight. Source analysis says the harness bend was directly under the strip and the bending stress warped both ends; transparent heat-shrink on both sides was too long. Local images show the overlong transparent heat-shrink near the strip end and the reworked harness routing. Post-rework QuickLook frame shows a continuous yellow light band during power-on verification.

## Unresolved Examples

- `m145-pt-0161`: heat-shrink length, bend radius, assembly drawing, process revision, frame-by-frame video, electrical test log, and long-run retest are not local.

## Specialist Routing

- Start with `workstation` / light-strip assembly review for strip seating, harness route, heat-shrink length, and visual acceptance.
- Add `vision-media` for close-up photo/video inspection of the strip ends and power-on state.
- Add `embedded-software` only if the strip does not power on, flickers, has wrong color, or ignores commands after mechanical rework.
