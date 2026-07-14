# Charging Pile Green Fast Blink During Ant Auto-Charge

## Symptoms

- Ant enters an OmniFlow charging pile in the 2F test area and appears to charge normally for about 1 to 15 minutes.
- The charging pile then enters green fast blink / green frequency blink, described in the source as `充电识别连接状态` or `充电桩系统关机`.
- Rebooting the charging pile can temporarily restore charging, but the symptom repeats.
- In `problem-tracking-unknown-pt-0061`, source wording conflicts: the general description says the pile was restarted, while the April 27 note says the Ant was restarted. Preserve the reset target instead of merging both actions.
- Battery state of charge may rise slowly, stay nearly unchanged, or fall during the reported window.

## Fault Tree

- Likely branch: charging session handshake or pile-side charge state is not sustained.
  - `problem-tracking-unknown-pt-0060` reports repeated green fast blink across `J33A49CS`, `J33A50CS`, `J33A51CS`, and `J33A52CS`.
  - In `0060`, the same symptom is also reported across multiple Ant robots: `A3778`, `A2055`, `A2046`, `A3772`, and `A3763`; `A3763` reportedly changed five piles before scheduling started and still reproduced.
  - `problem-tracking-unknown-pt-0061` reports `J33A52CS` green fast blink after about 15 minutes. The April 27 note claims recurrence about 1 minute after restarting the Ant, while the general description separately says restarting the pile temporarily helps.
  - Restart recovery is a reset symptom, not proof of root cause.
- Likely branch: real charge current is intermittent or absent in part of the session.
  - `0060` robot logs show mixed SOC trends: examples include `49 -> 48`, `48 -> 45`, `38 -> 40`, `38 -> 45`, `40 -> 49`, and `29 -> 47`.
  - `0060` local robot logs do not contain charger output current/voltage, relay/contact state, pile controller errors, decoded BMS/charger CAN handshake, or the exact LED fast-blink state.
  - `0061` normal position logs show nearly flat SOC: `005-source-LrEQb00YLoVYUwxENDCcZNjhnef.log` stays `74 -> 74`; `009-source-B6cWbocjno7mHJxI2oQcMUTGnkf.log` stays about `82 -> 83`.
  - `0061` Wormhole CAN battery extraction also conflicts by session: `006-source-O3nZbwZd3oghtfxje1fcgvVbnZc.log` rises `73.5% -> 90.6%`, while `010-source-RtaKbVyYGoYrucxhxcxcFNlHnzf.log` falls `86.9% -> 82.6%`.
- Possible branch: robot-side BMS/CAN reporting or charge protocol compatibility contributes.
  - The symptom is not isolated to one pile or one robot: `0060` names `A3778`, `A2055`, `A2046`, `A3772`, and `A3763`.
  - `A3763` reportedly changed five charging piles before scheduling started and still saw abnormal green blink.
- Possible branch: pile-side hardware, contact, power output, or controller state issue.
  - `0060` sampled video frames show charging pile tower light context, an Ant near/docked at the pile, robot green LED ring, and monitoring playback context for the 2F Ant test area.
  - Pile-side voltage/current/controller logs are not present, so this branch remains unconfirmed.
- Confirmed diagnostic branch: battery PDO and restart continuity can be decoded, but pile-side charge control remains blocked.
  - `0061` pcapng files are SocketCAN (`linktype=227`). On `can2`, CAN ID `0x2fb` bytes `6..7` interpreted little-endian and divided by 10 strongly match Wormhole `can_battery_status`: 75/117 and 69/76 nearest-time samples are exact, while 101/117 and 74/76 are within 0.1 percentage point. All nearest frame times are within 0.100 seconds. This validates the SOC field without claiming every asynchronous sample is identical.
  - The confirmed A3771 capture has a 164.112-second battery-PDO gap aligned with the robot uptime reset; after restart, decoded SOC falls `86.9% -> 82.3%` while Wormhole reports `86.9% -> 82.6%`.
  - The battery PDO remains present after restart, so broad battery-CAN disappearance is excluded. Pile controller state, charge enable/request, relay, output current/voltage, and the remaining `0x2fb` word meanings are still unavailable.

## Evidence Needed

- Exact timestamp window, pile ID, robot ID, and whether the robot was docked or already leaving.
- Charging pile controller logs, charger output voltage/current, relay/contact state, and internal error code around green fast blink.
- Robot BMS/CAN battery status aligned with the same window as the visible LED state.
- Decoded CAN frames or a protocol dictionary for charge enable, BMS/charger request/response, current limit, and the remaining `0x2fb` words.
- Timestamp-aligned video showing LED state before normal charge, at fast blink, after reboot, and after recurrence; `0061` confirms periodic green blinking visually but does not tie video time to the log/pcap clock.
- Explicit record of which device was rebooted in each attempt; use pile-controller boot logs for pile reset and robot uptime/Wormhole startup for Ant reset.
- Mechanical/contact evidence: robot dock alignment, charging brush/contact condition, pile connector, and cable/grounding state.

## Case Evidence: problem-tracking-unknown-pt-0060

- Case pack: `training/problem-tracking-unknown/case-packs/problem-tracking-unknown-pt-0060.md`.
- Local assets reviewed:
  - 12 robot-side logs under `assets/problem-tracking-unknown-pt-0060/`, total `613609` lines.
  - 3 MP4 videos, total `192.300449s`; AVFoundation fully decoded all `4820` frames, then `221` labeled samples covered both short videos and start/middle/end of the long screen recording.
  - 4 source battery-summary PNG screenshots inspected at original `1920x1079` resolution.
  - All `19` source-visible assets are downloaded and SHA-256 inventoried; no visible attachment remains missing.
- SOC evidence by log:
  - `002-source-MQMYbwF3VoSsRZxrk4RcRqBDnub.log`: `49 -> 48`, min/max `47/49`, `2026-04-01T09:25:00Z` to `09:36:00Z`.
  - `003-source-JDEKbdskDoiZUOxajJIcNjCJn6g.log`: SHA-256-identical duplicate of `002`, so it is not independent reproduction evidence.
  - `004-source-RmsrbZcB0oZf3bx13iXcvxu5ntd.log`: `35 -> 33`, min/max `23/51`, `2026-04-01T07:00:01Z` to `15:58:57Z`, with robot command/motion context.
  - `006-source-YuA4bJUPsoRZlQxHF1zclDSfnQJ.log`: `40 -> 45`, min/max `39/50`.
  - `007-source-WpAYbRnctovPmHx0drccSpGznit.log`: `48 -> 45`, min/max `42/50`.
  - `008-source-R9Hgb6RJEoTpNhxmVUocHgcknVf.log`: `45 -> 49`, min/max `44/49`.
  - `009-source-Rdnwb9xWdoLw1vxWnY1cgG1Tnv6.log`: `49 -> 48`, min/max `48/49`.
  - `010-source-DKXcb8KXuooOErxGVUocXXBunUc.log`: `42 -> 47`, min/max `42/49`.
  - `011-source-I87CbVBgMoxYnGxMv57csPw6ndM.log`: `40 -> 49`, min/max `40/49`.
  - `013-source-HAOmbsFmioR5XWxZquYcMea2nZc.log`: `29 -> 47`, min/max `24/48`, with `A3778` command labels early in the file.
  - `014-source-Pvn6bbAWXomF4JxvTKrcOIjanxh.log`: `38 -> 40`, min/max `38/40`.
  - `015-source-Cq0Rb8qkWog2W1xKXyDcYLNpnNd.log`: `38 -> 45`, min/max `38/46`.
- Visual evidence:
  - `001` was sampled every `0.5s` across its full `16.394900s`. It shows an Ant beside the pile, manipulation of the pile-front connector area, and visible/dark green tower segments.
  - `005` is a `158.167s` phone recording of the 2F CCTV playback UI. A `5s` full-duration overview plus `0.5s` samples over `0.25-20s`, `69-89s`, and `138-158s` show area/operation context throughout, not a close LED or electrical event.
  - `012` was sampled every `0.5s` across its full `17.738549s`. It shows visible/dark green tower segments and a close view of the Ant/charging-contact area.
  - Four fleet-summary screenshots at local `11:23/11:26/11:33/11:55` show `A3778` rising `45 -> 49` while `A3763` falls `39 -> 32`, among other mixed SOC changes. They do not map robots to piles or prove docking/current state.
- Evidence boundary:
  - The reviewed logs are robot-side position/status logs, not pile controller or charger electrical logs.
  - Full decode proves file readability; human samples support physical scene and light-state changes but not exact blink frequency, electrical state, or root cause.
  - Fleet-wide screenshots are not substitutes for one robot's synchronized pile/docking/current timeline.

## Case Evidence: problem-tracking-unknown-pt-0061

- Case pack: `training/problem-tracking-unknown/case-packs/problem-tracking-unknown-pt-0061.md`.
- Source symptom:
  - `J33A52CS` green fast blink after about 15 minutes of normal Ant auto-charge.
  - The April 27 note says restarting the Ant recovered charging for about 1 minute, but the general description says restarting the pile temporarily recovers. A3771 logs prove a robot restart only; neither temporary charge recovery nor a pile reboot is confirmed by synchronized evidence.
  - Source says `A2055` and `A3771` had little SOC change during a 30-minute charge test.
- Local assets reviewed:
  - 2 MP4 videos; representative frame contact sheet:
    `training/problem-tracking-unknown/evidence-frames/problem-tracking-unknown-pt-0061/video-contact-sheet.png`.
  - 4 logs under `assets/problem-tracking-unknown-pt-0061/`, total `58930` lines.
  - 4 pcapng captures under `assets/problem-tracking-unknown-pt-0061/`, about `206 MB`.
- Visual evidence:
  - Both original videos show the charging pile body, Ant side-contact docking context, and the green tower-light segment repeatedly switching between bright and dark.
  - `001` quarter-second samples over `20..28s` repeatedly show dark at integer seconds and bright at intermediate quarter-second samples. `002` shows the same pattern over `21..31s`. Persistent review sheets are `video-001-t20-28-quarter-second.jpg` and `video-002-t21-31-quarter-second.jpg`.
  - This confirms periodic green blinking in the recorded scenes, but not charger current, controller root cause, or exact alignment to the log/pcap clock.
- Robot/log evidence:
  - `005-source-LrEQb00YLoVYUwxENDCcZNjhnef.log`: `2026-04-27T06:25:31Z` to `2026-04-27T07:24:31Z`; `bat_percentage` count `709`, first/last `74 -> 74`, min/max `73/75`.
  - `009-source-B6cWbocjno7mHJxI2oQcMUTGnkf.log`: `2026-04-27T06:25:07Z` to `2026-04-27T07:27:07Z`; `bat_percentage` count `713`, first/last `82 -> 83`, min/max `81/87`; robot label `A3771` appears around `2026-04-27T06:49:47Z`.
  - `006-source-O3nZbwZd3oghtfxje1fcgvVbnZc.log`: Wormhole `can_battery_status` count `117`, first/last `73.5% -> 90.6%`.
  - `010-source-RtaKbVyYGoYrucxhxcxcFNlHnzf.log`: robot label `A3771`; Wormhole `can_battery_status` count `76`, first/last `86.9% -> 82.6%`.
  - `009` uptime drops from `2298` at `06:47:18Z` to `62` at `06:49:46Z`; `010` begins with Wormhole startup and confirms `robot_label: A3771`. This is direct robot-restart evidence, not pile-restart proof.
  - `005` and `009` contain many barcode `gvsp poll timeout` warnings. Treat them as barcode/camera side observations unless charge-state logs prove coupling.
- PCAP evidence:
  - All four files were decoded as SocketCAN with interface metadata: two `can1` captures (1,809,666 and 1,809,389 frames) and two `can2` captures (433,838 and 436,530 frames), covering roughly `06:25:50Z..07:28:00Z`.
  - The `can2` captures contain 17,735 and 17,734 `0x2fb` battery PDO frames. Bytes `6..7` little-endian divided by 10 are validated as SOC by the nearest-time match rates above.
  - First source attachment group: decoded SOC rises `73.5% -> 90.7%` (Wormhole `73.5% -> 90.6%`) while NXP `bat_percentage` stays `74 -> 74`. Source ordering suggests A2055, but the local logs do not name it.
  - Confirmed A3771 group: a 164.112-second `0x2fb` gap (`06:47:10.244Z..06:49:54.356Z`) aligns with the reboot. Post-restart SOC falls `86.9% -> 82.3%`; the first signed `0x2fb` word is mostly negative, but no local protocol definition proves its unit or semantic name.
  - This decodes battery SOC and restart continuity, not pile-controller handshake, relay/contact state, charge enable, current limit, or charger output current.
- Evidence boundary:
  - The case remains `needs-assets` because pile-side controller logs, charger output current/voltage, relay/contact state, and decoded charger/BMS CAN frames are missing.
  - Flat/rounded NXP `bat_percentage`, Wormhole extraction, decoded raw PDO, robot ID, and attachment grouping must remain separate. A present battery PDO does not prove successful charging.

## Logs And Files To Inspect

- Local cases:
  - `cases/needs-assets/problem-tracking-unknown/0060-OVm2wiWKjiXjKGkKfUrcUEyCnHd-2026-03-24-二楼测试环境充电桩充电时绿灯快速闪烁充电异常.md`
  - `cases/needs-assets/problem-tracking-unknown/0061-NHDxww8CGi67jakMu9zcX8pMnLf-2026-03-31-二楼测试环境充电桩充电时绿灯快速闪烁充电异常.md`
- Local assets:
  - `assets/problem-tracking-unknown-pt-0060/*.log`
  - `assets/problem-tracking-unknown-pt-0060/*.mp4`
  - `assets/problem-tracking-unknown-pt-0061/*.log`
  - `assets/problem-tracking-unknown-pt-0061/*.pcap`
  - `assets/problem-tracking-unknown-pt-0061/*.mp4`
- Search terms:
  - `bat_percentage`, `Battery`, `can_battery_status`, `charge`, `charging`, `充电`, `绿灯`, `快闪`, `频闪`, `J33A`, `A3778`, `A2055`, `A3771`, `A3763`, `J33A52CS`

## Likely Causes

- Charge handshake enters recognition/connection state but the session does not sustain power delivery.
- Charger controller or pile-side state machine latches into a recoverable abnormal state that reboot clears temporarily.
- Intermittent contact, pile output, or current limit causes slow/stalled charge while LED still shows a connection-related state.
- Robot BMS/CAN state or protocol compatibility causes inconsistent charge enable/current request behavior across piles.

## Exclusion Checks

- Do not diagnose a single bad pile if the same robot reproduces across several piles.
- Do not diagnose a single bad robot if multiple robots reproduce on multiple piles.
- Do not use green LED state alone as proof of charge current; compare with SOC/current/voltage trends.
- Do not treat charge recovery after reboot as root cause; it only proves state reset changes behavior.
- Do not collapse contradictory pile-restart and Ant-restart source statements. Confirm the reset target with device-local boot/uptime evidence; `0061` proves A3771 restarted but not that the pile did.
- Do not call restart a successful charging recovery when synchronized battery PDO SOC continues to fall after restart.
- Do not trust a pcap filename or CAN-ID list as decoded evidence. Preserve interface/timestamp/payload; for `0061`, only `0x2fb` SOC bytes `6..7 / 10` are validated against Wormhole output.
- Do not label the other `0x2fb` words as current, voltage, or charge state without a protocol dictionary, even when their sign correlates with SOC direction.
- Do not merge flat position-log SOC and Wormhole CAN SOC without checking robot ID and timestamp alignment.
- Do not count byte-identical log exports as independent reproductions.
- Do not infer a pile fault from fleet battery-summary screenshots without pile and docking association.

## Confirmed Examples

- None. These cases confirm a repeated symptom pattern and useful diagnostic branches, but not a final root cause.

## Unresolved Examples

- `problem-tracking-unknown-pt-0060`: repeated green fast blink after 1 to 15 minutes across several piles and robots. Robot-side SOC trends include slow charge, flat charge, and drops; charger-side logs/current/voltage are missing.
- `problem-tracking-unknown-pt-0061`: `J33A52CS` repeats green blinking after 15 minutes and after Ant restart. Original-video quarter-second samples confirm periodic green on/off. Battery PDO SOC is decoded; confirmed A3771 SOC falls after restart, but pile controller state, output current/voltage, contact/relay state, charge-enable handshake, and final fix remain unresolved.

## Specialist Routing

- Start with `can-bus` for BMS/charger handshake, SOC trend, and pcap decode requirements.
- Add `embedded-software` for robot-side charge state, reboot/state-machine transitions, and log timestamp alignment.
- Add `vision-media` for LED pattern, docking/contact position, and before/after reboot sequence.
- Add `network-infra` only if charger/robot service connectivity or remote controller communication appears in the evidence.
