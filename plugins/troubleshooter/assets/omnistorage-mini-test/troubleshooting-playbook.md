# Omnistorage Mini Test Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, or low voltage without a charger context: embedded-software first, then direct power/CAN/network evidence.
- Robot stationary at a charging coordinate while battery falls: hardware contact/power and embedded telemetry first, then vision-media; scheduler and boost/CAN remain evidence-conditional.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## RCS Work-Mode And Preset-Plan Coupling

Knowledge file: `docs/omnistorage-mini-test/knowledge/rcs-work-mode-preset-plan-coupling.md`

### First Checks

1. Establish the exact sequence and state domains.
   - Record the old and requested work mode, manually selected preset, final persisted preset, runtime mode, and every displayed label.
   - Do not treat the work-mode page and runtime overview as the same state domain without field/API evidence.
2. Load the applicable coupling contract before diagnosing a defect.
   - In `omnistorage-mini-test-pt-0043`, the source discussion says this behavior is an intentional customer-requested feature.
   - It explicitly confirms that selecting `标准模式` automatically selects `生产模式`.
   - Bind that mapping to product build, site/customer configuration, and feature flag; do not assume it is universal.
3. Correlate the coupled transition.
   - Preserve site, version, feature flag, user command, transaction/config revision, policy decision, old pair, persisted pair, runtime pair, UI refresh, and final labels.
   - A success toast proves only command/workflow completion.
4. Check atomicity and rollback.
   - Both state domains must commit together or both return to the previous consistent pair.
   - Partial persistence, delayed publication, stale cache, or one-field rollback is a defect even when the intended mapping is correct.
5. Check operator disclosure.
   - Confirmation should state the resulting preset/runtime mode before commit.
   - Ambiguous `当前模式` labels should identify their state domain.
6. Enter the display/state defect branch only after contract comparison.
   - If authoritative policy, persisted state, runtime state, and displayed labels disagree, inspect wrong enum mapping, stale refresh, cache/version drift, and cross-service publication.

### Evidence

- Authoritative work-mode-to-preset-plan mapping table with product version, site/customer scope, and feature flag.
- RCS request/response and one correlated transaction/config revision across policy selection, persistence, runtime application, publication, and UI refresh.
- Before/after snapshots for work mode, preset plan, runtime mode, and each UI field.
- Failure and rollback evidence when either state-domain update fails.
- Source code/change record, deployed build identity, and exact post-deployment replay.
- Matrix tests for every mapping plus refresh, restart, duplicate command, delayed event, stale cache, partial failure, and rollback.

### Exclusions

- Do not diagnose scanner/RFID first merely because the selected preset contains `不扫码`.
- Do not call `生产模式` a display defect solely because `上包不扫码模式[测试模式2]` was selected earlier; a later work-mode command may intentionally replace it.
- Do not collapse work mode, preset plan, runtime mode, and display label into one field; model them separately, then apply the verified coupling.
- Do not generalize the source discussion to every product version, site, or feature flag.
- Do not treat success messages as proof of atomic persistence, runtime application, or UI consistency.
- Do not claim a fix: no implementation change, deployment identity, or exact replay is available.

### Examples

- `omnistorage-mini-test-pt-0043`: a 27.19-second recording directly shows successful selection of no-scan test mode 2, successful work-mode selection of standard mode, and a later runtime overview showing production mode. The current-source solution image says the result is not a bug, confirms that standard mode automatically selects production mode, and explains that two operations were merged into one.

- `omnistorage-mini-test-pt-0043`: the complete coupling matrix, product/version/site scope, authoritative runtime field meanings, API/state trace, failure/rollback behavior, implementation, deployment, and exact replay remain unavailable. The standard-mode confirmation does not disclose the production-mode side effect.
