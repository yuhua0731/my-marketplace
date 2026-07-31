# CAN2 Fork-Arm Belt Harness Intermittent CANL Fault

## Symptoms

- Mantis CAN2 resistance alternates between approximately `60Ω` and `120Ω` only when the left fork arm is pressed, pushed, or moved.
- A disconnected moving-harness continuity test alternates between `OL` and finite low resistance or between buzzer and silence.
- A static resistance reading may be normal because the failure depends on fork-arm position and harness strain.

## Electrical Meaning

- A correctly powered-off CAN bus with two `120Ω` terminators reads approximately `60Ω` across CANH-CANL.
- Approximately `120Ω` means one termination path is no longer visible.
- Motion-driven `60Ω <-> 120Ω` therefore prioritizes an intermittent open/high-resistance conductor, crimp, pin, or connector in one termination branch.
- Do not call this transition a CANH-CANL short without near-zero CANH-CANL resistance or independent line-to-ground/line-to-supply evidence. A direct short is inconsistent with the `~120Ω` and `OL` states seen here.

## Fault Tree

1. Confirm measurement conditions: bus power off, probes across CANH-CANL, expected terminators installed, and meter/leads known good.
2. Move the fork arm through the complete working travel while measuring; record positions and exact resistance transitions.
3. Watch the ALLCAN-8_580 termination switch during movement to exclude accidental actuation.
4. Disconnect both ends of the fork-arm communication belt harness.
5. Measure the ALLCAN-8_580 and ALLCAN-4_590 board-side sockets while reproducing movement.
6. If both board-side readings remain stable, test harness CANH and CANL separately under bend, pull, and translation.
7. Use pin back-probing and segment-by-segment flexing to distinguish connector/crimp trouble from an internal conductor break.
8. Replace or repair the isolated harness, then repeat dynamic electrical and live communication checks before closure.

## Diagnostic Rules

- `~60Ω -> ~120Ω`: one termination branch dropped out; inspect for intermittent open/high resistance.
- `~60Ω -> near 0Ω`: investigate CANH-CANL short separately.
- `OL <-> finite` or intermittent continuity tone on one conductor during movement: localize to that harness/connector path.
- Stable board sockets with the moving harness removed deprioritize ALLCAN board replacement.
- A visually intact cable or connector does not exclude a broken internal strand, loose crimp, or poor pin retention.
- Identify CANH/CANL by pinout or controlled measurement. Do not infer conductor identity from wire color or media alone.

## Case-Specific Evidence

- `mantis-test-pt-0119` A01 is a `20.7105 s`, `1280x720` video. Full-span `0.5 s` sampling and original-frame checks show `118.5Ω` at `10.000 s` and `64.9Ω` at `10.500 s` while the left fork-arm area is manipulated, followed by further unstable readings.
- A02 is the recovered `3072x4096` source photo. It shows the module connector/harness layout but no visible break, short, pin identity, or meter result.
- A03 is a `24.5315 s`, `1080x1920` video. Full-span sampling shows `OL` at `10.999 s` and `0.604Ω` at `11.499 s` while an unplugged harness connector is tested. Complete audio analysis finds separated continuity-tone groups centered near `1.95 kHz`, corroborating intermittent continuity.
- The source states the ALLCAN-8_580 switch did not move, both board-side sockets stayed stable after harness isolation, CANH continuity remained normal, and CANL continuity became intermittent during fork-arm movement.
- Replacing the left fork-arm communication belt harness was followed by normal operation on `2026-06-01`, `2026-06-02`, and `2026-06-11`, then closure.

## Evidence Needed

- Powered-off CANH-CANL resistance over complete fork travel, with trigger positions recorded.
- Authoritative connector pinout and separate CANH/CANL continuity results under movement.
- Board-side socket readings after both moving-harness ends are disconnected.
- Post-repair dynamic resistance/continuity plus live CAN traffic or error-counter results.
- Failed-harness teardown or segment flex test if the exact crimp/strand location matters.

## Logs And Files To Inspect

- Meter video at original resolution, including probe placement, display, and mechanism position.
- Audio or measurement trace for continuity-tone and `OL` transitions.
- Connector/harness photos for routing, strain points, pin retention, and bend radius; visual normality is not an electrical exclusion.
- CAN interface error counters, heartbeat/frame-loss logs, or captures aligned to fork-arm motion when protocol impact must be proven.
- Harness pinout, part number, replacement record, and post-repair test record.

## Likely Causes

- Internal conductor strand fatigue in the moving belt/drag-chain harness.
- Loose or high-resistance crimp, backed-out pin, or connector retention fault.
- Excessive bend radius, local strain, or rubbing that opens one CAN conductor only at particular arm positions.
- Termination-switch actuation or board fault remain alternatives until the switch and isolated board sockets are tested; both were deprioritized in the confirmed case.

## Exclusion Checks

- The evidence supports an intermittent CANL path because the source identifies CANL; the media alone cannot prove the pin identity.
- The source phrase `CANL线路短路` should not be reused as an electrical conclusion. The observed topology supports intermittent open/high resistance unless separate short measurements exist.
- Do not replace ALLCAN boards before comparing isolated board-side socket resistance with harness-side continuity.
- Do not accept a static `~60Ω` reading or an intact-looking cable as proof that a motion-coupled path is healthy.
- No raw CAN frames or controller error counters tie each resistance transition to a protocol event.
- No failed-part teardown identifies the exact strand, crimp, pin, or belt-path location.
- No post-replacement video proves approximately `60Ω` throughout full travel. No-recurrence follow-up is useful operational evidence, not a substitute for a dynamic electrical retest.

## Confirmed Examples

- `mantis-test-pt-0119`: left fork-arm movement changed CAN2 resistance from `118.5Ω` to `64.9Ω`; isolated harness testing changed from `OL` to `0.604Ω` with intermittent continuity tones. The source reports stable board sockets, stable CANH, intermittent CANL, and no termination-switch movement. Harness replacement was followed by three no-recurrence checks and closure.

## Unresolved Examples

- `mantis-test-pt-0119`: the exact failed strand/crimp/pin, connector pinout, live CAN protocol impact, and post-repair full-travel electrical values remain unknown.

## Verification Checklist

- Power off and record baseline CANH-CANL resistance.
- Exercise full fork travel and capture the exact position of each transition.
- Isolate both harness ends and compare board-side versus harness-side behavior.
- Test CANH and CANL separately using an authoritative pinout.
- After repair, repeat full-travel resistance and continuity tests.
- Run live CAN traffic/error-counter checks under repeated motion and retain results.

## Specialist Routing

- `can-bus`: termination arithmetic, CANH/CANL isolation, resistance/continuity, live CAN verification.
- `mantis-handling`: fork-arm travel, belt/drag-chain routing, strain points, connector access, replacement.
- `vision-media`: correlate movement, meter display, probe placement, connector state, and continuity-tone timing.
