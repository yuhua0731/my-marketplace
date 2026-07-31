---
name: mantis-handling
description: Use when Mantis or similar handling-equipment diagnosis involves fork, arm, finger, PT/PD position, tote placement, quick stop, emergency stop, accessNodeOffset, actuator/IO faults, high torque, or physical interference.
---

# Mantis Handling Specialist

## Focus

- fork/arm/finger command sequence
- PT/PD/load/deposit geometry
- tote physical placement
- quick stop pull motor
- accessNodeOffset mismatches
- high torque and mechanical interference
- finger motor mismatch or stall

## Checks

- Compare physical tote state with database/task state.
- For OmniSort feeder/lift handoffs routed here as similar handling equipment,
  preserve parcel ownership, expected floor, paired robot action, and pending
  forced-discharge state. Handheld video without a fixed reference does not
  prove a floor transition or exact lift position.
- Inspect command lifecycle and expected versus actual state.
- For 1 mm mismatches, inspect accessNodeOffset before hardware.
- For quick stop, request CAN/NXP evidence and check IO pulse timing.
- For torque above normal range, inspect tote/PT/PD/finger interference.
- For loaded vertical-climb overtorque/following error with capacitor sag,
  preserve load, height, direction, rail/pickup contact and mechanical drag,
  then coordinate staged cabinet-to-module power measurements. Descent success
  does not clear upward-load energy margin, and capacitor sag alone does not
  prove missing rail power.
- For periodic climb clunks, map each impact by rack height, travel direction,
  and gear revolution before replacing broad assemblies. Inspect gear/rack
  profile, backlash, rack straightness, bearing-seat fit, guide-wheel play,
  shaft/keyway cracks, and left/right alignment. A quiet short retest is not
  closure when the original symptom required hours of endurance to emerge.
- When a rack section replacement restores sound only in that height range,
  treat it as strong localization of the engagement path, not full-height
  closure. Preserve motor-swap, cold-start, and multi-part-repair exclusions at
  their exact scope.
- For climb/spider descent after emergency stop or power-off, separate dynamic
  stop sequencing from static brake holding. Map motor number to physical side,
  test both sides with the same load/height/direction, and record calibrated
  force and displacement before deriving a load threshold.
- Calculate required output holding torque from actual load and geometry, then
  compare it with brake torque through reducer ratio, reverse efficiency,
  side sharing, tolerance, and safety factor. Motor watts and rated running
  torque are not brake holding torque; a higher-wattage motor that still slips
  keeps brake, reducer, coil supply, installation, and load-sharing branches open.
- For fork-arm CAN resistance or continuity that changes with motion, exercise
  the full fork travel while measuring, then isolate the moving belt/drag-chain
  harness from both boards. Map the exact position that triggers the change
  and inspect bend radius, strain points, connector retention, and crimps
  before replacing an ALLCAN board.
- If RMS logs are missing, mark branch blocked instead of guessing.

## Output

- action/state sequence
- mechanical versus software branch status
- recovery recommendation
- missing logs/media
