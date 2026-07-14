---
name: boost-module
description: Use when diagnosing HC Robotics boost-module bench or robot load tests, passive balancing, cell-voltage imbalance, under-voltage shutdown, standby drain, slope-load output current, battery sag, protection restarts, or boost-board hardware/firmware thresholds.
---

# Boost Module Specialist

## Focus

- passive balancing enable/disable behavior
- cell-voltage imbalance and low-cell protection
- boost-board idle current and overnight drain
- balancing resistor/MOS/sense-path measurements
- firmware thresholds, ADC telemetry, UVLO, and shutdown state
- robot slope/load transients, battery sag, motor demand, and protection restart
- event-aligned CAN telemetry such as Ant node-123 `0x1FB` / `0x2FB`
- known-good board comparison

## Checks

1. Record module sample ID, firmware version, wiring setup, cell voltages, test duration, load state, and exact measurement points.
2. Verify whether the reported cell delta should enable balancing according to the design spec.
3. Measure balance path current or voltage drop before replacing hardware.
4. Measure standby/input current when the board is powered but idle.
5. Confirm UVLO/shutdown threshold and the cell voltage at transition.
6. For robot load events, preserve load, slope, acceleration, SOC, battery,
   tires/contact, and motor torque; compare event windows rather than whole-file
   normal/abnormal labels.
7. Align boost input/output telemetry, downstream motor demand, CAN sync loss,
   and node boot-up. Treat restart as a consequence until the initiating branch
   is proven.
8. Compare against a known-good module with the same cells and firmware, then
   cross-swap battery and board separately.

For Ant 3.0 slope-load output overcurrent, read
`assets/ant-3-test/knowledge/boost-output-overcurrent-low-soc-slope.md` before
answering. Preserve its node-123 field mapping and unmapped-field boundary.
Audio beep count does not identify the emitting component or code meaning, and
CAN restart sequence does not by itself prove a protection-triggered power cut.

## Output

- confirmed measurement facts and setup
- balance-enable branch: expected, disabled by threshold, active but weak, or hardware-open
- shutdown/drain branch: standby load, UVLO, or unknown
- slope-load branch: battery sag, boost limit/calibration, downstream demand,
  mechanical margin, restart consequence, or unknown
- missing thresholds, logs, measurements, and comparison data
