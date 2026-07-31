# Boost Module Fault Taxonomy

## Passive Balance And Low-Cell Protection

- `hc_robotics.boost_module.passive_balance_no_action_low_cell_drain`
  - Product line: `unknown_or_new`; independent boost-module bench/corpus branch.
  - Typical symptom: two groups have visible voltage delta, passive shunt balance shows no observable convergence during powered idle, both groups may fall, and the board may self-shut down while the low group drops further and later rebounds unloaded.
  - Primary evidence: polarity and named probe endpoints; chemistry/capacity; continuous group voltage and board current; `I_balance * time` detectability; ADC and balance command; MOS/resistor current/temperature; exact cutoff transition; load/rest conditions; known-good and cross-swap results.
  - Primary specialists: `boost-module`, `embedded-software`, `vision-media`.
  - Secondary specialists: `can-bus` only when boost telemetry is available.
  - Knowledge: `knowledge/passive-balance-no-action-low-cell-drain.md`.

## Protection Shutdown And Power-Key Latch Failure

- `hc_robotics.boost_module.protection_shutdown_power_key_latch_fail`
  - Product line: `unknown_or_new`; independent boost-module bench/corpus branch.
  - Typical symptom: boost module 1.1 under instantaneous high-power load, for example `400W`, enters protection shutdown while low input/battery voltage still exists, and then the power switch button has no effect or cannot power the board off.
  - Primary evidence: one synchronized capture of source/board input, boost output, control rail, key contact and MCU input, latch/enable, gate drive, total current, load pulse, protection transition, and post-key rail decay; raw scope channel mapping and recovery/retest result.
  - Primary specialists: `boost-module`, `hardware`, `embedded-software`, `vision-media`.
  - Secondary specialists: `can-bus` only when boost telemetry is available.
  - Knowledge: `knowledge/protection-shutdown-power-key-latch-fail.md`.

## High-Load Transient Protection Restartable Shutdown

- `hc_robotics.boost_module.high_load_transient_protection_restartable_shutdown`
  - Product line: `unknown_or_new`; independent boost-module bench/corpus branch.
  - Typical symptom: a boost module automatically shuts down during a fast/high-power load step while input voltage is reportedly still present, then can reportedly be manually powered on again.
  - Primary evidence: one event-identified synchronized capture from source/load step through first crossed limit, output shutdown, post-shutdown input/output/control/latch/gate state, exact key event, output restoration, and post-restart load; documented protection/recovery specifications and repeated known-good comparison.
  - Primary specialists: `boost-module`, `hardware`, `embedded-software`, `vision-media`.
  - Secondary specialists: `can-bus` only when boost telemetry is available.
  - Knowledge: `knowledge/high-load-transient-protection-restartable.md`.

## Evidence Status

- Keep `needs-assets` cases trainable when visible text and local videos establish a reusable pattern, but mark root cause blocked until board-level thresholds, current path, and firmware state are available.
- Generic words such as `关机`, `电压`, or `异常` are insufficient for routing to Ant/C134 power branches when the corpus is `boost-module`.
- For low-cell tests, under-voltage protection and standby current are safety-critical branches; do not run long idle tests without monitoring the low cell.
- Passive shunt balance can only discharge the higher group; a rising low group or post-shutdown rebound is not balancing proof.
- Endpoint meter videos do not replace continuous voltage/current and cutoff-state capture. Preserve negative signs caused by reversed probes and compare magnitude only after endpoint verification.
- For `无法断电` after protection shutdown, separate output shutdown from actual control/latch rail power-off; a dark load or protected output does not prove the switch path is working.
- A persistent indicator proves only its local supply path is alive, not that the boost stage or load remains active. Scope max/min labels can occur at different times and do not map a source statement to a channel without named endpoints and probe settings.
- For `自行关机` with successful manual restart, prioritize recoverable UVLO/overcurrent/hiccup behavior before power-key latch failure.
- A successful manual restart is a separate source/evidence claim, not proof of designed protection or healthy recovery. Record load/source state during restart and prove output restoration under load.
- Treat changing scope-playback extrema as separate display windows until raw aligned samples prove one physical event. Preserve current sign until probe orientation is mapped.
- A DMM value is unmapped when its display and probe endpoints are not visible or recorded together, even if it matches the source description.
