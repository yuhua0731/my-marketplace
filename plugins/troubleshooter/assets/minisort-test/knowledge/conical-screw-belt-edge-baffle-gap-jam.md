# Head-Heavy Item Belt-Edge Containment Failure

## Symptoms

- A long, head-heavy, screw/bolt-like, tapered, or otherwise orientation-
  unstable item rotates or changes pose on a feeder or robot belt.
- The item exits the intended belt envelope, enters a side trough/guide gap,
  drops between interfaces, or is reported caught near a baffle mechanism.
- Throw-off or delivery fails even though there is no direct evidence of a
  motor, CAN, or command fault.
- In `minisort-test-pt-0103`, source terminology is `头重脚轻（锥形物品）`.
  Treat that as the source's handling class, not proof that every conical item
  behaves identically.

## Immediate Containment

1. Stop repeated direct handling if the item is outside the approved item
   envelope or can reach a pinch, drive, motor, or open drop boundary.
2. Use the approved tray/carrier when direct handling has not been validated.
3. Preserve the item, initial orientation, final position, belt/guide state,
   and fixed-camera video before retrieval or mechanism reset.
4. Do not repeatedly energize a mechanism with an item trapped at a belt or
   baffle boundary; isolate and recover it using the equipment safety process.

## Fault Tree

### 1. Item admissibility

- Record item length, width/head diameter, shaft/body diameter, mass, center of
  mass, surface, rolling tendency, aspect ratio, and initial orientation.
- Compare those values with the approved feeder and robot item envelope.
- If no envelope exists, treat direct handling as unqualified rather than
  assuming ordinary rectangular-parcel behavior.

### 2. Media-bounded motion reconstruction

- Mark first visibility, pose change, edge approach, loss of view, final
  position, and retrieval.
- Separate direct observations from operator/source descriptions of an unseen
  interval. An earlier pose change plus a later jam position does not prove the
  connecting path when the camera misses it.
- Use a fixed calibrated view when lateral drift, guide contact, or actuator
  timing is the discriminating evidence.

### 3. End-to-end containment

- Map feeder belt, transfer interface, robot belt, throw boundary, retaining
  strips, side troughs, guards, actuator/drive envelope, and drop path.
- Measure each opening against every item feature and possible orientation.
  Include belt tracking, guide/strip deflection, assembly tolerance, vibration,
  and the dynamic transfer overlap.
- A retaining strip on one machine is not continuous containment if an
  unguarded discontinuity remains at the interface.

### 4. Physical escape versus actuator/control fault

- Prioritize the physical branch when media shows orientation instability and
  an edge-gap final state.
- Open motor/CAN/software branches only for baffle non-motion, wrong command
  timing/state, mapped CAN/SDO errors, abnormal current/torque, or motion
  profiles correlated to the escape.
- Final proximity to a source-named motor does not identify that component or
  prove it failed.

### 5. Containment design maturity

- Current operational containment may be a tray/carrier.
- A direct-handling redesign requires compatible retaining strips/guides on
  every relevant machine and a safe transfer overlap.
- Review new strips/guards for pinch, snag, collision, sensor occlusion,
  service access, cleaning, jam recovery, fastener retention, and dynamic
  clearance.

### 6. Validation

- Use the original risk item class and worst orientations, including
  head-leading/head-trailing and edge-biased placement.
- Cover normal and worst permitted belt speed, acceleration/deceleration,
  transfer direction, throw destination, load, and repeated cycles.
- Acceptance requires no uncontrolled rotation, escape, gap entry, drop, jam,
  unsafe contact, or abnormal actuator state. Record cycle/sample count and
  failures.

## Diagnostic Rules

- Check the approved item envelope before calling an atypical-item handling
  failure a robot defect.
- Bound media conclusions to actual camera coverage; preserve unseen motion as
  unknown or source claim.
- Treat guidance as one containment chain across feeder, transfer, robot, and
  throw boundary.
- Use the approved tray/carrier while direct handling remains outside the
  demonstrated envelope.
- Derive strip/guard clearances from measured item and dynamic geometry, not
  unscaled photos.
- Require motor command/motion/current/error evidence before diagnosing an
  electrical or CAN baffle fault.
- Validate any physical change with the same risk item class, worst
  orientations, repeated cycles, and explicit escape/jam criteria.
- A conditional source proposal without installation and retest is not a fix.

## Evidence Needed

- Item dimensions, mass, center of mass, surface/friction, and supported-item
  specification.
- Belt width, speed and acceleration; side-gap, guide, retaining-strip, guard,
  actuator, and transfer-interface dimensions and tolerances.
- Fixed-camera video covering the complete pose-change-to-final-contact path.
- Belt/baffle commands and states, motor current/torque, and mapped errors when
  an actuator branch remains plausible.
- Feeder/robot guide design, installation photos, inspection measurements, and
  same-item before/after test matrix.

## Logs And Files To Inspect

- Original fixed-camera video with frame timestamps covering item pose,
  transfer, boundary exit, final contact, and retrieval.
- Original-resolution overview and final-position images; preserve scale,
  camera angle, item orientation, and component labels.
- Approved item-envelope specification and the tested item's dimensions,
  mass, center of mass, surface, and orientation distribution.
- Feeder/robot belt, transfer, retaining-strip, guard, drive and actuator
  drawings plus as-built measurements and revisions.
- Belt/baffle command and state timeline, motor current/torque, CAN/SDO errors,
  and motion profile only when an actuator/control branch remains open.
- Tray, reconstructed-feeder, and dual-strip test records with item class,
  orientation, speed, destination, cycles, failures, and acceptance criteria.

## Likely Causes

- High-priority supported branch: the item is outside the demonstrated direct-
  handling envelope of the current feeder/robot configuration.
- High-priority supported branch: the side trough/gap can capture the long
  head/shaft geometry after pose instability at the belt boundary.
- Probable but unmeasured branch: asymmetric mass/contact and belt motion cause
  rotation or orientation change that makes an item feature enter the opening.
- Open design branch: containment is discontinuous across feeder, transfer,
  robot, or throw boundary; the source's requirement for strips on both
  machines points here but does not prove the exact gap.
- Lower-priority branch unless new evidence appears: baffle motor, CAN, or
  command failure. Final proximity alone is insufficient.

## Exclusion Checks

- Do not generalize one screw/bolt sample to all parcels or all conical items.
- Do not claim an unseen edge-entry path was observed.
- Do not identify an adjacent component as a motor from position alone.
- Do not start with baffle CAN/SDO tuning unless non-motion or controller
  evidence supports it.
- Do not route an OmniSort Mini feeder/robot containment issue to
  `mantis-handling` merely because it is physical handling.
- Do not accept one-sided guidance as full transfer-chain containment.
- Do not claim a tray or dual-strip design fixed the issue without same-item
  retest evidence.

## Confirmed Examples

- `minisort-test-pt-0103`: current source revision `169` reports a
  head-heavy/source-defined conical screw item rotating, slipping to the belt
  edge, and causing throw failure. The original video directly shows pose
  change around `0.50-1.15 s` and a later stationary side-gap position around
  `12.6-16.2 s`; two original images show the bolt/screw geometry and final
  head/shaft relationship at the edge boundary.

## Unresolved Examples

- `minisort-test-pt-0103`: the camera does not show exact gap entry or
  identifiable motor contact. Geometry, motion/command logs, feeder redesign,
  dual-strip installation, tray retest, and post-change direct-delivery test
  remain absent.

## Search Terms

- `锥形物品`
- `头重脚轻`
- `螺丝钉`
- `原地旋转`
- `皮带边缘`
- `皮带与挡板之间`
- `挡板电机`
- `托盘`
- `供包机和机器人都使用挡条`
- `item envelope`
- `end-to-end containment`
- `belt edge gap`
- `retaining strip`
- `tray`

## Specialist Routing

- Start with `mechanical-structure` for item envelope, transfer-chain
  geometry, retaining strips, guards, gaps, and validation.
- Add `vision-media` for frame-bounded pose/contact evidence.
- Add `robot-motion` only when measured belt/robot acceleration or trajectory
  contributes to escape.
- Add `embedded-software` only when command/state/timing evidence is abnormal.
