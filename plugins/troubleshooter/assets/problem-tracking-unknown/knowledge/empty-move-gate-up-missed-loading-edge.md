# Empty Move Gate Up Missed Loading Edge

source_set: `problem-tracking-unknown-pt-0160`
case_count: 1 OmniSort baffle robot loading-edge case
status: runtime routing rules for empty-move baffle raise causing missed loading sensor edge

## Symptoms

- OmniSort baffle robot reports `装货时没有检测到商品` even though an in-wave parcel visibly reached the robot.
- The parcel may be thrown to the abnormal outlet before the UI reports loading failure.
- The issue is intermittent; `problem-tracking-unknown-pt-0160` reports 5 occurrences in more than 40 tests.
- The case can appear after a previous unload/throw followed by robot movement and then the next load.

## Fault Tree

1. Treat as gate/loading timing first.
   - Previous throw/unload completes.
   - Robot movement while empty raises the baffle: `BeltGateFSM::Up`, `Gate status set to: UP`.
   - Next load first lowers the baffle: `Handle::GateDown`, `BeltGateFSM::Down`.
   - Feeder supplies the parcel during `GateDown`, before `SortHandlingFSM::Loading` is armed.
2. Compare normal and failed loading order.
   - Normal: `SortHandlingFSM::Loading` starts before sensor `raw 1, filtered 1`, then transitions through `head -> center -> check`.
   - Failure: sensor `raw 1, filtered 1` appears before `Loading`, then `Loading -> fault`.
3. Treat final no-product as a missed-edge symptom.
   - `handling error, reason 3, sensor a 0, sensor b 0` is the final Loading-state snapshot.
   - It does not prove the sensor never saw the parcel.
4. Keep feeder sequencing as a secondary mitigation branch.
   - If the feeder can send the parcel before Loading is armed, either gate feeder supply or latch pre-Loading occupancy.
5. Keep hardware branches secondary.
   - Sensor hardware is not primary when `raw 1, filtered 1` is visible in the failure window.

## Evidence Needed

- UI exception screenshot with robot ID, barcode, task type, and occurrence time.
- Raw robot/NXP log covering the preceding unload/throw, movement, gate up/down, loading start, sensor transitions, and final error.
- Video or physical observation showing package arrival or abnormal throw direction when available.
- Firmware/source diff or release note for the baffle logic change.
- Post-fix retest log proving no empty-move `BeltGateFSM::Up` before the next load, or proving `Loading` captures the sensor edge correctly.

## Logs And Files To Inspect

- `cases/accepted/problem-tracking-unknown/0160-X5rZwTM3VivDg5kpOipcGlQOnEd-2026-06-11-机器人把波次内包裹抛到异常口然后报了装货失败.md`
- `assets/problem-tracking-unknown-pt-0160/retry-image-001-GFq9bG8Nzo9XURx8MT5cI5mhnUe.png`
  - UI exception: `装货时没有检测到商品`, robot `K16A40MN`, barcode `6939579894175`, task type `订单播种`, occurrence time `2026-06-11 17:29:52`.
- `assets/problem-tracking-unknown-pt-0160/retry-image-002-Df4FbBJEcoDkAqxuTsgciw2Hnte.png`
  - Annotated unload/throw screenshot around `2026-06-11T17:13:00+0800`.
- `assets/problem-tracking-unknown-pt-0160/retry-image-003-PZcxbqifRooZFbxeRQzc9KqgnE6.png`
  - Annotated sequence: `MOVE START: target: 2458mm`, `BeltGateFSM::Up`, `Handle::GateDown`, and sensor trigger.
- `assets/problem-tracking-unknown-pt-0160/retry-source-UxO1bFOeOo72jqxokvJcWmvRnId.log`
  - Normal load window: lines 21350-21368.
  - Failure window: lines 21664-21687.
- Search terms: `BeltGateFSM::Up`, `Gate status set to: UP`, `Handle::GateDown`, `BeltGateFSM::Down`, `SortHandlingFSM::Loading`, `raw 1`, `filtered 1`, `Loading -> fault`, `handling error, reason 3`, `sensor a 0, sensor b 0`.

## Likely Causes

- Robot logic raises the baffle during movement even when no parcel is on the robot.
- The next load must lower the baffle, creating a window where the feeder can trigger the light curtain before Loading is armed.
- The Loading FSM depends on the rising edge after entering Loading and does not retain pre-Loading occupancy.
- Source fix: modify robot logic so movement does not raise the baffle when the robot is empty.

## Exclusion Checks

- Do not diagnose scanner/SKU failure when scan and order task are already accepted.
- Do not diagnose wave/order allocation first when the case explicitly says the package is in-wave.
- Do not replace the light curtain only because final `sensor a 0, sensor b 0` is logged; first check whether a valid `raw 1, filtered 1` occurred before `Loading`.
- Do not split abnormal-outlet throw and load failure into unrelated defects until the baffle/gate timeline is checked.
- Do not rely on a generic `装货失败` route hit; require the gate-up / gate-down / missed-edge sequence.

## Confirmed Examples

- `problem-tracking-unknown-pt-0160`: OmniSort baffle robot `K16A40MN` intermittently threw an in-wave parcel to the abnormal outlet and then UI reported `装货时没有检测到商品`. Local log shows `BeltGateFSM::Up`, later `Handle::GateDown`, sensor trigger before `SortHandlingFSM::Loading`, and final `handling error, reason 3, sensor a 0, sensor b 0`. Source resolution prevents movement from raising the baffle when no parcel is on the robot; follow-up says verification passed.

## Unresolved Examples

- `problem-tracking-unknown-pt-0160`: full decoded video sequence, raw scheduler/order logs, source diff, and post-fix raw log are not local. Treat field verification as source follow-up evidence, not local replay proof.

## Specialist Routing

- Start with `scheduler-traffic` for task/feeder sequencing, order state, and command timing.
- Add `embedded-software` for robot baffle/loading FSM behavior and firmware logic.
- Add `vision-media` for UI screenshot and video/frame confirmation.
- Add `can-bus` only if gate motor/CAN status contradicts the state-machine timing evidence.
