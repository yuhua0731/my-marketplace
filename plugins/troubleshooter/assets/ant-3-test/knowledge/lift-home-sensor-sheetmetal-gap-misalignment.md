# Lift Home Sensor Gap And Tolerance Misalignment

source_set: `ant-3-test-pt-0124`
status: runtime diagnosis for Ant 3.0 dual-side lift lower-origin sensor mismatch

## Symptoms

- Lift completes downward homing and retreats upward, but front and rear origin sensors disagree.
- Physical indicator and runtime state may show one side on/true and the other off/false.
- Side-to-side sensor-target gaps or installation heights appear asymmetric.

## Fault Tree

1. Correlate both sides at the same motion phase.
   - Record physical sensor indicators, raw controller inputs, MQTT fields, command state, and timestamps together.
   - A single screenshot proves displayed values, not device identity, sampling alignment, or causal order.
2. Check geometry and design margin before protocol diagnosis.
   - Measure both sensor-target gaps, sensor and target heights, bend dimensions/angles, fastener adjustment, and installation datum.
   - Design to the documented stable detection range with full tolerance and environmental margin; do not use maximum working distance as the nominal target.
3. Check both gap extremes.
   - Too large: no trigger or intermittent trigger.
   - Too small: mechanical contact, probe damage, stuck behavior, or reduced tolerance to runout.
4. Check dual-side motion and coupling.
   - Mark and measure coupling/clamp position, lift skew, and side-to-side transition timing.
   - Coupling slip remains only a hypothesis until position, torque, or witness-mark evidence supports it.
5. Check the electrical input path if geometry is within specification.
   - Compare sensor power, indicator, connector, wiring continuity, input channel, raw IO, and MQTT mapping.
6. Check homing sequence and sample phase last.
   - Confirm the expected retreat distance and when each sensor should transition; inspect firmware/CAN only when physical and electrical checks do not explain the mismatch.

## Evidence Needed

- Approved sensor specification and drawing revision, including stable range, tolerance stack, and environmental margin.
- Calibrated as-found measurements for both gaps, sensor/target heights, bend geometry, and coupling position.
- Timestamp-aligned physical indicators, raw input values, MQTT values, command state, and motion position.
- Controlled gauge/fixture or target-movement test for transition point and hysteresis on each sensor.
- Before/after measurements and repeated homing under representative load and temperature.

## Logs And Files To Inspect

- Search fields: `inductiveSensorFront`, `inductiveSensorRear`, origin/homing state, lift position, retreat command, raw IO transitions, reset markers, and CAN input frames when applicable.
- Search mechanical terms: `sensor-target gap`, `stable sensing range`, `maximum working distance`, `bend tolerance`, `installation datum`, `dual-side height`, `coupling slip`, and `lift skew`.
- Inspect original-resolution photos with a scale or measurement record; captions and unscaled images are not measurements.

## Likely Causes

- Nominal sensor-target gap consumes the stable sensing margin.
- Sheet-metal bending, target position, sensor height, or assembly datum creates side-to-side gap asymmetry.
- Too-small clearance causes contact or sensor damage.
- Coupling slip or lift skew changes relative transition timing.
- Sensor, wiring, connector, input channel, or state mapping differs from the physical indicator.
- Homing sequence samples inputs at an unexpected phase.

## Exclusion Checks

- Do not call different MQTT booleans a reporting or firmware fault until physical indicators and raw inputs are aligned by timestamp.
- Do not infer exact millimeters or side identity from unscaled or inconsistently captioned photos.
- Do not treat maximum working distance as a stable nominal design point.
- Do not claim coupling slip without position, torque, witness-mark, or synchronization evidence.
- Do not treat a proposed gap range as closure until it is approved by specification/drawing and validated across tolerances.
- Do not close after a one-side adjustment; verify both sides, no contact, synchronous transitions, and repeated homing.

## Confirmed Examples

- `ant-3-test-pt-0124`: the current source records a front-true/rear-false lift-origin mismatch after homing and a `10 mm` retreat. Original photos support asymmetric geometry. A cited report records a nominal `2.5 mm` gap, a quoted stable range of `0~2.1 mm`, side-height values `23.77 mm` and `27 mm`, and recommends `1.5~2.0 mm`; these numbers and the coupling contribution remain report claims because no calibrated as-found record or post-fix validation was supplied.

## Unresolved Examples

- `ant-3-test-pt-0124`: exact device/time correlation, calibrated side measurements, sensor damage, coupling contribution, approved drawing/specification, and repeated post-fix homing remain unknown. The report also has conflicting side labels and internally inconsistent gap ranges, so fresh measurement is required.

## Specialist Routing

- `hardware`: own sensor specification, tolerance stack, measurement method, electrical input path, and closure criteria.
- `robot-motion`: own homing sequence, retreat/sample phase, dual-side skew, and transition timing.
- `vision-media`: separate visible asymmetry from unmeasured dimensions and reconcile side identity.
- `embedded-software`: correlate raw IO, MQTT, command state, and reset markers after physical checks.
- `can-bus`: inspect bus-level sensor/state evidence only when the preceding branches remain open.
