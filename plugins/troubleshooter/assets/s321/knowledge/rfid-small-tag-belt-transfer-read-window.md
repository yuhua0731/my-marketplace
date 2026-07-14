# S321 RFID Small Tag Belt Transfer Read Window

source_set: `s321-pt-0138`
case_count: 1 S321 RFID acquisition/read-window case
status: runtime routing rules for low RFID read-rate on small garment labels during dynamic feeder transfer

## Symptoms

- Project/site: `S321`.
- Product line: OmniSort / 慧仓闪电播.
- A small RFID label paper is attached inside or onto a transparent plastic garment bag.
- During feeder tests, one tag type often cannot be read while the parcel passes through the feeder.
- The operator must press or hold the item for about 2 seconds before read-success sound is heard.
- Test feeder speed: `0.6m/s`.
- Low-read-rate label size: `5cm x 3cm`.
- Static/top-down placement on the belt with the RFID reader can read successfully, but horizontal belt-to-belt transfer often needs several seconds before a successful read.

## Fault Tree

1. Confirm whether the fault is before or after scan acquisition.
   - This branch is for low read-rate or delayed RFID acquisition.
   - If logs already show `RFID-mqtt` receive and `parcel receive scan barcode`, use the scan-state/position branch instead.
2. Compare static and dynamic read behavior.
   - Static/top-down placement success but dynamic horizontal transfer delay points to read-window geometry.
   - Investigate antenna field exposure time, tag orientation, package edge position, and transfer speed before blaming RCS scheduling.
3. Inspect tag/package variables.
   - Small `5cm x 3cm` tag.
   - Transparent garment bag, folds, glare, and tag near the package surface/edge.
   - Supplier feedback says RFID tag quality varies and some garments contain silver thread that may affect reads.
4. Evaluate mitigation candidates.
   - Tilting the RFID reader did not solve the low read-rate in this case.
   - A fixed wait after unread scan can reduce efficiency and still fail when the tag is outside the readable field.
   - Moving the RFID reader/read gate to the throwing/first segment lets the system hold unread parcels before release and lets the operator reposition them.
5. Verify the gated-release flow.
   - RFID read success should occur before RCS releases/controls the throwing segment belt.
   - If unread, the package remains on the first segment and can be repositioned.
   - Retest must cover both read success and throughput against the `1200件/小时` target.

## Evidence Needed

- Raw RFID reader logs or vendor software screenshots showing failed/successful reads and latency.
- RCS/MQTT logs proving whether and when the RFID code was reported.
- Reader antenna mounting position/angle before and after relocation.
- Feeder speed, package path, tag side/orientation, and package edge position.
- Tag sample matrix across tag type, garment material, and silver-thread garments.
- Throughput test evidence after the relocation, especially whether `1200件/小时` is reached.

## Logs And Files To Inspect

- Case body: `cases/accepted/s321/0138-A0newitntiPz15kb8o3cAA3OnAe-2026-05-09-S321-RFID扫码成功率较低-影响供包作业.md`.
- Image: `assets/s321-pt-0138/retry-image-001-KEh2b0sqAovkCyxmUIKcyUENnmg.jpg`.
  - Shows the small label on transparent/semi-transparent bag material.
  - Shows barcode text `00015310447`, QR code, glare/fold/edge conditions, and small target size.
- Video: `assets/s321-pt-0138/retry-source-V6yrbkF82olzC6xLRQZc6Vc9n4g.mp4`.
  - Local metadata: MP4, H.264/AAC, about `5.2s`, size `3048069` bytes.
  - Representative frames show an operator feeding a plastic-wrapped garment package into the feeder/throwing belt, with the small label visible on the package.
- Search terms: `s321-pt-0138`, `S321`, `RFID扫码成功率较低`, `RFID标签纸`, `透明塑料服装袋`, `5cm`, `3cm`, `0.6m/s`, `小标签`, `手摁两秒`, `皮带与皮带交互`, `水平进入`, `投包段`, `RCS控制投包段皮带`, `MQTT`, `1060件/小时`, `1200件/小时`.

## Likely Causes

- The small RFID tag does not stay long enough or correctly oriented inside the antenna read field during dynamic belt-to-belt transfer.
- The label is near the package face/edge on transparent garment packaging, so folds, bag surface geometry, and package posture affect coupling.
- Tag quality variation and garment material, including possible silver-thread interference, may add read latency.
- The original reader/read gate placement allows unread packages to leave the operator-accessible correction zone.

## Diagnostic Rules

- When static placement reads but dynamic transfer does not, investigate read field geometry and tag exposure time before software scheduling.
- A fixed wait is weak if the package can be outside the reader field or at an unreadable orientation; it may reduce throughput without improving success rate.
- Prefer a hold-before-release gate: place the reader where unread packages remain accessible, then release the next belt only after RFID read success.
- Verify both read-rate and throughput; improved read success is not sufficient when the target is `1200件/小时`.
- Treat supplier comments about tag quality/material as hypotheses until reader logs and controlled tag/material tests confirm them.

## Exclusion Checks

- Do not merge with S321 scan-success/position-threshold failures; this case is about RFID acquisition before reliable scan success.
- Do not diagnose robot pickup or mission assignment first when the evidence is unread/delayed RFID acquisition.
- Do not claim the fixed-delay approach solves the case unless the unread edge/orientation cases become readable and throughput remains acceptable.
- Do not call closure from the `1060件/小时` result alone because the source records a `1200件/小时` contract target.

## Confirmed Examples

- `s321-pt-0138`: a `5cm x 3cm` small RFID label on a transparent garment bag read successfully when placed top-down on the reader belt, but often delayed during horizontal belt-to-belt transfer. Tilting the reader did not solve the issue. The operationally useful fix was moving the RFID read gate to the throwing/first segment so unread packages stay accessible until RFID read success.

## Unresolved Examples

- `s321-pt-0138`: raw RFID/RCS/MQTT logs, reader configuration, controlled tag/material tests, and formal post-change `1200件/小时` throughput proof are missing.

## Specialist Routing

- Start with `vision-media` for tag size, bag material, edge placement, and feeder transfer posture.
- Add `embedded-software` for RFID reader integration, MQTT reporting, and RCS belt-release gating.
- Add `scheduler-traffic` for package admission sequencing when the first/throwing segment holds unread items.
