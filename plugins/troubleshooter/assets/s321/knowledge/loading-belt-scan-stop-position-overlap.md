# S321 Loading Belt Scan Stop Position Overlap

source_set: `s321-pt-0137`
case_count: 1 S321 feeder position-boundary case
status: runtime guidance with explicit source-claim and verification boundaries

## Symptoms

- OmniSort `S321-1`: RFID/barcode ingestion succeeds, but a parcel remains on the final feeder/loading section and downstream pickup does not occur.
- Distinguish three separate milestones: `scan data received`, `parcel crossed scan section` (`0x02 包裹过扫描段`), and `robot pickup`. Success at one milestone does not prove the next.
- Route low or delayed RFID acquisition to the RFID read-window branch instead.

## Evidence Boundary From The Training Case

- Observed at `13:14:14`: parcel UUID `1778217254335-12` enters the conveyor; UPC `000158096177` is received; barcode `158096177` is attached; `K16B22SR` mission result is success; a repeat read warns that the parcel already has that barcode.
- Observed in `13:14:13..13:14:26` video: one light-colored parcel remains stationary on the far-left/last visible section while parcels move on the adjacent belt. The video cannot identify barcode, parcel UUID, event state, or robot.
- Observed in a later `16:45:29` controller sample: target `0.580000 m`, head `0.579878 m`, and positive remainder `0.000122 m` repeat three times. This is compatible with a stop-short boundary but is not proven to be the same `13:14` parcel.
- Source claim: the effective loading stop equaled the scan stop, parcel state required the head to reach the scan stop, and `0x02` was not emitted.
- Source proposal: set loading stop greater than scan stop by `5 mm` and retest. No before/after config or retest result is available.

## Fault Tree

1. **Scan acquisition**
   - Correlate RFID input and parcel barcode assignment for the same UPC/parcel UUID.
   - If either is absent, stay in scanner, antenna, label, MQTT, or parcel-association branches.
2. **Physical conveyor state**
   - Confirm whether the parcel is truly stationary, where it is relative to scan/loading boundaries, and whether adjacent belts still move.
   - Check obstruction, slipping, sensor/light-curtain sequence, encoder scaling, and commanded motion before assuming a pure state-machine fault.
3. **Scan-section transition**
   - Search the same parcel's aligned event window for `0x02 包裹过扫描段` and its state transition.
   - A source statement that an event was absent is not a negative-log proof; record the searched window and terms.
4. **Position-ordering invariant**
   - Compare effective scan-stop, loading-stop, head position, comparison operator, units, quantization, and tolerance.
   - Equality is unsafe when the controller can settle just below a strict crossing threshold.
5. **Downstream handoff**
   - Only after the scan-section transition is proven should robot readiness, pickup command/acknowledgement, parcel ownership, and scheduler state become the leading branch.

## Likely Causes

- Highest-value mechanism: scan acquisition succeeds but a position-sensitive scan-section transition remains blocked before pickup.
- Source-supported branch: loading stop and scan stop are equal or too close for the controller's actual settling error and comparison semantics.
- Open alternatives: physical obstruction/slip, sensor or encoder sequence error, motion-command failure, parcel association error, or downstream pickup handoff failure.

## Diagnostic Rules

- Treat `scan received`, `0x02 emitted`, and `pickup completed` as independent checkpoints tied by parcel UUID and timestamp.
- A small positive remainder is not zero: `0.580000 - 0.579878 = 0.000122 m` (`0.122 mm`). Preserve units and comparison semantics.
- Require a downstream ordering margin between loading stop and scan stop that exceeds the validated positioning uncertainty. Do not generalize the case's proposed `5 mm` without tolerance, package, speed, and geometry evidence.
- Correlate incident and reproduction windows before transferring numeric findings across them.
- Validate any offset with effective config, repeated `0x02` emission, pickup completion, no overshoot/interference, and representative package sizes/speeds.

## Exclusion Checks

- Do not call this an RFID read failure when the same parcel has both RFID receive and barcode-assignment evidence.
- A successful robot mission result does not prove physical pickup, and it does not by itself exclude robot or scheduler faults.
- The video proves a stationary parcel, not its identity or software state.
- The later `0.122 mm` sample supports the boundary mechanism but does not prove it occurred on the incident parcel.
- Do not claim that equal stop positions, missing `0x02`, or the `5 mm` fix is confirmed until raw config/event/retest evidence is obtained.

## Evidence Needed

- Effective scan-stop and loading-stop values, units, comparison operator, positioning tolerance, and firmware/config revision.
- Raw controller/event logs covering parcel UUID, RFID/barcode assignment, head position, target, `0x02`, state transition, pickup request, and acknowledgement in one aligned window.
- Camera-to-log time alignment and physical boundary markers.
- Before/after config dump and repeated post-change tests across representative package length, speed, and placement.

## Logs And Files To Inspect

- Incident-window conveyor and event logs keyed by parcel UUID, UPC, station, and robot.
- Effective scan/loading stop configuration plus controller comparison/tolerance implementation.
- Camera sequence spanning parcel entry, stop, scan-section pass, and pickup.
- Before/after test record containing config, package dimensions, speed, `0x02`, pickup result, and interference/overshoot checks.

## Search Terms

`S321-1`, `000158096177`, `1778217254335-12`, `K16B22SR`, `RFID-mqtt`, `parcel receive scan barcode`, `0x02`, `包裹过扫描段`, `parcelIntoEvent`, `lightCurtain triggered`, `manualplace_load_2belt_controller.c:95`, `package_to_waiting_distance`, `vpoint_waiting_on_loading_belt_in_meter`, `head_position_in_m`, `0.000122`, `0.580000`, `0.579878`, `上车段停止位置`, `扫码停止位置`.

## Confirmed Examples

- `s321-pt-0137`: `13:14` logs confirm RFID receive/barcode assignment and robot mission-success text; video confirms a stationary parcel; a later `16:45` sample confirms a repeated `0.122 mm` target shortfall.

## Unresolved Examples

- `s321-pt-0137`: equal effective stops, missing `0x02`, identity correlation across video/logs, application of `5 mm`, and post-change success remain unconfirmed because raw config/event/retest evidence is absent.

## Specialist Routing

- `embedded-software`: controller threshold comparison, effective config, event/state transition.
- `scheduler-traffic`: parcel identity/ownership, mission and pickup handoff after the event boundary.
- `vision-media`: physical stop and camera/log time alignment.
- No new specialist skill is required; this case fits the existing conveyor state-machine, handoff, and media domains.
