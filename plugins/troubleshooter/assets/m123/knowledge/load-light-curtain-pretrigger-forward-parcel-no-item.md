# Load Light-curtain Pre-trigger Causing No-item Detection

## Symptoms

- M123 / Mini Plus reports `装货时没有检测到商品` during production or
  locked-sowing loading.
- A parcel physically traverses the loading handoff and may end in the
  abnormal collection/outlet even though the load FSM reports no item.
- A load sensor is already high before `SortHandlingFSM::Loading` begins.
- UI identity may include a shuttle such as M004L, barcode and order-sowing
  task, while robot log identity uses sensor UIDs rather than those UI fields.

## Confirmed Evidence Pattern

In `m123-pt-0044`, original evidence establishes this sequence:

- UI event: M004L, barcode `111116`, order sowing,
  `装货时没有检测到商品`, `2026-04-02 16:27:33`.
- Robot screenshot monotonic timeline:
  - `00:43:40.168`: `uid 1, raw 1, filtered 1, triggered pos -215999`;
  - `00:43:40.194`: FSM enters `Loading`, 26 ms after the UID-1 high;
  - `00:43:40.878`: UID 1 falls, 684 ms after load entry;
  - `00:43:41.174`: UID 0 rises, 980 ms after load entry;
  - `00:43:41.585`: UID 0 falls after 411 ms high;
  - `00:43:44.194`: Loading faults exactly 4.000 seconds after entry;
  - `00:43:44.195`: `handling error, reason 3, sensor a 0, sensor b 0`.
- Full video review shows a parcel move far forward on the right-hand transfer
  around monitor `16:27:27-29`, then appear in the lower-right collection area
  around `16:27:30` and remain there. A separate camera shows an equipment
  indicator change from green at `16:27:33` to red at `16:27:34`.

This confirms an initial-high/per-sensor-sequence diagnostic branch. It does
not by itself prove the UID mapping, centering config or edge-only source code.

## Fault Tree

- Initial-state branch: a sensor is already high when Loading starts.
  - Edge-only logic may wait for a rising edge that the same sensor cannot
    generate until it falls and rises again.
  - State-entry initialization may discard a valid occupied state.
- Multi-sensor branch: UID identity and success sequence are misunderstood.
  - UID 1 is high before Loading and then falls.
  - UID 0 separately rises and falls after Loading starts.
  - Without UID-to-curtain and UID-to-sensor-A/B mapping, do not claim that no
    sensor rose or that the visible UID-0 pulse should have meant success.
- Physical-position branch: the parcel is forward before/while loading.
  - Source attributes this to disabled or ineffective lift-module centering.
  - Media supports forward motion/position but lacks a calibrated centerline,
    stop-position value and effective config snapshot.
- Sensor-quality branch: alignment, blockage, contamination, debounce,
  filtering, wiring or stuck/intermittent values.
  - Dynamic high/low transitions weaken a total dead-sensor hypothesis but do
    not exclude these branches.
- Fallback branch: four-second no-item failure leads to abnormal diversion.
  - Treat diversion as downstream until command ordering proves otherwise.

## Likely Causes

- Required sensor is already occupied at Loading entry, while success logic
  accepts only a later edge from that same sensor.
- UID-to-curtain or UID-to-sensor-A/B mapping is wrong or omitted in diagnosis
  or implementation.
- Parcel stop position is too far forward because centering is disabled,
  ineffective or miscalibrated; this remains a source-supported hypothesis
  until effective config and measurements are available.
- Sensor alignment, obstruction, contamination, filtering or wiring creates an
  invalid initial state or sequence.

## Evidence Needed

- UI/central-control identity: robot, barcode/task, station, load command,
  no-item event and abnormal-outlet command.
- Complete robot/NXP logs around load start with every sensor UID, raw and
  filtered level, edge, trigger position, FSM state and terminal A/B values.
- Authoritative mapping from UID 0/1 to physical curtains and sensor A/B.
- Load-handling code for state-entry snapshot, edge/level predicate, debounce,
  timeout, event consumption and stuck-high protection.
- Incident effective centering config, stop-position calibration and a
  measured/known-good parcel-position reference.
- Camera-to-station map and clock offsets when media is joined to log events.
- Exact fixed build plus normal, forward/pre-trigger, stuck-high/foreign-object
  and no-parcel regression results.

## Logs And Files To Inspect

- Robot/NXP: `sort_handling`, `uid`, `raw`, `filtered`, `triggered pos`,
  `SortHandlingFSM`, `Loading`, `handling error`, `sensor a`, `sensor b`.
- Central control/station: robot ID, barcode, station, `load_cmd`, no-item,
  abnormal outlet, fallback/recovery and operation identity.
- Config/code: centering effective value and precedence, stop-position
  calibration, state-entry initialization, edge history and success predicate.
- Media: complete parcel path, fixed transfer datum, monitor timestamp,
  indicator transition and final visible location.

## Diagnostic Rules

- Reconstruct one monotonic timeline per sensor UID; never aggregate all
  optical-curtain transitions into a generic triggered/not-triggered claim.
- Snapshot raw and filtered state exactly at Loading entry. If a required
  sensor is already high, edge-only logic may miss a real occupied state.
- Do not say "no rising edge" globally when another UID rises. First map UID
  to physical curtain, sensor A/B and the success predicate.
- Accept an initial high only with an active load transaction, debounced valid
  occupancy, plausible direction/second-sensor sequence, one-shot consumption
  and a stuck-high/foreign-object watchdog.
- If the parcel appears forward, verify effective centering and stop-position
  calibration before replacing sensors or lengthening the load timeout.
- Dynamic transitions exclude a simple always-dead interpretation, not wrong
  alignment, mapping, filtering or multi-sensor sequence logic.
- Keep no-item publication and abnormal diversion downstream until the first
  missing load-success gate is identified.
- Preserve original monitor pixels over generated alt text when dates or event
  descriptions conflict.

## Safe Fix And Verification

- Centering/config fix: prove the effective value in the incident process and
  measure parcel stop position, not only the UI value or source statement.
- Software fix: initialize Loading from current debounced sensor state and
  retain edge history, but do not turn any pre-existing high into success.
- Regression matrix:
  - normal centered parcel with expected sensor order;
  - forward parcel with the required sensor high before Loading;
  - stuck-high sensor and foreign object;
  - no parcel;
  - reversed or incomplete two-sensor sequence;
  - repeated production loads and recovery.
- Assert correct success/failure, no false success, no erroneous abnormal
  diversion, bounded timeout and exact build identity.

## Exclusion Checks

- Do not replace the optical curtain from the no-item UI alone.
- Do not call centering disabled confirmed without incident effective config.
- Do not claim no post-start sensor rise; UID 0 rises in the visible excerpt.
- Do not accept any initial high unconditionally.
- Do not infer station, robot or barcode ownership from video alone.
- Do not merge with stale target-reached false arrival or load-command ACK
  timeout unless those request/arrival/ACK failures are present.
- Do not claim source solutions were merged, deployed or release-ready without
  code, build and adversarial retest proof.

## Confirmed Examples

- `m123-pt-0044`: UID 1 is high 26 ms before Loading, falls 684 ms after entry;
  UID 0 then pulses high for 411 ms; Loading faults at exactly four seconds and
  reports both terminal sensors zero. Media shows the parcel transfer and
  downstream collection, while source attributes the initial high to a
  forward, uncentered parcel. The reusable conclusion is per-UID initial-state
  and edge-sequence handling, not a proven deployed fix.

## Unresolved Examples

- `m123-pt-0044`: no raw robot log, sensor mapping, source code, effective centering config,
  calibrated parcel position, central-control join, fixed build or post-fix
  regression is available.
- Camera/log/UI clocks align only to the incident seconds; exact offsets are
  not measured.
- The source hypothesis is strong enough to prioritize and test, but not to
  name the exact code/config root cause or approve release.

## Specialist Routing

- Start with `scheduler-traffic` for station/load/fallback ordering and stable
  robot/barcode/operation identity.
- Add `embedded-software` for per-UID sensor state, FSM entry, edge/level logic,
  debounce, timeout and stuck-high protection.
- Add `vision-media` for complete parcel path, forward-position claim,
  indicator transition and camera/clock boundaries.
