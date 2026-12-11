# CAIN-42 Second-Order RSI Preregistration (RSI-SO-1)

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED  
**Legal Entity:** FIRME AI CORPORATION  
**Frozen At (UTC):** `2026-12-11T23:20:34Z`  
**Preregistration JSON SHA-256:** `638b84a8bbd7a9a96cd55e123220950435496299d602b1cf2078d3b910d75744`  
**RFC 3161 Timestamp Verified:** `True` (TSA: `https://timestamp.sectigo.com`)  
**Public Randomness Beacon:** `drand_public_latest` (round `6720007`, randomness `8b4679a491dee13d31235d9e...`)  

## 1. Central Scientific Question

Does upgrading the meta-discovery process itself ($P_0 \to P_1 \to P_2$) — the mechanism that proposes, screens, and validates improvements to the object-level invention mechanism $M$ — produce **measurably stronger capability and discovery yield at equal total compute** than keeping $P_0$ frozen (`FIRST_ORDER_STATIC_META`)?

We explicitly reject calling self-modifying code or agent spawning "RSI". Second-order RSI requires an empirical, compute-matched, fresh-seed advantage of an improved improvement-discovery process over a static improvement-discovery process.

## 2. Experimental Design & 8 Compute-Matched Arms

- **Shared start:** Empty library, identical weak starting mechanism `M0_BASELINE` (all V2 optimizations OFF), identical 4-generation task streams.
- **Strict compute accounting:** Every object-level search op, validation op, meta-probe op, and meta-meta validation op is charged to `full_ops`.
- **Sample size:** $N = 20$ fresh seeds derived from the beacon above: `[829486, 812006, 817350, 842906, 870280, ...]`.

| Arm | Role |
|---|---|
| `SECOND_ORDER_RSI` | Primary treatment: Gen 1 primitive discovery under $M_0$, Gen 2 $P_0: M_0 \to M_1$, Gen 3 meta-meta $P_0 \to P_1$ & $P_1: M_1 \to M_2$, Gen 4 $P_1 \to P_2$ & $P_2: M_2 \to M_3$ |
| `FIRST_ORDER_STATIC_META` | Primary second-order control: $P_0$ frozen across all generations (evolves $M$ only) |
| `FROZEN_M0_EQUAL_COMPUTE` | Non-meta control: $M_0$ frozen, extra compute allocated directly to object search |
| `RANDOM_META_EQUAL_COMPUTE` | Null meta-mutation control: random unvalidated mutations to $M$ |
| `SINGLE_GEN_META` | Single-generation improvement control: only Gen 2 $M_0 \to M_1$, frozen thereafter |
| `HUMAN_DESIGNED_META` | Frozen KSR-81R human-designed procedure baseline |
| `NO_INHERITANCE_ABLATION` | Phase 8 ablation: evolves $M$ and $P$ with library reset every generation |
| `INHERITANCE_ONLY_FROZEN_M` | Phase 8 ablation: inherits validated primitives across generations with $M$ frozen at $M_0$ |

## 3. Primary Decision Rule, SESOI & Stopping Rule

- **Primary Hypothesis (`H_SO_PRIMARY`):** `SECOND_ORDER_RSI` vs `FIRST_ORDER_STATIC_META`:
  - **SESOI:** $\Delta \ge +0.04$ on untouched final 30-task solve rate,
  - **Statistical significance:** two-sided 95% paired $t$-interval lower bound $> 0$,
  - **Compute parity:** `full_ops(SECOND_ORDER_RSI) / full_ops(FIRST_ORDER_STATIC_META) <= 1.15`,
  - **Zero false positives:** `FP == 0`,
  - **Independent cold-start meta-discovery transfer:** `P_final` must outperform frozen `P0` when both start from cold `M0` on an unseen seed (`ci95_low > 0`).
- **Honest failure rule:** If any criterion fails, `SECOND_ORDER_RSI_SUPPORTED` MUST NOT be claimed; report `PARTIAL` or `SECOND_ORDER_RSI_NOT_SUPPORTED` honestly.
- **Stopping rule:** Every `(arm, seed)` runs exactly once (160 runs total). No optional stopping, no seed exclusion.
- **Generational stopping rule:** Stop claiming further generational gain once `Gen(k) - Gen(k-1) < 0.01` or its 95% CI includes 0.

## 4. Frozen Source File Hashes (SHA-256)

- `cain/hda2_rsi/primitive_inventor.py`: `562ed156c8a28234de74864d2dab39dd5f97d089fa07cffe0b5c870736bc2d37`
- `cain/hda2_rsi/stream_v2.py`: `fa771815e9ce7c493e257f9d7e6a3186bfb3f26fc9070bd638ac1e7efd5959df`
- `cain/hda2_rsi/second_order_rsi.py`: `0f5adce3ee6da6c59d59e8196b76c7588e1499bab6f64cfb307225d1ff4b6377`
