# ALLCAN-DM SD-Card Update Interrupted By Power-Baseboard Secondary Power-On

source_set: `component-test-pt-0056`
case_count: 1 reviewed ALLCAN-DM update/power-sequencing case
status: evidence-bounded runtime guidance; source reports the restart mechanism but provides no waveform, log, or successful repair proof

## Symptoms

- G楼 or C144 Mantis 3.0 uses an SD card to update ALLCAN-DM.
- Source reports a power-baseboard secondary power-on after whole-machine power-on.
- Source reports DM restarting and programming becoming abnormal.
- The exact failed update stage and post-interruption image state are unknown.

## Fault Tree

1. **DM rail or reset instability during the update window**
   - Measure rail dropout/dip, current transient, reset assertion, and boot reason.
2. **Baseboard power-command/state sequencing overlaps the update**
   - Align whole-machine power-on, autonomous secondary event, explicit commands, settle time, and update stages.
3. **Watchdog, bootloader, or application restart without rail loss**
   - A source-reported restart does not identify the electrical or software reset path.
4. **Firmware package, SD card, or stage-specific update failure**
   - Compare package/card hashes and stage markers only after power/reset is proven stable.
5. **Interrupted-update recovery**
   - Use supported recovery, clean rewrite, verify/readback, cold boot, and runtime acceptance.

## First Checks

1. Identify the stage: card detection, bootloader entry, erase, program, verify/readback, reset/first boot, or runtime.
2. Capture DM input rail, current, reset, boot reason, and baseboard state on one timeline from whole-machine power-on through verify completion.
3. Require a defined settle interval and suppress autonomous baseboard power events throughout the update window.
4. If using external 24V, disable and isolate the baseboard output; verify polarity, voltage/current limit, required ground reference, and no backfeed before connecting it.
5. After interruption, recover and cleanly rewrite, verify image/hash/version, cold boot, check communication/function, and repeat the update.

## Diagnostic Rules

- Do not translate `DM会被重启` into measured power loss. Keep rail, reset-line, watchdog/boot, and command-sequencing branches separate.
- A stable static 24V reading does not prove update-window stability; capture the secondary event dynamically at DM input.
- External update power is not a benign workaround when two sources can be active. Isolate the original feed and prevent reverse current/backfeed.
- Baseboard-command control is sufficient only when command acknowledgement, actual output state, settle window, and absence of autonomous secondary events are demonstrated.
- Deprioritize firmware image or SD-card content only after power/reset stability is proven; retain package/card A/B until then.
- The case remains unresolved because the source gives no successful retest, final procedure, or permanent design change.

## Evidence Needed

- DM rail/current/reset waveform and reset/boot reason across the secondary power event.
- DM bootloader/update log with exact stage, progress, failure code, and readback result.
- Power-baseboard command/state trace and guaranteed update settle window.
- Board revision, firmware package/image hash, SD-card identity, and procedure revision.
- External-supply wiring record proving baseboard-feed isolation, polarity, current limit, reference, and no backfeed.
- Same-unit A/B test, interrupted-update recovery, cold-boot/runtime acceptance, and repeated-update result.

## Logs And Files To Inspect

- Power-baseboard state/command log and DM boot/update/reset-reason log.
- Oscilloscope or recorder capture of DM input rail, current, and reset.
- Firmware manifest, image hash/version, SD-card hash, board revision, and update procedure.
- Search terms: `ALLCAN-DM`, `SD卡`, `电源底板`, `二次上电`, `DM会被重启`, `外接24V`, `secondary power-on`, `DM reset during flashing`, `power sequencing`, `backfeed`, `erase`, `program`, `verify`.

## Likely Causes

- Highest-priority branch: the update lacks a guaranteed stable DM power/reset window around the baseboard secondary event.
- Competing branches remain rail dropout, reset assertion, watchdog/boot behavior, or baseboard command/state sequencing.
- Firmware package and SD card remain open secondary branches; the source does not prove either good or bad.

## Exclusion Checks

- Do not route to ALLCAN-DM floor-code/no-read diagnostics without navigation evidence.
- Do not route to ALLCAN-LED J-Link/DLL/verify diagnostics; this is DM SD-card update and power/reset sequencing.
- Do not diagnose CAN from the intake label alone; require bus-specific command or communication evidence.
- Do not call external 24V safe without feed isolation and backfeed checks.
- Do not call either workaround effective, the image corrupted, or the case fixed without direct evidence.

## Confirmed Examples

- `component-test-pt-0056`: current Feishu revision `146` names G楼 and C144 Mantis 3.0, ALLCAN-DM SD-card update, a source-reported baseboard secondary power-on/DM restart, two cumbersome workaround descriptions, and `暂时无法完全解决`. These are source claims, not measured electrical findings.

## Unresolved Examples

- `component-test-pt-0056`: no source-visible assets; missing electrical capture, update/reset logs, package/card identity, safe external-supply wiring proof, workaround A/B result, recovery acceptance, and permanent fix.

## Specialist Routing

- Start with `embedded-software` for exact update stage, bootloader state, reset reason, recovery, and image/readback acceptance.
- Add `hardware` for rail/current/reset capture and external-supply isolation/backfeed safety.
- Add `mantis-handling` for safe Mantis access and repeatable field-update sequencing.
- Add `can-bus` only when baseboard commands or DM communication have bus-specific evidence.
- Add `vision-media` only when original wiring, scope, indicator, or procedure media exists.
