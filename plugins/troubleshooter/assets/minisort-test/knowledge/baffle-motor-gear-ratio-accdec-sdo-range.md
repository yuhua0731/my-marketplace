# Baffle Motor Gear-Ratio Acc/Dec SDO Range Error

## Symptoms

- Mini drag-chain baffle robot intermittently fails to lower the baffle during parcel throw-off.
- A fixed-camera clip may show the robot translate away while its front baffle assemblies remain raised.
- CANopen configuration may report `CO_SDOClientDownload error: -10` on `0x6083` and `0x6084` with abort `0x06090031`.

## First Checks

1. Align the physical event clock with configuration logs.
   - Preserve the camera time and log timezone separately.
   - A later SDO abort proves an investigation/configuration problem, not failure-time motor behavior.
2. Decode the exact original abort value.
   - Decimal `101253169` equals `0x06090031`, value too high.
   - Do not trust OCR or generated image alt text that appends ANSI reset characters and produces `1012531699`; that number equals `0x3c5a01f3`.
3. Validate both motion-profile objects.
   - Under CiA 402, `0x6083` is profile acceleration and `0x6084` is profile deceleration.
   - Collect requested value, units, gear-ratio conversion, object limit, SDO response, and post-write readback for each object.
4. Validate the motor-specific template.
   - Do not reuse a `1:1` throw/parabolic-motor profile for a `1:18` baffle motor without motor-side unit conversion and range checking.
5. Fail closed on configuration errors.
   - Both writes must succeed and read back before motion is enabled.
   - If either write aborts, latch initialization/configuration failure; do not continue silently with stale/default profile values.
6. Reconstruct the physical command lifecycle.
   - Align baffle-down command, controlword/statusword, target, lower-limit input, timeout, current/torque, and observed motion.

## Fault Tree

- Highest priority: requested `0x6083/0x6084` values exceed the accepted range because ratio/unit/template conversion is wrong.
- Plausible but unproven: software continues after a failed write and uses stale/default motion-profile values.
- Open: baffle-down command, state-machine gating, target, or lower-limit feedback is missing or late.
- Lower priority: physical obstruction, linkage, sensor, or motor load after valid profile writes are proved.
- Lower priority: generic CAN transport failure; an object-specific SDO abort is node-level protocol exchange, not heartbeat loss or timeout.
- Unsupported from a version table alone: firmware-commit regression.

## Likely Causes

- Wrong motor-specific scaling: a `1:18` baffle motor receives profile values derived from a `1:1` throw-motor template.
- Configuration failure is not latched, allowing the actuator sequence to continue with stale/default profile values; this remains unproven without readback and state-machine logs.
- If valid writes are proved, investigate missing command/state gating, lower-limit feedback, linkage, obstruction, or abnormal load.

## Evidence Needed

- Raw SDO request/response bytes or full NXP/CAN log for `0x6083` and `0x6084`, including requested values and object limits.
- Motor-specific unit/scaling formula, `1:18` ratio conversion, and post-write readback before and after the fix.
- Synchronized baffle-down command, controlword/statusword, target, lower-limit input, timeout, current/torque, and video timeline.
- Fix diff/deployment record and controlled repeated throw test with exact count and recurrence result.

## Evidence Boundaries

- Video can prove missing physical motion, not the internal CANopen or firmware cause.
- A cropped SDO screenshot without request bytes, values, limits, and readback proves rejection but not the complete scaling mechanism.
- A version-table difference is context, not causal evidence.
- A reported 50+ no-recurrence test after a configuration change supports improvement but does not replace successful write/readback logs and a controlled repeated throw sequence.

## Exclusion Checks

- Do not replace the motor before profile writes, ratio conversion, and readback are checked.
- Do not classify as a confirmed mechanical jam without obstruction or current/torque evidence after valid profile writes.
- Do not classify an object-specific `0x06090031` abort as generic CAN loss.
- Do not blame a firmware commit solely because one robot's commit differs.
- Do not confuse baffle non-descent with conical-object belt-edge drift/jam; that branch requires object-geometry and capture-point evidence.
- Do not present later configuration logs as synchronized failure telemetry.

## Confirmed Examples

- `minisort-test-pt-0100`: source reports `D004` baffle non-descent around `09:52:43` at roughly 5% probability. The 16.28-second video shows robot translation without a visible downward baffle stroke. A later screenshot shows node `3` rejecting `0x6083/0x6084` with decimal `101253169` / `0x06090031`. Source diagnosis says a `1:18` baffle motor received acceleration/deceleration scaling from a `1:1` throw-motor template. Source reports 50+ parcels without recurrence after changing the configuration. Exact values, readback, synchronized command/state logs, and controlled retest records remain missing.

## Unresolved Examples

- `minisort-test-pt-0100`: exact requested/accepted values, successful readback, failure-time command/state trace, and logged long-run retest remain unavailable; the source diagnosis is consistent and likely, not independently reconstructed end to end.

## Logs And Files To Inspect

- `assets/minisort-test-pt-0100/003-source-P8Zeb0TDCo468fxqLuectzLinWf.mp4`: physical event window.
- `assets/minisort-test-pt-0100/002-image-fec036229550.png`: original-pixel SDO abort lines.
- `assets/minisort-test-pt-0100/001-image-95dd88cdbfb5.png`: robot/version context only.
- Current or recovered raw NXP/CAN logs: search for both object writes, their exact values, response, readback, baffle command, statusword, limit input, timeout, current, and torque.

## Search Terms

- `挡板不下降`, `档板不下降`, `抛货`, `D004`
- `CO_SDOClientDownload error`, `6083`, `6084`, `0x06090031`, `101253169`, `node_id 3`
- `减速比`, `1:18`, `1:1`, `抛物电机`, `加减速`, `细分`, `参数写入值超出限制`

## Specialist Routing

- Start with `can-bus` for abort decoding, object identity, SDO response, and readback.
- Add `embedded-software` for template selection, unit conversion, initialization failure handling, and command/state sequence.
- Add `vision-media` for physical baffle state and cross-clock alignment.
- Add `hardware` only for obstruction, linkage, limit-input, current, or torque branches after valid profile writes are proved.
