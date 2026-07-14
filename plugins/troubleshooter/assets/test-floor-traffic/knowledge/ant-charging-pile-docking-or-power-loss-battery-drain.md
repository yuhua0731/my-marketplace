# Ant Charging Pile Docking Or Power-Loss Battery Drain

Runtime area: `omniflow.test_floor.ant_charging_pile_docking_or_power_loss_battery_drain`

## Symptoms

- OmniFlow Ant is found power-depleted, low-battery shutdown, or `馈电关机` at or near a charging pile.
- Robot-side logs show `bat_percentage` draining to `0` while `current_x/current_y` stay fixed and motor velocity is zero.
- Source or photos mention charging pile, duckbill, charging port, charger height/alignment, breaker, switch, power connector, or charger trip.
- The archive may say `scheduler_traffic`, but the first root branch is charger contact/power when the robot is already stationary at a charger.

## Fault Tree

1. Confirm the stationary drain pattern.
   - Read robot-side logs for `robotLabel`, `bat_percentage`, `current_x`, `current_y`, and motor velocity.
   - If battery decreases to `0` while `current_x/current_y` remain fixed and `motor_1_vel = 0, motor_2_vel = 0`, treat it as a stationary drain-at-charger problem.
2. Split the charger branch.
   - Mechanical docking/contact failure: duckbill did not enter the charging port, height/alignment changed, connector travel is blocked, or contacts are worn.
   - Charger power/trip failure: breaker/switch is off or tripped, AC input is absent, plug/socket is loose, charger output relay/contactor is off, or the pile was manually powered down.
3. Check scheduler only after charger contact/power.
   - Scheduler may route the robot to the charger, but it does not explain continued drain at a stationary charger coordinate unless logs show wrong-pile assignment, early charge release, or no charging task.
4. Exclude boost/CAN stale-battery branch unless there is direct CAN/boost evidence.
   - Require CANopen `7F`, `0x8110`, PDO loss, boost voltage/SOC collapse, or RMS-vs-robot telemetry mismatch before using the boost-module stale-battery pattern.

## Evidence Needed

- Robot ID and charger ID from source, photo, or label.
- Robot-side battery sequence and last stationary pose.
- Charging-pile physical photo: robot position, duckbill, charging port, pile height/alignment.
- Charger power photo or log: breaker/switch, AC input, plug/socket, relay/output status.
- Charger telemetry: charging current, voltage, state, relay, fault/trip record.
- Monitoring video only if it can show the docking/undocking sequence or power event.
- Human operation record if trip or manual power action is suspected.

## Logs And Files To Inspect

- Robot logs: `robotLabel`, `bat_percentage`, `current_x`, `current_y`, `current_theta`, `motor_1_vel`, `motor_2_vel`, `UPTIME`.
- Charger-side logs or telemetry: charging current, charging voltage, relay/contactor state, fault code, trip record, breaker state.
- Source/media: photos of robot/pile alignment, duckbill insertion depth, charging port, charger height, breaker, AC input, and power connectors.
- Monitoring video frames around the reported local time, but only use them as direct proof when labels or connector/power state are visible.
- Scheduler/RCS logs only when wrong-pile assignment, early charge release, missing charge command, or reservation conflict is suspected.

## Likely Causes

- Mechanical docking/contact failure is likely when the robot is at the charger, source mentions duckbill/contact/height/alignment, and robot logs show stationary battery drain to 0.
- Charger power/trip failure is likely when source or photos show breaker/power abnormality and the robot drains to 0 at a charger coordinate.
- Scheduler/traffic is secondary unless task or charge-command evidence shows the robot was sent to the wrong charger, left charge too early, or never entered a charging state.
- CAN/boost stale-battery is unlikely without CANopen, boost, or RMS-vs-robot telemetry divergence.

## Exclusion Checks

- Do not classify as scheduler traffic only because the archive `system_area` is `scheduler_traffic`.
- Do not classify as CAN/boost stale battery from low battery alone.
- Do not infer active charging from physical proximity to a pile.
- Do not infer breaker trip cause from a breaker photo without event logs or operator records.
- Do not treat photos as charging-current proof.
- Do not treat wide-angle monitoring video as insertion/trip proof unless labels, connector state, breaker movement, or indicator state are visible.
- Do not treat a generic charging-pile green-light route as sufficient when the fault is battery drain from docking or charger power loss.

## Confirmed Examples

- `test-floor-traffic-pt-0110`: A3763 was found dead in front of `J33A50CS`; source says the duckbill did not insert after charger height was changed, and charging returned to normal after height correction. Photos show A3763/J33A50CS and the duckbill mechanism. Log identifies `robotLabel: A3763`, battery drops from `49` to repeated `0`, and tail pose stays near `current_x = 100000.601562`, `current_y = 114998.796875` with motor velocity zero. Direct charger-current telemetry is missing, so the reusable confirmed pattern is mechanical docking/contact failure from source plus stationary drain evidence.

## Unresolved Examples

- `test-floor-traffic-pt-0110`: A2055 was found dead near `2442F09CS`; source says the pile tripped for unknown reason and may have been human-caused. Photos show A2055/2442F09CS and the Schneider breaker/power connector. Log identifies `robotLabel: A2055`, battery drops to repeated `0`, and tail pose stays near `current_x = 108001.601562`, `current_y = 114999.796875` with motor velocity zero. Direct charger-side trip telemetry and operator-action records are missing, so the power/trip branch is likely but not electrically confirmed.

## Specialist Routing

- `embedded-software`: robot-side NXP logs, battery trajectory, stationary pose, UPTIME, and whether software entered a charging state.
- `vision-media`: photos/videos of docking geometry, duckbill insertion, charger height, breaker/switch, plug/socket, and visible indicator states.
- `network-infra`: charger power infrastructure, breaker/switch, AC input, charger-side telemetry, and human/manual power events.
- `scheduler-traffic`: only after charger contact/power evidence is separated, or when wrong-pile assignment, early release, missing charging task, or traffic reservation behavior is suspected.
