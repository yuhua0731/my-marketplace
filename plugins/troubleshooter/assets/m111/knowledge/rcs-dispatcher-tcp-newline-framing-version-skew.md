# RCS Dispatcher TCP Newline Framing Version Skew

source_set: `m111-pt-0165`
case_count: 1 M111 startup failure after branch update
status: runtime routing rules for Sort/RCS startup failures caused by dispatcher TCP message framing mismatch

Runtime area: `omnisort.m111.rcs_dispatcher_tcp_newline_framing_version_skew`

## Symptoms

- M111 is updated by Jenkins to a feature or recovery branch, then RCS is restarted.
- Page repeatedly reports `send unRegisterRobots to dispatcher fail retry X times`.
- Clicking startup during that state fails.
- Downgrading or switching back to a previously working version restores startup.
- Updating dispatcher to a later compatible release fixes startup.

## Fault Tree

1. Dispatcher connectivity branch.
   - Confirm whether Sort/RCS has a TCP connection to dispatcher and whether unregister/register calls retry.
2. Version-skew branch.
   - Compare the working branch, failing branch, and dispatcher branch. In `m111-pt-0165`, `release-mini` merged a Sort release change that made the receiver require newline-delimited messages.
3. TCP framing branch.
   - Inspect whether receiver logic buffers incoming chunks and splits complete messages by `\n`.
   - Inspect whether dispatcher sender appends a stable newline delimiter to every JSON message.
4. JSON chunking branch.
   - If receiver parses each data chunk directly, TCP packet coalescing/splitting can corrupt JSON boundaries.
   - If receiver requires `\n` but sender omits it, buffered messages never complete and registration/unregister flows fail.
5. Startup symptom branch.
   - Treat startup failure as downstream of dispatcher link/protocol failure when unregister/register retries are already visible.

## Diagnostic Rules

- For M111 startup failure after branch update, check RCS/Sort control-to-dispatcher protocol compatibility before device or robot branches.
- Preserve exact branch names, Jenkins build time, RCS restart time, dispatcher version, and the first retry message.
- Compare `addonSocket.js` or equivalent TCP socket code across working/failing branches.
- If code contains `this.buffer += data.toString()` plus `while ((index = this.buffer.indexOf('\n')) >= 0)`, the sender must include newline delimiters.
- If dispatcher sends JSON without stable delimiter, update dispatcher or align both sides to the same framing contract.
- Do not treat `send unRegisterRobots to dispatcher fail retry X times` as the root cause; it is a protocol/connection symptom.

## Evidence Needed

- RCS/Sort logs around RCS restart and startup click, including unregister/register retry counts.
- Dispatcher logs showing accepted TCP connection, outbound frames, delimiters, and parse errors.
- Exact Jenkins build artifacts and Git commit hashes for RCS/Sort and dispatcher.
- Packet capture or socket debug showing whether JSON messages include `\n`.
- Post-fix startup log proving unregister/register succeeds with the compatible dispatcher.

## Logs And Files To Inspect

- Case body: `cases/accepted/m111/0165-No1lwm0tEiIed7kGesycY51Onrd-2026-06-16-M111更新I-1312-recover-error分支后-开机失败.md`.
- Local image: `assets/m111-pt-0165/retry-image-001-SwX0b84gxoc8UKxa5kUcCcI4nLf.jpg`.
  - 2560 x 1410 JPEG.
  - Shows `addonSocket.js` branch comparison. The failing/changed side uses buffered TCP receive logic with `this.buffer += data.toString()`, `this.buffer.indexOf('\n')`, `slice`, and `JSON.parse(message)`.
- Local image: `assets/m111-pt-0165/retry-image-002-KrYQbLYBPozDtJxYpGHcIcxSnxd.png`.
  - 994 x 649 PNG.
  - Shows the commit/comment: `fix: 修改接收调度报文的逻辑，增加缓冲池 Ref #111` and the newline split logic.
- Search terms: `m111-pt-0165`, `send unRegisterRobots to dispatcher fail retry`, `I-1312-recover-error`, `origin/release/release-lift-mini-protobuf`, `release-mini`, `release-lift-mini-protobuf`, `addonSocket.js`, `this.buffer`, `indexOf('\\n')`, `JSON.parse(message)`, `Ref #111`, `tcp消息`, `换行符`, `分隔符`.

## Likely Causes

- Sort/RCS receiver and dispatcher sender are on incompatible protocol versions.
- Receiver requires newline-delimited TCP frames but dispatcher sender does not append a stable delimiter.
- TCP stream chunking/coalescing exposes a previous assumption that one data event equals one JSON message.
- Branch merge pulled a stricter receiver into Mini/M111 without updating dispatcher to the matching release.

## Exclusion Checks

- Do not diagnose robot hardware, CAN, or motion startup when all robots fail due to dispatcher unregister/register retry.
- Do not diagnose Jenkins deployment failure until version/branch compatibility and TCP framing are checked.
- Do not fix by adding arbitrary retry delays; a framing mismatch needs a protocol-version alignment.
- Do not mix this with feeder/robot boot failures where logs show CAN sync loss, motor alarms, or robot-local errors.

## Confirmed Examples

- `m111-pt-0165`: after Jenkins updated M111 to `I-1312-recover-error` and RCS was restarted at `2026-06-16 09:55:09`, the page repeatedly reported `send unRegisterRobots to dispatcher fail retry X times` and startup failed. Branch comparison showed Sort/RCS receiver logic now buffers TCP data and splits messages by newline. The source conclusion says dispatcher and Sort control versions became stricter; the compatible dispatcher branch `origin/release/release-lift-mini-protobuf` sends TCP packets with stable separators and resolved startup.

## Unresolved Examples

- `m111-pt-0165`: no raw RCS log, dispatcher log, packet capture, exact commit hashes, or post-fix startup log is local. The source text and screenshots prove the compatibility pattern but not the byte-level failing frame.

## Specialist Routing

- Start with `scheduler-traffic` for RCS/dispatcher registration, unregister, and startup command lifecycle.
- Add `embedded-software` for backend protocol implementation and socket framing.
- Add `network-infra` only for TCP connectivity or packet-capture questions; the primary issue is application framing, not link loss.
- Use `vision-media` only to inspect code/issue screenshots when raw repository or logs are missing.

