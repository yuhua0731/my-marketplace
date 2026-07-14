# Robot Direction Config Migration Collision

source_set: `m111-pt-0057`
case_count: 1 M111 / M123Pro cross-project robot direction configuration collision case
status: runtime routing rules for M111 startup collision caused by persisted walking and receiving/throwing direction configuration mismatch

## Symptoms

- M111 uses M123Pro robot hardware and collides after startup.
- Anti-collision posts are damaged.
- Source states the robot walking direction and receiving/throwing direction configuration are reversed.
- The robot had been moved from an M123 environment where two robots on the upper layer used opposite running directions.
- The direction setting was configured when central control added the robot and persisted after power loss.
- M111 central-control version was older and lacked the add-robot direction configuration flow.

## Fault Tree

1. Confirm robot provenance.
   - Identify whether the robot came from M123, another layer, or another project with different direction conventions.
   - Record robot ID, source project, target project, layer, and station/lane.
2. Inspect persisted direction configuration.
   - Check walking direction and receiving/throwing direction, not only robot model or firmware.
   - Treat persisted configuration as live state after power loss; rebooting the robot does not prove the value was reset.
3. Compare central-control feature parity.
   - If the source project can set direction during add-robot but destination M111 cannot, this is version/feature skew.
   - Upgrade or add the Mini Pro-style add-robot direction configuration flow for Mini Plus/M111.
4. Validate traffic release.
   - Before releasing robots into traffic, run a low-speed direction sanity test and confirm receive/throw orientation against the map and station layout.
   - Include this in robot replacement and field maintenance handover.
5. Continue only if direction is verified correct.
   - If direction is correct, investigate map orientation, scheduler reservations, localization, obstacle handling, and robot-motion logs.

## Evidence Needed

- Robot ID and source/target project or layer record.
- Central-control add-robot configuration screenshots or API/config export for walking direction and receiving/throwing direction.
- Robot parameter dump proving the persisted direction value before and after migration.
- Startup collision video/photos and damaged anti-collision-post photos.
- Scheduler/RCS and robot-motion logs around startup and collision.
- Post-fix retest showing direction configuration can be set in the M111/Mini Plus add-robot flow and prevents recurrence.

## Logs And Files To Inspect

- Central-control robot list/add-robot configuration records for direction fields.
- Robot parameter/config export for walking direction and receive/throw direction.
- Operation logs around robot import/add, startup, traffic release, and emergency stop.
- Scheduler/RCS traffic logs for assigned path, lane, station, reservation, and collision window.
- Robot motion logs for commanded direction, actual movement direction, pose, and stop event.

## Likely Causes

- Cross-project robot replacement carried a persisted direction configuration from M123 into M111.
- M111 central-control version lacked the direction-setting UI/API during add-robot, so operators could not correct or see the mismatch.
- Commissioning/maintenance process did not require direction sanity checks before traffic release.

## Exclusion Checks

- Do not diagnose generic scheduler collision first when the source names reversed walking and receiving/throwing direction.
- Do not treat damaged anti-collision posts as the root cause; they are collision consequences.
- Do not classify this as embedded motion-control failure unless logs show configured and commanded direction are correct but physical motion is still wrong.
- Do not blame field operation alone when the destination UI lacks the required direction configuration path.

## Confirmed Examples

- `m111-pt-0057`: M111 used M123Pro robots and collided after startup, damaging two anti-collision posts. Source analysis says M123 upper layer had two robots with opposite running directions; direction was configured during central-control add-robot and persisted after power loss. A robot with opposite direction configuration was moved to M111, whose older central-control version lacked the add-robot direction configuration function, causing mismatch and collision risk.

## Unresolved Examples

- `m111-pt-0057`: no local collision video/photos, central-control configuration screenshot, robot parameter dump, traffic logs, robot-motion logs, or post-fix retest are available. Use this as a configuration-provenance and feature-parity diagnostic pattern.

## Specialist Routing

- Start with `scheduler-traffic` for robot add/import records, traffic release, station/lane assignment, and direction sanity gates.
- Add `robot-motion` for commanded versus actual movement direction and receiving/throwing orientation.
- Add `embedded-software` only if direction configuration is correct but robot motion direction remains wrong.
- Add `vision-media` if collision video or damaged-post photos are available.
