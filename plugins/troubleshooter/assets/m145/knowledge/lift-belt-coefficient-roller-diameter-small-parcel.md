# Lift-Belt Physical-Speed Scaling And Minimum-Parcel Short Transfer

## Symptoms

- OmniSort / M145 minimum parcel advances on the lift/feeder path but stops short of the robot or transfer endpoint.
- Lift-module feeding appears to end early, or parcel-length measurement is biased.
- Lift and feeder are reported to receive the same speed command or coefficient, but measured physical belt speeds differ.

## Evidence Boundary From m145-pt-0166

- Direct video observation: one small white parcel advances, is stationary by approximately 4.9 seconds, and remains stationary through the 9.833-second final frame without completing the shown transfer.
- Direct tachometer pixels: lift `35.525 m/min` (`0.592083 m/s`) and feeder `48.795 m/min` (`0.81325 m/s`). Their ratio is `0.7280`; the lift reading is approximately `27.2%` lower.
- Source claims, not direct configuration proof: equal speed command, equal configured coefficient, component reducer ratios about `0.7` and `0.71`, lift roller change from `φ38` to `φ30`, and recovery by increasing the lift coefficient across production libraries.
- The `14:20`/`20:28` chat screenshot does not label which ratio belongs to which component. The `φ38`/`φ30` screenshot is a participant statement, not a mechanical drawing or measurement.
- No raw command, effective config, aligned tachometer setup, motor RPM, mechanical revision, or post-fix acceptance is available. Exact root cause and repair remain unconfirmed.

## Fault Tree

1. Reconcile the event before comparing evidence.
   - Preserve site/library, parcel dimensions/mass/surface, task, controller version, command, direction, load, test mode, and synchronized clock.
   - Confirm the video, tachometer readings, config, and command belong to comparable runs.
2. Distinguish parcel stop from belt or drive stop.
   - Add a visible belt marker or encoder overlay and align command, drive state/current/RPM, sensors, and parcel video.
   - Separate fixed duration/distance end, state-machine cancellation, drive stop/fault, belt moving under a slipping/stuck parcel, sensor stop, and transfer-geometry blockage.
3. Trace the complete physical-speed chain.
   - `command/duration -> coefficient -> effective config -> motor RPM -> reducer ratio -> roller/effective radius -> belt surface speed -> parcel displacement -> sensor/transfer endpoint`.
   - Equal command or equal coefficient does not imply equal surface speed after mechanical geometry changes.
4. Measure both belts under aligned conditions.
   - Use the same command, duration, direction, load, operating state, tachometer model/contact point, and repeated sample method.
   - Normalize units and retain uncertainty. In this case the direct display pair differs by approximately 27.2%, not exactly 25%.
5. Check coefficient and effective configuration.
   - Record raw before/after values, units, formulas, file/library path, precedence, mechanical-revision mapping, runtime readback, and reload/restart behavior.
   - A correct edit in the wrong production library or an uneffective cached value is not a fix.
6. Check reducer, roller, and transmission mechanics.
   - Verify reducer component assignment and ratio direction from nameplate/drawing or measured input/output RPM.
   - Verify roller drawing/revision/effective diameter, belt thickness/tension/slip, load, bearing drag, and parcel-to-belt slip.
   - A claimed `30/38 = 0.7895` diameter ratio is directionally consistent but does not by itself close the observed `0.7280` ratio.
7. Validate the cause and rollout.
   - Re-run repeated minimum, nominal, and worst-supported parcels.
   - Verify transfer endpoint, belt speed, parcel length, sensor sequence, no overshoot/slip, and unaffected libraries/routes.
   - Record the exact affected mechanical revisions and production-library rollout, including rollback criteria.

## Diagnostic Rules

- Read instrument pixels directly; generated image descriptions can misread decimal placement.
- Compare physical speeds only under synchronized command/load/setup and repeated samples.
- Treat hardware geometry and coefficient as a chain, not interchangeable labels.
- A roller-diameter change is a high-priority branch, not confirmed cause, until effective config, command/RPM, mechanical evidence, and cause-directed post-fix tests agree.
- A stationary parcel does not prove a stationary belt; observe belt motion independently.
- Similar approximate reducer ratios do not eliminate reducer assignment, direction, tolerances, or RPM branches.
- Source-reported recovery is operational guidance, not durable closure without before/after effective configuration and repeated acceptance.

## Evidence Needed

- Raw command value, duration/distance, stop trigger, motor/drive state, RPM/current, sensor state, parcel-length computation, and aligned timestamps.
- Before/after coefficient names, values, units/formulas, source path/library, precedence, runtime readback, and reload/restart record.
- Tachometer model/calibration/contact setup, repeated readings, uncertainty, and synchronized lift/feeder measurement conditions.
- Reducer nameplate/drawing and ratio direction; roller drawing/BOM/revision/physical measurement; belt thickness, tension, slip, load, and bearing-drag checks.
- Post-change repeated minimum/nominal/worst parcel transfer, parcel-length, sensor, overshoot/slip, regression, and production-library rollout results.

## Logs And Files To Inspect

- Controller/scheduler feeding timeline, effective parameter dump, drive telemetry, sensor edges, length calculation, and library-loading logs.
- `M145`, `最小包裹`, `供包提前结束`, `包裹停在转接位`, `提升模组皮带`, `供包机皮带`, `35.525`, `48.795`, `0.728`, `27.2%`, `皮带系数`, `effective config`, `减速比`, `14:20`, `20:28`, `φ38`, `φ30`, `滚筒有效直径`, `belt slip`, `stop trigger`, `测长偏差`, `生产库体`.

## Likely Causes

- Mechanical revision changed but coefficient or effective library mapping remained stale.
- Command scaling, coefficient units/formula, reducer mapping, or effective configuration differs from engineering expectation.
- Belt/parcel slip, load, tension, drag, or tachometer setup adds residual difference beyond nominal geometry.
- Fixed duration/distance or sensor/state logic ends feeding before the slower physical path reaches the endpoint.
- Transfer geometry blocks the parcel while the belt continues moving.

## Exclusion Checks

- Do not use generated alt text `355.25`; the lift tachometer pixels read `35.525 m/min`.
- Do not call equal command or equal coefficient observed facts without raw command/config evidence.
- Do not map `14:20`/`20:28` to components from the screenshot alone.
- Do not confirm `φ38 -> φ30` or coefficient mismatch as root cause from chat and arithmetic alone.
- Do not infer belt/drive stop from a stationary parcel without a belt marker, RPM, current, or state evidence.
- Do not exclude scheduler/state-machine, sensor, slip, or geometry before synchronized evidence separates them.
- Do not call the coefficient change or fleet rollout complete without effective config and repeated post-fix acceptance.

## Confirmed Examples

- `m145-pt-0166` confirms a stopped-short parcel run and a `35.525` versus `48.795 m/min` displayed-speed pair. It supports the physical-speed-chain diagnostic rule but does not confirm the source-proposed roller/coefficient root cause or repair.

## Unresolved Examples

- `m145-pt-0166` lacks raw command/config, aligned repeated tachometer conditions, motor RPM, mechanical revision proof, stop/sensor timeline, post-change transfer/length results, and production-library rollout evidence.

## Specialist Routing

- `vision-media`: parcel-versus-belt motion, tachometer pixels/setup, synchronized event window, and post-fix visual acceptance.
- `embedded-software`: command/scaling/coefficient/effective config, drive state/RPM, sensors, and parameter loading.
- `scheduler-traffic`: duration/distance, feeding state, transfer endpoint, and task sequence after physical motion is synchronized.
