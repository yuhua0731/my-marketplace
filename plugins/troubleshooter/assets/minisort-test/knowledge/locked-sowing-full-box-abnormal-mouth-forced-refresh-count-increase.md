# Locked-Sowing Full-Box Abnormal-Mouth Forced Refresh Increases Count

source_set: `minisort-test-pt-0051`
case_count: 1 locked-sowing full-grid abnormal-mouth count-refresh case
status: runtime routing rules for Mini Plus locked-sowing mode where a full-grid exception sends a parcel to the abnormal mouth, forced locked-sowing refresh changes station count from expected `0/60` to `1/60`, and the fix is to avoid refresh during feeder first-belt to lift transition

## Symptoms

- Mini Plus production mode has two stations in locked-sowing mode.
- Station 2's target grid becomes full.
- After the operator handles the full-grid error, the robot sends the parcel to the abnormal mouth.
- Expected station 2 locked count remains `0/60`.
- Actual station 2 locked count becomes `1/60`.
- Source analysis says forced locked-sowing refresh during abnormal-mouth delivery can make total delivery count increase.

## Fault Tree

1. Confirm the locked-sowing full-grid precondition.
   - Case `minisort-test-pt-0051` source says both stations are in locked-sowing mode.
   - Source says station 2's target grid is full.
2. Confirm the count symptom, not robot speed.
   - Expected station counts are `0/59` and `0/60`.
   - Video frames show station 1 `0/59` and station 2 `1/60`.
   - There is no local evidence that the robot moved slowly; this is not the `0052` motion-speed branch.
3. Inspect abnormal-mouth delivery and refresh timing.
   - Source says the parcel is delivered to the abnormal mouth after full-grid handling.
   - Source analysis says if a parcel has just passed the first feeder belt but has not reached the lift module, forced locked-sowing refresh causes data abnormality and increases total delivery count.
4. Preserve intermediate physical/software state.
   - Track feeder first-belt, lift-module, robot, abnormal-mouth, and station locked-count state separately.
   - Do not collapse them into a single deliverable count during recovery.
5. Apply the resolution rule.
   - Do not force-refresh locked-sowing quantity in this state.
   - After abnormal-mouth delivery completes, prompt the operator and recover by retrieving abnormal-mouth quantity and rescanning.

## Diagnostic Rules

- If a full-grid abnormal-mouth path changes locked count from expected `0/60` to `1/60`, inspect forced refresh timing before scanner, full-box sensor, or robot movement.
- Treat the first-belt-to-lift window as a count consistency hazard.
- Total delivery count must not increase because a parcel is being moved to the abnormal mouth.
- Add a UI/operator prompt only after separating it from the core counter invariant: the durable rule is no forced refresh until abnormal-mouth delivery is reconciled.
- Keep this branch separate from full-box trigger sensor configuration and exception-mouth slow-run movement.

## Evidence Needed

- Frontend/backend logs for full-grid popup, error handling click, abnormal-mouth delivery, locked-sowing refresh, and Toast.
- Cache/DB snapshots for station locked quantity, total delivery quantity, feeder first-belt state, lift-module state, robot state, abnormal-mouth quantity, and `siteUuid`.
- Source diff showing forced-refresh suppression and Toast behavior.
- Post-fix retest showing station 2 remains `0/60` until abnormal-mouth quantity is intentionally retrieved/rescanned.

## Logs And Files To Inspect

- Case body: `cases/accepted/minisort-test/0051-LDywwU8sqiuRehkl5VmczBm1nOg-2026-03-31-Mini-Plus-扫描同一SKU锁定播种模式下满箱去了异常口后其锁定数与其他异常处理逻辑不一致.md`.
- Local video: `assets/minisort-test-pt-0051/001-source-KAifbyNMUowNO1xbP4qcMCPWnBh.mp4`, 8.3317s H.264 MP4, 2872x1792, 30.3 MB.
- Extracted frames: `/tmp/minisort-test-pt-0051-frames/frame-00.5s.jpg`, `frame-07.5s.jpg`, and `contact-sheet.jpg`.
- Search terms: `minisort-test-pt-0051`, `满箱去了异常口`, `锁定数与其他异常处理逻辑不一致`, `0/59`, `0/60`, `1/60`, `第一段皮带`, `未上提升模组`, `强制刷新锁定播种`, `总投递次数会变多`, `Toast提示`.

## Likely Causes

- Forced locked-sowing refresh runs while a parcel is between feeder first belt and lift module.
- The refresh path treats that intermediate parcel as available or newly deliverable, increasing station count from `0/60` to `1/60`.
- Abnormal-mouth delivery quantity is not reconciled before locked-sowing count refresh.

## Exclusion Checks

- Do not route to `full_box_exception_unload_delayed_move_slow_run` unless the symptom is robot speed toward the abnormal mouth.
- Do not route to full-box trigger-number CAN gateway mapping unless the failure is missing/failed trigger-count configuration.
- Do not diagnose scanner hardware when the visible issue is locked-count semantics after abnormal-mouth handling.
- Do not accept UI Toast as the root cause; it is an operator guard after the counter-refresh rule is fixed.
- Exclude this branch only after proving no forced refresh occurred or no parcel was in the first-belt-to-lift intermediate state.

## Confirmed Examples

- `minisort-test-pt-0051`: station 2 full-grid handling sends a parcel to the abnormal mouth. Expected locked count stays `0/60`, but video evidence shows station 2 at `1/60`. Source analysis says forced refresh while a feeder parcel has passed the first belt but has not reached the lift module makes data abnormal and increases total delivery count. Resolution is to avoid forced refresh and prompt the operator after abnormal-mouth delivery.

## Unresolved Examples

- `minisort-test-pt-0051`: local video does not show the full transition from pre-error `0/60` through full-grid handling; raw logs, DB/cache snapshots, source diff, and post-fix retest are not local.

## Specialist Routing

- Start with `scheduler-traffic` for locked-sowing count semantics, full-grid exception handling, and abnormal-mouth recovery.
- Add `embedded-software` for forced-refresh code path, frontend/backend cache updates, and Toast behavior.
- Add `vision-media` for UI frame confirmation.
