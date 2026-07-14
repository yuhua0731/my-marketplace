# Mantis 1000W Xinliu Retrofit Following Error And Jitter

## Symptoms

- CS006 Mantis climb motor was retrofitted from Weichuang to `1000w 心流电机`.
- Reducer ratio remains `10:1`, but code/drive adaptation is required.
- Vertical movement at `1.5m/s`, acceleration `1.0m/ss`, reports climb-motor following error and two climb motors are not synchronized.
- Reducing speed and acceleration to `0.5` still leaves abnormal vertical jitter.

## Fault Tree

1. Confirm retrofit scope before diagnosing a generic overload.
   - Preserve old/new motor model, reducer ratio, encoder resolution, drive parameters, wiring, and code branch.
   - `10:1` reducer ratio compatibility does not prove control compatibility.
2. Compare motor/drive parameterization.
   - Check electronic gear ratio, encoder direction/resolution, motor current/torque limits, speed/position loop gains, acceleration/deceleration, jerk profile, and following-error threshold.
3. Inspect paired-motor synchronization.
   - Capture actual/demand positions for both climb motors in the same timestamp window.
   - If positions diverge at high speed and still jitter at low speed, inspect dual-motor synchronization controller and mechanical load sharing.
4. Keep power-feed and mechanical branches as exclusions.
   - Rail power/capacitor voltage must still be measured, especially for upward climb.
   - Mechanical rail, chain, guide, coupling, or backlash issues need visual/current evidence before becoming primary.

## Evidence Needed

- Raw NXP/node402/dual402/CAN logs around the following error.
- Drive parameter dump before and after 1000W Xinliu adaptation.
- Weichuang vs Xinliu motor and encoder specs, rated torque/current, inertia, pole pairs, and gear ratio confirmation.
- Paired motor actual/demand positions, velocity, current/torque, and following error during vertical motion.
- Video or frame sequence showing the abnormal jitter.
- Rail/supercapacitor voltage and current during the same vertical motion.
- Same-condition retest after parameter/tuning changes.

## Logs And Files To Inspect

- `cases/needs-assets/cs006/0003-AzSjwtT20id9KokT25jcCmRkn0d-2026-04-01-CS006-003-螳螂爬升电机改造为-1000w-心流电机后运行异常.md`
- `assets/cs006-pt-0003/001-source-HhC1b0OsbovfQNxMUtUcTfstnKe.mp4`: local MP4; metadata duration `17.367s`, `540x960`.
- `training/cs006/evidence-frames/cs006-pt-0003/001-source-HhC1b0OsbovfQNxMUtUcTfstnKe.mp4.png`: QuickLook thumbnail of the CS006 vertical climb test setup.
- Search terms: `1000w 心流电机`, `伟创电机`, `代码适配`, `减速比 10:1`, `1.5m/s`, `1.0m/ss`, `0.5`, `跟随报错`, `位置不同步`, `异常抖动`.

## Likely Causes

- New Xinliu motor/drive parameters were not fully matched to the Mantis climb mechanism and dual-motor synchronization model.
- Electronic gearing or encoder scaling mismatch causes actual/demand position divergence.
- Loop gain, current limit, acceleration/jerk profile, or following-error threshold remains tuned for the old motor.
- Mechanical load sharing or backlash may amplify control mismatch, especially during vertical movement.

## Exclusion Checks

- Do not assume `10:1` reducer ratio alone means retrofit compatibility.
- Do not route to `rail_power_zero` without rail/capacitor voltage or cabinet wiring proof.
- Do not classify jitter as mechanical jam without video/current/inspection evidence.
- Do not treat lowering speed/acceleration to `0.5` as a complete fix when jitter persists or the audit requirement is higher.
- Do not replace the motor before comparing parameters, logs, and synchronization evidence.

## Confirmed Examples

- `cs006-pt-0003`: CS006-003 met Mantis 2.5 climb/horizontal `10:1` reducer ratio requirements, but the climb motor had been changed from Weichuang to `1000w 心流电机`. After code adaptation, vertical running at `1.5m/s`, acceleration `1.0m/ss`, produced climb-motor following error and two-motor position desynchronization. After torque analysis, reducing speed and acceleration to `0.5` still produced abnormal jitter. Local QuickLook thumbnail confirms the vertical Mantis test setup, but dynamic video details are not decoded locally.

## Unresolved Examples

- `cs006-pt-0003`: no raw drive/CAN logs, parameter dump, motor spec comparison, torque calculation, voltage/current waveform, decoded video frame sequence, or final retest result is local.

## Specialist Routing

- `mantis-handling`: climb mechanism, retrofit physical compatibility, reducer ratio, load sharing, jitter observation.
- `embedded-software`: motor parameter adaptation, dual-motor synchronization, position/velocity loop tuning.
- `can-bus`: node402/dual402 drive state, fault frames, parameter SDO/PDO dump.
- `vision-media`: video review of vertical jitter and physical test setup.
- `boost-module`: only if voltage/capacitor data suggests power-feed collapse.
