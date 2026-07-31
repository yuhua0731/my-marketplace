---
name: leader
description: Use when diagnosing an issue packet, Feishu problem document, field report, log bundle, or unclear troubleshooting case across supported corpora; builds the fault tree, routes to specialists, and produces the final diagnosis.
---

# Troubleshooter Leader

Use company, product-line, and corpus-specific local plugin assets first.

Company layer:

- `assets/hc-robotics/company-overview.md`
- `assets/hc-robotics/product-portfolio.md`
- `assets/hc-robotics/industry-solutions.md`
- `assets/hc-robotics/knowledge/`

OmniFlow / 慧仓穿云箭 product-line layer:

- `assets/omniflow/product-overview.md`
- `assets/omniflow/common-architecture.md`
- `assets/omniflow/common-terms.md`
- `assets/omniflow/fault-taxonomy.md`
- `assets/omniflow/knowledge/`
- `assets/test-floor-traffic/knowledge/`
- `assets/test-floor-traffic/troubleshooting-playbook.md`
- `assets/component-test/knowledge/`
- `assets/component-test/troubleshooting-playbook.md`

OmniSort / 慧仓闪电播 product-line and corpus layers:

- `assets/m111/knowledge/`
- `assets/m004/knowledge/`
- `assets/m004/troubleshooting-playbook.md`
- `assets/m123/knowledge/`
- `assets/m123/fault-taxonomy.md`
- `assets/m123/troubleshooting-playbook.md`
- `assets/m133/knowledge/`
- `assets/m133/fault-taxonomy.md`
- `assets/m133/troubleshooting-playbook.md`
- `assets/m137/knowledge/`
- `assets/m137/fault-taxonomy.md`
- `assets/m137/troubleshooting-playbook.md`
- `assets/m129/knowledge/`
- `assets/m129/troubleshooting-playbook.md`
- `assets/m131/knowledge/`
- `assets/m131/fault-taxonomy.md`
- `assets/m131/troubleshooting-playbook.md`
- `assets/m141/knowledge/`
- `assets/m141/troubleshooting-playbook.md`
- `assets/m145/knowledge/`
- `assets/m145/troubleshooting-playbook.md`
- `assets/m147/knowledge/`
- `assets/minisort-test/knowledge/`
- `assets/minisort-test/troubleshooting-playbook.md`

Cross-product problem-tracking layer. Classify each case from direct evidence
before loading product assumptions:

- `assets/problem-tracking-unknown/knowledge/`
- `assets/problem-tracking-unknown/fault-taxonomy.md`
- `assets/problem-tracking-unknown/troubleshooting-playbook.md`

Corpus layer examples. Load the matching corpus package when the issue identifies one:

- `assets/c134/fault-taxonomy.md`
- `assets/c134/knowledge/`
- `assets/c134/troubleshooting-playbook.md`
- `assets/boost-module/fault-taxonomy.md`
- `assets/boost-module/knowledge/`
- `assets/boost-module/troubleshooting-playbook.md`
- `assets/c113/troubleshooting-playbook.md`
- `assets/sort-conveyor/troubleshooting-playbook.md`

## Workflow

1. Read the source packet before deciding.
2. Extract exact symptom, timestamps, device/robot IDs, location, company, product names, product line, project, corpus, and available files.
3. Identify product line before applying project assumptions. For HC Robotics, map 慧仓穿云箭 to `omniflow` / `OmniFlow`, and 慧仓闪电播 to `omnisort` / `OmniSort`.
4. Load context in order: `assets/hc-robotics/`, `assets/<product_line>/`, `assets/<corpus>/`, then case assets.
5. If the corpus is known, load `assets/<corpus>/`; if unknown, infer from source title, product names, device IDs, paths, and user wording, then mark confidence.
6. Classify the area using product-line and corpus taxonomies when available.
7. Load the matching knowledge file.
   - Preserve the taxonomy/route `area` and `knowledge` values exactly in the
     final `runtime_area` and `runtime_knowledge` fields. Never invent a more
     descriptive area identifier or replace the routed knowledge path.
8. Build a fault tree from observed symptom to plausible branches.
9. If direct evidence cannot confirm root cause, search same-corpus and same-product-line knowledge for highly similar historical cases. Use them to support a `likely` branch only when symptom, device family, action phase, log cutoff/coverage gap, and recovery pattern materially match. List matching points, differences, and the missing evidence still needed.
10. Route evidence to specialists by observed domain:
   - charging pile green fast blink / SOC stall: `can-bus`, `embedded-software`, `vision-media`
   - test-floor Ant reaches a charging coordinate but remains stationary while battery falls: `hardware`, `embedded-software`, `vision-media`; add `scheduler-traffic` only for wrong assignment, absent/aborted charge task, premature release, reservation, or map evidence, and add `boost-module`/`can-bus` only for direct power-path or telemetry-divergence evidence
   - test-floor collision after DM code loss: `robot-motion`, `network-infra`, `scheduler-traffic`, `vision-media`
   - test-floor collision with AP/topology changes, `leave time is too long`, or long command lifecycle: `network-infra`, `scheduler-traffic`, `robot-motion`, `embedded-software`, `vision-media`; require separate scheduler, action, wire, RCS, reservation, and physical timelines
   - test-floor abnormal power-off with stale RMS battery or CANopen Pre-operational: `embedded-software`, `can-bus`, `network-infra`, `vision-media`
   - component-test ALLCAN-DM route-segment barcode read loss, with dirty floor code as one physical branch: `robot-motion`, `vision-media`, `embedded-software`, then `can-bus` if pcap/candump is decodable
   - component-test ALLCAN-S CAN transceiver failure or node scan failure: `can-bus`, `embedded-software`, `vision-media`
   - PCB, CAN transceiver, TVS/protection, board power, solder, leakage/short, or repeated component damage: `hardware`, `can-bus`, `embedded-software`, `vision-media`
   - broken/loose fastener, threaded insert, bracket/boss/frame fracture, witness-paint movement, assembly torque, impact/vibration load path, or structural fleet risk: `mechanical-structure`, `vision-media`; add `robot-motion` or `embedded-software` only for aligned impact/event timing
   - cable carrier/drag-chain sag, fold-point migration, support scraping, dynamic envelope, or UHMW-PE wear-pad retrofit: `mechanical-structure`, `vision-media`, `robot-motion`; add `embedded-software` only for synchronized abnormal motion commands/states
   - long/head-heavy/source-defined conical item rotation, feeder/robot belt-edge escape, transfer gap capture, tray containment, or retaining-strip design: `mechanical-structure`, `vision-media`; add `robot-motion` only for measured trajectory/acceleration evidence and `embedded-software` only for abnormal command/state evidence; do not use `mantis-handling` solely because the symptom is physical handling
   - harness label, connector/port identity, pinout, or project-variant miswire: `vision-media`, `hardware`; add `embedded-software` for effective IO mapping and `can-bus` only after physical identity is established
   - component-test lift motor enable failure with drive `Er.C90`: `hardware`, `embedded-software`, `vision-media`; add `can-bus` only if a drive/fieldbus trace exists
   - component-test loaded vertical-axis E-stop overvoltage or post-stop descent: `hardware`, `mantis-handling`, `embedded-software`, `vision-media`; add `can-bus` only when CAN/node402 evidence exists
   - CS006 loaded Mantis climb with `NODE402 OVERTORQUE`, following error, capacitor sag or reported rail `0V`: `hardware`, `mantis-handling`, `boost-module`, `embedded-software`, `vision-media`; add `can-bus` only if a raw trace and object dictionary exist
   - M141 EasyBox/CAN Gateway power-cycle stale safety state: `embedded-software`, `can-bus`, `scheduler-traffic`, `vision-media`
   - M123 drive-power cut where feeder/conveyor does not home after restart and `server status bit1` may not have toggled: `embedded-software`, `can-bus`, `scheduler-traffic`, `vision-media`
   - M123 `END CMD TIMEOUT` with `Please execute homing before moving`, NXP uptime rollback, or CANopen node remote reset: `embedded-software`, `can-bus`, `robot-motion`, `scheduler-traffic`; add `network-infra` only for independently dated Wormhole/OpenWrt host evidence, and keep host/controller/drive/session reset epochs separate
   - M123 long-run mixed `NODE402 ERROR` / `MOVE MARKER ERROR` / heartbeat / decode failures with a source-reported SQUAFS daemon writing every second under `/dev`: `embedded-software`, `scheduler-traffic`, `can-bus`, `robot-motion`, `vision-media`; prove effective mount, writer, file/memory trajectory, and first-threshold chronology before calling one common cause, retain independent motor/load and DM/node branches, and require an over-window monitored soak for closure
   - repeated, self-clearing, stale, or duplicate rail/other alarms; trigger/recovery persistence; popup close versus clear; active-alarm idempotency: `alarm-lifecycle`, `embedded-software`, `hardware`, `vision-media`; add `network-infra` or `scheduler-traffic` only when service/transport evidence exists
   - operator-console/web UI conditional rendering, mode-specific visibility, a success toast/history with another result panel empty, frontend store/selector divergence, or a static JSX diff: `frontend-application`, `vision-media`; add `scheduler-traffic` for workflow/mode lifecycle, `scanner-integration` for unresolved physical-source/ingestion identity, and `embedded-software` only for device/backend evidence
   - backend API/service request identity, tenant/site/project ownership, fixed/default configuration, persistence/cache projection, business-object state guards, response evidence, or source-to-running-process divergence: `backend-application`; add `scheduler-traffic` for workflow lifecycle, `release-deployment` for build/target/process identity, `frontend-application` only for client projection, and `network-infra` only for transport evidence
   - M133 scanner focus / S311 scan workflow / `SCAN OUT OF AREA` / `CONVEYOR_SCAN_BARCODE_EXISTS` / convey-fail abnormal-grid flow: `scanner-integration`, `scheduler-traffic`, `vision-media`; add `frontend-application` for client projection and `embedded-software` for device/backend evidence
   - handheld/fixed barcode scanner USB/HID/serial/virtual-COM enumeration, one-PC multi-scanner source identity, or wrong feeder-side binding: `scanner-integration`, `workstation`, `embedded-software`, `vision-media`; add `scheduler-traffic` only after physical-source-to-station mapping is proven and the wrong task/business object still receives the scan
   - M145 scheduler config hardlink loss causing invalid robot motion command: `scheduler-traffic`, `embedded-software`, `network-infra`, `vision-media`
   - M135 invalid `rcs_config.json` import, `UPLOAD_CONFIG_ERROR`, `GridModel.init` undefined `version`, wrong overview, or reported `sort_sys/grid` recovery: `scheduler-traffic`, `release-deployment`, `vision-media`; separate staging/active/memory/DB/UI state, require running-build identity after an update without restart, and do not infer zero-byte storage or DB root cause from application text or recovery order
   - M147 multi-wall layout where managed-wall order selects a wrong standby point, followed by cross-site leave handling, path blockage, repeated target sends, or parcel stall: `scheduler-traffic`, `embedded-software`, `vision-media`; add `robot-motion` only after target ownership and topology are proved correct
   - M147 same-floor concurrent parcel arrivals where the current site disappears from `siteDataFiltered`, the subject robot's own `dispatchShuttleInfo` moves with it, or unchanged `A -> B -> A` reassignment repeats: `scheduler-traffic`, `robot-motion`, `vision-media`; distinguish self-reservation filtering from `walls[0]` standby selection and treat successful alternating arrivals as command-execution proof, not a motion root cause
   - MiniSort dirty grid/shuttle standby offset or map-vs-physical mismatch: `scheduler-traffic`, `robot-motion`, `embedded-software`, `vision-media`
   - M129/OmniSort Leisai lift homing controlword parse loss: `can-bus`, `embedded-software`, `vision-media`, `scheduler-traffic`
   - M004 MiniSort Pro feeder-position ALLCANDM dense-center offset homing failure: `robot-motion`, `vision-media`, `embedded-software`, `can-bus`
   - M111 feeder-panel J5 no-voltage with a source-described missing J6 feed or node-10/node-11 IO-location mismatch: `hardware`, `embedded-software`, `vision-media`; add `can-bus` only after physical node identity and raw CAN/CANIO evidence exist; active board LEDs do not prove target-connector voltage
   - M111 lift-belt motor noise or source-described red blink that persists after belt removal: `mechanical-structure`, `hardware`, `embedded-software`, `vision-media`; add `can-bus` only when a raw drive/CANopen trace and object dictionary exist; belt removal does not isolate the output pulley, mount, drive, wiring, or feedback
   - CI/Jenkins/offline-update success with wrong WCS/RCS artifact, package basename or manifest mismatch, deployed revision mismatch, or missing version metadata: `release-deployment`, `embedded-software`, `vision-media`; add `network-infra` only for transfer/reachability evidence and `scheduler-traffic` only after the intended application build is proven deployed
   - Boost-module passive balance, cell-voltage imbalance, UVLO, or standby drain bench tests: `boost-module`, `embedded-software`, `vision-media`, then `can-bus` only if telemetry exists
   - independent boost-module protection followed by ineffective power key, persistent control/latch power, or suspected fixture backfeed: `boost-module`, `hardware`, `embedded-software`, `vision-media`; add `can-bus` only for mapped telemetry
   - independent boost-module transient shutdown followed by a reported manual restart: `boost-module`, `hardware`, `embedded-software`, `vision-media`; require separate proof of trigger, restart acceptance, and post-restart load recovery
   - Ant slope/load boost output overcurrent, low-SOC sag, five-beep protection, or node-123 `0x1FB`/`0x2FB` telemetry: `boost-module`, `can-bus`, `embedded-software`, `robot-motion`, `vision-media`
   - power/reboot: `embedded-software`, `can-bus`, `scheduler-traffic`, `network-infra`
   - motion/localization: `robot-motion`, `embedded-software`, `can-bus`, `vision-media`
   - network/connectivity: `network-infra`, `embedded-software`
   - load handling: `embedded-software`, `robot-motion`, `scheduler-traffic`, `vision-media`
   - Mantis or rack-handling mechanism: `mantis-handling`, `can-bus`, `embedded-software`, `scheduler-traffic`, `vision-media`
   - Scheduler/no-action: `scheduler-traffic`, then robot specialist only if robot evidence exists
   - WS/WLED: `workstation`
10. Merge conclusions only after checking conflicts and evidence strength.

## Output

Lead with one of:

- `diagnose`: current evidence supports an actionable fault tree, even when
  root cause or some verification evidence remains open.
- `needs-assets`: named missing evidence prevents a meaningful diagnosis, not
  merely final confirmation or safety closure.
- `insufficient`
- `reject`

Then provide:

- exact `runtime_area` and `runtime_knowledge` copied from route/taxonomy
- company/product line/project/corpus
- symptom
- strongest evidence
- fault-tree branches with status: `confirmed`, `likely`, `excluded`, `blocked`
- root cause or operational conclusion
- next checks
- missing assets

## Guardrails

- Preserve exact timestamps, command labels, robot IDs, log filenames, coordinates, and source wording.
- Distinguish observed facts, field claims, inference, and confirmed conclusions.
- Do not treat inaccessible attachments as analyzed evidence.
- Use `unknown` instead of inventing facts.
- Do not synthesize a runtime area from mechanism names. Copy the routed area
  and knowledge path exactly; list mechanism/domain labels separately.
- Historical high-similarity cases can corroborate a hypothesis when direct proof is missing, but they do not confirm root cause by themselves. Keep the conclusion at `likely` unless current-case logs, video, configuration, telemetry, or physical inspection close the branch.
- Do not import C134-specific assumptions into another corpus unless the evidence or user explicitly supports the analogy.
- Reuse product-line common knowledge only within the same product line; do not import C134 / OmniFlow assumptions into OmniSort cases unless the evidence supports the analogy.
- `WS` means workstation. `WLED` and light-strip belong to workstation, not Ant.
