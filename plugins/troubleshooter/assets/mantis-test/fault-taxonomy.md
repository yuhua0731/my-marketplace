# Mantis Test Fault Taxonomy

## Climbing Gear-Rack Periodic Wear

- `omniflow.mantis_test.climbing_gear_rack_periodic_wear_noise`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: Mantis spider mechanism develops position- or rotation-periodic `哐哐哐` / `哐当哐当` impacts during climbing after repeated travel or endurance running.
  - Primary evidence: gear/rack profile wear and enlarged mesh; impact position by rack height/direction; local recovery after rack-section replacement; PD dwell/retry/reversal traces when control-driven repeated acceleration is suspected.
  - Contributors: bearing-seat fit, guide-wheel play, shaft/keyway cracks, rack straightness, load, speed, acceleration, material pair, and drivetrain design margin.
  - Exclusions: temporary multi-part-repair silence is not closure; cold recurrence excludes heat as a necessary trigger; an unchanged motor A/B test excludes motor model as primary; raw CAN traffic without aligned decoded faults does not override mechanical localization.
  - Primary specialists: `mantis-handling`, `vision-media`.
  - Secondary specialists: `scheduler-traffic` for PD stop/retry sequences and `can-bus` for aligned decoded motor/CAN evidence.
  - Knowledge: `knowledge/climbing-gear-rack-periodic-wear-noise.md`.

## Fork Arm CAN Harness

- `omniflow.mantis_test.can2_fork_arm_belt_harness_intermittent_canl`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: Mantis 2.6.0 CAN2 resistance jumps between `60Ω` and `120Ω`, especially when the left fork arm is pressed, pushed, or moved.
  - Electrical meaning: `~60Ω` is two `120Ω` termination paths in parallel; motion-driven `~120Ω` means one path intermittently disappears, so prioritize open/high resistance over CANH-CANL short.
  - Primary evidence: source media shows `118.5Ω -> 64.9Ω` during arm movement and `OL -> 0.604Ω` during isolated harness testing; ALLCAN-8_580 termination switch mis-touch is excluded; board-side socket resistance remains stable after disconnecting the fork-arm communication belt harness; the source identifies CANH as stable and CANL as intermittent.
  - Primary specialists: `can-bus`, `mantis-handling`, `vision-media`.
  - Knowledge: `knowledge/can2-fork-arm-belt-harness-intermittent-canl.md`.

## Climb Motor Brake Holding Margin

- `omniflow.mantis_test.climb_motor_brake_holding_margin`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: Mantis climb/spider descends after emergency stop, moves under manual pressure after power-off, becomes left/right unlevel, or still lacks brake holding after a higher-wattage motor change.
  - Primary evidence: separate dynamic-stop and power-off-hold tests; calibrated per-side force/displacement; exact brake rather than motor rated-torque specification; brake coil voltage/current and engagement timing; reducer reverse efficiency, geometry, load sharing, and safety-factor calculation; controlled same-condition retest.
  - Evidence boundary: `mantis-test-pt-0120` conflicts between prose and load table, does not map motor 2 to physical left/right, and shows that the FlowServo `3.2Nm` document value is rated motor torque while a separate WB80ST drawing carries the `3.2Nm` brake value. Current source revision 435 says the 1200W brake force remained insufficient, excluding motor wattage alone as closure.
  - Primary specialists: `mantis-handling`, `hardware`.
  - Secondary specialists: `embedded-software` for stop/brake timing and `vision-media` for fixed-reference displacement evidence.
  - Knowledge: `knowledge/climb-motor-brake-holding-margin.md`.

## Node402 CANopen Tx Overrun With Shared CAN-Path Evidence

- `omniflow.mantis_test.node402_canopen_tx_overrun_syncdrive_fault`
  - Product line: OmniFlow / 慧仓穿云箭.
  - Typical symptom: Mantis 3.1.0 stops during MOVE; motor status light flashes red; logs show node402 `e.type 11`, `canopen tx overrun`, `PowerFsm` fault reaction, `SyncDrive fault event received`, or post-fault `NODE402 OVERTORQUE`.
  - Primary evidence: two logical axes emit `33041` / `0x8111` transmit-overrun histories `48 ms` apart before PowerFsm/HSM fault reaction; current source says a loose motor CAN line was reassembled and the issue did not recur. Treat that repair as a source-supported shared-path branch, not an independently confirmed physical root cause.
  - Evidence boundary: sensor-delay warnings are pervasive and non-discriminating; raw `0x00003001` must not be equated to decimal `3001`; raw CAN, exact 3.1.0 mapping, as-found connector evidence, and quantified retest are absent.
  - Primary specialists: `can-bus`, `hardware`, `embedded-software`.
  - Secondary specialists: `mantis-handling`, `vision-media` for exact axis/connector mapping, indicator evidence, and repair documentation.
  - Knowledge: `knowledge/node402-canopen-tx-overrun-syncdrive-fault.md`.

## Evidence Status

- For Mantis climbing noise after endurance tests, inspect gear/rack wear, material pairing, backlash, alignment, and bearing/shaft support before replacing motors or boards.
- For Mantis CAN2 resistance anomalies, perform dynamic measurements while moving the fork arm; static resistance can miss intermittent harness faults.
- For Mantis descent after emergency stop or power-off, inspect brake holding torque, reducer ratio, side load sharing, and load safety margin before diagnosing software hold.
- For Mantis runtime stop with node402 red-light/fault logs, locate the earliest nonzero Node402 history, decode numeric bases explicitly, and prioritize shared CAN paths when multiple axes fault nearly together; do not promote pervasive warnings or a source-only reseating claim to confirmed root cause.
- Measure board sockets and the removed harness separately before replacing ALLCAN boards.
- Record CANH/CANL separately; a single intermittent conductor can destabilize the whole CAN2 resistance reading.
