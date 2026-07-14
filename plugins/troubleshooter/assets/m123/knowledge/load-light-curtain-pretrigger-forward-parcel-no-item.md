# Load Light-curtain Pre-trigger Causing No-item Detection

## Symptoms

- M123 / Mini Pro reports `装货时没有检测到商品` during production or locked-sowing loading.
- The robot may appear to receive a parcel and then throw it to the abnormal outlet.
- The reported robot may be a shuttle such as `M004L`; UI event may show order sowing and a barcode.
- Logs or screenshots show the load optical curtain was already triggered before load handling started.

## Fault Tree

- Confirmed branch: optical curtain pre-triggered before the loading state.
  - In `m123-pt-0044`, screenshot evidence shows `sort_handling ... raw 1, filtered 1` at `2026-04-02T16:27:29+0800` before `SortHandlingFSM idle -> Loading`.
  - The same screenshot shows `raw 0, filtered 0` during the load window and `SortHandlingFSM::Loading running -> fault` at `16:27:33`.
  - The UI event reports `装货时没有检测到商品` for M004L at `16:27:33`.
- Package-position branch: parcel sits too far forward on the lift/loading module.
  - Source text and monitoring screenshot show the parcel positioned forward at `16:27:29`.
  - A forward parcel can block the robot/load optical curtain before the load command starts.
- Software timing branch: load success logic waits only for an edge after load start.
  - If the optical curtain is already triggered, the expected rising edge never appears inside the load-state window.
  - The logic then sees sensors low / no valid load event and reports no item.
- Fix branch:
  - enable feeder/lift centering so the parcel is not too far forward before loading;
  - allow the load flow to succeed when the optical curtain is already triggered before load start and the occupied state is otherwise valid.

## Evidence Needed

- UI event screenshot or logs with robot ID, time, barcode/task, and `装货时没有检测到商品`.
- Robot/load optical-curtain logs around load start:
  - state before loading;
  - `raw` / `filtered` values;
  - `SortHandlingFSM` transition into `Loading`;
  - load fault line and sensor values.
- Video or image showing package position on the lift module before robot load action.
- Feeder/lift centering configuration and whether centering was enabled at the time.
- Post-fix test with centering enabled and pre-trigger-compatible load logic.

## Logs And Files To Inspect

- Robot/NXP/load handling logs: search `sort_handling`, `raw`, `filtered`, `triggered pos`, `SortHandlingFSM`, `Loading`, `handling error`, `sensor a`, and `sensor b`.
- Central-control/app logs: search robot ID, `装货时没有检测到商品`, barcode, task type, abnormal outlet, and load command timestamps.
- Video/image assets: inspect parcel position relative to lift module, robot load area, and optical curtain before the load command starts.
- Feeder/lift config: inspect centering enable flag, stop-position calibration, and package alignment parameters.

## Diagnostic Rules

- If `raw 1, filtered 1` appears before the loading state, do not assume the load sensor is broken; check whether the package pre-triggered the curtain.
- If load logic waits for a rising edge, add a branch for "already occupied at load-start" when physical pre-trigger is possible.
- If the parcel is visibly too far forward, inspect centering/stop-position before tuning robot-side load timeout.
- Distinguish no-item due to no physical parcel from no-item due to missed edge:
  - no physical parcel: no video/position evidence and no pre-trigger;
  - missed edge: pre-trigger before loading plus fault after no new rising edge.
- Confirm fix with both normal-position and forward-position packages.

## Likely Causes

- Feeder/lift centering disabled or insufficient, placing the parcel too far forward.
- Robot/load optical curtain blocked before the load state begins.
- Load-state logic only accepts a post-start rising edge and ignores a valid pre-triggered occupied state.
- Sensor debounce/filtering hides the transition after the package moves, leaving `sensor a 0, sensor b 0` at fault time.

## Exclusion Checks

- Do not replace the load optical curtain solely from `装货时没有检测到商品` if pre-trigger timing is visible.
- Do not treat abnormal-outlet delivery as the first root cause; inspect why load success was not detected.
- Do not classify this as stale target/reached-event mismatch unless logs show wrong arrival correlation before loading.
- Do not diagnose station scan failure unless barcode/scan evidence, not load optical-curtain evidence, is the first failing signal.

## Confirmed Examples

- `m123-pt-0044`: M004L reported `装货时没有检测到商品` at `2026-04-02 16:27:33`. Source and screenshots show the parcel was forward on the lift module, the load optical curtain triggered before loading began, then the load FSM faulted after no valid post-start signal. Source resolution was to enable lift-module centering and handle the pre-triggered curtain case in load logic.

## Unresolved Examples

- `m123-pt-0044`: raw robot/NXP logs, station logs, sensor waveform, code diff, and post-fix retest are not local. The durable rule is the pre-trigger/edge-detection diagnostic branch, backed by source text and screenshots.

## Specialist Routing

- Start with `scheduler-traffic` for station/load sequence and abnormal-outlet task consequence.
- Add `embedded-software` for load-handling FSM, optical-curtain edge detection, and robot-side sensor processing.
- Add `vision-media` for parcel position on the lift module before load start.
