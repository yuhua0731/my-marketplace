# M004 Fault Taxonomy

## Camera Decode And Homing

- `omnisort.m004.allcandm_seam_crop_marker_detection`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: MiniSort Pro no-scan loading mode reports `移动时标记点检测异常` after locking `M004R`.
  - Primary evidence: event-aligned `dmenc: datamatrix decode failed`, raw frame and crop boundaries, exact seam/lock position, and selected upper/lower rows crossing a code band.
  - Evidence boundary: a later decoder error or untimestamped annotated frame supports the branch but does not prove it caused the UI alarm.
  - Primary specialists: `vision-media`, `embedded-software`, `robot-motion`; add `can-bus` only after direct CAN/drive evidence appears or the decode branch is excluded.
  - Knowledge: `knowledge/allcandm-seam-crop-marker-detection.md`.

- `omnisort.m004.allcandm_dense_center_offset_shuttle_home_fail`
  - Product line: OmniSort / 慧仓闪电播.
  - Typical symptom: MiniSort Pro self-test startup reports `SHUTTLE_HOME_FAIL` or `回原点时编码器异常` for `M004R` at feeder/conveyor position.
  - Primary evidence: robot at feeder-position code strip, decode debug image showing center-line mismatch, and `AllCANDM/dense_center_offset` value `0`.
  - Primary specialists: `robot-motion`, `vision-media`, `embedded-software`; add `can-bus` only when encoder/drive/CAN evidence remains after decode checks.
  - Knowledge: `knowledge/allcandm-dense-center-offset-shuttle-home-fail.md`.

## Evidence Status

- Treat the encoder-abnormal popup as symptom text, not proof of encoder hardware failure.
- Treat the marker-detection popup as symptom text, not proof of CAN or motor failure.
- For feeder-position homing failures, inspect DM/barcode decode geometry before replacing encoder/drive hardware.
- For seam-position marker failures, inspect ALLCAN-DM selected rows, crop window, and raw image before replacing hardware.
- Align UI and decoder clocks, robot identity, and event ID before treating a decode line as the marker-alarm cause.
- Do not infer the content of a source image whose media token is empty.
- Require before/after config and retest evidence before declaring the offset adjustment fully verified.
- Align historical `SCAN OUT OF AREA` rows with the actual homing alarm before using them as causal evidence.
