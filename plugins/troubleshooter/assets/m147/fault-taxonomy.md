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
  - Typical symptom: M147/Mini Pro site 2 no-scan feeding reports `提升机移动时上车段光幕传感器触发` while the parcel is physically entering the lift.
  - Primary evidence: source says the upper-car light curtain was stably triggered, not false-triggered; log screenshot shows `package_tracing.c:130 pack_num: 7, package not found on belt`, `belt_end: 3.062000`, and `package_tail: 3.062833`; source analysis says upper-car segment tail coordinate `3.063` differs from belt end coordinate `3.062`.
  - Primary specialists: `embedded-software`, `vision-media`, `scheduler-traffic`.
  - Knowledge: `knowledge/lift-entry-belt-coordinate-boundary.md`.

- `omnisort.m147.concave_parcel_multi_parcel`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: concave parcel triggers conveyor multi-parcel alarm.
  - Primary evidence: source says concave parcel entered station 2 lift and upper-car light curtain triggered once; video suggests irregular parcel shape.
  - Primary specialists: handling specialist, `vision-media`, `scheduler-traffic`.
  - Knowledge: `knowledge/concave-parcel-multi-parcel.md`.

## Scheduler And Site Dispatch

- `omnisort.m147.lift_error_force_discharge_recovery_no_repick`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M147/Mini Pro no-scan lift-entry light-curtain error is recovered by backward force-discharge, then robots stop at station 1 / station 2 and no robot continues receiving.
  - Primary evidence: `m147-pt-0143` timeline, `K24A15MN`, `K24A17MN`, both station lift modules have parcels, `提升机移动时上车段光幕传感器触发`, backward force-discharge recovery, no robot continues receiving.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/lift-error-force-discharge-recovery-no-repick.md`.

- `omnisort.m147.multi_site_same_floor_dispatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: same-floor multi-site arrivals make a robot choose the wrong site or move between sites.
  - Primary evidence: parcel arrival timeline, `dispatchingShuttleOnShuttleArrive`, `hasShuttleDispatching`, standby wall/site filtering.
  - Primary specialists: `scheduler-traffic`, handling specialist, `vision-media`.
  - Knowledge: `knowledge/multi-site-same-floor-dispatch.md`.

## Evidence Status

- For IO/harness issues, compare IO table, cable label, and actual plug location before blaming sensor, CAN, or software.
- Treat labels and physically fitting connectors as identity claims until cable continuity and readable socket silkscreen establish the endpoint.
- Do not equate loose-label photos with proof of actual insertion; preserve source statements separately.
- For M147/M149 cross-project labeling issues, verify each project table and field state separately, then record harness revision, connector labels, serial/batch scope, label source, rework, trigger test, and QA containment.
- Require expected and adjacent live input states after relabel/replug before claiming functional closure.
- For lift-entry light-curtain alarms with `package not found on belt`, compare package tail, belt end, and segment tail coordinates before replacing the light curtain.
- For scheduler cases, keep site timelines separate before drawing a service-side conclusion.
