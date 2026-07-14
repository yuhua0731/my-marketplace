# Robot ALLCAN-LED State Mismatch And Firmware Flash Failure

## Scope

Use this branch when a robot-body `ALLCAN-LED` remains in an initialization-like sequence or does not follow robot state, especially when a firmware update cannot complete through Wormhole. Do not use it for workstation WLED/HLED.

## Symptoms

- Robot-body `ALLCAN-LED` remains in an initialization-like sequence or repeatedly pulses one color instead of following robot state.
- The light does not track running, fault, standby or idle transitions.
- Wormhole reports transfer or setup progress but cannot complete target firmware programming.

## Fault Tree

1. State-to-color evidence
   - Align expected robot state, expected color, generated LED command or frame, and observed color on one timeline.
   - Video color alone proves only visible behavior; it does not prove the commanded state or mapping.
2. Firmware identity and compatibility
   - Compare robot ID, target board/controller, commit and tag against the approved project matrix.
   - Preserve raw table/export data when screenshot headers or generated descriptions disagree.
3. Flashing pipeline
   - Separate file transfer and RAM staging from target flash programming.
   - A successful write-file, fill-memory or configure-memory response does not override a later `flash-image` failure.
4. FlexSPI NOR command failure
   - Preserve package hash, board, target region/offsets, flash layout, bootloader/HAB state and every command status.
   - Test package/layout/configuration, bootloader compatibility, target flash access and hardware as separate branches.
5. State propagation
   - Inspect embedded command generation first.
   - Add CAN/status-frame analysis only when direct transport evidence exists or command generation is known good.
6. Fallback programmer closure
   - Record J-Link image, target, offsets, connect/program/verify status, reboot and version readback.
   - Retest repeated running/fault/standby/idle transitions before declaring the LED issue fixed.

## Key Rules

- Classify by the physical light and source evidence: robot `ALLCAN-LED` is not workstation WLED/HLED.
- Original pixels or raw exports outrank AI-generated image descriptions when exact values conflict.
- Treat outer `烧录完成` and inner `Write File complete` as staging evidence only. Final target program, verify, reboot and readback determine success.
- `20106 (0x4e8a) kStatus_FlexSPINOR_CommandFailure` localizes failure to the target flash command but does not by itself prove NOR hardware damage.
- A visible version outlier supports a mismatch branch only after its component column and approved baseline are unambiguous.
- `使用jlink处理` records an action, not successful repair.
- CAN is a conditional specialist branch, not an automatic root-cause label.

## Evidence Needed

- Robot ID, board/controller and approved firmware matrix.
- Package name, hash, offsets, bootloader/HAB state and flash layout.
- Raw Wormhole and J-Link connect/program/verify logs.
- Before/after version readback and reboot result.
- Timestamped robot state, expected color, generated LED command/frame and observed color.
- Robot/NXP/STM logs and CAN/status frames only where the state boundary requires them.
- Repeated post-update transition test across running, fault, standby and idle.

## Logs And Files To Inspect

- Approved project firmware matrix or raw robot-version export.
- Original-resolution version-table and flash-output images; do not rely on generated descriptions for exact columns or command values.
- Raw Wormhole and J-Link logs with package hash, target, offsets and all command statuses.
- Robot/NXP/STM logs plus timestamped robot-state and LED-command records.
- CAN/status capture only when the state-propagation boundary is under test.
- Before/after version readback and repeated state-transition retest record.

## Likely Causes

- Wrong image, controller target, version or project package.
- Package layout, offset or flash-configuration mismatch.
- Bootloader/HAB or programmer compatibility issue.
- Target FlexSPI NOR access failure; hardware remains only one branch until controlled retries isolate it.
- Correct firmware state generation with a downstream command/transport/execution failure, requiring direct state evidence.

## Exclusion Checks

- Do not route by stale workstation or CAN metadata when source media shows a robot-body indicator.
- Do not infer exact firmware columns from generated alt text when the original table geometry conflicts.
- Do not treat host transfer or memory-configuration success as target flashing success.
- Do not infer a flash-chip hardware failure from one FlexSPI command status.
- Do not infer a color-state mismatch from unsynchronized video.
- Do not declare J-Link repair or CAN root cause without direct verification evidence.

## Confirmed Examples

Case `m135-pt-0170` provides these bounded facts:

- A 91.034-second robot video shows initialization-like multicolor cycling for roughly 0-17 seconds followed by repeated orange-red on/off pulses, without synchronized robot-state evidence.
- A version table highlights `J51A76MN` with visible differing values, but original column geometry conflicts with the generated description and the approved baseline is absent.
- Wormhole output transfers `88876 (0x15b2c)` bytes, reports `0x88888888 Write File complete`, succeeds at fill/configure stages, then fails at `flash-image` with `20106 (0x4e8a) kStatus_FlexSPINOR_CommandFailure`.
- The source claims wrong firmware and says J-Link was used, but provides no J-Link log, before/after version readback or post-flash LED retest.

The reusable conclusion is a staged-versus-target flashing rule and a synchronized state-to-color verification workflow. The exact firmware mismatch, FlexSPI cause and repair remain unconfirmed.

## Unresolved Examples

- `m135-pt-0170`: exact NXP/STM column assignment, approved baseline, package and target details, cause of `0x4e8a`, J-Link result, version readback and post-flash LED transition behavior remain unresolved.

## Specialist Routing

- `embedded-software`: firmware matrix, package/target compatibility, bootloader, flash workflow and LED state generation.
- `vision-media`: original table/screenshot interpretation and synchronized light-state review.
- `can-bus`: only after collecting state/LED command frames or when embedded generation is known correct.
