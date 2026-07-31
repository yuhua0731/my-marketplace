# CS006 Fault Taxonomy

## Mantis Climb Power Feed

- `omniflow.cs006.mantis_climb_overtorque_rail_power_zero`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: loaded Mantis upward climb emergency-stops with `NODE402 OVERTORQUE` and following error while supercapacitor voltage drops.
  - Primary evidence: load/speed/direction, NXP overtorque/following-error log, named-probe capacitor and rail voltage/current, cabinet neutral/reference, series-supply topology/polarity, pickup/module-input measurement, and same-condition post-fix retest.
  - Primary specialists: `hardware`, `mantis-handling`, `boost-module`, `embedded-software`, `vision-media`.
  - Secondary specialist: `can-bus` only when a raw trace and object dictionary exist.
  - Knowledge: `knowledge/mantis-climb-overtorque-rail-power-zero.md`.

## Mantis Dual-Climb Motor Retrofit And Synchronization

- `omniflow.cs006.mantis_1000w_xinliu_retrofit_following_jitter`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: after a climb motor/encoder/drive retrofit, vertical motion reports following error or left/right position desynchronization; lowering speed/acceleration may remove the fault while leaving jitter.
  - Primary evidence: old/new motor-drive-encoder specifications, effective left/right parameter readbacks, physical displacement-per-count checks, synchronized paired target/actual/current/torque/status traces, exact load/profile/build identity, full-timeline media review, and a same-condition closure matrix.
  - Evidence boundary: an unchanged `10:1` reducer ratio does not prove compatible electronic gearing or control; handheld video does not measure synchronization or vibration; `已解决` remains a source claim without the exact change and retest.
  - Primary specialists: `mantis-handling`, `embedded-software`, `can-bus`, `hardware`.
  - Secondary specialists: `mechanical-structure`, `vision-media`, `release-deployment`; `boost-module` only after synchronized rail/DC-link evidence indicates an energy-path branch.
  - Knowledge: `knowledge/mantis-1000w-xinliu-retrofit-following-jitter.md`.

## Evidence Status

- Treat Mantis climb overtorque under load as an energy-path branch until each supply, combined output, cabinet output, rail, pickup, module input and supercapacitor/DC link are measured under the failing motion. Capacitor sag alone does not prove rail `0V`.
- Treat Mantis motor-retrofit following error/jitter as an end-to-end mapping, effective-parameter, loop-stability, dual-axis synchronization, mechanical-load-sharing, electrical-integrity, and deployment branch until synchronized evidence separates them.
- Generic C134 Mantis load/tote rules do not replace CS006 rail-power evidence.
- `OVERTORQUE` and `following error` are drive symptoms; confirm whether they are caused by external supply collapse before replacing motor hardware.
