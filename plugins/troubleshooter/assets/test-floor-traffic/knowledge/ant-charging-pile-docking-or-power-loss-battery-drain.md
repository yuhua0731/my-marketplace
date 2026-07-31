# Ant Charging Pile Docking Or Power-Loss Battery Drain

Runtime area: `omniflow.test_floor.ant_charging_pile_docking_or_power_loss_battery_drain`

## Symptoms

- OmniFlow Ant is found depleted or reportedly shut down at or near a charging pile.
- The robot completes a final MOVE to a charging coordinate, remains stationary, and `bat_percentage` continues falling or reaches `0`.
- Source or media mentions duckbill/charging-port insertion, charger height/alignment, breaker trip, missing current, or power interruption.
- The archive may say `scheduler_traffic`, but successful arrival does not prove a successful charging session.

## Charging Phase Model

Treat these as four separately evidenced phases:

1. `arrival`: robot reaches the intended charging coordinate and stops.
2. `contact`: duckbill/connector is mechanically inserted with sufficient travel, force, and alignment.
3. `delivery`: charger is energized and supplies expected voltage/current through relay/contactor and contacts.
4. `acceptance`: robot/BMS accepts current and pack current, voltage, or SOC responds within the expected dwell.

Never promote evidence from an earlier phase into proof of a later phase. A completed MOVE, fixed pose, close photo, tower light, or breaker presence does not prove charging current.

## Fault Tree

1. Establish arrival and stationary drain.
   - Align robot identity, final command, expected/actual coordinate, command completion, last nonzero motor state, battery sequence, and uptime.
   - A stationary decline confirms failed charging after arrival, not why charging failed.
2. Test mechanical contact.
   - Check pile height, robot/pile datum, duckbill insertion depth and travel, spring/pusher force, lateral/yaw alignment, contact wear/contamination, obstruction, and recent bracket/height work.
   - Preserve before-state measurements before adjustment; compare with a known-good pile/robot under the same pose.
3. Test charger power delivery.
   - Preserve as-found breaker reference/state, AC input, plug/socket, protection, relay/contactor, charger output voltage/current, fault/trip history, and operator actions.
   - A breaker photo or source report is not a timestamped trip event or cause.
4. Test robot-side acceptance and telemetry.
   - Correlate charger output with pack current/voltage, BMS charge permission, contactor, SOC, boost/power path, and robot-versus-RMS telemetry.
   - Use CAN/boost branches only when direct telemetry, error, or divergence exists.
5. Check scheduler only when the charge lifecycle is abnormal.
   - Require wrong-pile assignment, no/aborted charge task, premature release, reservation conflict, or map/config mismatch. Successful final motion makes traffic a secondary branch.
6. Add runtime protection.
   - After arrival, require contact plus current/voltage or bounded SOC response. Alarm and stop indefinite dwell when SOC continues falling without charging proof.

## Evidence Needed

- Robot ID, charger ID, authoritative coordinate/pile mapping, final command, pose, motor state, uptime, and battery timeline.
- Charger/robot datums, measured height and insertion depth, pusher travel/force, contact surface, and timestamped before/after photos.
- Breaker as-found state with reference marks, AC input, charger output voltage/current, relay/contactor/contact-sensor state, fault/trip event, and operator history.
- Pack current/voltage, BMS charge permission/contactor, SOC response, boost/CAN evidence, and RMS comparison where relevant.
- Monitoring video with readable identity and complete docking/power-loss window; synchronize robot, charger, scheduler, and camera clocks.
- Post-fix charging curve, controlled A/B test, exact intervention, repeated cycles, and recurrence-free duration.

## Logs And Files To Inspect

- Robot logs: `robotLabel`, command-set ID, expected/actual target, completion, `current_x`, `current_y`, `current_theta`, motor velocity, `bat_percentage`, uptime, and heartbeat cutoff.
- Charger logs: session start/stop, contact, relay/contactor, voltage, current, fault/trip code, breaker/protection state, and reset/operator action.
- BMS/boost/CAN: charge permission, pack voltage/current, contactor, SOC, protection, node state, and cross-system timestamp alignment.
- Media: original-resolution docking geometry, measured datum, connector travel, breaker reference, indicator meaning, and complete event window.
- Scheduler/RCS only for assignment, charging-task lifecycle, reservation, release, or coordinate/pile mapping questions.

## Likely Causes

- Mechanical height/alignment/contact failure when arrival is proven, a recent pile or bracket change exists, and connector travel is absent or marginal.
- Charger power/trip failure when contact is established but AC input, protection, relay/contactor, or output is absent.
- Robot-side BMS/boost/power-path rejection when charger output is present but pack current or SOC does not respond.
- Charge-task/assignment failure only when scheduler evidence shows wrong pile, missing/aborted task, premature release, reservation conflict, or bad coordinate mapping.
- Battery/SOC telemetry fault only when pack measurements or another authoritative system diverge from robot telemetry.

## Diagnostic Rules

- `arrival != contact != delivery != acceptance`.
- A long stationary battery decline at a charger coordinate prioritizes contact and charger power in parallel.
- A recent height/bracket/alignment change raises the mechanical branch, but closure still needs measured before/after state and charging response.
- `bat_percentage = 0` is a telemetry observation, not physical shutdown proof when heartbeat/status logs continue.
- NXP `PowerFsm` motor-drive initialization is not charger-power evidence.
- A post-fix aligned photo or green indicator cannot establish the pre-failure state or sustained current.
- Route to scheduler only on charge-task/assignment/reservation evidence; route to boost/CAN only on direct power-path or telemetry-divergence evidence.

## Exclusion Checks

- Do not classify as scheduler traffic only because archive `system_area` says `scheduler_traffic`.
- Do not infer contact, current, or battery acceptance from charging-coordinate arrival or physical proximity.
- Do not infer breaker trip state or cause from a static breaker photo without reference, event record, or measurements.
- Do not infer shutdown solely from battery value `0`.
- Do not use `PowerFsm` strings as charger-state evidence.
- Do not classify as boost/CAN stale battery from low SOC alone.
- Do not claim fixed from an intervention statement without post-fix charging telemetry and recurrence evidence.

## Confirmed Examples

- `test-floor-traffic-pt-0110`, A3763/J33A50CS: the final MOVE to `(100000,115000)` completes at `09:57:26Z`; the robot is stationary near `(100000.6,114998.8)` by `09:57:31Z`, and battery falls from about 24% to first 0 at `11:40:03Z`. Source says a previous-day pile-height change prevented duckbill insertion, then height correction restored normal charging. This is an operationally sufficient mechanical contact resolution, but lacks pre-failure measurements, charger current, and post-fix charging curve.

## Unresolved Examples

- `test-floor-traffic-pt-0110`, A2055/2442F09CS: the final MOVE to `(108000,115000)` completes at `11:32:23Z`; the robot is stationary near `(108001.6,114999.8)` by `11:32:27Z`, and battery falls from about 24% to first 0 at `13:24:08Z`. Logging continues at 0 through `13:29:54Z`. Source says the pile tripped for an unknown reason and may have been affected by human action; no breaker event, AC/output telemetry, operator record, or shutdown edge confirms that branch.

## Specialist Routing

- `hardware`: docking geometry/contact, pile height, connector/pusher, breaker, AC input, relay/contactor, output, and physical power path.
- `embedded-software`: command/pose/uptime/battery chronology, charge-state instrumentation, BMS acceptance, and no-charge watchdog behavior.
- `vision-media`: measured geometry and complete identity/timestamped docking or breaker sequence; retain media limitations.
- `scheduler-traffic`: conditional on wrong assignment, absent/aborted charge task, premature release, reservation, or map evidence.
- `boost-module` and `can-bus`: conditional on direct BMS/boost/CAN/power-path evidence or cross-system telemetry divergence.
