# C132 Troubleshooting Playbook

Use this as the human-readable entrypoint before specialist routing.

## Global Process

1. Record exact symptom, timestamp, robot ID, station/location, task/container ID, and available filenames.
2. Classify the case by observed symptom, not by incidental WS/robot/location words.
3. Load the matching knowledge file and traverse the highest-value fault branch first.
4. Mark every branch as `confirmed`, `likely`, `excluded`, or `blocked`.
5. Treat unavailable videos, images, logs, and chat records as missing assets, not analyzed evidence.
6. Stop only at confirmed root cause, sufficient operational conclusion, or excluded branch.

## Route Order

- Reboot, shutdown, charging, low voltage: embedded-software first, then can-bus/scheduler/network.
- Shutdown blocked after robot lock/manual lock: scheduler-traffic first, then embedded state-machine only if logs show command/state failure.
- DM code loss, deviation, angle, collision precursor: robot-motion first, then embedded/can-bus/media.
- Disconnect, AP, MQTT, Kafka, RVS, site-wide service symptoms: network-infra first.
- Lift, tote, fork, arm, PT/PD, quick stop: handling specialist plus embedded/can-bus/media.
- Mechanical scrape, bracket contact, drag-chain sag, rail interference: vision-media first, then robot-motion/hardware evidence; embedded only if motion logs implicate control behavior.
- Task assignment, locks, no-action, deadlock/interlock: scheduler-traffic first.
- Robot ALLCAN-LED or body state lights stuck on initialization color: embedded-software first, then can-bus/media if state-frame or visual evidence exists.
- WLED/HLED/light strip, workstation sensor/display/operator station: workstation; do not classify as Ant only because an Ant was nearby.

## C132 Fork Cover Deformation Rail Wear

Knowledge file: `docs/c132/knowledge/fork-cover-deformation-rail-wear.md`

### First Checks

- Identity and station:
  - Reconcile robot ID, side, image caption, component, and repeatable rail
    coordinate before comparing two images or claiming recurrence.
- Cover deformation / rail interference:
  - A static cover-bottom bulge/profile irregularity near a local rail-wear path
    opens this branch but does not directly prove contact.
  - Confirm with full-stroke/load contact, measured minimum-clearance loss, or
    paired witness marks. If direct contact was not captured, repair of the
    suspected source followed by same-condition, same-station non-progression
    can provide operational support.
- Rail material or surface finish:
  - Consider when wear is distributed along the rail or repeats without a nearby
  interference source after dynamic clearance checks. Requires material,
  hardness, coating, lubrication, contamination, debris, or batch evidence.
- Slider/rail interface:
  - Inspect preload, alignment, lubrication, contamination, embedded debris,
    and paired wear on the slider or mating surface before assigning the rail
    itself as the failed part.
- Assembly alignment:
  - Consider screw seating, cover mounting height, rail height, fork parallelism,
    bracket deformation, and post-rework assembly tolerances.
- Load/endurance exposure:
  - Heavy-load endurance can expose a small interference; it is not sufficient
    as root cause without a contact source.
- Closure evidence:
  - Identify the actual action and same-condition acceptance evidence behind a
    closed status. A status transition alone leaves diagnosis unresolved.

### Evidence

- Robot ID, side, fork location, load, endurance hours, and exact rail station.
- Resolve any body/caption device-ID conflict before assigning evidence to a
  robot or inferring a repeated-unit pattern.
- Close-up images of the worn rail before cleanup and after retest.
- Preserve as-found debris and both mating surfaces before cleaning, polishing,
  adjustment, or replacement.
- Images of nearby cover/guard/bracket geometry and screw seating.
- Dynamic clearance check through the full fork stroke under representative
  load.
- Minimum cover-to-rail clearance at repeatable stroke/rail coordinates and
  paired witness marks on both suspected contact surfaces.
- Retest duration and whether new powder, discoloration, scratch depth, or noise
  appeared.
- Station-registered, same-angle, same-lighting baseline and follow-up images;
  differently framed clean views cannot independently prove zero progression.
- If field inspection says no abnormal interference, record whether this was a
  static visual check or a dynamic full-stroke/load check.
- For any `已解决/问题关闭` claim, require the named cause, exact intervention,
  effective date, and equivalent-load/stroke retest with acceptance criteria.

### Exclusions

- Exclude CAN/drive root cause unless same-window logs show motor, CAN, or drive
  alarms related to fork movement.
- Exclude normal break-in wear when the wear is concentrated and paired with
  powder/discoloration.
- Exclude rail material as the first branch when a visible cover deformation
  aligns with the contact path.
- Do not call dynamic contact confirmed from one annotated static photo, and do
  not call retest closure image-proven when follow-up photos do not identify the
  original wear station.
- Do not transfer `c132-pt-0174` cover-deformation causality to another rail-wear
  case without current-case contact or intervention evidence.
- Do not call a source row resolved merely because its workflow state says
  `已解决，问题关闭`.

### Examples

- `c132-pt-0174`: C132-2 reworked `J38A07SP` ran `35kg` pull/return for
  `14h`. A-side inner fork rail top had concentrated abnormal wear,
  discoloration, and powder. A static annotated image shows a local cover-bottom
  profile irregularity; source analysis says it was slightly bulged downward and
  rubbed the rail during extension/retraction. Resolution was repairing or
  replacing the deformed cover. After rail surface repair, source follow-up on
  `2026-04-13` after `90h` and `2026-04-17` after `198h` reported no new wear.
  This intervention sequence strongly supports the branch, but the images do
  not directly show dynamic contact or a station-registered progression series.

- `c132-pt-0174`: no before/after clearance measurements, no dynamic contact
  video, no paired witness marks, no rail/cover material inspection, and no
  torque/current trend were available. The 90h and 198h views use different
  framing and do not independently prove zero new wear at the original station.
- `c132-pt-0005`: C132-2 reworked `J38A07SP` and `J38A11SP` ran `35kg`
  pull/return for `87h`; A-side inner fork silver/black rail top showed
  localized line/speck-like marks in two annotated close-ups. Source says field
  inspection found no noise or obvious abnormal interference and initially
  planned continued observation. Revision `115` later says only `已解决，问题关闭`;
  no cause, action, or retest is documented. The body lists `J38A07SP` and
  `J38A11SP`, while the first image caption says `J38A08SP`. Treat this as an
  unresolved rail-wear symptom until identity, dynamic clearance, paired
  interfaces, material/lubrication, intervention, and retest evidence are
  complete.
