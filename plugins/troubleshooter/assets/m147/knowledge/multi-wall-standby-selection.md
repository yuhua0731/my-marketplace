# M147 Multi-Wall Standby Selection

## Symptoms

- In M147/Mini Pro, a parcel reaches a feeder/lift site but the selected robot does not arrive to receive it.
- A robot is reported at a standby point belonging to the other side/site, then cross-site leave logic, path blockage, repeated target sends, stall, or timeout follows.
- The layout assigns multiple managed walls to one side and standby selection changes when wall-list order changes.
- Typical signals include `standby point`, `sampleWallId`, `setAreaInfo`, `onLockMission`, `tryToLetOtherSiteShuttleLeave`, `setDispatchShuttleInfo`, `setTargetRes: false`, and `system_stalled`.

## Fault Tree

1. Establish separate video/operator and scheduler-log event windows; correlate only with stable parcel, robot, site, and request IDs.
2. Inspect the effective area schema: managed-wall set, list order, side, site index, direction, origin track, config version, and reload time.
3. Determine whether standby is explicit, topology-derived, or silently selected from the first managed wall.
4. Validate that the selected standby/load target belongs to the intended site/side/track and is reachable from the robot's current point.
5. Reconstruct both sites' parcel ownership, shuttle occupancy, reservations, opposite-site leave decisions, and dispatch state at one timestamp.
6. Trace target generation, send, acknowledgement/rejection reason, retry, timeout, physical arrival, load, and terminal state.
7. Only after target validity is proved, branch to robot motion, feeder/lift IO, parcel transfer, or hardware.
8. Verify the deployed correction with wall-order permutation, simultaneous-site, restart/reload, replay, and repeated parcel tests.

## Diagnostic Rules

- Treat managed walls as an eligibility set. Do not give list position hidden standby semantics unless the schema explicitly defines and validates that invariant.
- Prefer an explicit `standbyWallId` or `standbyPointId`. Otherwise derive a unique candidate from site, side, origin track, direction, topology, reachability, and reservation state.
- During robot-area initialization, log the effective config version, complete wall set, candidate standby points, selected point, and rejection reason for each discarded candidate.
- Before diagnosing generic path blockage, prove that the requested standby/load target belongs to the intended site and came from the correct effective configuration.
- Keep current physical position, configured standby, dispatch target, and scheduler label separate. `arrived standby point` does not prove that the point is valid for the requested site.
- Preserve per-site parcel ownership and occupancy when two sites share a floor/track; opposite-site leave logic must converge without mutual waiting.
- A rejected target requires a reason-coded bounded retry. Do not continuously resend an unchanged invalid target at millisecond cadence.
- Treat no-scan mode as causal only after mode A/B evidence or a mode-specific branch trace.

## Evidence Needed

- Parcel ID, robot ID, site UUID, target floor/track/offset, request ID, and synchronized timestamps.
- Effective managed-wall list, explicit/derived standby identity, area key, site index, direction, origin point, config source/version, reload time, and readback.
- Standby candidate set, topology/reachability result, selected point, and rejection reason for every other candidate.
- `parcel arrive`, `onLockMission`, `setDispatchShuttleInfo`, `goto load point`, target request/response, physical arrival, load, and terminal-state timeline.
- Per-site occupancy, reservations, locks, parcel ownership, opposite-shuttle state, and leave/cancel decisions.
- Planner path/conflict reason, robot pose, feeder/lift IO, and synchronized media only after the generated target is verified.
- Pre/post code or config identity, deployed build, wall-order permutation results, repeat count, and recurrence result.

## Logs And Files To Inspect

- Backend robot-area initialization around `setAreaInfo` and standby lookup.
- Effective area configuration and runtime readback, not only an offline/default file.
- Scheduler and site logs for `onLockMission`, `tryToLetOtherSiteShuttleLeave`, `setDispatchShuttleInfo`, `dispatchShuttleToSiteOrStandby`, and `goto load point`.
- Dispatch transport logs for target acknowledgement, rejection reason, retry count, and timeout.
- Planner/reservation snapshots for the requested track/offset and conflicting occupancy.
- Robot motion/pose and feeder/lift IO synchronized to the same parcel/request IDs.
- Search terms: `areaInfo.walls[0]`, `standbyPoint`, `sampleWallId`, `setAreaInfo success`, `arrived standby point`, `setTargetRes: false`, `system_stalled`, `receive setTarget result timeout`.

## Likely Causes

- Managed-wall list order is incorrectly used to choose the standby wall.
- Standby lookup filters by the robot's origin track plus the wrong wall and therefore returns a point owned by another site/side.
- Cross-site arbitration consumes the invalid standby/occupancy state and enters mutual leave/wait or conflicting target generation.
- An unchanged rejected target is retried without a stable reason code or bound, delaying a useful failure response and increasing load.
- Effective configuration differs from the intended/default wall ordering after reload or robot re-registration.

## Exclusion Checks

- `path blockage` is downstream evidence until target/site/standby validity is proved.
- Non-pickup alone does not establish robot hardware failure when scheduler target generation is already invalid or conflicting.
- A parcel visible on a feeder does not establish sensor failure without synchronized IO and package-state evidence.
- A `parcel arrive` record in another reproduction window cannot explain unsynchronized video.
- No-scan mode is context unless scan-mode comparison or mode-specific code proves causality.
- Do not merge this branch with same-floor candidate filtering: first-wall standby coupling and `hasShuttleDispatching` candidate exclusion are distinct mechanisms.
- A source-named commit is not deployment or closure proof without diff, build identity, and retest.

## Confirmed Examples

- In `m147-pt-0146`, direct screenshots show standby lookup using `areaInfo.walls[0]`, ordered left/right wall lists beginning with A0/A3, K24A10MN associated with A3-2 during a site-1 request, cross-site leave handling, repeated target attempts, two stalled parcel flows, timeout, and reset.
- The source concludes that M147's same-side multi-wall layout violated the old first-managed-wall standby assumption and names `e17c711` as the correction. Exact diff, deployed build, and post-fix acceptance remain unverified.

## Unresolved Examples

- The 15:55 video and 16:46-16:50 log screenshots lack shared parcel/robot identity and remain separate reproductions.
- The exact corrected standby-selection algorithm, runtime configuration after deployment, wall-order invariance, and recurrence result are not available.

## Acceptance Matrix

- Permute managed-wall order without changing the selected standby point.
- Exercise one and multiple wall groups on each side, every origin track, both directions, and every configured site.
- Test robot at correct standby, wrong-side position, opposite site, in transit, and already reserved.
- Test one parcel and simultaneous parcels at both sites on the same floor.
- Test scan and no-scan modes; attribute differences only when a mode-specific path is observed.
- Restart/reload/re-register robots and prove effective configuration plus standby choice remains stable.
- Replay/retry duplicate events and prove idempotent ownership, bounded target retry, and no mutual wait or orphan reservation.
- Require correct parcel transfer, terminal states, no `system_stalled`, no target timeout, and no manual reset across repeated cycles on the deployed build.

## Specialist Routing

- Start with `scheduler-traffic` for site ownership, occupancy, reservations, cross-site leave logic, target lifecycle, retry, and timeout.
- Add `embedded-software` for area schema, effective configuration, standby derivation, code/build identity, and instrumentation.
- Add `vision-media` to establish parcel persistence and physical movement while preserving synchronization limits.
- Add `robot-motion` only when the generated target is correct but planning, reachability, or physical arrival still fails.
