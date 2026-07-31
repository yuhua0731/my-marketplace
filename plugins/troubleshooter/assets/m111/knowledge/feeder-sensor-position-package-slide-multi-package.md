# M111 Feeder Package-Tracking Alarms And Recovery Timeout

## Symptoms

- Mini/M111 no-scan infeed reports `供包机包裹滑动` after the first feeder light curtain.
- Direct use of the second feeder section reports `供包机多包`.
- Recovery waits for a shuttle, briefly enters force throw/unload, and may appear stuck for about one minute.

## Fault Tree

- Initial feeder classification branch.
  - Source-reported: changing light-curtain positions in `/etc/station_config/sensor.json` resolved the alarms.
  - Observed: package tracing reports both length and position checks false, unknown package detection, `length_sensor_state 0`, `LENGTH_SENSOR_ERROR`, and distinct `LOADING_ERROR` types `1` and `9`.
  - Open alternatives: physical sensor mounting/order, controller input state, or error-code/state-machine mapping.
- Recovery-wait branch.
  - Central control can report `RECOVER_CONVEYOR_ERROR_WAITING_SHUTTLE_AT_SITE` until a shuttle reaches the feeder error site.
  - Once present, robot 013 changes to force unload and normally exits the physical action in about 4-5 seconds.
- Stop-command timeout branch.
  - After `stop force unload action`, central starts a timer for `funcId: 14, funcValue: 1`.
  - `SEND_UDP_COMMAND_TIMEOUT` exactly 60 seconds later explains the one-minute state boundary; it does not prove one minute of physical unloading.
  - In the reviewed incident, robot 013 entered Emergency during recovery, emitted persistent CANopen index-`0x6064` read errors, then reconnected MQTT and reset CAN nodes. This is a time-aligned secondary branch, not a confirmed cause of the feeder alarms.

## Diagnostic Rules

- Align the UI alarm time with feeder `LOADING_ERROR ... error type`, package length/position checks, and central `CONVEYOR_EVENT_0X01/0X09`.
- Compare `/etc/station_config/sensor.json` with measured first/second-section geometry, light-curtain order, coordinate origin, and parcel travel direction before replacing hardware.
- Treat high-frequency `package infeed error skip, sensors[0].length_sensor_state 0` as a package-tracing symptom. It does not alone distinguish config mismatch, mounting, input, or software mapping.
- Require a before/after config diff and repeat tests through both feeder sections before calling the configuration cause confirmed.
- Measure force-unload duration separately from command-acknowledgement duration:
  - action: `change to force unload` through `stop force unload action`;
  - acknowledgement: `create send udp command timer, funcId: 14` through success or `SEND_UDP_COMMAND_TIMEOUT`.
- When `funcId 14` times out, align robot Emergency, CANopen, MQTT reconnect, node reset, and response evidence before changing conveyor recovery logic.

## Evidence Needed

- Before/after `/etc/station_config/sensor.json`, deployed hash, and exact changed coordinates.
- Physical light-curtain order/position measurements and controller input transitions.
- Authoritative mapping from feeder error types and `0X01/0X09` to Chinese UI alarms.
- Post-fix feeder/central logs from controlled first- and second-section tests.
- Synchronized robot/recovery video plus raw UDP/CAN evidence for the `funcId 14` response.

## Logs And Files To Inspect

- Feeder: `package_tracing.c`, `package_length_is_correct`, `package_position_is_correct`, `unknown package detected`, `length_sensor_state`, `LENGTH_SENSOR_ERROR`, `LOADING_ERROR`.
- Central: `CONVEYOR_EVENT_0X01`, `CONVEYOR_EVENT_0X09`, `RECOVER_CONVEYOR_ERROR_WAITING_SHUTTLE_AT_SITE`, `change to force unload`, `stop force unload action`, `funcId: 14`, `SEND_UDP_COMMAND_TIMEOUT`.
- Robot: `IntoEmergency`, CANopen index `6064`, MQTT disconnect/reconnect, CAN-node reset, and decoded command response.

## Likely Causes

- Configured light-curtain positions/order do not match physical feeder geometry. Confidence is medium because this is the source-reported fix without a config diff.
- Sensor mounting/input or package-tracing mapping produces impossible length/position transitions.
- Robot Emergency or communication/CANopen instability prevents stop-force-unload acknowledgement and holds the central state until its 60-second timeout.

## Exclusion Checks

- Exclude a physically continuous one-minute force unload when the action ends after 4-5 seconds and only the acknowledgement timer continues.
- Exclude robot 013 as sufficient cause of the initial slide/multi-package alarm when feeder package-tracing errors occur first.
- Exclude sensor replacement until config-to-physical alignment and input transitions are checked.
- Exclude confirmed configuration root cause without a before/after diff, measured alignment, and post-fix repeat.
- Exclude workstation/WLED routing.

## Confirmed Examples

- `m111-pt-0035`: video shows `供包机多包` at `17:13:57`, recovery waiting for a robot, and `供包机包裹滑动` at `17:14:57`. Feeder logs show error types `1` and `9` with invalid package-tracing state. Central logs show short force-unload windows followed by 60-second `funcId 14` timeouts. The source reports a `sensor.json` light-curtain-position fix, but the exact config change and post-fix proof are absent.

## Unresolved Examples

- `m111-pt-0035`: exact sensor coordinate error, error-code dictionary, post-fix recurrence result, and robot-013 stop-command failure cause remain unknown.

## Specialist Routing

- Start with `embedded-software` for feeder package tracing, sensor config, and robot state evidence.
- Add `scheduler-traffic` for shuttle wait, force-unload state, and command timer ordering.
- Use `vision-media` for light-curtain/parcel sequence and physical action duration.
- Use `can-bus` for robot Emergency, persistent CANopen failures, and missing command acknowledgement.
