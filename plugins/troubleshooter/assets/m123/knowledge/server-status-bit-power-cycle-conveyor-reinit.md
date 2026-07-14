# Server Status Bit Power-cycle Conveyor Reinit

source_set: `m123-pt-0141`
case_count: 1 M123 two-feeder drive-power interruption with protocol screenshots and local feeder log
status: stale-high power bit strongly supported by screenshot-decoded `0x62`; raw packets and 9352 restart log missing

## Symptoms

- OmniSort / M123 MiniSort Pro loses drive power after door-lock or safety power interruption, then restarts.
- After restart, one or more feeder/conveyor stations do not home or do not run their origin procedure.
- UI reports feeder motor error and feeder CAN node heartbeat loss at the same recovery timestamp.
- Restarting the conveyor-side service or process, recorded in the source as `9352`, can restore feeder recovery.

## Fault Tree

1. Reconstruct the power-cycle timeline before treating the feeder as a standalone motor failure.
   - In `m123-pt-0141`, source text records door-lock drive-power cut at `13:04:19`, successful restart at `13:21:10`, both feeders not homing, station 2 motor error recoverable, and station 1 CAN heartbeat loss not recoverable until `9352` restart.
   - Local log `assets/m123-pt-0141/retry-source-EcmKbfXCyoJe3dxThICcP1pHnUe.log` first shows node 7 heartbeat timeout at `13:04:23.769`, followed by nodes 4/3/2/1 and 110 timeout lines in the inspected power-cut window, then six `PDO disable failed` events and `sys shutdown enter disable state` at `13:05:07`.
2. Check whether central control sent the server power-state transition.
   - Protocol screenshot `retry-image-004-VnDnbZ6KcomnEfxuExacwpbwnvh.png` defines `server status bit1` as power state: `0: 紧急停止`, `1: 良好`.
   - Inspect the original protocol image when generated image descriptions conflict. For this case the original pixels clearly show `0: 紧急停止`, `1: 良好`; a source-generated alt description reverses them and is not evidence.
   - Packet screenshot `retry-image-003-VrhDbGQVao5jV5xtIOvcsAmAnjd.png` shows sent messages `01 02 62 ...` and `01 01 62 ...` at 13:08:59-13:09:00. By the documented byte order, byte 3 is server status; `0x62` has bit1 set, so both messages still report power `良好` after the 13:04 cut.
   - This directly supports one stale-high sample. Request raw packet history before calling every transition frame-confirmed.
   - Source analysis says the missing bit1=0 transition prevented feeder-side peripheral reinitialization.
3. Separate expected power-cut CAN fallout from the recovery blocker.
   - Heartbeat timeouts during the power-loss window can be a consequence of drive-power cut.
   - A persistent unrecoverable `供包机CAN节点心跳丢失` after restart points to stale recovery state or missing reinitialization, not necessarily a broken CAN device.
4. Compare recoverable motor error versus non-recoverable heartbeat loss.
   - UI screenshot `retry-image-002-YQspbLHPGoR17bxqQ84cydaCn2b.jpg` shows `2026-06-05 13:21:10` errors: `供包机电机错误` and `供包机CAN节点心跳丢失`.
   - Source text says station 2 recovered after motor-error recovery, while station 1 heartbeat loss could not recover until `9352` restart.
5. Validate recovery by service restart and subsequent homing.
   - Local log shows `sys running enter enable state` at `2026-06-05T13:21:11`, `homing complete, target reached`, `position origin reached`, then one `SDO response error` / `can_bus_SDO_write()` at `13:21:12`.
   - Screenshot `retry-image-001-JwwVbtBiboOPyjxunsxciEDunLc.jpg` shows the upper system at `13:21:10` entering running, detecting `M123-SITE-1-CONVEYOR: receive-conveyor-error: CONVEYOR_EVENT_0X0F`, `DOOR-B open`, and clearing site package caches.
   - The local feeder log contains no standalone `9352` process/restart record; preserve that link as source-reported operational sequence rather than exact process proof.

## Evidence Needed

- Raw central-control packet/log history proving every `server status bit1` transition before, during, and after the power cut; current screenshot proves a stale-high sample at 13:08:59.
- Exact command/process identity for `9352` and its restart log.
- CAN heartbeat or candump trace showing whether nodes resumed after `9352` restart.
- Confirmation that station 1 and station 2 run the same feeder firmware/config before comparing recovery behavior.
- Target object/index and impact of the immediate post-homing SDO write failure.
- Current-source revision `223` contains exactly four images and one log attachment; all five are acquired. The old queue `asset_count=7` was an intake overcount, not an evidence gap.

## Logs And Files To Inspect

- Case body: `cases/accepted/m123/0141-IeU8wApy6inePnk94otcvqzwn2e-2026-06-05-M123-迷你播Pro-动力电断电-重新开机后1号供包机没有对原点.md`.
- Local log: `assets/m123-pt-0141/retry-source-EcmKbfXCyoJe3dxThICcP1pHnUe.log`.
- Local images: `retry-image-001-JwwVbtBiboOPyjxunsxciEDunLc.jpg`, `retry-image-002-YQspbLHPGoR17bxqQ84cydaCn2b.jpg`, `retry-image-003-VrhDbGQVao5jV5xtIOvcsAmAnjd.png`, `retry-image-004-VnDnbZ6KcomnEfxuExacwpbwnvh.png`.
- Search terms: `server status`, `bit1`, `0x62`, `01 02 62`, `01 01 62`, `动力电`, `门锁动力电断电`, `供包机CAN节点心跳丢失`, `供包机电机错误`, `CONVEYOR_EVENT_0X0F`, `heartbeat timeout`, `PDO disable failed`, `sys shutdown enter disable state`, `sys running enter enable state`, `can_bus_SDO_write`, `9352`.

## Likely Causes

- Missing `server status bit1 = 0` transition during drive-power loss likely prevents feeder-side logic from seeing the interruption and reinitializing peripherals; stale-high `0x62` is directly visible in a post-cut packet screenshot.
- Upper-system reset can leave a feeder in stale state if the conveyor service did not observe a full power-state transition.
- CAN heartbeat loss after a power event can be a recovery-state symptom; treat it as root cause only after power-state transition and reinitialization are verified.

## Exclusion Checks

- Do not diagnose a damaged motor or CAN board only from heartbeat loss during the power-cut window.
- Do not treat station 2's recoverable motor error as identical to station 1's unrecoverable heartbeat loss; compare post-recovery behavior.
- Do not claim bit1 root cause as frame-level confirmed unless raw status-write logs or protocol frames are available.
- Do not ignore the screenshot evidence: documented byte order plus `0x62` directly supports bit1=1 at the sampled post-cut time, even though raw history is absent.
- Do not use generated image alt text when it contradicts readable protocol pixels; record the conflict and use the original image as the source of truth.
- Do not equate `position origin reached` with fully clean recovery while the immediate SDO write failure remains unexplained.
- Do not route this to C134/Mantis power knowledge from the word `重启`; this is an OmniSort M123 feeder/conveyor power-state reinit case.

## Confirmed Examples

- `m123-pt-0141`: source timeline and screenshots show door-lock drive-power interruption, restart at `13:21:10`, feeder motor error plus CAN heartbeat loss, and source-reported recovery after `9352` restart. Local log confirms first heartbeat timeout at 13:04:23.769, repeated nodes 7/4/3/2/1 timeouts, 13:05:07 shutdown-disable, 13:21:11 re-enable, 13:21:12 homing/origin, and an immediate SDO write failure. Protocol screenshots decode sent server-status byte `0x62` with bit1=1 at 13:08:59 after the cut.

## Unresolved Examples

- `m123-pt-0141`: raw bit-transition history and `9352` restart logs are missing. The stale-high sample is screenshot-confirmed, but the complete transition sequence, exact service identity, and post-restart CAN health are unresolved.

## Specialist Routing

- `embedded-software`: central-control server status bits, conveyor service restart/reinit, state-machine recovery.
- `can-bus`: node heartbeat loss, SDO/PDO errors, post-power CAN recovery.
- `scheduler-traffic`: startup/running transition, site cache clearing, feeder availability after recovery.
- `vision-media`: UI screenshots and protocol screenshot only; do not use screenshots alone to prove raw frame timing.
