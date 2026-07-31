# C132 Fork Cover Deformation Rail Wear

## Scope

Use this when C132 / OmniFlow Mantis fork rails show localized top wear, powder,
discoloration, or scratches after endurance pull/return operation, especially
when nearby fork covers or guard plates may be deformed.

The route name identifies a candidate fault family. It does not mean cover
deformation is confirmed for every routed case.

This is primarily a mechanical interference and handling-domain pattern. Do not
start from CAN, firmware, or scheduler unless same-window logs show drive,
communication, or task-flow faults.

## Symptoms

- A-side fork inner rail top has concentrated abnormal wear, dark discoloration,
  bright rubbed areas, or powder/debris.
- Wear appears after `35kg` load pull/return endurance operation.
- A nearby fork outer cover or guard plate is locally bent, bulged, or shifted
  toward the rail.
- After cover repair/replacement and rail surface repair, endurance retest shows
  no new wear.
- In unresolved recurrence cases, the rail may show localized scratches and
  debris after longer endurance exposure even when field inspection reports no
  obvious noise or static interference.
- A source may later say only `已解决，问题关闭`; without a named cause,
  intervention, and equivalent-condition retest, that is lifecycle status, not
  resolution proof.

## Fault Tree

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

## Evidence Needed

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

## Logs And Files To Inspect

- Case source text and follow-up notes.
- Local images under `assets/<case_id>/`, especially rail-top close-ups and
  cover deformation photos.
- If available: motor current/torque trend during fork movement, motion alarms,
  CAN/drive faults, and maintenance repair records.

## Likely Causes

- Fork outer cover bottom locally deformed downward, rubbing the inner rail top
  during fork movement.
- Post-rework cover or bracket mounting tolerance leaves insufficient dynamic
  clearance.
- Rail surface wear is a secondary result of mechanical contact, not the primary
  component failure.
- Slider/rail lubrication, contamination, preload, or surface condition causes
  abrasive wear when no adjacent contact source survives dynamic checks.

## Diagnostic Rules

- A localized wear stripe plus powder/debris should trigger immediate inspection
  of adjacent covers, guard plates, screw heads, and brackets for interference.
- Repair the contact source before judging rail durability. Polishing or
  replacing the rail alone can hide the symptom temporarily.
- Validate with endurance retest under the same load and inspect the same rail
  station; no new wear after a meaningful retest supports the interference
  diagnosis.
- Keep an evidence ladder: static profile/wear alignment is branch support;
  dynamic contact, clearance loss, or paired witness marks are direct
  confirmation; intervention plus registered non-progression is operational
  confirmation when direct contact was not captured.
- If dynamic clearance is not measured, keep the evidence gap explicit even when
  photos and retest strongly support the diagnosis.
- Absence of noise is not enough to exclude light mechanical rubbing. Use
  same-station photos, debris/scratch progression, and dynamic clearance checks.
- `已解决/问题关闭` without root cause, action, and retest is not diagnostic
  closure and must not be used to train a confirmed fix.
- An annotated image shows the author's region of interest; the annotation does
  not prove contact, scale, depth, material, or device identity.
- Repeated-unit or fleet inference requires reconciled IDs, common part/lot or
  process, and the number inspected, not only two captions or close-ups.

## Exclusion Checks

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

## Confirmed Examples

- `c132-pt-0174`: C132-2 reworked `J38A07SP` ran `35kg` pull/return for
  `14h`. A-side inner fork rail top had concentrated abnormal wear,
  discoloration, and powder. A static annotated image shows a local cover-bottom
  profile irregularity; source analysis says it was slightly bulged downward and
  rubbed the rail during extension/retraction. Resolution was repairing or
  replacing the deformed cover. After rail surface repair, source follow-up on
  `2026-04-13` after `90h` and `2026-04-17` after `198h` reported no new wear.
  This intervention sequence strongly supports the branch, but the images do
  not directly show dynamic contact or a station-registered progression series.

## Unresolved Examples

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

## Specialist Routing

- `mechanical-structure`: paired interfaces, as-found debris, alignment,
  clearance, material/lubrication, load path, and endurance acceptance.
- `mantis-handling`: fork extension/retraction, loaded stroke geometry, and
  operating sequence.
- `vision-media`: compare rail wear photos, cover deformation photos, and
  before/after retest stations.
- `embedded-software` or `can-bus`: only if movement logs show drive/CAN alarms
  in the same time window.
