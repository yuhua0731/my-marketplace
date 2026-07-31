# Recovery First-Parcel Scan Gap

## Symptoms

- A feeder/package-loss abnormal is cleared through forced discharge or recovery.
- Recovery appears complete, belts stop, and normal package admission resumes.
- The first package after recovery shows `未扫到条码` or has no scanner result,
  while the immediately following package scans normally.
- A scanner query can show successful records before and after the gap while
  displaying `0 NoRead`.

This pattern localizes a recovery-to-scan sequencing gap. It does not by itself
identify which scan-pipeline edge failed.

## Fault Tree

1. **Identity and time alignment**
   - Join recovery operation/generation, station, feeder, package, trigger,
     image, decode result, and UI result with stable IDs.
   - Preserve order observed within each source. Map source wall time,
     controller monotonic time, scanner time, and video PTS before claiming
     exact cross-source order or latency.
2. **Recovery terminal state**
   - Separate popup cleared, belts stopped, feeder error cleared, package state
     reset, scanner connected, scanner ready, scan window armed, and admission enabled.
3. **Trigger and capture pipeline**
   - Locate the first missing edge:
     `package detected -> trigger created -> trigger sent -> trigger received ->
     scanner armed -> image captured -> decoded/NoRead -> result associated -> UI`.
4. **Physical and decode path**
   - If an image exists, compare first/second package label, pose, illumination,
     focus, exposure, symbology, travel timing, and decode timeout.
5. **Result association**
   - If decode exists, inspect operation/package correlation, stale-generation
     rejection, late results, deduplication, retention, and UI mapping.
6. **Correction and closure**
   - Map the exact code/config change to one failed edge and prove the deployed
     build with repeated recovery tests and negative controls.

## Diagnostic Rules

- Compare the first and second post-recovery packages at every pipeline edge;
  do not collapse trigger creation, transport, capture, decode, association,
  and UI display into one generic "scanner trigger" event.
- Do not reopen package admission merely because belts stopped or the popup
  cleared. Require feeder/package tracking and scanner ready/armed to
  acknowledge the same recovery generation.
- A scanner query with surrounding successes, no first-package row, and
  `0 NoRead` prioritizes pre-decode or capture-record branches. It does not
  prove the feeder sent no trigger until filters, retention, clocks, and raw
  send/receive logs are verified.
- Immediate next-package success lowers the probability of a persistent
  scanner outage, but does not exclude first-package label, pose, timing,
  capture, or association differences.
- Re-arm and retry must be idempotent. An old-generation event must not arm,
  consume, suppress, or associate the first trigger of the new generation.
- Record reason-coded state transitions and admission decisions with operation,
  generation, package, trigger, image, and result IDs plus wall and monotonic time.
- Escalate to network diagnosis only when trigger-send and trigger-receive
  evidence diverge or scanner-service connectivity fails.
- Close only after the exact change, build, deployment, and repeated recovery
  matrix prove first-package scans, later-package scans, real NoRead handling,
  delayed-ready behavior, and lost/duplicate-trigger behavior.

## Evidence Needed

- Recovery operation/generation and terminal-state transitions.
- Package admission plus first/second package identities and physical timing.
- Trigger create/send/receive/ack records for both packages.
- Scanner ready/armed, exposure, capture, decode/NoRead, result, and
  acknowledgement records.
- Scanner query filter/sort/retention semantics and clock mapping.
- Same-package or equivalent-label controlled runs to separate sequencing from
  optical/decode causes.
- Exact code/config diff, build, deployment identity, repeated cycle count,
  recurrence window, and rollback or negative-control result.

## Logs And Files To Inspect

- Central-control recovery lifecycle and package-admission logs.
- Feeder package detection, package-state reset, and trigger-generation logs.
- Trigger transport publish/send, receive, acknowledgement, timeout, and retry logs.
- Scanner service ready/armed, exposure, capture, decode/NoRead, retention, and result logs.
- Package/result association and UI event logs.
- Original recovery video, scanner query screenshots, and original scanner images.
- Search terms: `强排后首包`, `恢复后第一个包裹`, `首包无扫码记录`,
  `次包扫码正常`, `未扫到条码`, `0 NoRead`, `scan_trigger_on`,
  `scan_trigger_off`, `scanner ready`, `scanner armed`, `re-arm`,
  `capture`, `exposure`, `result association`, `recovery generation`,
  `operation_id`, `package_id`, `trigger_id`, `image_id`, `result_id`.

## Likely Causes

- Admission opens before scanner-ready/armed reaches the same recovery generation.
- Recovery leaves a trigger edge, one-shot latch, debounce state, or package
  tracker unarmed for the first new package.
- Trigger is created but lost, rejected, delayed, or associated with a stale generation.
- Scanner receives the trigger while busy/not armed, or capture/record creation is suppressed.
- Decode succeeds but its result is late, deduplicated, or associated with the wrong package.
- Recovery changes first-package travel timing or pose so it crosses the scan
  zone before readiness or without a usable image.

## Exclusion Checks

- A missing scanner UI row is not proof that the feeder sent no trigger.
- `0 NoRead` in a filtered query is not proof that no image was captured.
- One successful next package does not completely exclude intermittent scanner
  hardware/service readiness.
- Different first and second packages cannot exclude label, pose, focus,
  exposure, or illumination without a controlled comparison.
- Popup clearance and stopped belts are not scanner-ready/armed evidence.
- Source-entered times, video PTS, controller logs, and scanner timestamps are
  not interchangeable until synchronized. Within-source order remains usable,
  but exact cross-source order or latency does not.
- A statement such as `修改代码后已解决` is not root-cause, deployment, or
  regression proof without the change and repeated tests.
- Keep startup stale-package-cache, helper-dispatch failure, and light-curtain
  length/stop-position routes separate unless their defining evidence appears.

## Confirmed Examples

- Media can confirm the bounded pattern: recovery clears, the first visible
  package produces `未扫到条码`, the next produces a product result, and a
  scanner query has no visible intervening result while reporting `0 NoRead`.
  This confirms the symptom and raises the pre-decode/capture-record branch;
  it does not confirm the failed software edge.

## Unresolved Examples

- When raw feeder, trigger, scanner, and association logs are absent, retain
  trigger creation, transport, readiness, capture, decode, and association as
  separate hypotheses. A later code-fix claim does not select among them.

## Specialist Routing

- Start with `embedded-software` for recovery generations, feeder state,
  trigger edges, scanner readiness, capture, and result association.
- Add `scheduler-traffic` for recovery lifecycle and admission sequencing.
- Use `vision-media` for package motion, barcode pose, UI transitions, scanner
  query evidence, and event-window alignment.
- Add `network-infra` only after send/receive or connectivity evidence diverges.
