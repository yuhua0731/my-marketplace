# Emergency-stop Button Harness Pinout Reversed

source_set: `m135-pt-0169`
case_count: 1 M135 emergency-stop harness pinout case
status: runtime routing rules for emergency-stop signal inversion caused by harness drawing / connector terminal pin definition error

## Symptoms

- M135 emergency-stop signal logic is reversed.
- Pressing the emergency-stop button produces no RCS emergency-stop alarm.
- Releasing/resetting the button causes the system to continuously report emergency-stop.
- Source analysis points to the feeder emergency-stop button harness mating connector side.
- Harness drawing review found a drawing error; corrective action was to re-crimp the harness terminal connector.

## Fault Tree

1. Treat signal inversion as physical contact/pinout evidence first.
   - Pressed -> no alarm and released -> continuous alarm is a classic NO/NC or pin assignment inversion pattern.
   - Check button contact, connector pinout, terminal crimp position, and wire color before changing software logic.
2. Inspect harness connector and drawing.
   - Source says the feeder emergency-stop button harness mating connector side was abnormal.
   - Source says checking the harness drawing found a drawing error.
   - Old drawing copy-modification is a high-risk path for stale or swapped pin definitions.
3. Verify at every layer.
   - Button contact continuity.
   - Harness connector pin state.
   - Controller/NXP9352 DI readback.
   - RCS emergency-stop alarm state.
4. Escalate to IO table/RCS only after physical wiring is proven correct.
   - If pinout and contact state are correct but RCS remains inverted, inspect DI polarity, IO definition, and software mapping.

## Evidence Needed

- Harness drawing and connector pinout before/after correction.
- Photos of emergency-stop button terminals, mating connector, and re-crimped terminal positions.
- Continuity or voltage readings for pressed and released states at the button, connector, and controller DI.
- RCS/NXP9352 DI readback or alarm screenshots showing pressed -> alarm and released -> normal after repair.
- Old drawing source and diff proving which copied pin definition was wrong.

## Logs And Files To Inspect

- `cases/accepted/m135/0169-N0GiwRu4uinhoXkRavJcfOuUnwg-2026-06-16-M135-急停按钮线束角位错误.md`
- No local assets are present under `assets/m135-pt-0169/`.
- Search terms: `急停信号逻辑反转`, `按下急停按钮时 RCS 无急停报警`, `松开按钮复位后系统持续上报急停信号`, `急停回路`, `供包机急停按钮线束`, `对接插件`, `图纸错误`, `端子插件重新压接`, `脚位定义`, `NO/NC`, `pinout`.

## Likely Causes

- Emergency-stop harness connector pin assignment or terminal angle/position is wrong.
- Harness drawing copied from an older design retained an incorrect pin definition.
- NO/NC contact semantics were reversed between drawing, crimped terminal, and controller DI expectation.

## Exclusion Checks

- Do not diagnose RCS emergency-stop software logic until button contact and harness pinout are measured.
- Do not merge with stale IO-table cases unless the evidence is nonexistent point definition or copied IO table residue.
- Do not treat this as a failed emergency-stop button until NO/NC contact usage and connector pin positions are checked.
- Do not close the case without live pressed/released retest at both controller DI and RCS alarm layers.

## Confirmed Examples

- `m135-pt-0169`: pressing the emergency-stop button produced no RCS emergency-stop alarm, while releasing/resetting the button caused continuous emergency-stop reporting. Source analysis found an abnormal feeder emergency-stop button harness mating connector, then a harness drawing error, and corrected it by re-crimping the terminal connector.

## Unresolved Examples

- `m135-pt-0169`: missing harness drawings, connector photos, pin numbers, continuity measurements, DI readback, RCS screenshots, and post-recrimp retest logs.

## Specialist Routing

- Start with `embedded-software` for DI/RCS alarm state correlation and controller input semantics.
- Add `can-bus` if NXP9352/CAN DI mapping or imported IO table evidence is involved.
- Add `vision-media` when harness drawing screenshots, connector photos, or button wiring photos are available.
