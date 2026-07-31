# S321 Fault Taxonomy

## Feeder And Scan Position Boundary

- `omnisort.s321.loading_belt_scan_stop_position_overlap`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: scan succeeds, robot reaches or finishes mission, but the parcel remains on the loading/last feeder segment.
  - Primary evidence: same-parcel RFID receive and barcode assignment; stationary parcel on the last visible section; aligned raw event search for `0x02 包裹过扫描段`; effective stop-position values and head/target comparison.
  - Boundary clue: a later sample may show `package_to_waiting_distance` tiny but positive and `head_position_in_m` just below `vpoint_waiting_on_loading_belt_in_meter`; correlate it to the incident before calling it causal.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/loading-belt-scan-stop-position-overlap.md`.

## Feeder RFID Acquisition Window

- `omnisort.s321.rfid_small_tag_belt_transfer_read_window`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: small RFID garment labels read when placed top-down/static, but low read-rate or delayed read occurs during horizontal belt-to-belt feeder transfer.
  - Primary evidence: correlated reader/MQTT/RCS timestamps plus controlled static-versus-dynamic trials across tag, package, geometry, and speed variables. The `5cm x 3cm` tag, `0.6m/s` speed, two-second hold, and relocation result in the seed case are source claims, not direct media measurements.
  - Control boundary: hold an unidentified parcel in the accessible first segment; release it only after positive read-to-parcel association and delay admission of the next identity until handoff.
  - Primary specialists: `vision-media`, `hardware`, `embedded-software`, `scheduler-traffic`.
  - Knowledge: `knowledge/rfid-small-tag-belt-transfer-read-window.md`.

## Evidence Status

- Treat scan-success logs as exclusion evidence against RFID/scanner read failure.
- Treat millimeter-level position gaps as meaningful when the state machine uses strict threshold crossing.
- Treat scan acquisition, scan-section transition, and pickup as separate milestones tied by parcel UUID and timestamp.
- Do not generalize a proposed stop-position offset without effective config, positioning tolerance, and post-change regression evidence.
- Do not merge scan-success position-boundary failures with RFID low-read-rate cases.
- Treat static-read success plus dynamic-transfer failure as evidence for read-window geometry, tag orientation, package material, or antenna placement; do not jump straight to RCS scheduling.
- A fixed unread-wait can be a throughput risk and is not proof of read success when the tag may be outside the reader field.
- Package motion and operator contact do not prove RFID state, exact latency, or read success without a synchronized reader/RCS event.
- Treat vendor tag-quality/material opinions and source-reported operational improvement as bounded claims until controlled telemetry and throughput tests corroborate them.
