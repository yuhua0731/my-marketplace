# Full-box Light Strip Unbound Trolley

source_set: `m143-pt-0121`
case_count: 1 M143 B0 full-box light-strip target-binding case
status: runtime routing rules for WLED presets working while B0 full-box events turn the light strip off because the line-rod cart is not bound

## Symptoms

- M143 has WLED light strips configured.
- WLED page preset light-up is normal.
- UI-triggered full-box test is normal in general.
- B0 wall full-box workflow is abnormal:
  - first B0 full-box trigger makes the strip unlit;
  - second full-box trigger changes the strip from red to unlit.
- Source analysis says `没绑线棒车`.

## Fault Tree

1. Prove baseline control first.
   - If WLED presets do not light, diagnose WLED device, power, network, preset ID, or API.
   - If presets and generic UI trigger are normal, do not start with hardware replacement.
2. Preserve wall/cell scope.
   - Record wall `B0` and affected cells such as `B0-1` through `B0-5`.
   - Compare with A wall/B2 wall or other cells only after B0 evidence is preserved.
3. Inspect line-rod cart binding.
   - Missing cart binding can leave a full-box event without a resolved physical target.
   - The event may execute and temporarily set a color, then clear to off because target/cart mapping is absent.
4. Inspect workflow target resolution.
   - Compare full-box event payload, wall/cell ID, trolley/cart ID, WLED device ID, and preset/color command.
   - Check whether first and second full-box events use different states or cleanup paths.
5. Verify after binding.
   - Bind the line-rod cart.
   - Trigger first and second B0 full-box events and confirm the intended state persists.

## Evidence Needed

- Binding/config export showing B0 wall/cell to line-rod cart mapping before and after correction.
- WLED preset list and device ID mapping.
- Full-box event logs for first and second trigger, including wall/cell/cart target and WLED command result.
- Video/frame sequence showing red-to-off transition and post-binding retest.
- Confirmation whether other walls/cells share the same missing binding.

## Logs And Files To Inspect

- WLED preset/device configuration.
- Workstation/light-strip binding table for wall, cell, line-rod cart, and WLED device.
- Full-box trigger service logs around B0 first and second trigger.
- UI operation logs for full-box trigger and recovery/clear operations.
- Video/screenshots of B0 wall light state during trigger sequence.

## Likely Causes

- B0 wall/cells are not bound to the required line-rod cart.
- Full-box workflow resolves a logical wall/cell but cannot resolve the physical WLED/cart target.
- Cleanup or second-trigger logic clears an unresolved target to off after briefly applying red.

## Exclusion Checks

- Do not replace WLED/light-strip hardware if manual preset and generic UI light-up are normal.
- Do not classify as generic WLED preset error if the preset works outside the B0 full-box workflow.
- Do not diagnose full-box sensor failure if the UI event is triggered and the visible issue is the light state after the trigger.
- Do not close from binding alone; retest first and second B0 full-box triggers.

## Confirmed Examples

- `m143-pt-0121`: WLED presets and UI-triggered full-box light-up are normal, but B0 wall first full-box trigger turns the light strip off and second trigger changes red to off. Source analysis says `没绑线棒车`. Local layout image highlights B0-1 through B0-5; local video representative frame shows the physical light-strip scene.

## Unresolved Examples

- `m143-pt-0121`: no raw binding export, WLED preset mapping, event logs, frame-by-frame red-to-off video extraction, fix, or post-binding retest is local.

## Specialist Routing

- Start with `workstation` for light-strip workflow, WLED preset, and wall/cell/cart binding.
- Add `scheduler-traffic` for full-box event target resolution and wall/cell state transitions.
- Add `vision-media` for video/layout screenshot inspection.
- Add `embedded-software` only if WLED command/API execution remains wrong after binding is corrected.
