# M131 Fault Taxonomy

## Scanner Interface, Source Identity, And Station Binding

- `omnisort.m131.handheld_scanner_usb_no_com_binding`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: a handheld scanner is reported as USB instead of COM, or barcode data reaches RCS but cannot be attributed persistently to the correct feeder side on a multi-scanner PC.
  - Primary evidence: exact model/PN/serial, USB/PnP/interface/driver/COM identity, unique-barcode source trace, RCS adapter and station-binding configuration, full-topology FAT, and reconnect/reboot/order retest.
  - Primary specialists: `scanner-integration`, `workstation`, `embedded-software`, `vision-media`.
  - Knowledge: `knowledge/handheld-scanner-usb-no-com-binding.md`.

## Evidence Status

- Treat scanner model family names and suffixes as identity evidence, not proof of supported USB/HID/virtual-COM profiles.
- Treat `扫码成功` as decode/ingress evidence only; it does not prove physical-source or station ownership.
- Identify the data owner of `暂无数据`; it can coexist with accepted barcode values elsewhere in the UI.
- Require stable physical scanner -> OS identity -> RCS input -> feeder-side mapping across replug, reboot, connection-order, and UI-mode changes.
- Treat FAT with substitute/self-provided scanners as weak evidence for the shipped scanner model.
- Do not diagnose barcode focus/format when accepted scans are visible, and do not call the exact scanner incapable of COM without OS plus manual/supplier evidence.
