# M147 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## Single-Parcel Multi-Parcel Alarm: Geometry, Sensor Edges, And Belt-Speed Chain

Knowledge file: `docs/m147/knowledge/concave-parcel-multi-parcel.md`

### First Checks

1. Correlate one event.
   - Align station, timestamp, package ID, camera creation time, popup, raw controller/package logs, configuration revision, and recovery action.
2. Establish physical item count.
   - Review complete camera coverage for a true second item, overlap, unseen item, one physical item, and stale tracked-item state.
3. Trace the sensor and alarm chain.
   - Identify upstream, lift-entry, and multi-parcel channels; capture raw edges, polarity, mapping, debounce/window, blind zones, contamination/alignment/wiring, and the exact alarm predicate.
   - A lamp color is not a named IO edge.
4. Trace transport speed and length estimation.
   - Follow `command/duration -> coefficient -> effective config -> motor RPM -> reducer -> roller/effective radius -> belt speed -> parcel displacement -> measured length/sensor window -> alarm decision`.
   - Distinguish belt stop, parcel stop, slip, sensor termination, and state-machine termination.
5. Test parcel geometry as a variable.
   - Record calibrated dimensions, mass, support, concavity depth/profile, surface, skew, orientation, human contact, and approved envelope.
   - Repeat the same parcel in controlled orientations and compare normal/minimum known-good parcels.
6. Inspect package state and duplicate logic.
   - Check package identity, occupancy lifecycle, state transitions, timeouts, stale cache, and duplicate/multi-parcel decision inputs.
7. Prove or reject the cited M145 mechanism locally.
   - Verify M147 mechanical revision, roller/reducer identity, command, effective coefficient/readback, aligned physical speeds, residual slip/load, and measured parcel displacement.
8. Validate the correction.
   - Record exact change and deployed identity; repeat deformed, rotated, normal, and minimum parcels while checking sensor edges, length, speed, transfer, overshoot/slip, and recurrence.

### Evidence

- Raw feeder/lift/controller and package-tracking logs around `15:45:25`, package ID, alarm predicate, and complete pre/post state sequence.
- Named sensor map and raw edge timeline for upstream, lift-entry, and multi-parcel channels; polarity, debounce/window, mapping, and synchronized video.
- Calibrated parcel dimensions, mass, support, concavity profile, orientation, approved envelope, repeatability, rotated A/B, and known-good comparisons.
- M147 command/duration, coefficient names/values/units/formulas, config source/precedence/revision, apply/reload and effective readback.
- M147 motor RPM/current, reducer assignment, roller drawing/diameter/revision, repeated belt speed, slip/load/tension, parcel displacement, and measured length.
- Exact correction, deployed build/config/mechanical identity, repeated post-fix tests, side effects, affected scope, and recurrence result.

### Exclusions

- Do not call concavity the root cause from the title and visible profile.
- Do not infer one clean light-curtain pulse from an indicator color; require named raw IO.
- Do not confirm M145's roller/coefficient mechanism on M147 from the citation alone.
- Do not copy the M145 ratio or coefficient remedy without M147 hardware/configuration/speed evidence and acceptance limits.
- Do not replace sensors before separating physical occupancy, channel mapping, transport, and package-state branches.
- Do not route first to scheduler/site dispatch unless physical/sensor/transport evidence is valid and stale service-side duplicate state or post-recovery assignment remains.
- Do not declare a true two-parcel event when reviewed media shows one item; retain unseen/stale-item uncertainty instead.
- Do not treat parcel removal, UI recovery, a proposed change, or one successful run as verified closure.

### Examples

- `m147-pt-0147` confirms one visible deformed parcel and an exact station-2 `供包机多包` alarm at `2026-06-16 15:45:25`. It confirms the count/state contradiction and the need to separate item count, sensor edges, transport/length modeling, geometry, and package state.

- `m147-pt-0147` lacks raw IO/logs, calibrated parcel geometry, M147 command/configuration/mechanical/speed evidence, exact correction, and retest. Revision 83's M145 same-cause statement remains a cross-case hypothesis.

## M147 Lift-entry Belt Coordinate Boundary And Package Ownership Divergence

Knowledge file: `docs/m147/knowledge/lift-entry-belt-coordinate-boundary.md`

### First Checks

1. Correlate the event before assigning cause.
   - Align popup time, package ID, package-tracing failures, coordinate values, and loading-controller states.
2. Separate real parcel occupancy from false light-curtain input.
   - A physically present parcel can keep the curtain active while software tracking has already lost belt ownership.
   - A false input has no corroborating object and requires IO-edge, alignment, contamination, or wiring checks.
3. Inspect package ownership at the belt boundary.
   - Compare `package_tail` with `belt_start` and `belt_end` in the same timestamp window.
   - Record the signed delta. Here, `3.062833 - 3.062000 = 0.000833` coordinate units.
4. Reconcile effective coordinate configuration.
   - Compare segment head/tail, belt start/end, measurement/calibration points, package-length/offset inputs, lift handoff boundary, units, configuration revision, and runtime readback.
5. Inspect boundary semantics and handoff ordering.
   - Check inclusive/exclusive comparison, precision, rounding, tolerance, and ownership transfer across `LOADING_IDLE`, `LOADING_LIFT_MOVE`, and `LOADING_PACKAGE_INTO`.
6. Check parcel motion and geometry.
   - Verify incomplete discharge, slip, skew, measured length, tracking offset, physical retention, or a parcel held at the curtain.
7. Close with an identified correction and retest.
   - Repeat normal and near-end parcels through the same site and prove ownership persists until handoff completes.

### Evidence

- Raw feeder/lift logs around the event, including configuration loading and complete pre/post state transitions.
- Effective running coordinates, units, configuration revision, write/apply/reload result, and readback for segment, belt, measurement, and handoff boundaries.
- Source/build identity or instrumentation showing inclusive/exclusive comparison, precision, rounding, and tolerance.
- Upper-car light-curtain IO waveform or timestamped input-edge trace.
- Video or frame sequence showing parcel position, geometry, discharge, and curtain occupancy.
- Exact corrected value and a post-change normal/near-boundary retest.

### Exclusions

- Do not diagnose a pure light-curtain false trigger when the parcel is independently shown to occupy the curtain; without IO evidence, keep hardware truth bounded rather than calling it proven.
- Do not replace or realign the sensor before comparing package tail, belt end, segment boundary, and effective runtime configuration.
- Do not choose `3.063`, `3.062`, or a software tolerance as the repair without configuration semantics and a retest.
- Do not make no-scan mode causal from one incident.
- Do not route to concave/multiple-parcel handling without geometry or multi-object evidence.
- Do not route to scheduler/site-dispatch recovery unless the unresolved symptom occurs after recovery as robot assignment or no-repick behavior.
- Do not treat parcel removal and UI recovery as proof of root-cause elimination.

### Examples

- `m147-pt-0145`: the UI records the lift-moving upper-car light-curtain alarm at `2026-06-18 10:10:13`; source text says the curtain was stably occupied; the same event window repeatedly reports package 7 not found on belt and shows `package_tail: 3.062833` beyond `belt_end: 3.062000`. This confirms the reusable physical-occupancy/software-ownership divergence and prioritizes coordinate-boundary diagnosis.

- `m147-pt-0145`: exact coordinate units, effective configuration, comparison semantics, light-curtain IO, physical parcel sequence, corrected field/value, and post-fix retest are absent. Coordinate mismatch is strongly supported, but the exact root cause and fix are not confirmed.

## Lift Error Force-discharge Recovery No Repick

Knowledge file: `docs/m147/knowledge/lift-error-force-discharge-recovery-no-repick.md`

### First Checks

1. Split the episode.
   - Diagnose the initial light-curtain alarm separately from the later
     backward-recovery no-repick failure.
   - Keep obstruction, IO, coordinate/package tracking, and lift-state causes
     open for the first alarm.
2. Audit recovery direction parity.
   - Compare forward and backward handler selection, guards, callbacks,
     cleanup, and terminal conditions.
   - Forward recovery success cannot prove backward recovery coverage.
3. Freeze both stations under one recovery generation.
   - Record parcels, lift states, robot states, station/site missions,
     reservations, dispatch owners, operation ID, and recovery generation.
4. Require explicit convergence.
   - Explain each robot as ready, assigned, blocked, released, or failed.
   - Recovery must yield exactly one continued receiving assignment or an
     explicit reason-coded safe block, not silent stopped robots.
5. Verify deployed closure.
   - Confirm the exact `adc2f43` change and deployed build.
   - Test forward and backward force-discharge with one and then two occupied
     stations; reject orphan/duplicate parcel, mission, reservation, and
     dispatch state.

### Evidence

- RCS/scheduler and feeder/lift logs around `09:32:10` to `09:33:10`.
- Backward force-discharge operation, callback, acknowledgement, cleanup, and
  terminal-state trace.
- Parcel/task/station/lift/robot/reservation/dispatch snapshots before and
  after recovery.
- Light-curtain IO, package-tracking log, and physical parcel position for the
  first alarm.
- `adc2f43` repository, diff, build identity, deployment record, and
  forward/backward one-/two-station retest.

### Exclusions

- Do not call the whole incident a light-curtain hardware fault from alarm text.
- Do not claim stale parcel/site/shuttle ownership as the exact root without
  state traces.
- Do not blame robot hardware without command, acknowledgement, state, and
  physical-motion evidence.
- Do not claim `adc2f43` was deployed or fixed recurrence without build and
  retest evidence.
- Do not collapse this into coordinate-boundary or generic multi-site
  dispatch; the distinguishing evidence is omitted backward recovery handling.

### Examples

- `m147-pt-0143`: the source records the exact two-minute episode above and
  names the forward-only/backward-missing Mini Pro recovery handling fixed by
  `adc2f43`.

- `m147-pt-0143`: exact state residue, initial alarm cause, code diff, deployed
  build, and post-fix behavior are unavailable; do not convert the
  source-named branch omission into a more specific stale-owner or closure
  claim.

## Multi-Site Same-Floor Dispatch

Knowledge file: `docs/m147/knowledge/multi-site-same-floor-dispatch.md`

### First Checks

- Confirmed branch: subject-unaware reservation filtering removes the current valid site.
  - In `m147-pt-0148`, site 2 parcel `1781768354310-21` arrived at `2026-06-18T15:39:24.170000+0800`; site 1 parcel `1781768360147-20` arrived at `15:39:27.927000+0800`.
  - At `15:39:27.959`, `siteDataRaw` contained both sites. Current site 2's `dispatchShuttleInfo` contained `K24A14MN` on `HT2`, while `siteDataFiltered` retained only site 1.
  - The visible filter ends with `!site?.hasShuttleDispatching({ trackName: this?.originPoint?.trackName })` and exposes no subject-robot exclusion.
- Confirmed consequence: moving the reservation reverses the sole candidate.
  - After `K24A14MN` moved to site 1, site 1 contained its dispatch entry and only site 2 survived. The same relationship reversed after every arrival.
  - The raw log contains 2,218 strictly alternating cross-site moves from `15:39:28.006` through `16:17:52.198`, followed by urgent stop/destroy/reinitialization.
- Confirmed downstream impact: both parcels stalled.
  - Site 2 stalled at `15:40:24.171`; site 1 stalled at `15:40:27.927`.
- Excluded primary branch: arrival-date sorting.
  - Site 2 was earlier by 3.757 seconds. Sorting received a one-site list after filtering and could not compare the two parcels.
- Blocked closure branch: exact correction and deployment.
  - The source solution and follow-up sections are empty. No diff, build, deployment, post-change trace, or retest proves closure.

### Evidence

- One immutable pre-filter snapshot containing parcel UUID, millisecond `arriveDate`, readiness, destination, site, track, current robot, occupancy, dispatch entries, and reservation owners for every candidate.
- A candidate rejection ledger naming each predicate, observed value, expected value, subject robot, competing owner, and decision epoch.
- Robot lifecycle from `pre_arrive_load_point` through `dispatchingShuttleOnShuttleArrive`, `siteDataRaw`, `siteDataFiltered`, `sortedSitesData`, `setDispatchShuttleInfo`, target acknowledgement, physical arrival, and terminal state.
- Exact source/build identity for the filter and `hasShuttleDispatching`, plus the deployed correction and both arrival-order retests.

### Exclusions

- Exclude robot hardware as primary when targets succeed and the robot reaches both sites repeatedly.
- Exclude parcel detection when both parcels have valid `parcel arrive`, destination, track, readiness, and later stall records.
- Do not call arrival sorting the root cause when the earlier/current site was removed before sorting.
- Do not treat urgent stop, destroy, or reinitialization as a fix without a deployed identity and post-change trace.
- Do not use a short unsynchronized video to prove scheduler identity or command causality.
- Route first-managed-wall or wrong-standby evidence to `omnisort.m147.multi_wall_standby_selection`; it is a separate mechanism.

### Examples

- `m147-pt-0148`: both HT2 parcels were visible in `siteDataRaw`, but the current site disappeared from `siteDataFiltered` whenever it contained `K24A14MN` in its dispatch map. Reservation transfer then reversed the sole candidate, producing 2,218 alternating moves and two stalled parcels.
- `m147-pt-0148`: site 2 arrived first. The source sentence saying site 1 arrived earlier conflicts with direct timestamps and must not be repeated as fact.

- `m147-pt-0148`: exact incident code revision, correction, deployed build, reason for the 16:17 restart, recurrence result, and acceptance retest are not recorded.

## M147 Multi-Wall Standby Selection

Knowledge file: `docs/m147/knowledge/multi-wall-standby-selection.md`

### First Checks

1. Establish separate video/operator and scheduler-log event windows; correlate only with stable parcel, robot, site, and request IDs.
2. Inspect the effective area schema: managed-wall set, list order, side, site index, direction, origin track, config version, and reload time.
3. Determine whether standby is explicit, topology-derived, or silently selected from the first managed wall.
4. Validate that the selected standby/load target belongs to the intended site/side/track and is reachable from the robot's current point.
5. Reconstruct both sites' parcel ownership, shuttle occupancy, reservations, opposite-site leave decisions, and dispatch state at one timestamp.
6. Trace target generation, send, acknowledgement/rejection reason, retry, timeout, physical arrival, load, and terminal state.
7. Only after target validity is proved, branch to robot motion, feeder/lift IO, parcel transfer, or hardware.
8. Verify the deployed correction with wall-order permutation, simultaneous-site, restart/reload, replay, and repeated parcel tests.

### Evidence

- Parcel ID, robot ID, site UUID, target floor/track/offset, request ID, and synchronized timestamps.
- Effective managed-wall list, explicit/derived standby identity, area key, site index, direction, origin point, config source/version, reload time, and readback.
- Standby candidate set, topology/reachability result, selected point, and rejection reason for every other candidate.
- `parcel arrive`, `onLockMission`, `setDispatchShuttleInfo`, `goto load point`, target request/response, physical arrival, load, and terminal-state timeline.
- Per-site occupancy, reservations, locks, parcel ownership, opposite-shuttle state, and leave/cancel decisions.
- Planner path/conflict reason, robot pose, feeder/lift IO, and synchronized media only after the generated target is verified.
- Pre/post code or config identity, deployed build, wall-order permutation results, repeat count, and recurrence result.

### Exclusions

- `path blockage` is downstream evidence until target/site/standby validity is proved.
- Non-pickup alone does not establish robot hardware failure when scheduler target generation is already invalid or conflicting.
- A parcel visible on a feeder does not establish sensor failure without synchronized IO and package-state evidence.
- A `parcel arrive` record in another reproduction window cannot explain unsynchronized video.
- No-scan mode is context unless scan-mode comparison or mode-specific code proves causality.
- Do not merge this branch with same-floor candidate filtering: first-wall standby coupling and `hasShuttleDispatching` candidate exclusion are distinct mechanisms.
- A source-named commit is not deployment or closure proof without diff, build identity, and retest.

### Examples

- In `m147-pt-0146`, direct screenshots show standby lookup using `areaInfo.walls[0]`, ordered left/right wall lists beginning with A0/A3, K24A10MN associated with A3-2 during a site-1 request, cross-site leave handling, repeated target attempts, two stalled parcel flows, timeout, and reset.
- The source concludes that M147's same-side multi-wall layout violated the old first-managed-wall standby assumption and names `e17c711` as the correction. Exact diff, deployed build, and post-fix acceptance remain unverified.

- The 15:55 video and 16:46-16:50 log screenshots lack shared parcel/robot identity and remain separate reproductions.
- The exact corrected standby-selection algorithm, runtime configuration after deployment, wall-order invariance, and recurrence result are not available.

## Photoelectric Height-Limit Harness Label And DIO Misconnection

Knowledge file: `docs/m147/knowledge/photoelectric-height-limit-dio-label-miswire.md`

### First Checks

1. Engineering mapping
   - Confirm project, revision, device, input function, DI/DIO address, board type, bus, and node ID from the authoritative IO table or schematic.
2. Harness and label identity
   - Record harness part/revision, both endpoint labels, pinout, label template, BOM, ECN, and supplier/assembly batch.
   - A label is an identity claim, not proof of the cable's electrical endpoint.
3. Actual socket and continuity
   - Preserve the as-found state and readable board silkscreen.
   - Trace the cable continuously or use continuity testing under safe isolation.
4. Effective runtime mapping
   - Verify software/gateway mapping when runtime configuration can differ from the engineering table.
5. Functional behavior
   - Trigger the sensor and record expected and adjacent input states before and after correction.
6. Cross-project and production containment
   - Verify each project separately, then identify affected serials, WIP/inventory, label source, supplier/assembly lots, and rework/QA scope.

### Evidence

- Project/revision-specific IO table, schematic, harness drawing/BOM, pinout, ECN, and authoritative label template.
- Clear as-found and corrected photos with cable continuity and board silkscreen visible.
- Continuity or endpoint trace identifying the sensor lead.
- Before/after live input states while triggering the sensor.
- Effective runtime IO mapping if software/gateway configuration can override the table.
- Project-specific evidence for every named project or model.
- Affected serial/batch, WIP/inventory scope, supplier/assembly records, rework instruction, and QA result.

### Exclusions

- Do not infer actual socket insertion from loose-label photos without readable silkscreen or continuity.
- Do not infer a cable's function from its label alone.
- Do not replace the sensor before mapping function, harness, socket, and live input.
- Do not change firmware or CAN wiring to compensate for an unverified physical identity mismatch.
- Do not infer runtime effect or adjacent-channel function without input-state evidence.
- Do not extend a finding to another project from a shared title or part number alone.
- Do not claim correction or safety closure without functional retest and containment.

### Examples

Case `m147-pt-0177` provides these bounded facts:

- The M147 IO table maps `限高光电传感器` to DI02 on feeder-segment ALL CAN-4, `9352 BUS-1`, 1 MHz, CAN ID 12.
- Two field photos show `DIO2` and `DIO3` labels under visible part number `M001-K51-224B`, but do not independently identify which lead is the sensor or which socket it occupies.
- The source states the height-limit signal lead should be on DIO2 but was labeled and connected as DIO3.
- The title also names M149, but no M149 table, field photo, batch, or confirmation exists.

The reusable conclusion is to trace engineering identity through the harness and actual socket before runtime diagnosis. Actual insertion, runtime effect, correction, M149 scope, and production containment remain unverified.

- `m147-pt-0177`: clear socket/cable trace, drawings and label source, DI02/DI03 trigger state, corrected state, M149 evidence, affected serial/batch, and QA containment are absent.
