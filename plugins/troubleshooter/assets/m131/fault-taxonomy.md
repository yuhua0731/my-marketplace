# M131 Fault Taxonomy

## Scanner Interface And Station Binding

- `omnisort.m131.handheld_scanner_usb_no_com_binding`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: Honeywell `OH4503` handheld scanner is seen as a USB device instead of a COM/serial port, so RCS cannot receive COM scanner data or bind the scanner to the correct feeder/workstation station.
  - Primary evidence: exact scanner model suffix such as `OH4503-1-1USB`, OS device-class/COM-port evidence, RCS scanner binding configuration, and replacement/retest proof.
  - Primary specialists: `embedded-software`, `workstation`, `vision-media`.
  - Knowledge: `knowledge/handheld-scanner-usb-no-com-binding.md`.

## Evidence Status

- Treat scanner model family names as insufficient; preserve exact interface suffixes such as `1USB`.
- Treat FAT with substitute/self-provided scanners as weak evidence for the shipped scanner model.
- Do not diagnose barcode focus/format/scan-result mapping until the scanner input reaches RCS through a supported interface.
