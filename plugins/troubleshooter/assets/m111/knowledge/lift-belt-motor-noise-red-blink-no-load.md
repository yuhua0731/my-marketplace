# M111 Lift Belt Motor Noise After Belt Removal

source_set: `m111-pt-0032`
case_count: 1 Mini/M111 lift-module motor-noise case
status: runtime rules for loaded stutter/noise where a rotation-correlated tone remains after the synchronous belt is removed

## Symptoms

- The Mini/M111 lift belt produces abnormal sound during scripted operation.
- The source may describe intermittent stutter and a red-flashing motor status light.
- After the synchronous belt is removed, the exposed motor-side output pulley can still rotate with a repeatable tonal sound.

## Fault Tree

1. Preserve the isolation boundary.
   - Removing the synchronous belt excludes the downstream belt, driven pulley, idlers, and conveyed load as the sole source of the remaining sound.
   - It does not isolate the motor from its output pulley, set screw, spacer, mount, drive electronics, phase wiring, encoder, or command profile.
2. Check the motor-side mechanical path first.
   - Power off and hand-turn the motor/output pulley.
   - Inspect output-pulley runout, set screw, shaft fit, spacer contact, motor bearing, mounting preload, and frame resonance.
   - Remove or substitute the output pulley when safe so that pulley contact is separated from an internal motor-bearing sound.
3. Check the loaded belt path independently.
   - Inspect belt tension and tracking, pulley alignment/runout, driven bearings, idlers, guard clearance, and load drag.
   - A downstream defect may amplify the loaded symptom even when it is not the source of the no-belt tone.
4. Check drive, feedback, and command behavior.
   - Capture exact command speed, direction, acceleration, reversal cadence, current/torque, encoder state, phase wiring, drive state, and error code on one timeline.
   - Decode a red blink only with the exact motor/drive model and vendor code table.
5. Close by controlled comparison.
   - Compare motor-side no-belt, belt-installed no-load, and representative loaded runs at the same commanded speed.
   - Swap one item at a time: output pulley, motor, cable/encoder, then drive.

## Diagnostic Rules

- Call a run `belt removed`, not `motor internal only`, while the output pulley, mount, controller, and wiring remain in the test boundary.
- Rotation-correlated audio after belt removal raises the motor-side mechanical and drive/feedback branches; it does not confirm an internal motor defect.
- Treat source-described `卡顿` and red blinking as claims until visible motion, exact blink sequence, current/speed telemetry, or drive logs corroborate them.
- Align video motion, audio, command, LED state, current/torque, and errors to the same timestamps before deciding whether sound and stutter have one cause.
- Use a known-good motor at matched speed, microphone position, and mount condition when comparing tones.
- Require a same-condition post-fix repeat before closing the case.

## Evidence Boundary From m111-pt-0032

- The current source revision contains two QuickTime videos and both originals were reviewed.
- Loaded video: 54.267 seconds, 1,628 decoded frames at 30 fps. Belt-image motion smoothing aligns with higher audio energy around 6.5-8.5 seconds and 30.0-32.75 seconds.
- In the loaded video, the only clearly sampled illuminated device is green. The source-described red motor-status blink was not captured well enough to decode.
- Belt-removed video: 46.578 seconds, 1,397 decoded frames at 30 fps. The synchronous belt is visibly absent from the exposed motor-side toothed pulley.
- The output pulley visibly rotates around 14.8-21.1 seconds and 37.6-43.4 seconds. Those windows contain a repeatable roughly 396-408 Hz dominant component and are about 4-5 dB above the laptop-operation interval.
- The audio finding supports a rotation-correlated tone compatible with the source-described squeak. It does not identify motor bearing, commutation, pulley contact, or mount resonance as the source.
- No motor/drive model, blink-code table, readable command values, current/torque/speed trace, driver/CAN log, physical measurement, swap result, final repair, or post-fix repeat is available.

## Logs And Files To Inspect

- Original loaded-belt and belt-removed videos with synchronized audio.
- Drive/controller alarm and state logs spanning the exact visible stutter or tone window.
- Command speed, direction, acceleration, current, torque, encoder, and phase-state telemetry.
- Raw CAN/CANopen trace plus the correct object dictionary when the drive uses CAN.
- Motor/drive model label, firmware/configuration export, and vendor blink-code table.
- Mechanical inspection record for output-pulley runout, set screw/shaft fit, mount, belt path, bearings, idlers, and guards.
- Controlled swap and post-fix repeat results at matched speed and load.

## Evidence Needed

- Exact motor and drive/controller model, firmware, and vendor blink-code table.
- Full red-blink sequence and same-window command, speed, current, torque, encoder, phase, and drive error data.
- Power-off hand-turn result and output-pulley/set-screw/runout/mount inspection.
- Belt tension/tracking, driven-pulley bearing, idler, guard-clearance, and load-drag measurements.
- Matched-speed known-good audio comparison with fixed microphone distance.
- One-variable-at-a-time motor, output-pulley, cable/encoder, and drive swap.
- Post-fix no-belt, belt-installed no-load, loaded, and continuous-script repeats.

## Likely Causes

- Motor-side mechanical path: output pulley/set screw/shaft fit, motor bearing, mount preload, or frame resonance.
- Drive/feedback path: phase or encoder issue, rough commutation, drive protection, or unstable current control.
- Script profile: aggressive acceleration, reversal, or speed transitions exposing a marginal motor-side condition.
- Loaded belt path as an additional contributor: tension, tracking, pulley/bearing drag, or rubbing.

## Exclusion Checks

- Do not close on a pure downstream belt/load cause when a rotation-correlated tone remains after belt removal.
- Do not close on an internal motor defect merely because the belt was removed.
- Do not map a nearby green safety light to the source-described motor red blink.
- Do not infer overcurrent, encoder fault, phase loss, CANopen fault, or driver protection without the model-specific code or telemetry.
- Do not route this OmniSort lift module to Mantis solely because it is a handling mechanism.
- Do not route to workstation, scheduler, or conveyor-recovery logic without their own symptoms.

## Confirmed Examples

- None. The reviewed evidence localizes the remaining tone to the motor-side test boundary, but no component root cause or fix is confirmed.

## Unresolved Examples

- `m111-pt-0032`: loaded operation has two visually/audio-aligned high-energy windows; after belt removal the exposed output pulley rotates with a repeatable tone. The downstream belt path is not the sole source of that remaining tone, while motor body, output pulley/mount, drive/feedback, and command profile remain unresolved.

## Specialist Routing

- Start with `mechanical-structure` for belt/pulley/bearing/mount/runout isolation.
- Add `hardware` for motor, drive power, phase/encoder wiring, and component swaps.
- Add `embedded-software` for command profile, drive state, and aligned telemetry.
- Add `vision-media` for synchronized motion/audio/indicator review.
- Add `can-bus` only when raw CAN/CANopen evidence and the object dictionary are available.
