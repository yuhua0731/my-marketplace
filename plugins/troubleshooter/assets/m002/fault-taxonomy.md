# M002 Fault Taxonomy

## OmniSort Registration And Map Bounds

- `omnisort.m002.register_offset_out_of_track_bounds_bad_map`
  - Symptom: one shuttle stays in initialization because its raw and serialized
    registration position exceeds the effective track bound; a wrong tooth/map
    entry is one branch until the deployed map and coordinate provenance prove it.
  - Evidence boundary: compare raw position, transformed/rounded request,
    event-time bound, response and per-robot status. Global startup success or a
    later in-range registration does not prove root-cause correction.
  - Knowledge: `knowledge/register-offset-out-of-track-bounds.md`.

## OmniFlow ALLCAN Node Response Loss

- `omniflow.m002.allcan_node_reboot_sdo_timeout`
  - Symptom: post-motion verification sends node-16 SDO uploads, receives no response, and times out while the node is pre-operational.
  - Knowledge: `knowledge/allcan-node-reboot-sdo-timeout.md`.

## OmniFlow Finger Motor Target Miss

- `omniflow.m002.finger_motor_target_miss_low_output_live_can`
  - Symptom: one finger motor misses target with low current, torque, and speed while node-specific heartbeat, PDO, and SDO remain live.
  - Knowledge: `knowledge/finger-motor-target-miss-low-output-live-can.md`.

## Evidence Boundaries

- Do not merge a target-position miss with an SDO timeout unless the same event window contains the request/response failure.
- Live CAN excludes only broad communication loss in the observed window; it does not prove driver, power, wiring, command, or mechanism health.
- Treat undocumented raw fields and electrical claims as unknown/source claims until a schema, measurement record, repair, and recurrence retest are available.
