# Feeder Light Curtain Length Undermeasure Stop Outside

## Symptoms

- OmniSort / M123 feeder or loading module stops a package outside the light curtain or outlet boundary.
- Source or logs show package length measured much shorter than the actual physical package.
- The package may be soft, wrinkled, bag-like, semi-transparent, or otherwise irregular.
- Package tracking may stop before the normal `sensor_id: 0` / `ready to aboard shuttle` endpoint.
- `sort_conveyor` logs may contain `pkt len`, `abnormal trigger`, or `scan_trigger_on()` / `scan_trigger_off()` errors, but generic trigger errors require a control comparison.

## Fault Tree

1. Confirm and time-align the physical symptom before changing scheduler or shuttle logic.
   - In `m123-pt-0031`, full video decode shows the soft package stationary at the right-side outlet/light-curtain boundary from overlay `17:29:53` through the last frame at `17:29:59`.
   - Treat the source's `17:30:35` as a claim because it does not match the direct video/log window.
2. Compare the target package with immediate successful controls, not only a nominal length.
   - Packages 15-19 validate at `0.281372-0.375574m`; each reaches sensor 0 and emits `ready to aboard shuttle`.
   - Source text says target package 20 is physically about `0.30m`, while raw log records `0.186613m`, sensor 2 `0.168598m`, and sensor 1 `0.202229m`.
3. Follow the package to its terminal tracking gate.
   - Package 20 has no sensor-0 passage, `ready to aboard shuttle`, `LOADING_WAITING`, or lift-step completion before the log gap.
   - Package 21 starts at `17:29:58.218384` while package 20 is still visible at the stop position; do not infer successful ownership transfer from the next package starting.
4. Distinguish package-specific trigger evidence from background noise.
   - Package 20 alone in the immediate sequence has `abnormal trigger, sensor_id: 3, pkt len: 0.000000`.
   - `scan_trigger_on/off failed` also appears on packages 15-19, which complete normally; it is not a root cause by itself.
5. Branch on measurement formation before changing downstream behavior.
   - Check package opacity/shape, beam geometry/alignment, edge timing, debounce/filtering, sampling cadence, conveyor speed, and length conversion.
6. Then check how measured length and terminal-gate state drive stopping and handoff.
   - Prove whether stop distance trusts the short length or whether missing sensor-0/ready state leaves the package at the boundary.
7. Preserve the evidence boundary.
   - `sort_conveyor.log` jumps from `17:29:59.071087` to `17:40:14.029448`; no target-window CANopen IO or motor telemetry, raw IO waveform, config, code trace, or reproduction is available.

## Evidence Needed

- Case body and source screenshot showing physical stop position.
- Raw `sort_conveyor.log` lines for the same package number across sensors 3/2/1/0.
- Immediate successful packages through sensor 0 and `ready to aboard shuttle` for comparison.
- Exact stop-time log window covering the moment the package stopped outside the light curtain.
- Light-curtain IO waveform or sampled state transitions for each sensor.
- Conveyor speed, length-calculation parameters, debounce/filter config, and sensor alignment/calibration.
- Full-span video sampling plus original-resolution event/final frames showing package motion and final position.
- Reproduction with the same package and at least one control package of known length.

## Logs And Files To Inspect

- Case body: `cases/accepted/m123/0031-FxxlwxQ4uimW2akKbR8cOXt7nzg-2026-04-01-Mini-Plus-M123二号站点供包机包裹停止位置超出光幕.md`.
- Local images: `assets/m123-pt-0031/001-image-dbd465b94af6.jpg`, `assets/m123-pt-0031/002-image-38a1daf5971e.png`.
- Local video: `assets/m123-pt-0031/003-source-UdvLbLfaPoG7QyxWsNkcoPsLnce.mp4`.
- Local log bundle: `assets/m123-pt-0031/004-source-Lm20b2JQkoRMKRxNjSkcr13Dnkc.zip`.
- Search terms: `validation new package`, `package passed sensor_id`, `pack_num`, `pack_id`, `pkt len`, `abnormal trigger`, `scan_trigger_on`, `scan_trigger_off`, `warning loading_time`, `LOADING_WAITING`, `lift step`.
- Compare the exact target window with preceding packages; package IDs are reused elsewhere in long logs.

## Likely Causes

- Package shape/material or sensor geometry creates unstable beam blocking and a short effective trigger interval.
- Sensor 3 edge quality, alignment, debounce/filtering, or sampling is unstable.
- Conveyor speed or length conversion is wrong for the observed crossing interval.
- Stop-distance logic trusts the short measured length, or terminal tracking never reaches sensor 0/ready and leaves the package at the boundary.

## Exclusion Checks

- Do not diagnose shuttle dispatch or stale opposite-site state unless logs show parcel already on a shuttle or station reservation/dispatch loop.
- Do not diagnose MOXA, MQTT, or robot network faults without robot disconnect, broker discovery, or ping evidence.
- Do not diagnose CAN/power-cycle recovery from later heartbeat/PDO errors outside the package stop window.
- Do not make `scan_trigger_on/off failed` causal when immediate successful control packages show the same messages.
- Do not search globally for `pack_id: 20` without the target timestamp; package IDs are reused.
- Do not call the light curtain hardware failed from one screenshot; require repeated package-specific trigger evidence, IO waveform, or swap/calibration proof.
- Do not claim root cause from source annotations alone; match the screenshot values with raw log lines when available.

## Confirmed Examples

- `m123-pt-0031`: source reports a `~30cm` package. Raw log records `0.186613m`, `0.168598m`, and `0.202229m`, then lacks the normal sensor-0/ready endpoint. Full video review shows the soft package stopped from `17:29:53` through `17:29:59`; preceding packages 15-19 reach sensor 0 and ready despite generic scan-trigger errors.

## Unresolved Examples

- `m123-pt-0031`: final mechanism remains unresolved because the direct log ends at `17:29:59.071087`, source time differs, and no IO waveform, config, code trace, calibrated geometry, or repeated reproduction is available.

## Specialist Routing

- Start with `embedded-software` for package-tracking length calculation, state machine, and stop-position logic.
- Add `vision-media` to inspect package shape, physical stop position, and representative frames.
- Add `can-bus` only if motor/sensor node errors line up with the same package crossing window.
- Add `scheduler-traffic` only if station reservation, shuttle handoff, or package ownership evidence appears after the measurement issue is resolved.
