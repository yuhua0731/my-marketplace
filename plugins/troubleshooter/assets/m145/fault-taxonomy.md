# M145 Fault Taxonomy

## CAN Gateway And IO Function Codes

- `omnisort.m145.can_gateway_function_code_compatibility_stop_button_display`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M145 overview otherwise renders but feeder emergency-stop/pause controls remain absent after a structurally populated relationship table is uploaded and services restart, often following CAN-gateway firmware/schema change.
  - Primary evidence: exact gateway firmware/schema version; raw before/after relationship rows; loader acceptance/effective config; service/frontend metadata payload; relationship node/channel/function/topic fields reconciled with physical IO semantics; post-fix screenshot and restart regression.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, and `vision-media`; add `can-bus` only for direct gateway communication or live IO-state evidence.
  - Knowledge: `knowledge/can-gateway-function-code-compatibility-stop-button-display.md`.

## Scheduler Configuration

- `omnisort.m145.scheduler_config_hardlink_invalid_motion_command`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: system starts and robot appears online, but robot does not move; map and physical position diverge; `END CMD TIMEOUT ERROR` follows.
  - Primary evidence: runtime `move_cmd payload` with impossible `speed`/`acc`/`dec`, normal visible scheduler config, process effective-config path/inode/precedence, and source-reported duplicate directories or lost hardlink.
  - Primary specialists: `scheduler-traffic`, `embedded-software`, `network-infra`, `vision-media`.
  - Knowledge: `knowledge/scheduler-config-hardlink-loss-invalid-motion-command.md`.

## Overview Geometry Rendering

- `omnisort.m145.overview_robot_width_scale_config_mismatch`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M145 overview page renders robot icons wider than slot/grid cells while the effective robot-width source and rendering transform are not yet proven.
  - Primary evidence: same-frame robot/slot geometry and zoom; target-project process-effective config provenance; robot model/preset; runtime geometry payload; slot/grid definition; renderer unit/axis/scale calculation. A config screenshot whose path names another project is an exclusion, not target-runtime proof.
  - Primary specialists: `scheduler-traffic`, `vision-media`, `embedded-software`.
  - Knowledge: `knowledge/overview-robot-width-scale-config-mismatch.md`.

## Mechanical Interference

- `omnisort.m145.throwing_baffle_drive_shaft_scrape`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M145 lift-module throwing-mechanism baffle or side guard scrapes the active drive shaft, wheel, or roller.
  - Primary evidence: marked fixed/rotating contact pair; calibrated static/dynamic clearance; full-cycle video; baffle slot position/torque; shaft/pulley axial position and runout; bearing alignment; drawing/BOM/tolerance stack; controlled before/after adjustment or notch-design validation. Visual near-overlap supports the branch but does not replace measurements.
  - Primary specialists: `mechanical-structure`, `vision-media`; add `robot-motion` only for synchronized speed/load/position dependence and `embedded-software` only for abnormal command/state evidence.
  - Knowledge: `knowledge/throwing-baffle-drive-shaft-scrape.md`.

- `omnisort.m145.drag_chain_sag_stainless_bracket_scrape`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M145 cable carrier folds/sags onto a lower stainless support near D door, causing scrape noise; a UHMW-PE wear pad may be proposed as the sliding interface.
  - Primary evidence: dynamic forward/reverse contact video, carrier/support measurements, bend radius/cable fill/fold-point travel, witness marks, installed drawing/material/fastening match, and endurance result. A handheld inspection and drawing alone do not prove repair.
  - Primary specialists: `mechanical-structure`, `vision-media`, `robot-motion`; add `embedded-software` only for synchronized abnormal motion commands or states.
  - Knowledge: `knowledge/drag-chain-sag-stainless-bracket-scrape.md`.

## Feeding Mechanical Parameters

- `omnisort.m145.lift_belt_coefficient_roller_diameter_small_parcel`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M145 minimum parcel advances but stops short of the robot/transfer endpoint, feeding appears to end early, or parcel-length measurement is biased while reported command/config and physical motion disagree.
  - Primary evidence: synchronized parcel-versus-belt motion; raw command/duration/stop trigger; effective coefficient/config; repeated aligned tachometer readings; motor RPM/current; reducer assignment/direction; roller/effective diameter; sensor timeline; cause-directed post-fix result. In `m145-pt-0166`, direct evidence confirms a stopped-short run and `35.525` versus `48.795 m/min` displays, not the proposed roller/coefficient root cause.
  - Primary specialists: `vision-media`, `embedded-software`, `scheduler-traffic`; inspect the complete command-to-parcel-displacement chain and preserve physical-speed, state/sensor, slip, and transfer-geometry branches until synchronized evidence separates them.
  - Knowledge: `knowledge/lift-belt-coefficient-roller-diameter-small-parcel.md`.

## Robot Body Status Light Assembly

- `omnisort.m145.status_light_strip_harness_heatshrink_warp`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: M145 robot-body status indicator strip first/last `1-3` LED beads are offset or not straight while sampled blue/green/red/amber/off response and continuity remain present.
  - Primary evidence: revision `183` source analysis names harness bending under the strip and overlong transparent heat-shrink; five current-source originals hash-match locally; three full-resolution images show sleeve/harness rework geometry; 13 distributed frames cover complete 12.467-second symptom and 5.27-second post-rework videos.
  - Evidence boundary: combined rerouting and sleeve resizing followed by a continuous straight powered band supports an assembly root-cause family, but unscaled media, simultaneous changes, no approved dimensions, and no endurance prevent per-change attribution or fleet closure.
  - Primary specialists: `mechanical-structure`, `hardware`, `vision-media`; do not use `workstation` without explicit workstation WLED/HLED context.
  - Knowledge: `knowledge/status-light-strip-harness-heatshrink-warp.md`.

## Evidence Status

- Treat UI config values as expected-state evidence, not proof of what the running scheduler read.
- Treat raw command payload as higher-value evidence than overview state when diagnosing no-move/timeout.
- Treat screenshot-only filesystem conclusions as provisional until path/inode checks or raw deployment logs confirm them.
- Treat runtime/visible value divergence as proof of effective-config mismatch, not automatic proof of hardlink loss; preserve cache, precedence, parser, unit-conversion, and initialization branches until file identity is established.
- Treat scheduler ACK as receipt only; require status/position progression and `END_COMMAND_EVENT` before claiming motion completion.
- Treat overview geometry screenshots as display/config evidence only; prove renderer root cause with raw config, frontend payload, and scale calculation.
- Treat old function-code names as firmware-version-dependent; a relationship table that looks structurally complete can still fail after CAN gateway firmware upgrade.
- Treat successful upload and service restart as delivery attempts, not proof that the intended file/schema became effective or semantically bound.
- Treat relationship channel strings and physical DI addresses as separate identifiers until the gateway schema defines their mapping.
- Treat counterintuitive function-code names and Chinese descriptions as evidence of possible schema drift; do not invent corrected code names.
- Treat missing feeder stop/pause buttons as a config/schema/effective-runtime binding branch before blaming frontend rendering or CAN wiring.
- Treat source-reported recovery after modifying function codes as operational evidence, not durable closure without corrected rows, loader acceptance, restored-control screenshot, and restart regression.
- Treat lift-module baffle/drive-shaft scrape as a local mechanical-envelope problem; do not merge it with drag-chain scrape or belt-speed coefficient cases.
- Treat a close static photo as strong evidence of small clearance, but still require witness marks, measured clearance, or cycle video before prescribing part changes.
- Treat drag-chain scrape as a dynamic mechanical-envelope problem; do not prove clearance from a static photo alone.
- Treat unclear video contact frames as an evidence gap, not as confirmed root-cause detail.
- Treat a UHMW-PE pad as a sacrificial interface mitigation, not automatic proof that carrier length/routing is acceptable or that the repair passed endurance.
- Treat equal command or equal configured lift/feeder coefficients as source/config claims, not proof of physical equivalence; trace effective config, RPM, reducer, roller radius, belt speed, and parcel displacement.
- Treat `35.525` versus `48.795 m/min` as a confirmed displayed-value pair only; prove synchronized measurement conditions before assigning the 27.2% difference to hardware or control.
- Treat a reported `φ38` to `φ30` roller change as a high-priority branch, not confirmed root cause; `30/38` does not fully close the observed `35.525/48.795` ratio.
- Treat a stationary parcel as ambiguous until belt motion, drive state, sensor/state-machine stop, slip, and transfer geometry are independently observed.
