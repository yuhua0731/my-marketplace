# Ant 3.0 Lift Motor Direction And NXP Firmware Mapping

## Symptoms

- Ant 3.0 lift mechanism runs in the opposite direction after initialization.
- Motor reverse/polarity parameter may already be enabled.
- Different firmware or product versions can command opposite motor shaft directions for the same lift-up behavior.
- Updating or modifying NXP firmware resolves the direction mismatch.

## Fault Tree

1. Confirm the physical direction mismatch.
   - Compare commanded action, expected lift movement, actual lift movement, and motor shaft direction.
   - Do not diagnose only from clockwise/counterclockwise without mapping it to lift-up/lift-down.
2. Verify servo/motor parameters.
   - Check `polarity(0x607E)`, saved-to-servo state, Node ID, software version, homing method, and direction-related profile/homing parameters.
   - If polarity is not set as expected, correct parameter configuration first.
3. If polarity is already reversed, inspect NXP firmware direction mapping.
   - Compare previous/Bate and Ant 3.0.0 firmware direction conventions for the same initialization or lift command.
   - Inspect whether firmware applies servo polarity before/after its own sign inversion, homing direction, or axis mapping.
4. Avoid premature hardware rewiring.
   - Do not swap motor phases, connectors, or mechanical orientation until parameter and NXP mapping are verified.
   - Firmware fix evidence should be paired with motion retest.
5. Verify after update.
   - Run initialization and explicit lift-up/lift-down commands.
   - Record expected direction, actual direction, motor shaft direction, firmware version/commit, and parameter file.

## Evidence Needed

- Before/after NXP firmware version, branch, or commit.
- Servo parameter screenshots or exports showing `polarity`, Node ID, software version, homing method, and save state.
- Video or frame-by-frame observation proving before/after shaft and lift directions.
- NXP/CAN/motor logs around initialization and lift move command.
- Wiring or connector evidence only if firmware/parameter mapping does not explain the issue.

## Logs And Files To Inspect

- Search case notes for `举升机构电机运行方向相反`, `电机反转设置`, `NXP固件`, `Bate版本`, `3.0.0版本`, `顺时针旋转`, and `逆时针旋转`.
- Inspect servo config for `polarity(0x607E)`, `reversed`, `softwareVersion(0x100A)`, `Nodeid(0x2001:01)`, `homingMethod(0x6098)`, `Save To Servo`, and parameter file exports.
- Inspect NXP firmware direction constants, axis sign mapping, homing direction, lift-up/lift-down command implementation, and parameter application order.
- Use videos to confirm physical direction, but keep missing frame-by-frame review as a named evidence gap.

## Likely Causes

- NXP firmware direction convention or axis sign mapping differs from the servo parameter expectation.
- Firmware version migration changed the meaning of a lift-up command relative to Bate/previous version.
- Parameter `polarity=reversed` is present but the firmware path applies an additional sign inversion or uses an inconsistent axis mapping.

## Exclusion Checks

- Exclude lift origin sensor gap when there is no front/rear sensor-state mismatch or physical sensor clearance evidence.
- Exclude drive-wheel slip/rotation tuning; this branch is lift motor direction, not chassis movement.
- Exclude ALLCAN/power short unless there is spark, smoke, reset, board damage, or voltage-drop evidence.
- Exclude pure parameter misconfiguration when screenshots show the relevant reverse/polarity setting already enabled.
- Exclude wiring swap only after firmware direction mapping and saved servo parameter state are confirmed.

## Confirmed Examples

- `ant-3-test-pt-0123`: after Ant 3.0 configuration and initialization, the lift mechanism motor ran in the opposite direction.
  - Source says motor reverse setting had already been enabled and NXP firmware version was correct.
  - Two local servo config screenshots show `softwareVersion(0x100A) 26031501`, `Nodeid(0x2001:01) 3`, and `polarity(0x607E) reversed`.
  - Source analysis says Bate-version lift-up motor rotation was clockwise, while 3.0.0-version lift-up motor rotation was counterclockwise.
  - Source resolution says modifying/updating NXP firmware solved the issue.
  - Local videos are present and representative frames show the lift mechanism/motor environment, but frame-by-frame direction proof and after-fix retest video are not local.

## Unresolved Examples

- `ant-3-test-pt-0123` lacks firmware diff, raw NXP/CAN logs, frame-by-frame direction analysis, wiring/pinout proof, and after-fix retest logs.

## Specialist Routing

- `embedded-software`: NXP firmware direction convention, axis sign mapping, command implementation, and version/commit validation.
- `robot-motion`: mechanical lift direction, shaft-to-lift mapping, and lift-up/lift-down behavior.
- `can-bus`: servo parameter object values and saved-parameter verification.
- `vision-media`: before/after video or frame-level direction confirmation.
