# Full-box Light Strip Target Binding And State Clear

source_set: `m143-pt-0121`
case_count: 1 M143 B0 full-box light-state case
status: runtime triage rule; the red/off sequence is media-observed while the
unbound-line-rod-cart cause is source-claimed and awaits config/retest proof

## Symptoms

- WLED page preset light-up works.
- Generic UI full-box light-up is reported normal.
- One wall/cell workflow behaves differently:
  - first B0 full-box trigger leaves the target strip off;
  - second B0 trigger makes the target strip red, then off.
- Media may show neighboring strips staying lit while the target changes.
- Source analysis may say `没绑线棒车`, but no binding export or post-change
  test is available.

## Fault Tree

1. Prove the global control baseline.
   - Confirm the target strip can display more than one color and neighboring
     strips remain powered.
   - If direct WLED control fails too, branch to device, power, network, preset
     ID, or API delivery.
2. Separate trigger receipt from resulting state.
   - A trigger-correlated color/off change means some response occurred; it
     does not prove the correct physical target or persistent state resolved.
   - Capture backend receipt before calling the sensor healthy.
3. Resolve the complete target graph.
   - Check `wall/cell -> line-rod cart -> WLED endpoint -> preset/state` using
     stable IDs.
   - A highlighted wall/cell screenshot does not prove cart binding.
4. Compare event lifecycle and cleanup.
   - Diff first/second trigger payloads, target IDs, command/ack, timeout, state
     owner, and cleanup/clear operation.
   - Transient red followed by off can be a state-clear path as well as an
     unresolved target.
5. Verify any binding diagnosis.
   - Save before/after binding evidence.
   - Replay both triggers and confirm the documented expected state persists.

## Evidence Needed

- B0 wall/cell -> line-rod cart -> WLED endpoint/preset binding export before
  and after correction.
- First/second full-box event payloads, target-resolution trace, WLED
  request/response, and cleanup/state-transition log.
- Exact mapping between physical strip and B0 cell.
- Expected persistent state after each event.
- Post-change two-trigger video and a recurrence window.

## Logs And Files To Inspect

- WLED preset list and endpoint/device ID mapping.
- Workstation wall/cell/cart binding table.
- Full-box event-service logs around both triggers.
- Target resolver output, command acknowledgement, timeout, and state cleanup.
- Original video around the trigger interaction and state transition.

## Likely Causes

- Missing B0 wall/cell to line-rod-cart binding.
- Incomplete cart to WLED endpoint/preset mapping.
- Event ownership, timeout, or cleanup clears the requested state.
- Context-specific endpoint or preset mismatch between generic UI and B0
  physical full-box paths.

Keep these as branches until configuration and post-change tests confirm one.

## Exclusion Checks

- Do not replace the light strip first when the same strip displays green and
  red and neighboring strips remain lit.
- Do not call this a generic preset failure solely from the B0 workflow when
  direct/generic UI control works.
- Do not call the sensor completely dead when its interaction is followed by a
  visible state change; still verify backend receipt.
- Do not treat a highlighted B0 layout image as proof of missing binding.
- Do not close from `没绑线棒车` alone; require a binding diff and both
  post-change trigger tests.

## Confirmed Examples

- `m143-pt-0121`: revision 138 reports normal WLED preset/generic UI control
  and B0-specific first-off/second-red-to-off behavior. The original video
  shows the upper strip green before the first interaction, off afterward,
  red after the second interaction through 20.1s, and off at 20.2s while
  neighboring visible strip states remain unchanged.

## Unresolved Examples

- `m143-pt-0121`: source analysis says `没绑线棒车`, but there is no
  binding/config export, event/command/cleanup log, exact physical-to-logical
  strip mapping, expected-state definition, applied fix, or post-binding
  retest. The first exact switch frame is also hidden by camera movement.

## Specialist Routing

- Start with `workstation` for wall/cell/cart/WLED binding and expected state.
- Add `scheduler-traffic` for full-box event target resolution, ownership, and
  cleanup transitions.
- Add `vision-media` to preserve the exact physical trigger and color sequence.
- Add `embedded-software` only if binding and workflow mapping are correct but
  WLED/API command execution or acknowledgement is wrong.
