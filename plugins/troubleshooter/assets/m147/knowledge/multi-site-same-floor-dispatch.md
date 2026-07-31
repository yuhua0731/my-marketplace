# Multi-Site Same-Floor Dispatch

## Symptoms

- Mini / OmniSort has two conveyors or lift modules reaching the same floor close together.
- One robot moves between two sites or appears undecided instead of serving the parcel already waiting.
- Both sites can reach `system-stalled` while robot target commands continue succeeding.
- Site selection depends on concurrent parcel readiness, current-site occupancy, dispatch-reservation ownership, candidate filtering, and only then candidate ordering.

## Fault Tree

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

## Evidence Needed

- One immutable pre-filter snapshot containing parcel UUID, millisecond `arriveDate`, readiness, destination, site, track, current robot, occupancy, dispatch entries, and reservation owners for every candidate.
- A candidate rejection ledger naming each predicate, observed value, expected value, subject robot, competing owner, and decision epoch.
- Robot lifecycle from `pre_arrive_load_point` through `dispatchingShuttleOnShuttleArrive`, `siteDataRaw`, `siteDataFiltered`, `sortedSitesData`, `setDispatchShuttleInfo`, target acknowledgement, physical arrival, and terminal state.
- Exact source/build identity for the filter and `hasShuttleDispatching`, plus the deployed correction and both arrival-order retests.

## Logs And Files To Inspect

- Compare both site states at the same timestamp; never diagnose from one site's log alone.
- Count repeated `A -> B -> A` decisions while parcel IDs, track, readiness, and reservation state remain unchanged.
- Search terms: `dispatchingShuttleOnShuttleArrive`, `hasShuttleDispatching`, `siteDataRaw`, `siteDataFiltered`, `sortedSitesData`, `arriveDateFurthestSite`, `dispatchShuttleInfo`, `DISPATCHING_SHUTTLE_ON_FIRST_ARRIVE_FAIL`, `goto load point`, `leave site`, `system-stalled`.

## Likely Causes

- The candidate filter treats the deciding robot's own same-track reservation as a competing dispatch and removes its current valid site.
- Moving the robot transfers that reservation, so the same subject-unaware predicate removes the newly current site and reverses the sole candidate.
- Reassignment lacks a versioned decision boundary or hysteresis, allowing unchanged parcel and reservation state to trigger another opposite move.
- No bounded `A -> B -> A` detector converts a non-converging decision sequence into a reason-coded stop while retaining parcel ownership.
- Missing per-predicate rejection telemetry hides the first invalid candidate removal and makes downstream arrival sorting look causal.

## Diagnostic Rules

- `hasShuttleDispatching` must distinguish the robot making the decision from a competing robot. The subject robot's own current-site reservation must not disqualify that site.
- If the current site has a ready compatible parcel and no independent blocker, require it to remain a candidate. Fail closed and expose the violated predicate if it disappears.
- Apply arrival-date ordering only after candidate invariants pass. A sole opposite-site candidate does not prove its parcel is earlier.
- Bind reassignment to a versioned parcel/reservation decision. Moving the same reservation must not immediately reverse the last decision without changed evidence.
- Detect repeated `A -> B -> A` decisions with unchanged identities. Stop at a bounded threshold with a reason-coded terminal state while preserving parcel ownership.
- Resolve prose/timestamp conflicts with raw millisecond event time, not explanatory wording or variable names.
- Verify the correction with site-1-first, site-2-first, simultaneous, one-site-only, no-ready-parcel, competing-robot reservation, restart, and repeated-cycle tests.

## Exclusion Checks

- Exclude robot hardware as primary when targets succeed and the robot reaches both sites repeatedly.
- Exclude parcel detection when both parcels have valid `parcel arrive`, destination, track, readiness, and later stall records.
- Do not call arrival sorting the root cause when the earlier/current site was removed before sorting.
- Do not treat urgent stop, destroy, or reinitialization as a fix without a deployed identity and post-change trace.
- Do not use a short unsynchronized video to prove scheduler identity or command causality.
- Route first-managed-wall or wrong-standby evidence to `omnisort.m147.multi_wall_standby_selection`; it is a separate mechanism.

## Confirmed Examples

- `m147-pt-0148`: both HT2 parcels were visible in `siteDataRaw`, but the current site disappeared from `siteDataFiltered` whenever it contained `K24A14MN` in its dispatch map. Reservation transfer then reversed the sole candidate, producing 2,218 alternating moves and two stalled parcels.
- `m147-pt-0148`: site 2 arrived first. The source sentence saying site 1 arrived earlier conflicts with direct timestamps and must not be repeated as fact.

## Unresolved Examples

- `m147-pt-0148`: exact incident code revision, correction, deployed build, reason for the 16:17 restart, recurrence result, and acceptance retest are not recorded.

## Specialist Routing

- Start with `scheduler-traffic` for candidate predicates, subject/competitor reservation ownership, decision epochs, and convergence.
- Add `robot-motion` for target/path execution after candidate selection is verified.
- Add `vision-media` to confirm physical occupancy and movement while preserving the lack of log synchronization.
