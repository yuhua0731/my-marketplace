# Lift To Feeder Transfer Light Curtain Missing Causes Parcel Lost

## Symptoms

- Mini / M111 feeder retrofit or new feeder installation.
- The lift module and feeder transfer boundary lacks a Keyence light-curtain sensor.
- During throwing, the parcel reaches the `拉锯段` and the system reports `包裹丢失`; throwing cannot continue.
- Installing the missing light curtain restores normal feeder supply.

## Fault Tree

- Confirmed branch: missing transfer light-curtain coverage.
  - In `m111-pt-0033`, the source explicitly says no Keyence light-curtain sensor was installed between the lift module and feeder.
  - The local image shows the lift-module / feeder transfer area with red boxes marking the side positions around the transfer boundary.
  - The source resolution says the feeder worked normally after installing the light curtain.
- Likely branch: package-tracing state loses the parcel-presence handoff between lift and feeder.
  - The alarm appears when the parcel reaches the `拉锯段`, which is consistent with an expected sensor transition missing at the transfer boundary.
- Blocked confirmation branch: controller logs and sensor-state proof.
  - No local feeder log, CANIO input trace, wiring drawing, or post-fix validation image/log is available.

## Diagnostic Rules

- For Mini/M111 `包裹丢失` during throw at the `拉锯段`, verify the physical light-curtain coverage at the lift-module to feeder transfer before tuning software.
- If the Keyence light curtain is absent at this boundary, treat the case as an installation/design coverage gap, not as a robot dispatch, scheduler, or `sensor.json` position issue.
- After adding the light curtain, verify:
  - sensor power/alignment;
  - controller/CANIO input toggles when a parcel crosses;
  - feeder package-tracing log no longer reports parcel lost at the transfer;
  - a real throw test completes feeder supply.
- Keep missing light curtain distinct from mispositioned light curtain:
  - missing sensor coverage -> install/commission the transfer detector;
  - existing sensors but slide/multi-package/length errors -> inspect `/etc/station_config/sensor.json` and physical sensor order.

## Evidence Needed

- Feeder package-tracing logs around `包裹丢失`.
- CANIO or controller input trace for the transfer light-curtain signal before and after installation.
- Electrical drawing / IO table showing the expected Keyence light-curtain position and input mapping.
- Post-fix image or video showing the installed light curtain and parcel crossing test.

## Logs And Files To Inspect

- Feeder package-tracing log around `包裹丢失`, `拉锯段`, `package lost`, `lost package`, `length_sensor_state`, and transfer sensor events.
- CANIO / sensor input state logs for the added Keyence light curtain.
- IO table, installation drawing, and wiring record for the lift-to-feeder transfer detector.

## Likely Causes

- Keyence light curtain omitted during the new feeder installation or retrofit.
- Transfer detection point not covered by any installed sensor, leaving the package-tracing state machine without the expected parcel-presence transition.
- IO table, installation checklist, or commissioning checklist did not enforce the lift-to-feeder boundary detector.

## Exclusion Checks

- Exclude feeder sensor-position configuration only after verifying all required light curtains are physically present and controller input states toggle.
- Exclude robot or scheduler root cause when installing the missing light curtain restores normal feeder supply.
- Exclude J5/J6 feeder panel power wiring unless the immediate evidence is sensor port no-voltage rather than absence of the sensor at the boundary.
- Exclude workstation/WLED routing; this is feeder/lift transfer detection.

## Confirmed Examples

- `m111-pt-0033`: Mini M111 new feeder installation lacked the Keyence light curtain between the lift module and feeder. During throwing, parcels reached the `拉锯段` and triggered `包裹丢失`, preventing throwing. The source states that after installing the light curtain, feeder supply was normal.

## Unresolved Examples

- `m111-pt-0033`: missing feeder logs, CANIO input traces, IO/wiring drawing, and post-fix media keep the controller-side confirmation blocked, even though the operational resolution is clear.

## Specialist Routing

- Start with `vision-media` for physical detector presence, coverage, bracket position, and parcel-crossing path.
- Use `embedded-software` for feeder package-tracing state and transfer sensor event interpretation.
- Add `can-bus` or CANIO review only if the sensor is present but input state does not toggle or is mapped incorrectly.
- Add `scheduler-traffic` only if package ownership or throw task state remains inconsistent after transfer detection is verified.
