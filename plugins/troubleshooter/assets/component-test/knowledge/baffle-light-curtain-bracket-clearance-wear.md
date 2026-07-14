# Baffle Light-Curtain Bracket Clearance Wear

source_set: `component-test-pt-0089`
case_count: 1 large baffle robot light-curtain bracket clearance case
status: runtime routing rules for baffle/light-curtain bracket wear powder caused by insufficient mechanical clearance

## Symptoms

- `92S` large baffle robot.
- Baffle lifting/lowering motion and Keyence light curtain area show wear and a large amount of powder.
- Source analysis says the light-curtain bracket was installed in a nonconforming position and did not leave enough distance from the lifting baffle.
- Source resolution is to adjust the light-curtain bracket mounting position and leave more than `1mm` clearance from the lifting baffle.

## Fault Tree

1. Confirm physical wear.
   - Inspect video or photos for powder/debris, rub marks, and bracket/baffle contact path.
   - Treat powder along the bracket edge as mechanical contact evidence until excluded.
2. Identify the interfering pair.
   - Moving part: lifting baffle / baffle edge.
   - Static part: Keyence light-curtain bracket or nearby sensor mounting structure.
3. Measure clearance across full travel.
   - Required source fix: leave `>1mm` between light-curtain bracket and lifting baffle.
   - Check not only the stop position, but the whole lift/lower path, including flex and tolerance stack-up.
4. Reposition and verify.
   - Move the bracket to restore clearance.
   - Run repeated cycles and inspect for new powder or fresh scratches.
   - Recheck light-curtain alignment/safety function after bracket movement.
5. Preserve installation standard.
   - Record before/after clearance, bracket position, fastener condition, and sensor alignment so the same installation error is not repeated.

## Evidence Needed

- Before/after clearance photos or feeler-gauge measurement showing `>1mm`.
- Bracket drawing or installation standard for the Keyence light curtain.
- Video covering a full lift/lower cycle after bracket adjustment.
- Photos of rub marks, powder location, bracket edge, baffle edge, and fasteners.
- Confirmation that light-curtain signal/alignment still works after relocation.
- Cycle count after repair with no new powder.

## Logs And Files To Inspect

- Case body: `cases/accepted/component-test/0089-XdW6wI1zVivLOvknm7xc8m2In9f-2026-04-07-大版挡板机器人-挡板支架与光幕磨损.md`.
- Video: `assets/component-test-pt-0089/001-source-S5pKbTnJ8ogdKcxLj6ecencInCb.mov`.
  - Local metadata: QuickTime MOV, H.264/AAC, about `6.5s`, size `1447050` bytes, visible source metadata `360 x 640`.
  - Representative frames: `/tmp/component-test-pt-0089-frames/frame-00.3s.jpg`, `frame-01.2s.jpg`, `frame-02.4s.jpg`, `frame-03.6s.jpg`, `frame-04.8s.jpg`, `frame-06.0s.jpg`, `contact-sheet.jpg`.
  - Frames show close-up baffle/light-curtain mounting area with light-colored powder/debris and very small apparent clearance near the moving baffle path.
- Search terms: `component-test-pt-0089`, `92S`, `大版挡板机器人`, `挡板升降`, `基恩士光幕`, `光幕支架`, `挡板支架`, `磨损`, `大量粉末`, `安装位置不符合要求`, `升降挡板`, `1mm`, `Keyence`, `light curtain`.

## Likely Causes

- Light-curtain bracket mounted too close to the lifting baffle.
- Tolerance stack-up, bracket flex, or baffle wobble reducing dynamic clearance below the required gap.
- Incorrect installation standard or missing after-install clearance check.
- Sensor bracket moved or fasteners loosened after running vibration.

## Diagnostic Rules

- For powder/wear around a light curtain on a baffle robot, inspect bracket-to-baffle clearance before electrical sensor or software diagnosis.
- Dynamic clearance matters; verify the full travel path rather than a single static point.
- After moving a light-curtain bracket, always revalidate safety sensor alignment and signal behavior.
- Document before/after clearance and use a measurable gap target; visual clearance alone is weak evidence.

## Exclusion Checks

- Do not diagnose Keyence light-curtain electronics without signal faults or alignment errors.
- Do not diagnose baffle motor/drive fault without current, encoder, command, or drive alarm evidence.
- Do not diagnose CAN communication loss without logs showing CAN/heartbeat/telemetry errors.
- Do not claim closure without post-adjustment motion test and no-new-powder inspection.

## Confirmed Examples

- `component-test-pt-0089`: `92S` large baffle robot showed wear/powder around the baffle and Keyence light-curtain bracket. Source conclusion was insufficient bracket clearance; the fix was to reposition the bracket and leave more than `1mm` gap from the lifting baffle.

## Unresolved Examples

- `component-test-pt-0089`: no before/after clearance measurement, installation drawing, post-adjustment video, or long-cycle recurrence proof is local.

## Specialist Routing

- Start with `vision-media` for video/photo inspection of powder, rub marks, bracket position, and baffle motion path.
- Add `hardware` for bracket mounting, gap measurement, fasteners, tolerance, and Keyence installation standard.
- Add `embedded-software` only when signal/alignment behavior needs verification after mechanical correction.
