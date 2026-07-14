# CS006 Fault Taxonomy

## Mantis Climb Power Feed

- `omniflow.cs006.mantis_climb_overtorque_rail_power_zero`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: loaded Mantis upward climb emergency-stops with `NODE402 OVERTORQUE` and following error while supercapacitor voltage drops.
  - Primary evidence: load/speed/direction, NXP overtorque/following-error log, capacitor voltage/current waveform, rail-power measurement, cabinet neutral, series-supply polarity, and post-fix retest.
  - Primary specialists: `mantis-handling`, `embedded-software`, `vision-media`.
  - Secondary specialists: `can-bus`, `boost-module`.
  - Knowledge: `knowledge/mantis-climb-overtorque-rail-power-zero.md`.

## Mantis Climb Motor Retrofit

- `omniflow.cs006.mantis_1000w_xinliu_retrofit_following_jitter`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: after retrofitting the CS006 Mantis climb motor from Weichuang to `1000w 心流电机`, vertical run at `1.5m/s`, acceleration `1.0m/ss`, reports following error / two-motor position desynchronization; lowering speed/acceleration to `0.5` still leaves abnormal jitter.
  - Primary evidence: retrofit context, `10:1` reducer ratio requirement, source-reported following error and desynchronization, QuickLook thumbnail of vertical Mantis test setup, and missing parameter/log evidence explicitly recorded.
  - Primary specialists: `mantis-handling`, `embedded-software`.
  - Secondary specialists: `can-bus`, `vision-media`, `boost-module`.
  - Knowledge: `knowledge/mantis-1000w-xinliu-retrofit-following-jitter.md`.

## Evidence Status

- Treat Mantis climb overtorque under load as a power-feed branch until rail power, neutral wiring, supply polarity, and supercapacitor voltage are checked.
- Treat Mantis motor retrofit following error/jitter as a parameter and synchronization branch until old/new motor specs, drive parameters, and paired motor positions are compared.
- Generic C134 Mantis load/tote rules do not replace CS006 rail-power evidence.
- `OVERTORQUE` and `following error` are drive symptoms; confirm whether they are caused by external supply collapse before replacing motor hardware.
