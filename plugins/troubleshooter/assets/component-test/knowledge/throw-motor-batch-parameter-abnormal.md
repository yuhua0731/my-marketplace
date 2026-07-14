# Throw Motor Batch Parameter Abnormality And Damage

source_set: `component-test-pt-0041`
case_count: 1 batch/multi-context Flowser/Xinliu throw-motor abnormality case
status: runtime routing rules for multiple throw/lift stepper motors with short-circuit, stall, no-load abnormal noise, and suspected abnormal configuration parameters

## Symptoms

- Three Flowser/Xinliu stepper throw motors are damaged or abnormal in the same problem record.
- M111 lift-module throw motor: short-circuit alarm during operation and abnormal noise under no load.
- M111 Mini robot throw motor: stall alarm.
- CS002 baffle robot throw motor: stall alarm; source notes abnormal rotor shaft protrusion, possibly caused by synchronous pulley disassembly.
- Supplier explicitly says the motor configuration parameters are abnormal and need separate investigation.
- Source action: send motors back to the vendor for inspection.

## Fault Tree

1. Treat as a batch/configuration/mechanical-handling investigation first.
   - Multiple motors across lift, Mini, and baffle contexts point beyond a single robot runtime state.
   - Preserve motor labels, serial/batch IDs, driver versions, and parameter exports before replacement.
2. Split the symptom branches.
   - `短路`: phase short, insulation failure, driver overcurrent, wiring/connector fault, or wrong current/drive parameters.
   - `堵转`: mechanical jam, pulley/bearing/shaft damage, wrong acceleration/current limit, or load path resistance.
   - `无负载异响`: bearing/rotor rub, shaft/pulley damage, bad commutation/drive parameter, or internal mechanical defect.
3. Inspect the mechanical evidence.
   - Photo labels identify one `sort挡板机器人抛物电机，堵转`, one `迷你机器人抛物电机，堵转`, and one `提升模组抛物电机运行异常（短路）`.
   - Left motor has a long exposed shaft and no pulley installed; center/right motors have synchronous pulleys installed.
   - The source note about abnormal rotor shaft protrusion makes pulley removal/press-fit/bearing damage a required branch.
4. Inspect the parameter branch.
   - Supplier comment about abnormal configuration parameters is high-value but not final proof.
   - Require exact parameter names, old/new values, target motor model, driver firmware, and controller profile mapping.
5. Inspect the electrical branch.
   - For short-circuit alarms, measure phase resistance, insulation, cable/connector continuity, and current waveform.
   - Correlate with drive statusword/error code and alarm timestamp if logs are available.
6. Verify after correction.
   - After parameter correction or replacement, run no-load sound/current, loaded throw, repeated cycle, and stall/short alarm checks.

## Evidence Needed

- Vendor teardown/return report for all three motors.
- Motor serial number, batch/lot, model, firmware/driver version, and controller parameter export.
- Exact abnormal parameters and corrected values.
- Drive/controller logs around short-circuit, stall, and no-load noise.
- Phase resistance, insulation, winding/connector continuity, current waveform, and no-load current.
- Pulley removal/installation history, shaft protrusion measurement, bearing/preload inspection, and photos before/after pulley removal.
- Post-correction or post-replacement retest evidence.

## Logs And Files To Inspect

- Case body: `cases/accepted/component-test/0041-AVHQw796yieI5sktwGtcdSKIn3d-2026-04-08-心流步进电机损坏3台.md`.
- Image: `assets/component-test-pt-0041/001-image-f1b24f109e93.jpg`.
  - Shows three suspect motors on a workbench.
  - Label evidence: `sort挡板机器人抛物电机，堵转`, `迷你机器人抛物电机，堵转`, `提升模组抛物电机运行异常（短路）`.
  - Left motor has exposed shaft/no pulley; center and right motors have synchronous pulleys.
- Review crops: `/tmp/component-test-pt-0041-crops/left-motor-shaft-label.jpg`, `center-motor-pulley-label.jpg`, `right-motor-pulley-label.jpg`.
- Search terms: `component-test-pt-0041`, `心流步进电机损坏3台`, `抛物电机`, `短路`, `堵转`, `无负载运行时异响`, `电机配置参数异常`, `电机转子轴伸出量明显异常`, `拆卸同步带轮`, `寄回厂家`.

## Likely Causes

- Incorrect motor/driver configuration parameters shared across related throw-motor applications.
- Motor batch/vendor defect requiring teardown to confirm.
- Mechanical damage from pulley removal or press-fit, causing shaft protrusion, bearing preload change, rotor rub, or stall.
- Electrical damage in winding, cable, connector, or driver power stage.
- Application overload or misalignment that presents as stall but is not an internal motor defect.

## Diagnostic Rules

- Multiple throw motors with short/stall/no-load noise should trigger a shared batch/configuration review before treating each as isolated.
- Supplier comments about abnormal parameters are leads; require parameter export/diff before final root cause.
- For `堵转` after pulley handling, inspect shaft protrusion, bearing, pulley press-fit, and alignment before CAN/software branches.
- For `短路`, require electrical measurements before declaring motor winding damage.
- Treat returned-motor photos as identification evidence, not teardown proof.

## Exclusion Checks

- Do not route to emergency-stop overvoltage without E-stop, descending load, DC-bus voltage, or regenerative braking evidence.
- Do not route to CAN heartbeat loss without heartbeat timeout, stale telemetry, or failed direct CAN communication.
- Do not route to baffle drop / wheel jam without physical jam, encoder abnormality, collision, or dropped baffle evidence.
- Do not close from vendor return request alone; final closure needs vendor report, corrected parameters, or retest evidence.

## Confirmed Examples

- `component-test-pt-0041`: three suspect throw motors are photographed and labeled: baffle robot throw motor stall, Mini robot throw motor stall, and lift-module throw motor short-circuit. Source text also reports no-load abnormal noise and supplier-identified abnormal configuration parameters.

## Unresolved Examples

- `component-test-pt-0041`: exact parameter names/values, drive logs, measurements, vendor teardown, and retest evidence are missing.

## Specialist Routing

- Start with `vision-media` for returned motor labels, shaft/pulley condition, and visible mechanical clues.
- Add `embedded-software` for controller/driver parameter export and firmware/profile mapping.
- Add `can-bus` only when drive/CAN statusword, heartbeat, or telemetry evidence is present.
- Add `hardware` for phase resistance, insulation, winding, bearing, shaft, pulley, and teardown evidence.
