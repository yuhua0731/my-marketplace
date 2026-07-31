# M147 Fault Taxonomy

## Physical IO And Harness Labeling

- `omnisort.m147.photoelectric_height_limit_dio_label_miswire`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: a height-limit sensor harness label or actual socket conflicts with the project IO table, for example source-stated DIO3 label/insertion while M147 engineering data expects DI02.
  - Primary evidence: project/revision IO mapping; harness part, endpoint labels and pinout; continuous cable-to-socket trace with readable silkscreen; live expected/adjacent input states; corrected-state and production-containment records.
  - Primary specialists: `vision-media` and `hardware`; add `embedded-software` for effective mapping disputes and `can-bus` only for live input transport after physical identity is known.
  - Knowledge: `knowledge/photoelectric-height-limit-dio-label-miswire.md`.

## Handling And Parcel Detection

- `omnisort.m147.lift_entry_belt_coordinate_boundary`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M147/Mini Pro reports `提升机移动时上车段光幕传感器触发` while a parcel stably occupies lift entry, but package tracking simultaneously rejects that parcel at the belt-end boundary.
  - Primary evidence: timestamp-correlated real-occupancy evidence; repeated same-package `package not found on belt`; exact `package_tail`, `belt_start` and `belt_end`; effective segment/belt/handoff configuration, units and readback; controller-state sequence; IO/physical parcel evidence; exact correction and near-boundary retest.
  - Primary specialists: `embedded-software`, `vision-media`; add `scheduler-traffic` only for post-recovery assignment or no-repick symptoms.
  - Knowledge: `knowledge/lift-entry-belt-coordinate-boundary.md`.

- `omnisort.m147.single_parcel_multi_parcel_speed_chain`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: one visibly deformed parcel enters the M147 lift module but the feeder reports multi-parcel.
  - Primary evidence: physical item count and camera coverage; named raw sensor edges and alarm predicate; package identity/state; calibrated geometry/orientation; command-to-effective-config-to-belt-speed-to-length chain; exact correction and repeated A/B retest.
  - Primary specialists: `embedded-software`, `mechanical-structure`, `vision-media`; add `scheduler-traffic` only for a remaining service-side duplicate or post-recovery assignment symptom.
  - Knowledge: `knowledge/concave-parcel-multi-parcel.md`.

## Scheduler And Site Dispatch

- `omnisort.m147.lift_error_force_discharge_recovery_no_repick`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M147/Mini Pro no-scan lift-entry light-curtain error is recovered by backward force-discharge, then robots stop at station 1 / station 2 and no robot continues receiving.
  - Primary evidence: `m147-pt-0143` timeline, `K24A15MN`, `K24A17MN`, both station lift modules have parcels, `提升机移动时上车段光幕传感器触发`, backward force-discharge recovery, no robot continues receiving, and source solution `adc2f43` naming Mini Pro forward-only special handling that omitted backward force-discharge.
  - Evidence boundary: the source-named fix prioritizes recovery-direction branch asymmetry, but no raw state logs, code diff, deployed build, or post-fix retest proves the exact omitted operation or closure.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/lift-error-force-discharge-recovery-no-repick.md`.

- `omnisort.m147.multi_wall_standby_selection`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: a robot is assigned a wrong-side/site standby point in an M147 multi-wall layout, then cross-site leave handling, path blockage, repeated target sends, parcel stall, or timeout follows.
  - Primary evidence: effective managed-wall set/order and config version; explicit or derived standby identity; `setAreaInfo`, `sampleWallId`, target/site/track; both sites' ownership, occupancy and reservation timeline; target acknowledgement/rejection and bounded retry; deployed correction and wall-order permutation retest.
  - Evidence boundary: a source-named fix plus code/config/log screenshots strongly supports the list-order coupling mechanism, but does not prove the exact diff, deployed build, or closure.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`; add `robot-motion` only after the generated target is proved correct.
  - Knowledge: `knowledge/multi-wall-standby-selection.md`.

- `omnisort.m147.multi_site_same_floor_dispatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: same-floor multi-site arrivals make one robot alternate between sites while both parcels remain waiting or reach `system-stalled`.
  - Primary evidence: raw millisecond parcel-arrival order; one immutable `siteDataRaw` snapshot; current robot, track and per-site `dispatchShuttleInfo`; per-predicate `siteDataFiltered` rejection reasons; `sortedSitesData`; target acknowledgement and physical arrival; bounded `A -> B -> A` transition count.
  - Primary mechanism: a subject-unaware same-track `hasShuttleDispatching` check can treat the deciding robot's own current-site reservation as a competing reservation, remove the current valid site, and transfer the exclusion to the opposite site after every move. Arrival-date sorting is downstream and cannot recover an already removed site.
  - Evidence boundary: raw logs and code screenshots establish the incident mechanism and 2,218 alternating moves, but no exact code diff, deployed build, post-change trace, or acceptance result proves closure.
  - Primary specialists: `scheduler-traffic`, `robot-motion`, `vision-media`.
  - Knowledge: `knowledge/multi-site-same-floor-dispatch.md`.

## Evidence Status

- For IO/harness issues, compare IO table, cable label, and actual plug location before blaming sensor, CAN, or software.
- Treat labels and physically fitting connectors as identity claims until cable continuity and readable socket silkscreen establish the endpoint.
- Do not equate loose-label photos with proof of actual insertion; preserve source statements separately.
- For M147/M149 cross-project labeling issues, verify each project table and field state separately, then record harness revision, connector labels, serial/batch scope, label source, rework, trigger test, and QA containment.
- Require expected and adjacent live input states after relabel/replug before claiming functional closure.
- For lift-entry light-curtain alarms with `package not found on belt`, compare package tail, belt end, and segment tail coordinates before replacing the light curtain.
- For a multi-parcel alarm with one visible parcel, separate physical count, raw sensor edges, transport/length modeling, geometry, and package state; a linked cross-project cause is a branch until verified on the affected machine.
- For scheduler cases, keep site timelines separate before drawing a service-side conclusion.
- For wrong standby, validate target/site/topology and effective wall configuration before treating `path blockage` as root cause; managed-wall order must not silently define standby identity.
- Keep first-wall standby coupling separate from simultaneous-arrival candidate filtering even when both produce site-to-site movement or no-pickup.
- For same-floor candidate filtering, distinguish the subject robot's own reservation from a competing robot, log every rejected candidate, and stop unchanged `A -> B -> A` decisions at a bounded threshold while preserving parcel ownership.
