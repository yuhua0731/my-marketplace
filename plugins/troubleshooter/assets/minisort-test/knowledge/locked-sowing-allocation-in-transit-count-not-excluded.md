# Locked-Sowing Allocation Does Not Exclude In-Transit Quantity

## Symptoms

- Mini Plus production mode has two stations in locked-sowing mode.
- One station has a parcel already on a robot or lift/in-transit path.
- Another station performs a percentage allocation, such as 50%/50%.
- Expected station quantities are equal, but one side is one item higher, such as expected `0/37` and `0/37`, actual `0/37` and `0/38`.
- Or one station closes while the peer station has unfinished parcels on the feeder/lift path and robot; expected peer display includes those parcels, such as `2/41`, but actual remains `0/41`.
- Source analysis says locked-sowing calculation did not account for in-transit quantity.

## Fault Tree

- Confirmed branch: locked-sowing allocation/accounting problem.
  - Case `minisort-test-pt-0046` source says both stations are in locked-sowing mode and station 1 performs 50%/50% allocation while station 2 has a parcel on a robot.
  - Video frames show the allocation dialog and final quantities.
  - Case `minisort-test-pt-0047` source says station 2 fed three parcels, with one completed, one on the feeder/lift path, and one on a robot; station 1 then closes.
  - Video frames show locked-sowing SKU `111113`, station 1 supply status `0/48`, and station 2 locked quantity around `0/41`.
- Confirmed branch: in-transit precondition.
  - Source operation says a parcel is on a robot and has not reached the target grid.
  - For `minisort-test-pt-0047`, source explicitly names both robot-side and lift-module-side in-transit quantities.
  - Video frame shows toast: `另一侧站点上有包裹正在投递，请在投递完后再执行这个操作`.
- Confirmed branch: quantity includes an item that should be excluded.
  - Expected station 2 quantity is `0/37`; actual is `0/38`.
  - For station-close recalculation, expected station 2 display is `2/41`; actual remains `0/41` even after the two remaining parcels drop.
  - Source resolution says locked-sowing calculation should remove in-transit quantity.
- Likely branch: allocation used total/remaining quantity without subtracting robot-on-way or lift-module quantity before splitting.
- Blocked branch: exact formula and data source.
  - No logs, DB/cache snapshots, source diff, or post-fix retest are local.

## Evidence Needed

- Allocation request/response logs and frontend state before/after confirmation.
- DB/cache snapshots for total quantity, locked quantity, in-transit/on-robot quantity, lift-module quantity, and station allocation values.
- Source code diff for locked-sowing allocation formula.
- Post-fix retest covering robot in-transit quantity and lift in-transit quantity.

## Logs And Files To Inspect

- `cases/accepted/minisort-test/0046-SHodw26GliaA5pkrlqhca36fnIG-2026-03-30-Mini-Plus-扫描同一SKU锁定播种模式下包裹在机器人上时进行分配-分配后的包裹总数比实际多1.md`: source body.
- `assets/minisort-test-pt-0046/001-source-Zs7ubpOKso3rFQxxYhdcgUqnnOd.mp4`: 23.9s H.264 MP4, 2872x1792.
- `/tmp/minisort-test-pt-0046-frames/frame-12.5s.jpg`: shows final `0/37` and `0/38` plus in-transit warning toast.
- `cases/accepted/minisort-test/0047-DHFEwsHfxioEgokbUZDccuqwnlb-2026-03-30-Mini-Plus-扫描同一SKU锁定播种模式下包裹未投递完成前关闭一侧站点任务-另一侧站点数据展示异常.md`: source body.
- `assets/minisort-test-pt-0047/001-source-W5M0bCCoNocrLUx8TAMcray4nsd.mp4`: 36.06s H.264/AAC MP4, 2644x1440.
- `training/minisort-test/evidence-frames/minisort-test-pt-0047/contact.jpg`: shows locked-sowing frames with station 1 `0/48` and station 2 around `0/41`.
- Search terms: `minisort-test-pt-0046`, `minisort-test-pt-0047`, `锁定播种`, `扫描同一SKU`, `分配`, `50%`, `0/37`, `0/38`, `0/41`, `2/41`, `在途量`, `机器人上`, `提升模组`, `关闭一侧站点任务`, `可投递量`.

## Likely Causes

- Locked-sowing allocation formula split the full visible quantity instead of subtracting goods already in transit.
- Robot-on-way and lift-module quantities were not excluded from the allocatable pool.
- A still-live physical parcel caused one station's displayed locked count to be one higher than the expected split.
- Station-close redistribution reused the same allocation pool without subtracting unfinished robot/lift in-transit parcels, so the peer station stayed at `0/41` instead of `2/41`.

## Exclusion Checks

- Do not diagnose scanner failure when the issue is a post-allocation count mismatch.
- Do not route to WRS return-box timeout rollback unless the evidence is WRS return-box detail counters.
- Do not route to abnormal-mouth cache ownership unless the symptom is abnormal parcel display or redelivery data moving to the wrong side.
- Do not route to close-site clear-pool feedback ordering unless the peer station closes/unlocks; in this branch the issue is quantity display after in-transit exclusion, not feedback order.
- Do not accept `37 + 38` as a harmless rounding result until in-transit quantity is explicitly subtracted and the allocation formula is reviewed.
- Do not accept `0/41` as correct after station close when source says two unfinished parcels should still display as `2/41`.
- Exclude this branch only after proving no robot/lift/on-the-way quantity existed at allocation time.

## Confirmed Examples

- `minisort-test-pt-0046`: station 2 starts feeding and has a parcel on a robot. Station 1 confirms 50%/50% allocation. Expected `0/37` and `0/37`, actual station 2 shows `0/38`. Source analysis says locked-sowing did not calculate in-transit quantity; fix is to remove in-transit quantity from the calculation.
- `minisort-test-pt-0047`: station 2 feeds three parcels, one completed, one on feeder/lift path, and one on a robot; station 1 closes. Expected station 2 display is `2/41`, actual remains `0/41` after the remaining parcels drop. Source analysis says robot and lift-module in-transit quantities were not removed, same as `minisort-test-pt-0046`.

## Unresolved Examples

- `minisort-test-pt-0046`: no raw logs, DB/cache snapshots, source diff, or post-fix retest is local.
- `minisort-test-pt-0047`: no raw logs, DB/cache snapshots, source diff, or post-fix retest is local; video frames confirm UI state but not the calculation data source.

## Specialist Routing

- Start with `scheduler-traffic` for locked-sowing allocation, station ownership, and in-transit count semantics.
- Add `embedded-software` only for source-code/formula review or if device callbacks still mutate in-transit quantity.
- Add `vision-media` for UI video/frame confirmation.
