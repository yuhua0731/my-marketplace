# S321 RFID Small Tag Belt Transfer Read Window

source_set: `s321-pt-0138`
case_count: 1
status: runtime guidance for delayed or missing RFID acquisition during dynamic two-segment feeder transfer

## Scope And Routing

- Product line: OmniSort / 慧仓闪电播.
- Project context: S321 two-segment feeder with RFID identity before parcel release.
- Use this branch when RFID reads are missing or delayed before a reliable parcel identity exists.
- If a same-parcel RFID/barcode event already exists and the parcel then fails to cross the scan/loading boundary, use `omnisort.s321.loading_belt_scan_stop_position_overlap` instead.
- Specialists: `vision-media`, `hardware`, `embedded-software`, `scheduler-traffic`.

## Symptoms

- A small garment RFID label reads in static/top-down placement but is delayed or missed during horizontal belt-to-belt transfer.
- Read success changes with package orientation, edge position, motion path, or manual repositioning.
- Fixed dwell is proposed to gain read time, but unread orientations remain possible and throughput is at risk.
- The system needs to prevent an unidentified parcel from leaving the operator-accessible segment.

## Evidence Boundary

- Direct media from the source confirms only a printed retail label under/against translucent material and one short feeder event with sustained operator contact.
- The media does not expose the RFID inlay, tag quality, reader field, reader UI, tag ID, MQTT/RCS state, measured belt speed, or an unambiguous read-success instant.
- Static/top-down success, dynamic/horizontal delay, the unsuccessful angle change, first-segment relocation, operational improvement, `1060 items/hour`, and the `1200 items/hour` target are source-reported claims.
- Vendor comments about tag quality and silver-thread garments are hypotheses until controlled tests and per-read telemetry support them.

## Fault Tree

1. Establish the acquisition boundary.
   - Correlate tag ID and timestamps across reader output, MQTT, RCS parcel association, hold, and release.
   - If a valid same-parcel identity exists, leave this branch and inspect downstream transition or conveyor state.
2. Reproduce static versus dynamic behavior.
   - Use the same tag and reader configuration for static/top-down placement and controlled horizontal transfer.
   - Record read count, latency, RSSI when available, antenna/channel, speed, orientation, and package path for every trial.
3. Split tag and package variables.
   - Vary tag lot/inlay, side/orientation, edge/height, garment material, metallic or silver-thread content, and package posture one variable at a time.
4. Inspect reader-field geometry and configuration.
   - Capture antenna position, angle, distance, power, channel, polling, shielding, and firmware/config before moving hardware.
   - Map the effective read zone across the actual transfer trajectory; angle alone is not a complete geometry test.
5. Verify hold-before-release and admission ordering.
   - Hold an unread parcel in the accessible first/throwing segment.
   - Release only after the reader event is associated with that parcel.
   - Admit the next RFID identity only after the current parcel crosses the configured handoff boundary.
6. Validate capacity and integrity.
   - Measure read success, latency percentiles, false/duplicate IDs, manual interventions, and sustained throughput with representative prepared feeding.

## Evidence Needed

- Raw reader/vendor-software records with tag ID, read count, RSSI, antenna/channel, and failed/successful latency.
- Aligned MQTT and RCS records for parcel association, first-segment hold/release, handoff, and admission of the next code.
- Before/after reader position, angle, distance, power, polling, firmware, and configuration snapshots.
- Controlled repeated matrix across tag lot, orientation, package edge/height, material, metallic content, speed, and transfer path.
- Post-change read-rate and latency distributions, duplicate/false-read checks, manual-intervention count, and sustained contractual-throughput result.

## Logs And Files To Inspect

- Reader/vendor-software export containing tag IDs, per-read timestamps, antenna/channel, RSSI or equivalent signal data, and read counts.
- MQTT broker/client records and RCS logs covering the same tag, parcel association, hold, release, handoff, and next-code admission window.
- Reader configuration and firmware export plus measured before/after antenna position, angle, distance, power, and shielding.
- Trial sheet keyed by tag lot, inlay, material, orientation, edge/height, speed, read latency, result, and manual intervention.
- Continuous-feed acceptance report with read reliability, false/duplicate IDs, latency percentiles, interventions, and sustained throughput.

## Likely Causes

- Insufficient or inconsistent field exposure during the actual horizontal transfer trajectory.
- Tag orientation, package posture, edge/height, inlay variation, or material coupling that changes effective readability.
- Reader position/configuration that leaves part of the transfer path outside the reliable read zone.
- Hold/release or next-code admission ordering that allows an unidentified or ambiguously associated parcel to advance.
- These are fault branches to test, not confirmed causes for the seed case.

## Diagnostic Rules

- Static success plus dynamic failure prioritizes exposure time, orientation, coupling, and transfer trajectory, but does not by itself prove antenna geometry.
- A fixed wait does not repair a tag that remains outside the effective field or in a non-readable orientation; validate geometry before trading throughput for dwell.
- When parcel identity is uncertain, hold the parcel in an accessible first segment and release only after positive read-to-parcel association.
- Do not admit a new RFID identity until the current parcel crosses the handoff boundary; verify reader, MQTT, and RCS ordering as one timeline.
- Isolate tag, material, orientation, geometry, speed, and software variables with repeated per-read telemetry.
- Accept a mitigation only when read reliability and sustained throughput both pass, including false/duplicate-ID and manual-intervention criteria.
- Keep vendor opinions and source-reported improvements as hypotheses or operational claims until controlled evidence corroborates them.

## Exclusion Checks

- Do not merge this pre-acquisition branch with scan-success/`0x02`/position-threshold failures.
- Do not call RCS scheduling the primary cause before proving that the reader acquired and associated a code.
- Do not accept fixed dwell as a repair if edge/orientation cases remain unreadable or throughput falls.
- Do not promote tag quality, garment material, or silver thread to root cause without a controlled sample matrix.
- Do not generalize one unsuccessful reader-angle change; capture effective geometry and field coverage for the installation.
- Do not infer RFID state, exact delay, speed, or read success from package motion or operator contact alone.
- Do not call closure from an operationally improved source statement or a throughput result below the contractual target.

## Confirmed Examples

- `s321-pt-0138`: the source reports static/top-down success and delayed horizontal transfer, an unsuccessful angle change, and improved containment after moving the read gate to the first/throwing segment. This supports the read-window and hold-before-release workflow, not a confirmed physical root cause.

## Unresolved Examples

- `s321-pt-0138`: tag/inlay quality, material coupling, effective field geometry, exact read latency, MQTT/RCS ordering, post-change reliability, and the `1200 items/hour` target remain unproven.

## Search Terms

`S321`, `RFID扫码成功率较低`, `RFID标签纸`, `小标签`, `静态读取`, `水平进入`, `皮带与皮带交互`, `读窗`, `边缘位置`, `等待x秒`, `投包段`, `第一段`, `读到码后放行`, `RCS`, `MQTT`, `1060件/小时`, `1200件/小时`.

## Specialist Routing

- `vision-media`: establish package trajectory, tag-facing side, edge/height, hand contact, and what the media cannot prove.
- `hardware`: map antenna/read-field geometry, coupling, shielding, power, tag/inlay, and material branches.
- `embedded-software`: correlate reader output, MQTT events, parcel association, and controller hold/release state.
- `scheduler-traffic`: verify first-segment admission, handoff, current-parcel ownership, and next-code ordering.
