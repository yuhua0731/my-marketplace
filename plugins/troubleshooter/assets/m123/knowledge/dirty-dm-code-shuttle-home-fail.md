# Dirty DM Code Causing Shuttle Home Fail

## Symptoms

- M123 / MiniSort Pro startup or homing fails.
- The same robot and event time show `SHUTTLE_HOME_FAIL` and/or `回原点时编码器异常`.
- A DM camera frame, code-strip inspection, or recovery after cleaning points to the optical localization path.

## Diagnostic Order

1. Correlate robot ID, occurrence time, overview position, and the DM camera frame.
2. At that position, inspect the exact DM strip plus camera lens/window, illumination, focus, framing, and decoder output.
3. Preserve a before image. Clean one identified surface at a time, capture the same view afterward, and repeat startup/homing enough to test recurrence.
4. If decode quality and homing do not recover, inspect illumination/focus/geometry before escalating to encoder, motor, drive, CAN, power-transient, and mechanical branches.

## Fault Tree

- **DM/code optical quality - first branch**
  - Dirt, smudge, abrasion, glare, or partial occlusion can destroy DM modules.
  - Lens/window contamination, exposure, illumination, and focus can mimic a dirty code.
- **Camera-to-code geometry**
  - Framing or center-offset problems can produce similar alarms, but require measured geometry or configuration evidence.
- **Encoder/drive/CAN**
  - Investigate when hardware faults persist after optical checks or when logs independently identify encoder/drive errors.
- **Power or mechanical state**
  - A single normal-looking voltage lowers sustained-undervoltage priority but cannot exclude a transient; obstruction and reference-position faults require motion evidence.

## Reusable Rules

- Alarm wording is not component proof. `回原点时编码器异常` can be an upstream presentation of failed visual localization.
- Do not replace encoder, motor, or drive parts before checking DM image quality when optical evidence is present.
- Intervention response is strong triage evidence, but cleaning alone does not identify the exact dirty code or prove durable closure.
- Keep contamination separate from `AllCANDM/dense_center_offset`: contamination is an optical-quality branch; offset is a geometry/configuration branch.
- Record decoder result/confidence, same-view before/after images, and repeated post-clean startup/homing outcomes.
- Treat one displayed voltage as a snapshot, not a power waveform.

## Evidence Needed

- Alarm robot ID and occurrence time, paired across all alarm tabs.
- Overview position and the exact DM camera frame at that position.
- Decoder result/confidence plus exposure, focus, and illumination state.
- Same-view images before and after cleaning.
- Repeated startup/homing results and later recurrence status.
- Hardware logs or voltage waveform only when optical checks do not explain the event.

## Logs And Files To Inspect

- Sort Control System alarm details and overview position.
- DM decoder/camera diagnostics around the alarm timestamp.
- Homing state-machine, encoder, drive, and CAN logs for the affected robot.
- Original-resolution code-strip and camera/lens/window images.
- Cleaning record and repeated post-clean startup/homing results.

## Likely Causes

- Dirty, smudged, abraded, glared, or partially occluded DM code.
- Dirty lens/window, bad illumination, exposure, focus, or framing.
- Camera-to-strip geometry/center offset when measured evidence supports it.
- Encoder, drive, CAN, power-transient, or mechanical faults only after the optical branch is tested.

## Evidence Boundary

For `m123-pt-0129`, M003R showed both alarms at `2026-05-09 15:17:13`; the companion UI displayed `55.02V`. The source reports dirty DM codes and recovery after cleaning. A camera still shows a visibly disturbed symbol area near `C0002400`, but that still cannot distinguish dirt from glare, exposure, blur, lens contamination, or another optical artifact. No raw logs, decoder telemetry, same-view post-clean image, or repeated-retest count are available, so contamination is an operational diagnosis at medium confidence rather than a fully instrumented root cause.

## Exclusion Checks

- Do not infer encoder hardware failure from the translated alarm alone.
- Do not assert that the most visibly disturbed code is the one that failed without decoder output.
- Do not use one voltage value to exclude transients.
- Do not convert a cleaning recovery into geometry proof or a fleet-wide rule.
- Do not call a recurring issue closed without repeated post-clean homing/startup tests.

## Confirmed Examples

- `m123-pt-0129`: M003R showed both alarms at the same timestamp; the source attributes the event to dirty DM codes and reports recovery after cleaning.

## Unresolved Examples

- `m123-pt-0129`: the exact failed code, optical mechanism, decoder state, and repeat-test durability remain unknown.

## Search Terms

- `SHUTTLE_HOME_FAIL`
- `回原点时编码器异常`
- `M123Pro开机失败`
- `DM码脏污`
- `清洁条码后恢复正常`
- `C0002360`
- `C0002400`
- `C0002440`
- `DM decode`
- `dense_center_offset`

## Specialist Routing

- `vision-media`: code modules, contamination, glare, focus, illumination, and before/after comparison.
- `robot-motion`: startup/homing sequence and robot position.
- `embedded-software`: alarm translation, decoder state, homing state machine, and event logs.
- `can-bus`: only when encoder/drive/CAN evidence remains after optical checks.
