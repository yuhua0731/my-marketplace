# Baffle And Throw Motor Shared 7.5A Fuse Overload

source_set: `component-test-pt-0042`
case_count: 1 reported baffle/throw motor shared-fuse case
status: runtime diagnosis for a reported fuse opening with an unverified shared-branch overload explanation and unverified split-fuse remedy

## Symptoms

- CS002 `71S/45S` medium baffle robots reportedly stopped abnormally during operation.
- The current source says teardown found a blown `7.5A` fuse.
- The source says a later-added baffle motor shared the throwing-motor fuse, simultaneous load exceeded fuse capacity, and one independent `7.5A` fuse per motor solves the problem.
- No physical fuse/wiring evidence, schematic, fuse identity/curve, current-time capture, aligned command log, implementation record, or post-change retest is available. Treat the topology, overload mechanism, and remedy as source claims.

## Logs And Files To Inspect

- Fuse/holder marking and continuity record; before/after power schematic and harness drawing.
- Per-branch/common-path current, voltage, temperature, and synchronized command/alarm logs.
- Mechanical jam/drag inspection, harness/connector insulation and continuity, motor winding/current, and driver isolation results.
- Installed-change record plus repeated normal, concurrent, jam/fault-isolation, and endurance retest results.

## Fault Tree

1. Confirm the event boundary.
   - Identify the exact fuse, protected loads, unit, holder, branch, and event time; verify element continuity and preserve markings/as-found wiring before replacement.
   - A fuse opening localizes an interrupted current path but does not identify why its time-current/thermal threshold was crossed.
2. Test sustained aggregate load.
   - Measure throwing-motor, baffle-motor, and common-path current and duration under individual and simultaneous normal duty.
   - Compare against the exact fuse time-current curve, `I^2t`, ambient/holder derating, and conductor/load envelope. The `7.5A` label is not an instantaneous trip threshold.
3. Test transient and repeated duty.
   - Capture simultaneous startup, reversal, acceleration, repeated cycling, and thermal accumulation with synchronized motor commands.
4. Test stall and mechanical load.
   - Check jam, drag, alignment, transmission, and load while correlating motion with branch current.
5. Test downstream electrical faults.
   - Isolate harness abrasion/intermittent short, connector damage, motor winding fault, and driver-stage fault one branch at a time.
6. Test fuse and holder selection.
   - Verify manufacturer/part, fast/slow characteristic, current/voltage/interrupt rating, holder compatibility, temperature, voltage drop, age, and replacement history.
7. Validate protection topology.
   - Each branch fuse must protect its wire, connector, PCB path, driver, and load while tolerating valid transients.
   - A branch split does not upgrade the common upstream feed, return, connector, supply, or upstream protection, all of which still carry the sum current.
8. Use control logs for chronology only.
   - Embedded/CAN evidence can establish intended concurrency, retries, and shutdown consequences; it cannot replace electrical protection evidence.

## First Checks

1. Preserve exact fuse marking, holder, continuity, branch position, wiring, discoloration, connector state, unit identity, and event timestamp.
2. Draw the complete energy path from source and upstream protection through common feed/return, split point, each fuse, conductor/connector/PCB path, driver, and motor.
3. Instrument both motor branches and the common path; align current/voltage with commands, actual motion, fuse event, and temperature.
4. Exercise individual motion, simultaneous startup, reversal, repeated duty, and a controlled safe jam/stall condition.
5. Isolate one branch at a time and inspect insulation/continuity, driver output, motor winding/current, and mechanical drag.
6. Verify the proposed split at the actual split point, including upstream/common-path capacity, selectivity, crossfeed/backfeed, voltage drop, and fuse/holder temperature.

## Evidence Needed

- Original fuse/holder/wiring photos, continuity result, exact part and ratings, time-current curve, `I^2t`, and derating conditions.
- Before/after schematic or harness drawing with source, common path, split point, branch protection, returns, connectors, PCB paths, drivers, motors, and upstream protection.
- Per-branch/common-path current and voltage for steady duty, simultaneous start, reversal, repeated cycles, jam/stall, and fault isolation.
- Mechanical inspection and one-change isolation results for drag/jam, harness/connector, motor, and driver.
- Synchronized controller/driver/CAN commands and alarms around the opening.
- Installed-change record and repeated worst-case normal/fault/endurance retest across representative temperature.
- Variant/BOM/topology proof before transferring the conclusion between `71S` and `45S`.

## Diagnostic Rules

- Do not increase a fuse rating to suppress opening until downstream wire, connector, PCB path, driver, load envelope, and upstream coordination are proven.
- Do not call aggregate overload confirmed from a reported blown fuse or a current peak above nominal rating; use the exact current-time characteristic and event duration.
- Independent branch fuses improve isolation only when each branch and every shared upstream/common path are correctly rated and selectively protected.
- A split-fuse proposal is not a verified fix until installed topology, concurrent worst-case operation, controlled fault isolation, temperature, voltage drop, and recurrence all pass.
- Verify vehicle variant/BOM/topology equivalence before broad rollout.

## Likely Causes

- Leading source claim: sustained combined throwing- and baffle-motor load crossed the shared fuse's current-time envelope.
- Open alternatives: simultaneous startup/reversal or repeated-duty thermal accumulation; motor stall from jam/drag; harness, connector, winding, or driver short; wrong/degraded fuse or holder; incomplete protection coordination.
- No root-cause branch is confirmed by the available body-only evidence.

## Exclusion Checks

- Do not diagnose CAN as root cause from abnormal stop alone; use CAN only for aligned command and consequence timing.
- Do not merge with a motor-parameter batch issue without unit-level motor alarm, parameter, and isolation evidence.
- Do not infer sustained combined load when startup/reversal, repeated heating, stall/drag, short, driver, fuse-selection, and holder branches remain untested.
- Do not assume two independent `7.5A` fuses increase shared-source or shared-return capacity.
- Do not call the remedy deployed, safe, or effective without implementation and post-change proof.
- Do not transfer this diagnosis across all CS002, `71S`, or `45S` vehicles without matching topology and duty.

## Confirmed Examples

- `component-test-pt-0042`: confirmed only as a revision-113 source record reporting a CS002 `71S/45S` abnormal stop and a blown `7.5A` fuse. The body attributes the event to a shared throwing-/baffle-motor fuse and proposes separate `7.5A` branch fuses; this heading does not confirm that attribution or remedy.

## Unresolved Examples

- `component-test-pt-0042`: physical topology, fuse/current-time behavior, alternative overcurrent branches, installed split, `71S/45S` equivalence, and post-change result remain unverified.

## Specialist Routing

- Start with `hardware` for energy-path mapping, fuse/current-time analysis, conductor protection, branch isolation, and protection coordination.
- Add `mechanical-structure` for jam/drag/stall evidence.
- Add `embedded-software` for command concurrency and shutdown chronology.
- Add `can-bus` only when aligned bus evidence exists, and `vision-media` when original physical evidence becomes available.
