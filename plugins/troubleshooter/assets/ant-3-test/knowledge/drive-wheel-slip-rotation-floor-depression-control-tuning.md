# Drive Wheel Slip During Rotation From Floor Depression And Control Tuning

## Symptoms

- Ant 3.0 rotation deviates during functional testing.
- 109 runway: rotation does not reach the target angle.
- 110 runway: rotation overshoots.
- Source evidence mentions walking/drive-wheel slip during rotation.
- `diff_drive` log screenshot may show negative `heading` error, meaning the robot is behind the target angle.

## Fault Tree

1. Separate rotation lag from rotation overshoot.
   - `ant-3-test-pt-0122` 109 runway is a rotation-not-in-place case.
   - `ant-3-test-pt-0122` 110 runway is a rotation-overshoot case.
2. For rotation lag, inspect mild slip and control compensation.
   - The case source says slight rotation slip can be mitigated by tuning rotation-control parameters.
   - The tradeoff is that actual rotation duration can become longer than the planned duration.
   - The local log screenshot shows `diff_drive` warnings and negative `heading` error, supporting a lag-behind-target branch.
3. For overshoot, inspect traction/contact first.
   - The case source says the 110 runway center floor is depressed and feels slippery.
   - It records severe drive-wheel slip during startup, then severe deceleration slip from inertia, causing overshoot.
   - The local floor image shows anti-slip tape and visible floor condition change near the marked test point.
4. Inspect drive-wheel contact geometry.
   - The recorded follow-up says to raise drive-wheel height to avoid drive-wheel suspension and prevent slip.
   - A partly unloaded drive wheel can slip even if motor command, localization, and CAN state are otherwise normal.
5. Treat firmware update as retest evidence, not root cause by itself.
   - The case records an NXP firmware update and retest videos.
   - Without firmware version, parameter diff, and before/after heading/cross-track metrics, do not promote firmware to confirmed root cause.

## Evidence Needed

- Raw motion/control logs around the rotation windows, including `heading`, `cross_track`, `along_track`, target yaw, actual yaw, speed, angular velocity, and controller state.
- Before/after 109 and 110 runway test metrics after NXP update, control tuning, anti-slip tape, and drive-wheel height adjustment.
- Floor flatness/depression measurement at the rotation point.
- Tire/drive-wheel condition, wheel height, load distribution, and contact-force measurement.
- Video or frame sequence showing wheel slip at startup, steady rotation, and deceleration.
- Final acceptance result: repeated rotation tests reach target without overshoot and without excessive actual rotation time.

## Logs And Files To Inspect

- Case body: `cases/accepted/ant-3-test/0122-YdiQwy7lfislK2kt8ZSceWKHnrf-2026-05-15-蚂蚁3.0主动轮打滑问题.md`.
- Log screenshot: `assets/ant-3-test-pt-0122/retry-image-001-X8Jsb1k0foOKTxxgyzYcGhQSnKc.png`.
- Floor image: `assets/ant-3-test-pt-0122/retry-image-002-NNezbmSZxoYigKx3GexcsMh5nlh.jpg`.
- Videos: `retry-source-NrEFbDOmHo4bIbxhyYWcK6SOnOf.mp4`, `retry-source-IOLFbbof0otNmPxjU9acNcvOnyc.mp4`, `retry-source-KGR9bsiKIo1eZExHpAxcfFfKn0c.mov`, `retry-source-ECEDbLyxOoxJA5xEjEucgFOfn2c.mp4`, `retry-source-OYFUbSRuVoTLrvxnRN8cgjgXnQg.mp4`.
- Search terms: `heading`, `diff_drive`, `cross_track`, `along_track`, `109跑道`, `110跑道`, `旋转不到位`, `旋转过头`, `主动轮打滑`, `地面凹陷`, `防滑贴`, `主动轮悬空`, `垫高主动轮`, `旋转调控参数`, `NXP固件`.

## Likely Causes

- Low floor traction or floor depression at the rotation point reduces available friction.
- Drive-wheel contact/load is insufficient, possibly close to wheel suspension on uneven floor.
- Rotation-control tuning is insufficient for mild slip, causing target-angle lag.
- Severe startup/deceleration slip plus inertia causes overshoot and cannot be solved by controller tuning alone.

## Exclusion Checks

- Do not route to QR/DM localization loss first when the case evidence points to wheel slip, floor depression, and drive-wheel contact.
- Do not route to CAN/ALLCAN power reset unless logs show reset, heartbeat loss, power drop, or communication fault aligned with the rotation window.
- Do not treat an NXP firmware update as confirmed root cause without before/after metrics.
- Do not tune controller parameters as the only fix when floor depression or drive-wheel suspension is visible or reported.
- Do not close without repeated 109/110 runway retest and numeric motion-error comparison.

## Confirmed Examples

- `ant-3-test-pt-0122`: Ant 3.0 `K17A28AN` slipped during rotation. For 109 runway, source records slight slip and rotation not reaching target; the log screenshot shows negative `heading` error. For 110 runway, source records depressed/slippery floor, severe startup slip, deceleration slip from inertia, and overshoot. Follow-up actions were NXP firmware update, anti-slip tape at the floor depression, and raising drive-wheel height to avoid drive-wheel suspension.

## Unresolved Examples

- `ant-3-test-pt-0122`: final resolution is not explicitly recorded. Local review lacks raw motion logs, complete frame-by-frame slip analysis, wheel-height/floor-flatness measurements, firmware version delta, controller parameter diff, and numeric after-fix retest metrics.

## Specialist Routing

- Start with `robot-motion` for rotation target tracking, heading/cross-track/along-track trends, and control tuning.
- Add `vision-media` for floor condition, anti-slip tape, wheel contact, and video/frame inspection.
- Add `embedded-software` for NXP firmware version, controller state, and robot-side logs.
- Add `can-bus` only if motion logs show aligned CAN heartbeat, power, or motor-controller communication anomalies.
