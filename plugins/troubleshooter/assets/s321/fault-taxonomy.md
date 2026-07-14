# S321 Fault Taxonomy

## Feeder And Scan Position Boundary

- `omnisort.s321.loading_belt_scan_stop_position_overlap`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: scan succeeds, robot reaches or finishes mission, but the parcel remains on the loading/last feeder segment.
  - Primary evidence: `0x02 包裹过扫描段` missing; `package_to_waiting_distance` is tiny but positive; `head_position_in_m` is just less than `vpoint_waiting_on_loading_belt_in_meter`.
  - Primary specialists: `embedded-software`, `scheduler-traffic`, `vision-media`.
  - Knowledge: `knowledge/loading-belt-scan-stop-position-overlap.md`.

## Feeder RFID Acquisition Window

- `omnisort.s321.rfid_small_tag_belt_transfer_read_window`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: small RFID garment labels read when placed top-down/static, but low read-rate or delayed read occurs during horizontal belt-to-belt feeder transfer.
  - Primary evidence: `5cm x 3cm` small tag, transparent garment bag, operator must press/hold about 2 seconds, `0.6m/s` feeder speed, reader relocation to throwing/first segment improves operational result.
  - Primary specialists: `vision-media`, `embedded-software`, `scheduler-traffic`.
  - Knowledge: `knowledge/rfid-small-tag-belt-transfer-read-window.md`.

## Evidence Status

- Treat scan-success logs as exclusion evidence against RFID/scanner read failure.
- Treat millimeter-level position gaps as meaningful when the state machine uses strict threshold crossing.
- Do not merge scan-success position-boundary failures with RFID low-read-rate cases.
- Treat static-read success plus dynamic-transfer failure as evidence for read-window geometry, tag orientation, package material, or antenna placement; do not jump straight to RCS scheduling.
- A fixed unread-wait can be a throughput risk and is not proof of read success when the tag may be outside the reader field.
