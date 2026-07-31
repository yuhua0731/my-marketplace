# Empty Move Gate Up Missed Loading Edge

source_set: `problem-tracking-unknown-pt-0160`
case_count: 1 OmniSort baffle-robot loading-edge case
status: runtime diagnostic rule for gate-down/load-arm ordering

## Symptoms

- OmniSort baffle robot reports `装货时没有检测到商品` after a parcel
  physically travels toward the robot.
- An in-wave/order-sowing parcel may be reported at the abnormal outlet before
  the no-item event.
- The sequence can follow a successful unload and a robot movement that leaves
  the baffle UP; the next load must lower it before Loading begins.
- The issue is intermittent. The source reports five occurrences in more than
  40 tests on K16A40MN.

## Confirmed Evidence Pattern

The captured robot log contains 12 Loading sessions from one boot interval:

- Nine successful controls: UID 1 rises 553-632 ms after Loading starts
  (mean 588.6 ms), then the FSM reaches
  `head -> center -> check -> terminate` in 1.041-1.109 seconds.
- Three faults: UID 1 rises 123, 177 and 104 ms before Loading starts while
  GateDown is active. UID 0 still rises 668, 632 and 673 ms after Loading.
  Every session faults at 4.001 seconds with
  `handling error, reason 3, sensor a 0, sensor b 0`.
- Each failed session starts GateDown 716-719 ms before Loading. The gate had
  previously reached UP after movement.

One complete failed sequence is:

1. `00:29:30.599`: movement to 2458 mm and `BeltGateFSM::Up` start.
2. `00:29:31.320`: gate reaches UP.
3. `00:29:31.488-.489`: next handle enters GateDown.
4. `00:29:32.101`: UID 1 rises, 104 ms before Loading.
5. `00:29:32.205`: gate reaches DOWN and Loading starts.
6. UID 1 falls at +245 ms; UID 0 rises at +673 ms and falls at +971 ms.
7. Loading faults at +4.001 seconds and reports final A/B zero.

This confirms a gate-down/load-arm/per-UID ordering discriminator. It does not
by itself prove physical UID mapping, the exact code predicate, parcel/outlet
identity or deployment of the source-proposed fix.

## Fault Tree

- Empty-move policy branch:
  - previous unload completes;
  - movement raises the gate although the source says the robot is empty;
  - stale UP state forces the next load through GateDown.
- Gate/load barrier branch:
  - feeder release occurs while GateDown delays Loading;
  - the required UID-1 edge occurs before load detection is armed.
- Sensor-state branch:
  - edge-only logic discards pre-entry occupancy;
  - UID-to-curtain/A-B mapping or expected direction/order is misunderstood;
  - initial high is accepted without transaction or stuck-high protection.
- Hardware branch:
  - gate mechanism, alignment, blockage, curtain alignment/contamination,
    wiring, filtering or intermittence.
  - Complete UP/DOWN events and dynamic UID edges lower, but do not eliminate,
    these branches.
- Task/fallback branch:
  - barcode/order identity, no-item publication and abnormal-outlet command
    are not joined to one raw-log operation.
- Build/release branch:
  - captured app is `2.1.0`, build `May 29 2026 09:49:48`, with blank App
    commit; fixed code/build and post-fix logs are absent.

## Likely Causes

- Movement raises the gate after an unload even when the robot has no parcel,
  creating an unnecessary GateDown before the next load. This is the source's
  field conclusion and is strongly consistent with the captured sequence.
- Feeder release is not barred until both gate-down completion and Loading arm.
- Loading depends on a post-entry UID-1 edge and does not safely retain a
  valid pre-entry occupancy.

## Evidence Needed

- Stable join across robot, barcode/order, station, load sequence, UI event,
  camera and abnormal-outlet command.
- Complete robot log around previous unload, occupancy, movement, gate UP,
  GateDown, Loading, every UID edge, terminal A/B and error.
- Authoritative UID 0/1 to physical curtain and sensor A/B mapping.
- Source code for empty-move gate policy, feeder/load-arm barrier, entry-state
  snapshot, edge latch, debounce, direction/order predicate and timeout.
- Effective build/config for the incident and fixed version, including commit
  or package identity.
- Post-fix normal, pre-trigger, stuck-high/foreign-object, no-parcel,
  reversed/incomplete, repeated-load and recovery results.

## Logs And Files To Inspect

- Robot/NXP: `MOVE START`, target, sequence ID, `BeltGateFSM::Up`,
  `Gate status set to: UP`, `Handle::GateDown`, `BeltGateFSM::Down`,
  `SortHandlingFSM::Loading`, per-UID `raw`/`filtered`, trigger position,
  `head`, `center`, `fault`, reason 3 and terminal A/B.
- Scheduler/feeder: robot, barcode, operation/load ID, gate-ready/load-armed
  barrier, release command, no-item event and abnormal-outlet command.
- Build/config: app version, build time, commit, empty-occupancy source,
  gate-up policy, load-state entry and effective feeder interlock.
- Media: every parcel introduction, far robot interface, gate, final outlet,
  readable robot/operation identity and synchronized clock.

## Diagnostic Rules

- Reconstruct each load on one monotonic timeline from prior unload/occupancy
  through movement, gate UP/DOWN, Loading entry, per-UID edges and terminal
  result.
- Compare successful controls. Treat a repeatable pre-entry versus post-entry
  edge separation as stronger evidence than the final UI label.
- Final `sensor a 0, sensor b 0` is a terminal snapshot, not proof that no
  parcel pulse occurred. Search backward through raw and filtered transitions.
- Never say no sensor rose after Loading when UID 0 did. Map UID to physical
  curtain, A/B and the success sequence before accepting or excluding it.
- Hold feeder release until gate status is DOWN and load detection is armed,
  or represent the two conditions in one explicit versioned barrier.
- If empty movement must not raise the gate, base the decision on a fresh,
  debounced occupancy state and log why gate-up was suppressed or allowed.
- If pre-entry occupancy can count, require an active load transaction,
  debounced level, plausible direction/second-sensor sequence, one-shot
  consumption and stuck-high/foreign-object/stale-state watchdogs.
- Treat previous board replacement as context, not cause, without old/new
  firmware, config or hardware evidence.

## Safe Fix And Verification

- Source policy fix: suppress gate-up when movement begins with proven-empty
  occupancy. Verify the occupancy source, stale-state behavior and every move
  target rather than checking only one happy path.
- Sequencing fix: do not release the parcel until gate DOWN and Loading armed
  are both acknowledged; record timestamps at each side of the barrier.
- Edge-latch fix: carry valid pre-entry occupancy only with the transaction and
  anti-false-success guards above.
- Regression matrix:
  - normal load with gate already down;
  - empty move followed by load;
  - parcel arriving during GateDown before Loading;
  - stuck-high sensor and foreign object;
  - no parcel;
  - reversed/incomplete UID sequence;
  - repeated load/unload/move cycles and fault recovery.
- Assert no false success, no missed real parcel, bounded timeout, correct
  diversion behavior, no stale edge reuse and exact fixed-build identity.

## Exclusion Checks

- Do not start with scanner/SKU or wave allocation when scan/task are accepted
  and the robot timeline exposes the load-state discriminator.
- Do not replace the light curtain from the no-item popup or final A/B zeros;
  both UIDs change dynamically in every captured failure.
- Do not call this a gate motor/CAN failure when UP/DOWN completions are present
  and no aligned motor/CAN error exists.
- Do not claim no post-start sensor rise; UID 0 rises in all three faults.
- Do not assign board-replacement causality without old/new evidence.
- Do not infer robot, barcode, exact attempt or abnormal outlet from video
  alone when the endpoint, identity and clock are absent.
- Do not claim the source fix was merged, deployed, sufficient or release-ready
  from `已验证通过` without a fixed build and raw adversarial retest.

## Confirmed Examples

- `problem-tracking-unknown-pt-0160`: K16A40MN has three captured reason-3
  faults with UID-1 rises 104-177 ms before Loading during GateDown, versus
  nine successful controls with UID-1 rises 553-632 ms after Loading. The
  source attributes the setup to gate-up during empty movement.

## Unresolved Examples

- `problem-tracking-unknown-pt-0160`: project/site, operation-level UI/video/
  log join, physical UID/A-B mapping, direct empty-occupancy proof, code diff,
  fixed build and post-fix raw regression are missing.
- The video proves feeder transfer but not the final abnormal outlet.
- Previous-day mainboard replacement is not established as causal.

## Specialist Routing

- Start with `scheduler-traffic` for operation identity, feeder release,
  load-arm barrier, no-item publication and downstream diversion ordering.
- Add `embedded-software` for gate/Loading FSM order, per-UID state, edge latch,
  debounce, timeout, occupancy policy and fixed-build verification.
- Add `vision-media` for complete parcel paths, final-outlet visibility,
  identity and clock boundaries.
- Add `can-bus` or `hardware` only when gate completion or aligned electrical
  evidence contradicts the state-machine sequence.
