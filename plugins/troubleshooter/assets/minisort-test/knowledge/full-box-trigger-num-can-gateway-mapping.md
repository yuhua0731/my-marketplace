# Full Box Trigger Number CAN Gateway Mapping

## Symptoms

- Mini Plus / MiniSort full-box trigger configuration loads for minutes.
- Wall trigger count is absent, transparent, or shown as not imported.
- Editing a count spins for minutes and fails without a useful popup.
- Central-control logs repeatedly query `FullWatcherTriggersNumber` and may
  report `PUBLISH_FAIL_MAX_RETRY_TIMES_EXCEEDED`.
- After configuration changes, related application mappings can report
  `responseTopicHookQueueMap not found`.

## Contract Boundaries

- `/FullWatcherForBox/<wall-bin>` reports a sensor's full-box state.
- `/FullBoxTriggersNumber/<wall-bin>` carries the editable number of sensors
  required to declare full box.
- A working watcher topic does not prove trigger-count configuration works.
- In the corrected Mini Plus schema, trigger-count `Physical Location ID`
  values end in `-trigger-num`, for example
  `WALL-A-0-1-trigger-num`.
- The corresponding MQTT topic does not carry that suffix, for example
  `/FullBoxTriggersNumber/WALL-A-0-1`.

Do not copy the suffix blindly between schema identity and runtime topic.

## Fault Tree

### 1. Central UI And Request Orchestration

- Measure request count, timeout, retry interval, and whether requests are
  serialized. Per-sensor retries can accumulate into minute-scale page load.
- Preserve the first request, last retry, final result, and user-visible error.
- A transparent card is a state-loading symptom, not by itself a styling bug.

### 2. Source Configuration Schema

- Compare watcher-state rows and trigger-count rows separately.
- For every wall/bin, verify the trigger-count row has the expected function,
  `-trigger-num` Physical Location ID, and unsuffixed MQTT topic.
- Compare against the product/project schema version; do not infer the
  pre-fix row from a corrected workbook.

### 3. CAN Gateway Mapping Generation

- Regenerate mapping from the reviewed source configuration.
- Verify representative topic, node, OD index, and sub-index identities, not
  only aggregate row counts.
- Capture generation errors and the generated output from the event-aligned
  gateway version/configuration.
- Historical topic/OD rows prove only that a mapping shape once existed; they
  do not prove the current project state.

### 4. Central Import And Runtime Registration

- Reimport the matching allCan configuration only after gateway generation is
  known good.
- Verify exact request topic, response topic, correlation/hook registration,
  payload, timeout, and final response.
- `responseTopicHookQueueMap not found` is an application registration or
  mapping-state signal. It is not evidence of IP, broker, or physical network
  failure without connectivity symptoms.

### 5. Physical And Interlock Collateral

- Align wall/door identity before combining a door failure with the full-box
  branch.
- When a lock request returns `DOOR_IS_OPENED`, verify the door-state sensor,
  cart-in-position state, and actual door before replacing lock hardware.
- Urgent-stop failures observed in the same screenshot remain separate until
  a shared timestamped cause is shown.

## Likely Causes

- Source schema and CAN-gateway generation do not agree on the
  `FullBoxTriggersNumber` identity contract.
- Central allCan import or runtime response-hook registration remains stale
  after only part of the mapping chain is refreshed.
- Serialized timeout/retry behavior amplifies a missing mapping into a
  minute-scale UI wait.

These are ordered diagnostic branches. Without before-fix and event-aligned
runtime evidence, they are not independently confirmed root causes.

## Diagnostic Sequence

1. Reproduce once and record wall/bin, operation, first request, last retry,
   and final UI result.
2. Compare `FullWatcherForBox` and `FullBoxTriggersNumber` source rows.
3. Validate `-trigger-num` only on trigger-count Physical Location IDs.
4. Generate gateway mappings and inspect representative identities plus
   generation diagnostics.
5. Import the matching allCan configuration into central control.
6. Query and edit one trigger count while recording request/response hooks and
   MQTT payloads.
7. Trigger the same full-box condition and capture the resulting MQTT/state
   transition.
8. Repeat after restart or redeploy to prove the mapping is durable.

## Logs And Files To Inspect

- Before/after workbook rows for both watcher state and trigger count.
- Gateway version/config identity, mapping-generation diagnostics, and
  generated topic/node/OD/sub-index output.
- Central allCan import record and mapping/relationship consistency report.
- Central request/response, timeout/retry, and response-hook registration
  logs for one wall/bin.
- Broker or packet evidence only when a connectivity branch is suspected.
- Door-state, cart-in-position, lock command, and physical-door evidence when
  lock failures are present.

## Evidence Needed

- Before/after configuration rows or an exact schema diff.
- Gateway version/config identity and event-aligned mapping-generation output.
- Representative mapping identities and aggregate consistency checks.
- Raw central-control request, response, retry, and hook-registration logs.
- Final MQTT proof for both query/edit and actual full-box triggering.
- Same-condition post-fix regression after restart/reimport.

Count equality, workbook correction, successful import, or a route hit is not
runtime closure by itself.

## Exclusion Checks

- Do not route this to workstation WLED/HLED from a stale module label.
- Do not call it frontend styling while import/query state is incomplete.
- Do not use watcher-state success as trigger-count success.
- Do not treat mixed-year or non-event-aligned gateway logs as fix proof.
- Do not classify missing response-hook registration as network outage without
  broker reachability, disconnect, latency, or packet evidence.
- Do not call `ELECTROLOCK_LOCK_FAIL` a mechanical lock fault when the same
  response says `DOOR_IS_OPENED`.
- Do not close after editing XLSX or matching table counts; require runtime
  request/response and trigger evidence.

## Confirmed Examples

`minisort-test-pt-0053` showed minute-scale page loading, missing imported wall
counts, and a silent A0 edit failure. Corrected A/B-0 and A/B-3 workbooks each
contain 40 watcher rows and 40 trigger-count rows with systematic
`-trigger-num` Physical Location IDs. The source attributes the failure to the
missing suffix and missing gateway support, then reports recovery after gateway
configuration change and mapping refresh.

The observations independently confirm abnormal UI/import state, repeated
trigger-number queries, corrected target schema, missing cart response hooks,
and A/B open-door interlock responses.

## Unresolved Examples

For `minisort-test-pt-0053`, the remaining evidence boundaries are:

- the before-fix workbook is missing;
- the exact publish-failure line is source-reported, not available as raw log;
- the supplied gateway archive's 2026 segment is heartbeat-only, while its
  full-box mapping rows are historical 2023 data;
- gateway `V3.0.12`, mapping-count reports, and final MQTT recovery proof are
  unavailable;
- the body names C/D door failure while images identify A/B.

Therefore the configuration/mapping diagnosis is a source-supported working
conclusion, not an independently reconstructed root cause or verified durable
fix.

## Specialist Routing

- `scheduler-traffic`: central UI/API orchestration, allCan import, mapping and
  relationship state.
- `embedded-software`: gateway configuration, generation lifecycle, runtime
  registration, and logs.
- `can-bus`: topic-to-node/OD/sub-index mapping and event-aligned CAN evidence.
- `vision-media`: UI and log-screenshot inspection.
- Add `network-infra` only when independent broker or connectivity evidence is
  present.
