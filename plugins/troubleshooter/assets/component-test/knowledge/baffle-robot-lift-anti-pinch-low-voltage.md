# Baffle Robot Lift Anti-Pinch And Correlated Motor Alarm

source_set: `component-test-pt-0080`
case_count: 1 baffle robot / lift collision case with UI screenshots, hardware alarm screenshot, physical photo, and CCTV playback
status: runtime routing rules for lift anti-pinch stops correlated with an unresolved shuttle hardware alarm

## Symptoms

- A baffle robot or shuttle collides with, interferes with, or enters the travel envelope of a lift.
- The lift reports anti-pinch vehicle protection while moving, for example `D端提升机移动时防夹车触发`.
- The robot reports a hardware/CAN alarm in the same window.
- Example `component-test-pt-0080`: source text says I39B71S hit the rising-end lift; the UI shows `D端提升机移动时防夹车触发` at `2026-04-02 11:35:06`, while the hardware alarm screenshot shows `I39B71S`, `2026-04-02 11:35:08`, `SHUTTLE CAN ERROR 12577`. The source maps `12577 -> 0x3121` and calls it main-motor low voltage, but the available assets do not contain the exact vendor alarm table needed to verify that semantic label.

## Fault Tree

1. Establish the physical sequence first.
   - Align CCTV/video, lift UI, robot alarm, robot motion, and lift position records; measure clock offsets before ordering events from different systems.
   - In this case anti-pinch is recorded at `11:35:06`, CCTV shows rapid convergence and perspective overlap at `11:35:07-08`, and the robot alarm row is at `11:35:08`.
2. Correlate robot hardware alarm with lift protection.
   - If a robot alarm occurs within seconds of lift protection, retain drive/power, interlock/motion, and mechanical/sensor branches until synchronized evidence orders them.
   - A later alarm row does not prove that a drive fault initiated the physical interference; it may be cause, consequence, or collateral behavior.
3. Decode the hardware alarm but keep raw evidence limits explicit.
   - Source analysis states `SHUTTLE CAN ERROR 12577` maps to `0x3121` and calls it main-motor low voltage.
   - Without the exact drive/firmware alarm table, do not assign low-voltage, overvoltage, or another vendor meaning to `0x3121`.
   - Without raw CAN/NXP/controller and voltage evidence, the alarm does not prove whether a drive/power event preceded or followed physical interference.
4. Test the source's power hypotheses rather than accepting them.
   - Inspect main-motor power cable seating and cable movement while measuring voltage and drive state.
   - Measure motherboard output under the event load and preserve before/after evidence.
   - A loose cable or abnormal motherboard output remains a hypothesis until manipulation, measurement, repair, and repeatable retest agree.
5. Separate lift anti-pinch from robot motion root cause.
   - The lift anti-pinch event may be a protection response to physical interference, not the initiating failure.
   - If motion logs show the robot was commanded into the lift envelope, route to scheduler/traffic or motion planning.
   - If vendor-decoded drive/power logs show a fault before interference, route to CAN/embedded/power.

## Evidence Needed

- UI event screenshot with exact anti-pinch event text and timestamp.
- Robot hardware alarm screenshot or log with robot ID, timestamp, alarm name, and alarm code.
- CCTV/video around at least 30 seconds before and after the anti-pinch event.
- Raw robot/NXP/CAN and lift PLC/interlock logs around the event, including motor voltage, controller voltage, CAN state, robot position, lift height, and sensor state.
- Exact vendor alarm table for the installed drive and firmware.
- Physical inspection photos of motor power cable, connector, motherboard output, lift channel clearance, and anti-pinch sensor.
- Repair or retest evidence after tightening cable, replacing cable/connector, or checking motherboard output.

## Logs And Files To Inspect

- Search terms: `D端提升机移动时防夹车触发`, `防夹车`, `上升端提升机`, `I39B71S`, `SHUTTLE CAN ERROR 12577`, `12577`, `0x3121`, `主电机`, `电压低`, `供电线松动`, `主板供电输出异常`.
- UI/event records around `2026-04-02 11:35:06`.
- Robot hardware alarm records around `2026-04-02 11:35:08`.
- CAN/NXP logs for motor voltage and state transitions if available.
- CCTV frames covering the robot position in the lift aisle before, during, and after the anti-pinch event.

## Likely Causes

These are investigation branches, not confirmed or probability-ranked causes.

- Robot/lift occupancy or motion interlock allowed both assemblies into the shared envelope.
- Mechanical clearance, guide, lift geometry, or sensor-target behavior caused real anti-pinch actuation.
- Robot drive, controller power, cable, or motherboard output fault altered motion before interference.
- Collision or protective stop produced a secondary hardware/CAN alarm.
- Sensor false trigger remains open only if synchronized position and clearance evidence excludes physical interference.

## Exclusion Checks

- Do not treat `D端提升机移动时防夹车触发` as the root cause by itself; it may be a protection result after physical interference.
- Do not conclude motor low voltage caused the collision unless voltage/CAN evidence precedes the physical interference.
- Do not assign any named vendor fault to `0x3121` without the exact alarm table for the installed drive/firmware.
- Do not classify as Ant localization only because the source mentions a collision; require DM/pose/path evidence before using DM-code or localization branches.
- Do not replace the lift anti-pinch sensor before checking robot power alarm timing and physical interference.
- If raw CAN/NXP logs are missing, keep CAN state-transition analysis open.

## Confirmed Examples

- `component-test-pt-0080`: source text says that after CS002 ran for a period, baffle robot `I39B71S` hit the rising-end lift at `11:35`, triggering anti-pinch protection and stopping equipment. UI screenshot shows the protection at `11:35:06`; hardware screenshot shows `SHUTTLE CAN ERROR 12577` at `11:35:08`. CCTV shows rapid convergence and perspective overlap at monitor time `11:35:07-08`, but the exact contact point is occluded.

## Unresolved Examples

- `component-test-pt-0080`: the source's `12577 -> 0x3121 -> low voltage` mapping and cable/motherboard hypotheses are unverified. Raw CAN/NXP/lift interlock logs, official alarm semantics, voltage traces, clearance/sensor measurements, wiring inspection, repair evidence, and repeated post-action retest are absent.

## Operational Conclusion

- Physical convergence, anti-pinch protection, and a near-window robot alarm are supported. The initiating root cause and permanent fix are not confirmed.
- First synchronize the physical, interlock, motion, and drive/power timelines. Keep the hardware alarm's vendor meaning unnamed until the exact alarm table is available.

## Specialist Routing

- `vision-media`: CCTV sequence, robot/lift physical position, lift channel clearance, visible collision or obstruction.
- `can-bus`: `SHUTTLE CAN ERROR 12577`, `0x3121`, motor low-voltage and CAN state timing if raw frames/logs are available.
- `embedded-software`: robot hardware alarm mapping, motor fault handling, controller state around low-voltage.
- `robot-motion`: only if command/pose logs show the robot was routed into the lift envelope or failed to clear it.
- `scheduler-traffic`: only if task allocation or lift/robot interlock timing caused both devices to occupy the same space.
