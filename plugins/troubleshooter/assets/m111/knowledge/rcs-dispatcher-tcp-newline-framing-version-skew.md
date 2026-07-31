# RCS Dispatcher TCP Newline Framing Version Skew

source_set: `m111-pt-0165` plus cited S287 framing investigation
status: runtime rules for Sort/RCS startup blocked by dispatcher stream-framing compatibility

Runtime area: `omnisort.m111.rcs_dispatcher_tcp_newline_framing_version_skew`

## Symptoms

- RCS/Sort was updated or restarted and startup now fails.
- `send unRegisterRobots to dispatcher fail retry X times`,
  `SEND_LIFT_INIT_CMD_FAIL`, or an equivalent dispatcher command retry appears
  before the startup failure.
- A previous RCS/Sort version works, a new version fails, or aligning the
  dispatcher version changes the outcome.
- Socket code changed around buffering, `split('\n')`, `indexOf('\n')`, or
  JSON parsing.

## First Decision

Separate these gates in order:

1. TCP connection established.
2. Expected bytes observed in both directions.
3. One complete application frame extracted.
4. JSON parsed.
5. Response action correlated with the pending command.
6. Command state advanced and startup continued.

A connected socket proves only gate 1. A complete JSON object on the wire can
still remain invisible to a receiver that waits for a delimiter.

## Fault Tree

1. Reachability or connection lifecycle failure.
2. Sender omits, varies, or duplicates the agreed delimiter.
3. Receiver assumes one TCP chunk equals one message.
4. Receiver buffers but never sees the configured delimiter.
5. Receiver loses a partial remainder or fails to extract multiple messages
   from one chunk.
6. Sender and receiver builds implement different framing contracts after a
   partial branch update.
7. Frame is complete but JSON or action correlation is invalid.
8. Command succeeds internally but response/state transition is lost.
9. Build-environment or library behavior changed serialization; unconfirmed
   until binaries and bytes are compared.

## Diagnostic Rules

- TCP is a byte stream. Never equate a receive callback or packet with an
  application message.
- Version the application framing contract with both endpoints. For LF
  framing, require exactly one LF after each complete JSON message.
- The receiver must append bytes to a persistent buffer, extract every complete
  LF-delimited message, parse each one, and retain the incomplete remainder.
- Capture sender and receiver build IDs, config hashes, deployment time, and
  first failing command before changing versions.
- During A/B testing, change one endpoint at a time. A working rollback proves
  compatibility sensitivity, not which endpoint is wrong.
- Inspect packet bytes around the first failure. Record whether the response
  exists, ends in `0a`, is valid JSON, and carries the expected action and
  correlation fields.
- Do not mask framing defects with retries or startup delay. Explicit sender
  framing and a robust buffered receiver are complementary defenses.

## Evidence Needed

- Exact RCS/Sort and dispatcher build IDs, configuration hashes, deployment
  times, and branch-to-artifact mapping.
- Logs for the first failed and first successful dispatcher command.
- Event packet capture showing direction, complete JSON, delimiter byte,
  action, and correlation fields.
- Post-alignment startup, restart, reconnect, retry, split-message, and
  back-to-back-message results.

## Logs And Files To Inspect

- RCS/Sort socket receive, parse-error, command-correlation, and startup logs.
- Dispatcher connection, command handling, serialization, and send logs.
- Jenkins artifact metadata and both endpoint Git/build manifests.
- Packet captures filtered to the dispatcher TCP port with payload bytes.
- Receiver implementation around persistent buffer, delimiter extraction,
  remainder retention, JSON parsing, and pending-command completion.

## Likely Causes

- Sender and receiver builds implement different framing contracts.
- Dispatcher emits complete JSON without the delimiter required by the
  receiver.
- Receiver treats one TCP callback as one message, loses a partial remainder,
  or does not extract multiple messages from a chunk.
- Frame parsing succeeds but action/correlation handling does not advance the
  pending startup command.

## Reusable Historical Evidence

The cited S287 investigation contains a normal LF-ending capture and a no-LF
capture from `2025-08-27`:

- Normal capture: four dispatcher response payloads are exact JSON ending LF;
  all carry `resetLiftStatus`.
- No-LF capture: 1,097 complete dispatcher response payloads are exact JSON
  ending `}` without LF; one final capture-end payload is partial.
- The no-LF set includes two 112-byte `unRegisterRobots` success responses.
- Requests in both captures use STX/ETX, showing that the two directions may
  use different framing contracts.

This proves a real dispatcher framing failure mechanism and shows that the
`unRegisterRobots` action family can be affected. It does not prove the bytes
of a later M111 event.

## M111 Evidence Boundary

- Current M111 source reports: old version starts; `release-mini` fails;
  receiver framing changed; a compatible dispatcher branch sends stable
  delimiters.
- Code screenshots show persistent-buffer newline parsing and `Ref #111`.
- Missing: M111 RCS/Sort log, dispatcher log, event packet capture, full
  deployed commit/build mapping, and post-fix startup/retry evidence.
- Therefore classify the protocol/version family with high confidence, but
  label M111 missing LF and durable resolution as source-supported rather than
  event-byte or post-fix confirmed.
- S287 mentions Ubuntu and Boost version changes but also says the cause needs
  confirmation and found no relevant source difference. Do not promote that
  correlation to root cause.

## Closure Gate

Record all of the following before declaring closure:

- Exact RCS/Sort and dispatcher builds and framing configuration.
- Event capture showing command and response boundaries at byte level.
- First successful unregister/register or lift-init response after alignment.
- First startup, process restart, TCP reconnect, repeated retry, split-message,
  and back-to-back-message results.
- A recurrence-free observation window appropriate to the site.

## Exclusion Checks

- Do not prioritize robot hardware, CAN, motor, or motion when dispatcher
  command retry is the first stable failure.
- Do not call a socket connection application-level success.
- Do not call Jenkins faulty without comparing the deployed artifacts.
- Do not infer M111 event bytes from the historical S287 capture.
- Do not call Ubuntu, Boost, missing LF, or the reported fix confirmed beyond
  the evidence boundary above.
- Do not fix framing mismatch with arbitrary retry counts or delays.

## Confirmed Examples

- Historical S287 captures directly contain LF-ending exact JSON in one set
  and 1,097 no-LF exact JSON responses in another, including two successful
  `unRegisterRobots` response payloads. This confirms the reusable framing
  mechanism and the affected action family.

## Unresolved Examples

- `m111-pt-0165` is source-supported as a protocol/version compatibility
  incident. Missing LF in the M111 event and durable recovery after the
  reported dispatcher update remain unresolved because event traffic,
  complete build mapping, and post-fix logs are absent.
- Ubuntu and Boost changes remain an unconfirmed historical hypothesis.

## Search Terms

`send unRegisterRobots to dispatcher fail retry`, `SEND_LIFT_INIT_CMD_FAIL`,
`I-1312-recover-error`, `release-mini`, `release-lift-mini-protobuf`,
`addonSocket.js`, `this.buffer`, `indexOf('\\n')`, `split('\\n')`,
`JSON.parse(message)`, `Ref #111`, `resetLiftStatus`, `homingStart`,
`getLiftStatus`, `TCP stream`, `换行符`, `分隔符`, `缓冲池`.

## Specialist Routing

- `scheduler-traffic`: command lifecycle, registration, startup gating.
- `embedded-software`: buffer/parser implementation and version behavior.
- `network-infra`: packet capture, byte direction, TCP lifecycle.
- `vision-media`: only when code screenshots must substitute for source access.
