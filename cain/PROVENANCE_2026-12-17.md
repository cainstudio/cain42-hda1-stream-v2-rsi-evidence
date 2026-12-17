# Restored frozen HDA-1 source files (17 December 2026)

The HDA-1 preregistration (`artifacts/hda/HDA1_PREREGISTRATION.json`, frozen 2026-12-11T20:57:42Z, RFC 3161 timestamp verifies) lists eight source files by SHA-256 in `hashed_files`. Until today they were not in this package, so the offline verifier stopped at 16 of 17 checks.

The eight files below are copied byte for byte from the public repository
[cainstudio/cain-42-rsi-mission-2026-12-12](https://github.com/cainstudio/cain-42-rsi-mission-2026-12-12/tree/40c86d55c583c4c348fff5c08ea20d18b75a45d4/code)
at commit `40c86d55c583c4c348fff5c08ea20d18b75a45d4` (`code/ksr81r/` and `code/hda/`). They were not edited. Each hash is the one the timestamped preregistration names:

| File | SHA-256 (matches preregistration) |
|---|---|
| `cain/ksr81r/engine.py` | `662e47251bbc8988cb04d7056ba22ec414633a2c00fac4874d532efd5a6c3113` |
| `cain/ksr81r/meta.py` | `a4c2b4ef3b64c07977ed68863ad66526555f256a3c66c4839eeb5499af644522` |
| `cain/ksr81r/diagnosis.py` | `5062323edd20850a1ce50f4162ac4b8e0a77da5d4416f6fc65ecbb8686477179` |
| `cain/ksr81r/micro_ir.py` | `f370e65275bd5c8516fc0c433ef584a4ed846ed2954c132857c8fecdc2e3efa0` |
| `cain/ksr81r/domains.py` | `043b0ac2ff78c022bb8c986414aa1d4ec28503b56e84a4f5d4cb88abe8f71d35` |
| `cain/hda/core.py` | `d15dca813deae765094db7210af483df27573cd58a1d155cdd1427bf4f9c9b60` |
| `cain/hda/mechanisms.py` | `a6b6ff4e07d0e0a14e5a5d22d433479e1983f331e654c7dc63c95674e672acac` |
| `cain/hda/confirm.py` | `3d0e6e326b76f94b64273d873b4cd624ca4fe1cd17c29cea54a0655c070c3138` |

The same KSR-81R files, with the same hashes, are also in
[cainstudio/cain42-external-replication-kit-2026-12-14](https://github.com/cainstudio/cain42-external-replication-kit-2026-12-14).

## Check it yourself

```
git clone https://github.com/cainstudio/cain42-hda1-stream-v2-rsi-evidence
cd cain42-hda1-stream-v2-rsi-evidence
python3 -I src/cain_hda2_rsi/verify_mission_offline.py CAIN42_HDA1_RSI_MISSION_2026-12-11 .
```

Expected last line: `OVERALL: PASS (17/17)`.

## What this changes and what it doesn't

- It fixes a packaging gap only. No result, number, record or verdict in this repository was changed.
- Passing means the published HDA-1, RSI-SO-1 and Stream V2 numbers recompute from the raw records here, and the code matches what was frozen. It is internal verification, not outside replication. The status is still **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**.
- The verifier's last check looks for a "0 external replications" line in the 11 December disclosure. That text is historical and was left as it was. The current record of outside work is in the README section "External verification of CAIN-42".
