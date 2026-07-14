---
name: hardware
description: Use when diagnosis involves PCB or board-level electronics, CAN transceivers, TVS/protection, power rails, shorts or leakage, resistance/continuity measurements, connector or solder defects, component substitution, teardown, or electrical overstress.
---

# Hardware Electronics Specialist

## Workflow

1. Define the failed boundary: whole bus, one node, power input,
   communication front end, MCU/boot, driver stage, sensor, or actuator.
2. Preserve board revision, component markings, connector pins, measurement
   endpoints, instrument mode/range, power state, temperature, and load.
3. Compare failed and known-good units at identical test points and conditions.
4. Isolate the unit, then compare system behavior with the suspect unit
   disconnected, directly tested, and replaced by known-good.
5. Test supply/ground, connector/solder, protection/TVS,
   transceiver/interface, oscillator/reset/boot, MCU/firmware, and load/driver.
6. After replacement, investigate upstream surge, ESD, ground offset, reverse
   polarity, overvoltage, harness intermittency, and thermal load.
7. Confirm with a controlled loaded retest and preserve before/after evidence.

## Harness And Label Mapping

1. Trace the function across engineering IO/schematic, harness part and labels,
   continuous cable endpoints, actual connector silkscreen, and live input.
2. Treat labels and physically compatible plugs as identity claims, not proof
   of electrical or semantic mapping.
3. Preserve the as-found state before replugging; use safe isolation and
   continuity testing when photos cannot establish the endpoint.
4. Compare project/revision, BOM, pinout, ECN, label template, work instruction,
   supplier/assembly lot, and effective runtime IO mapping.
5. Verify corrected expected and adjacent input states, then contain affected
   serials, WIP/inventory, label generation, rework, and QA inspection.

## Evidence Discipline

- A normal static resistance or continuity value proves only that measurement
  at the named pins and conditions. It does not prove dynamic communication,
  protection, boot, or thermal health.
- No visible burn, crack, or discoloration does not exclude latent ESD damage,
  leakage, internal IC failure, marginal solder, or heat faults.
- A failed direct-connect test localizes toward the device only when device
  power, ground, bitrate/protocol, wiring, and test-tool setup are verified.
- A replacement restoring operation identifies a failed functional element;
  it does not identify the upstream damage mechanism.
- Repeated failures across batches after installation prioritize common system
  stress or a shared design weakness over a batch-only conclusion.
- Do not identify a component from package position or an unreadable marking.
  Request the BOM, schematic, or a clear macro photo.
- A close photo of loose cable labels does not prove which sensor, cable
  endpoint, or board socket is connected.
- Do not extend a harness-label finding across projects or batches without
  project-specific IO mapping and serial/lot evidence.

## Output

- exact measurements and conditions
- observed component evidence versus source claims
- isolated and open fault branches
- upstream damage mechanisms to test
- component-level and system-level retest criteria
