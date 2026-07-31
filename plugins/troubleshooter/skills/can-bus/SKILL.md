---
name: can-bus
description: Use when diagnosis involves CAN, candump, pcap, CANopen, motor heartbeat, quick stop, TPDO/IO timing, boost-module voltage/current, or device state transitions.
---

# CAN Bus Specialist

## Focus

- CANopen/device state
- motor heartbeat loss
- quick stop and operation enabled transitions
- TPDO/IO timing and missed short pulses
- boost-module voltage/current
- candump/pcap timing around fault

## Checks

- Align CAN timestamps with NXP/system logs.
- Identify exact state transition sequence.
- Treat node state 0/`bootup` plus `CO_EM_HB_CONSUMER_REMOTE_RESET` as a
  CANopen-node epoch change. Compare it with controller uptime before calling a
  controller or whole-device reboot, and invalidate dependent positioning or
  homing state until the current node epoch is re-established.
- Separate device-reported state from upper state-machine interpretation.
- For pcapng link type `227`, decode the 16-byte SocketCAN frame directly
  (CAN ID, DLC, payload, interface timestamp). `tcpdump` showing
  `UNSUPPORTED` is not evidence that the capture is unreadable.
- For CANopen command timeouts, independently prove SYNC continuity,
  heartbeat/NMT state, SDO request and matching response, PDO/status change,
  and application callback/completion. A matching SDO download response can
  coexist with an application timeout; a missing SDO download response can
  coexist with an operational heartbeat. CAN physical-layer ACK only proves
  that at least one receiver acknowledged a frame; it is not the target-node
  SDO response or application completion. Do not collapse these layers into
  generic bus loss.
- For SDO aborts, decode the exact original numeric field before assigning a
  meaning; OCR and rendered ANSI reset bytes can append false digits. Preserve
  request/response time separately from the physical event, and require the
  requested value, units/scaling, object limit, response, and readback before
  treating a profile write as accepted.
- Resolve CAN node IDs to physical device names from the same runtime boot log
  or configuration before attributing an EMCY/status transition to the failed
  mechanism.
- Keep raw EMCY codes raw unless the exact vendor alarm table is available;
  do not infer low-voltage, overvoltage, or another named cause from a numeric
  code or nearby event alone.
- For motor PDO evidence, decode and label each plotted signal by CANopen
  object, not by anonymous channel names. Prefer EDS/DBC or captured SDO PDO
  mapping; if unavailable, mark object labels as inferred from CiA402 layout
  and data behavior.
- For a motor-direction mismatch, map command axis to CAN node, drive serial,
  harness, motor, and mechanism before interpreting values. Capture target
  position/velocity sign and scaling plus event-time SDO upload/download,
  acknowledgement, save action, reset persistence, and override state for
  `polarity(0x607E)`. A configuration UI or node number alone is not effective
  state or physical-component identity.
- For motor following-error, stall, overtorque, or current-abnormal cases,
  generate a three-panel evidence chart when raw CAN data exists:
  1. position following: demand versus actual position, with units/counts;
  2. speed response: demand versus actual velocity, with raw or scaled units;
  3. load evidence: torque/current demand versus actual, with raw or scaled
     units.
- Use one shared time axis aligned to the fault window, and mark command
  creation, target write/change, first warning, and fault timestamp.
- For quick stop, inspect whether IO changed, how long it lasted, and whether TPDO mode could miss it.
- For target-reached events, verify whether the motor moved after the event or repeated an old target.
- For low-voltage, correlate battery/boost-module evidence with shutdown or lift failure.
- For a powered-off two-terminator CAN bus, interpret approximately `60Ω` as
  both `120Ω` termination paths present and approximately `120Ω` as one path
  missing. If mechanism movement switches between those values, prioritize an
  intermittent open/high-resistance conductor, crimp, pin, or connector. Do
  not call it a CANH-CANL short without near-zero differential resistance or
  independent line-to-ground/line-to-supply evidence.
- For moving harnesses, record resistance or continuity throughout full
  mechanism travel, isolate both harness ends, compare board-side sockets, and
  test CANH/CANL separately using an authoritative pinout. A static normal
  reading and a visually intact cable do not exclude an internal strand fault.
- For a mechanical-noise case with a raw CAN CSV, full frame parsing can show
  capture continuity, heartbeat/SYNC presence, and whether EMCY frames exist.
  It cannot name torque, position, PD dwell, or retry behavior without the
  PDO/object dictionary and time alignment to the physical sound window; do
  not let generic live traffic override direct mechanical localization.

## Output

- exact frame/time evidence when available
- PDO object mapping and chart-format evidence when raw CAN motor data exists
- confirmed/excluded electrical or motor branches
- unknowns caused by missing CAN logs
- next CAN evidence needed
