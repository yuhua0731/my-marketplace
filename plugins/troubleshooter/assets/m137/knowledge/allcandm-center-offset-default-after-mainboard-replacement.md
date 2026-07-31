# M137 ALLCAN-DM Center Offset After Mainboard Replacement

source_set: `m137-pt-0154`
case_count: 1 focused M137 station forced-discharge alignment case
status: runtime guidance with source-claim and media-evidence boundaries

## Symptoms

- After a station exception, forced discharge reaches station 1 and then reportedly moves the robot a short distance left.
- Robot and lift module are left out of alignment.
- The source describes scan failure and post-arrival oscillation after mainboard replacement.

## Evidence Boundary

- Current Feishu revision `76` states that mainboard replacement reset the ALLCAN-DM center-offset configuration to its default and that setting the offset to `10` pixels resolved the issue.
- Treat that causal chain and remedy as a field-source conclusion. No before/after configuration dump, DM decode frame, motion log, board record, or repeated post-fix run is available.
- The 9.434-second MOV was reviewed across the complete visual span. A small object moves along the conveyor and the scene has a brief global blur/viewpoint shift near `4.87s`, stabilizing by about `6.6s`.
- The video has no readable DM code, setting, command, coordinate, or fixed external reference. It cannot distinguish camera motion from robot/platform motion, quantify lateral displacement, or independently prove repeated oscillation.
- The `10`-pixel value is specific to this source and project. It is not a universal OmniSort calibration value.

## Fault Tree

1. Configuration migration or calibration loss after hardware replacement.
   - Compare the project baseline with the stored and effective ALLCAN-DM center-offset values.
   - Confirm that the active process and board loaded the intended configuration.
2. Vision/localization instability.
   - Align DM frames, decode quality, center error, scan updates, target pose, and actual pose around station arrival.
   - Determine whether loss or bias caused a corrective motion after arrival.
3. Forced-discharge command or state transition.
   - Reconstruct the exception, forced-discharge command, station target, and motion-state sequence.
   - Separate commanded lateral motion from localization correction.
4. Physical station or lift alignment.
   - Measure robot-to-lift geometry and final tolerance only after target pose and effective calibration are known.
5. Configuration application or communication.
   - Use embedded/CAN evidence only to verify config loading, ALLCAN-DM telemetry, or communication state; ALLCAN naming alone does not prove a CAN fault.
6. Media attribution.
   - Global video motion without a fixed reference can come from camera movement, stabilization, robot/platform motion, or a combination.

## First Checks

1. Record robot ID, station, event time, forced-discharge command, target pose, actual pose, and final alignment.
2. After mainboard/camera/storage/configuration replacement, compare project baseline, stored center offset, and effective runtime center offset.
3. Capture DM images/decode results and scan counters before and after arrival.
4. Reproduce the same station-1 exception/forced-discharge path while synchronizing commands, pose, scan updates, and a fixed-reference video.
5. Only then decide whether to change calibration, scheduler flow, or mechanical geometry.

## Diagnostic Rules

- Preserve and restore project-specific DM calibration through board, camera, storage, firmware, or configuration-image replacement.
- A stored value is not enough; verify the active runtime value and decode behavior.
- For post-arrival lateral correction or oscillation, inspect vision/calibration and target-versus-actual pose before moving lift hardware.
- Treat `10` pixels only as the source-reported M137 remedy; obtain the applicable project baseline before reuse.
- A video with global motion and no external reference cannot quantify robot displacement or prove oscillation.
- Closure requires the same forced-discharge path to finish with stable decode, stable final pose, and measured robot-to-lift alignment.

## Evidence Needed

- Previous calibrated, reset/default, stored, and effective center-offset values plus configuration key/path.
- DM image/decode logs and scan-failure counters around `2026-06-11 10:59`.
- Robot target/actual pose, lateral correction, and localization/motion logs.
- RCS/RMS/WRS exception and forced-discharge command timeline.
- Mainboard ID, replacement record, software image, and config-restore checklist.
- Robot-to-lift alignment measurement and allowed tolerance.
- Fixed-reference pre/post video and repeated post-fix forced-discharge result.

## Logs And Files To Inspect

- ALLCAN-DM configuration baseline, persisted config, effective runtime dump, and load/startup logs.
- DM original frames, decode output, center error, scan counters, and scan-failure records around `2026-06-11 10:59`.
- Robot command, target pose, actual pose, localization, and motion-state logs.
- RCS/RMS/WRS exception and forced-discharge command timeline.
- Mainboard replacement and configuration-restore records.
- Fixed-reference pre/post video and robot-to-lift alignment measurements.

## Likely Causes

- Source conclusion: mainboard replacement reset or lost the project-specific ALLCAN-DM center-offset calibration.
- Source conclusion: the resulting default setting reduced scan reliability and triggered post-arrival correction.
- Open alternatives: forced-discharge command flow, ineffective config loading, station geometry, or camera/viewpoint motion can produce overlapping symptoms and require synchronized evidence.

## Exclusion Checks

- Do not infer dirty floor-code contamination without DM imagery or scan evidence.
- Do not classify the case as generic CAN failure from stale metadata or the ALLCAN name.
- Do not mechanically realign the lift before verifying robot target/actual pose and effective DM calibration.
- Do not publish `10` pixels as a universal product setting.
- Do not claim the current MOV proves robot-only left movement, repeated oscillation, or its amplitude.
- Do not treat a source-reported successful setting change as full causal closure without before/after and repeated-run evidence.

## Search Terms

`m137-pt-0154`, `M137`, `站点1`, `触发异常`, `强排`, `往左再走一小段`, `提升模组和机器人位置没对齐`, `10点59分`, `ALLCAN-DM`, `中心偏移`, `默认值`, `主板更换`, `扫码失败`, `到位后震荡`, `10像素`, `effective config`, `calibration migration`.

## Confirmed Examples

- `m137-pt-0154`: the source reports station-1 forced-discharge misalignment after mainboard replacement, attributes it to default ALLCAN-DM center offset, and says changing the setting to `10` pixels resolved the issue. Full-span video review supports a station/conveyor motion event but does not independently prove the configuration cause, robot-only lateral motion, or repeated oscillation.

## Unresolved Examples

- `m137-pt-0154`: exact previous/default/effective values, DM decode evidence, target/actual pose, measured alignment, camera-motion attribution, semantic audio, and repeated post-fix acceptance remain unavailable.

## Unknowns

- Exact previous/default/effective configuration values and load path.
- Mainboard identity and restore procedure.
- DM scan evidence, commanded target, actual displacement, and alignment tolerance.
- Whether the visible global shift is camera motion, robot/platform motion, or both.
- Semantic audio content and repeated post-fix result.

## Specialist Routing

- Start with `robot-motion` and `vision-media` for calibration, DM decode, target/actual pose, and fixed-reference motion evidence.
- Add `scheduler-traffic` for exception and forced-discharge command sequencing.
- Add `embedded-software` and `can-bus` only to verify configuration application or communication state.
