# MiniSort NXP Interface And RCS Robot Identity Mismatch

source_set: `minisort-test-pt-0097`
case_count: 1 reviewed CS007 robot-interface identity case
status: evidence-bounded runtime guidance; original screenshots confirm interface-scope and two NXP/RCS mismatches, but root cause and repair remain open

## Symptoms

- A Mini/MiniSort robot initialization script requires an NXP MAC.
- DHCP leases and industrial-PC ARP show one MAC for each `10.0.64.x` Wormhole endpoint.
- Direct NXP `net iface` inside that Wormhole page shows NXP `eth0` on `192.168.40.10` with another MAC.
- RCS radio communication address matches direct NXP for one robot but differs for two others.

## Fault Tree

1. **Different interfaces/L2 scopes are being compared**
   - DHCP/ARP observe the outer site-LAN endpoint; direct NXP output identifies internal `eth0`.
2. **RCS stored/discovered identity differs from direct NXP**
   - D002 and D001 remain unequal after separator/case-only normalization.
3. **RCS provisioning, storage, or undocumented transformation**
   - Inspect the source record and byte-level write/read path.
4. **Physical robot, NXP board, Wormhole, or label swap**
   - Reconcile serials and live interfaces on the same physical unit.
5. **Initialization-script source/format mismatch**
   - Identify the exact interface/address required by the consumer before changing data.
6. **Stale DHCP/ARP state**
   - Relevant to the outer endpoint only; it cannot alone explain direct-NXP versus RCS mismatch.

## First Checks

1. Draw the path and name every device, interface, L2 segment, IP, and observer.
2. On the physical robot, capture the Wormhole/site-side identity and direct NXP `net iface` with timestamps and serial labels.
3. Normalize MACs only by removing separators and folding case; compare all six bytes and record the first differing byte.
4. Export the exact RCS row/DB/config/API value and its robot binding; do not rely only on a UI label.
5. Inspect the initialization script parser, expected format/interface, command input, and downstream consumer.
6. Preserve before-state, correct one mapping, initialize the intended robot, then repeat after cold start/cache renewal.

## Diagnostic Rules

- DHCP and ARP prove the source MAC observed on their segment, not an internal NXP MAC behind Wormhole/router/proxy.
- `net iface` evidence must include interface name, internal IP, physical robot, outer access endpoint, and timestamp.
- Separator and case changes are representation normalization. Prefix changes, byte swaps, duplication, truncation, or derivation are data transformations and require an authoritative rule.
- One matching robot does not validate a global transformation when other robot rows differ; audit per-robot provisioning and board history.
- IP reachability or matching DHCP/ARP values do not prove the physical robot, internal NXP board, or RCS identity.
- Do not edit bindings until the authoritative interface and script consumer are known.

## Evidence Needed

- Network/interface ownership diagram for Wormhole site-side and NXP internal `eth0`.
- Raw DHCP/ARP or packet evidence if cache/on-wire identity matters.
- RCS DB/config/API records and value-generation/write path for D004, D002, and D001.
- Initialization script name, parser, exact input and downstream identity contract.
- Physical robot/board serial mapping, swap/provisioning history, correction, and repeated end-to-end retest.

## Logs And Files To Inspect

- DHCP lease export, `arp -a` or neighbor table, packet capture, direct `net iface`, RCS robot record, provisioning/config history, and initialization command/result.
- Search terms: `NXP MAC`, `Wormhole`, `192.168.40.10`, `net iface`, `DHCP Leases`, `arp -a`, `RCS 扫描发现`, `射频通讯地址`, `02049F31A1C8`, `02049F169969`, `020416169969`, `02049F1BA1B9`, `02041B1BA1B9`, `interface scope`, `MAC byte comparison`.

## Likely Causes

- Comparing outer Wormhole/site-LAN identity with internal NXP `eth0` as if they were one interface.
- Per-robot RCS provisioning/storage/transformation error for D002/D001.
- Physical NXP board/Wormhole/robot-label swap or stale provisioning record.
- Initialization script consuming an undocumented address source or format.

No branch is a confirmed root cause without the missing topology, record,
physical identity, script, and retest evidence.

## Exclusion Checks

- Do not call `02:04:A0...` versus `02:04:9F...` formatting-only; formatting cannot change bytes.
- Do not substitute DHCP/ARP MAC for NXP `eth0` without interface/topology proof.
- Do not accept the statement that all NXP and RCS values agree: original evidence supports D004 only, not D002/D001.
- Do not confirm K02A20/K02A11 cross-use from suffix resemblance alone.
- Do not diagnose CAN from an intake label or claim repair without an end-to-end retest.

## Confirmed Examples

- CS007 evidence matrix:
  - K02A17 / `.110`: DHCP=ARP `0204A0A131C8`; NXP `02049F31A1C8`; RCS D004 `02049F31A1C8`.
  - K02A20 / `.101`: DHCP=ARP `0204A0A11BB9`; NXP `02049F169969`; RCS D002 `020416169969`.
  - K02A11 / `.102`: DHCP=ARP `0204A0169969`; NXP `02049F1BA1B9`; RCS D001 `02041B1BA1B9`.
- Twelve original screenshots confirm these displayed values. DHCP/ARP and NXP are different interface scopes; D002/D001 are exact NXP/RCS mismatches.

## Unresolved Examples

- The interface derivation, physical board mapping, D001/D002 RCS write path, initialization-script contract, correction, and successful retest are unknown.

## Specialist Routing

- Start with `network-infra` for interface ownership, L2 scope, DHCP/ARP and on-wire identity.
- Add `embedded-software` for direct NXP `net iface`, board identity, address generation and initialization script.
- Add `scheduler-traffic` for exact RCS record, robot binding and provisioning path.
- Add `vision-media` to read original screenshots while preserving screenshot/time limitations.
