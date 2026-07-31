# Throw Motor Multi-Context Fault Isolation

source_set: `component-test-pt-0041`
case_count: 1
status: runtime guidance for multiple throw-motor short-circuit, stall, and no-load-noise reports across different device contexts

## Scope And Routing

- Stable runtime area: `omnisort.component_test.throw_motor_batch_parameter_abnormal`.
- The area name is a retrieval identifier; it does not prove a common batch, parameter defect, or shared root cause.
- Use when one record combines multiple throw-motor abnormalities across lift, Mini, or baffle contexts and exact unit attribution is incomplete.
- Specialists: `vision-media`, `mechanical-structure`, `hardware`, `embedded-software`.
- Add `can-bus` only when a mapped drive/CAN alarm, heartbeat, statusword, or communication trace exists.

## Symptoms

- Different units are described with `短路`, `堵转`, or abnormal noise without load.
- One unit may have a bare shaft after pulley handling while others retain timing pulleys.
- A supplier or manufacturer says configuration parameters are abnormal but provides no exact export or corrected result.
- Several units appear in one report, creating pressure to call a batch issue before model, lot, profile, or failure-signature commonality is established.

## Evidence Boundary

- The seed photo directly confirms three physically present motors and field labels for baffle-robot stall, Mini-robot stall, and lift-module abnormal/short-circuit.
- The photo is post-removal and cannot prove serial/model commonality, shaft tolerance, internal damage, parameter mismatch, alarm semantics, or a shared cause.
- Short-circuit, both stalls, no-load noise, abnormal shaft protrusion, suspected pulley-removal damage, abnormal configuration, and the return-to-manufacturer plan are source claims.
- The source image description conflicts with original labels by calling all three motors M111 Mini units; original pixels take precedence for visible identity.

## Fault Tree

1. Build a per-unit identity ledger.
   - Record serial, model, supplier lot, project/device, driver, firmware, wiring, pulley, parameter profile, exact alarm, timestamp, load, and handling history.
   - Do not merge units identified only by a workbench label.
2. Apply a commonality gate.
   - Compare model, lot, supplier, parameter template, driver, harness, commissioning, and pulley-removal process.
   - Elevate a common cause only when a shared attribute and matching failure signature are demonstrated.
3. Decode each alarm independently.
   - `短路`: separate motor winding, cable/connector, driver power-stage protection, current/threshold configuration, and external short branches.
   - `堵转`: separate mechanism resistance, shaft/bearing/pulley damage, phase loss, insufficient drive current, motion profile, and stall-detection threshold branches.
   - No-load abnormal noise: separate bearing/rotor rub, pulley imbalance/fit, drive excitation/profile, wiring, and internal motor branches.
4. Preserve and compare configuration.
   - Export the as-found profile before editing or return.
   - Compare against the exact motor, driver, firmware, and application profile; preserve parameter names, old/new values, units, and vendor semantics.
5. Inspect electrical boundaries.
   - Measure phase-to-phase resistance, phase-to-frame insulation, cable/connector continuity, driver output/current waveform, temperature, and controlled substitutions.
6. Inspect mechanical and application boundaries.
   - Measure shaft extension, axial/radial play, runout, bearing/rotor drag, pulley fit/alignment, removal method/force, and mechanism resistance.
   - Compare no-load and representative loaded behavior under unchanged settings.
7. Close per unit, then decide containment scope.
   - Require exact cause/correction and repeated no-load plus loaded retest for each unit.
   - Apply fleet, batch, profile, or process containment only after the common attribute is proven.

## Evidence Needed

- Per-unit serial/model/lot, project/device, driver/firmware, harness, pulley, profile, alarm, timestamp, load, and handling ledger.
- Raw alarm definition and surrounding drive/controller logs for each `短路`, `堵转`, and noise report.
- Pre-change and corrected parameter exports with exact names, values, units, profile mapping, and vendor rationale.
- Phase resistance, insulation, continuity, current waveform, driver output, temperature, and known-good substitution results.
- Shaft extension, axial/radial play, runout, bearing/rotor drag, pulley fit/alignment, removal method/force, drawing tolerance, and known-good comparison.
- Manufacturer intake and teardown report with chain of custody, unit-specific finding, correction, and returned parts.
- Repeated no-load current/noise and representative loaded-cycle evidence after correction.

## Logs And Files To Inspect

- Unit inventory sheet linking field label to serial/model/lot and physical motor.
- Drive/controller alarm export with exact code, definition, timestamp, state, current, velocity, position, command, and protection status.
- Motor/driver configuration exports before and after any change.
- Electrical measurement sheet naming endpoints, instrument mode, temperature, cable state, and known-good comparison.
- Mechanical measurement sheet for shaft, bearing, pulley, runout, fit, alignment, removal/installation history, and application drag.
- Manufacturer return/teardown report and post-correction no-load/loaded regression record.

## Likely Causes

- Unit-specific motor, cable/connector, driver, parameter, shaft/bearing/pulley, or application-load fault.
- A shared parameter template, model/lot, supplier process, driver/harness, or maintenance process only if the per-unit ledger demonstrates commonality.
- Multiple different mechanisms grouped into one report remains equally plausible until unit-level evidence is available.
- These are test branches, not confirmed causes for the seed case.

## Diagnostic Rules

- Decompose every multi-unit report into unit-specific identity, symptom, context, change, and evidence before common-cause reasoning.
- Treat `短路` and `堵转` as protection/diagnostic outputs, not physical root causes, until their definitions and measured failed boundaries are known.
- Repetition triggers a commonality screen; it does not prove batch or configuration causation.
- Capture parameters, wiring, alarms, dimensions, and as-found mechanical state before return, replacement, pulley work, or editing.
- Swap motor, cable, driver, profile, and mechanism/load one variable at a time and record whether the fault follows the unit or installation.
- Suspected pulley-removal damage requires method/force history, shaft dimension/runout/play, bearing/rotor drag, and drawing or known-good comparison.
- Close each unit with exact cause/correction and repeated no-load plus representative loaded operation; scope containment from proven commonality.

## Exclusion Checks

- Do not infer a batch or shared cause from multiple motors appearing in one report or photograph.
- Do not promote a supplier parameter comment without exact exports, mapping, correction, and A/B result.
- Do not infer abnormal shaft length, internal damage, common model, or causality from a post-removal workbench photo.
- Do not equate a short-circuit alarm with confirmed winding short before motor, cable, connector, driver, and configuration branches are separated.
- Do not equate a stall alarm with confirmed mechanical jam; electrical, profile, threshold, and load branches remain open.
- Do not prioritize CAN without mapped drive/CAN evidence.
- Do not treat manufacturer return, replacement recovery, or vendor opinion alone as root-cause or recurrence-prevention proof.

## Confirmed Examples

- `component-test-pt-0041`: original pixels confirm three differently labeled motors and pulley states. This supports a per-unit inventory and fault-isolation workflow, not a shared-cause conclusion.

## Unresolved Examples

- `component-test-pt-0041`: unit identity/model/lot, alarm semantics, parameter exports, electrical/mechanical measurements, commonality, manufacturer findings, and retest results are absent.

## Search Terms

`心流步进电机损坏3台`, `抛物电机`, `短路`, `堵转`, `无负载异响`, `电机配置参数异常`, `转子轴伸出量`, `拆卸同步带轮`, `寄回厂家`, `参数导出`, `相间电阻`, `绝缘`, `轴向间隙`, `径向跳动`, `故障跟随`, `共因门槛`.

## Specialist Routing

- `vision-media`: read original labels and visible shaft/pulley state; state what the post-removal photo cannot prove.
- `mechanical-structure`: measure shaft, bearing, pulley, fit, runout, alignment, handling method, and application drag.
- `hardware`: isolate winding, insulation, cable/connector, driver output/protection, current, and thermal branches.
- `embedded-software`: preserve and map alarm semantics, driver/controller profiles, firmware, motion settings, and protection thresholds.
- `can-bus`: conditional only after mapped CAN/drive traces are present; it is not a default first branch.
