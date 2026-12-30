#!/usr/bin/env python3
"""
leanVM Fiat-Shamir parameters at leanVM main 982946bf6b (2026-12-29, PROTOCOL_VERSION 20, 55 commits after
bc52cb9742), for the post-quantum soundness draft v0.11 (task L17). Python 3, no dependencies. Exact rationals.
params_v03.py (bc52cb9742) is kept; l17-report.md tabulates old against new.

Tags: [V] read in code at 982946bf6b (file:line in l17-report.md), [M] measured by an instrumented copy of the
verifier on the repo's own aggregation benchmark (`leanvm-bench --log-inv-rate 1 aggregate --xmss N`, release build,
Rust 1.99.0; l17-report.md section 3), [I] inferred.

Differences from params_v03.py:
  * MAX_STACKED_LOG is 32 (was 30), so the WHIR table has 17 columns and a proof has up to 7 Merkle trees
    [V layout.rs:102-103, whir.rs:36]. Lean's static query bound is 13787 (was 12767) [V Verifier/Cost.lean:959].
  * The bus replaced the table constraints: a bus fingerprint group of 5 calls, no merged `r_m` group of 9 (now 3)
    [V bus.rs:132-134, lib.rs:326; M group lists in work/logs/v11/].
  * The static longest group is 33 (was 34): level-0 queries are 223 at rate 1 [V whir.rs:36-41].
  * Unchanged: |E| = 2^192, SECURITY_BITS = 128, the one 17-bit grind, 24-byte scalars, 64- and 48-word leaves,
    the duplex, the seed, the 192-bit challenge, the proof of work in lane 3, the IV preimage (493,448 Keccak-f).
  * leanPCS (security 160 bits, its own verifier) enters only through the aggregation guest's statements; it does
    not change the execution verifier's transcript [V Spec/Schemes/LeanPcsVerifier.lean:44].

Usage:  python3 params_v04.py
"""
import re
from fractions import Fraction as F
from math import ceil, log2

Q = 2 ** 192                 # |E| [V verifier/src/field.rs:112-131 (E = three u64 limbs), transcript.rs:97-100]
SECURITY_BITS = 128          # [V verifier/src/transcript.rs:100; Spec/Verifier/Parameters.lean:147]
QUERY_GRINDING_BITS = 17     # [V verifier/src/whir.rs:25]; the only grind: grind_check is called at whir.rs:363, 394
                             # and, with fold_grinding_bits = 0 (a no-op), at whir.rs:309 [V transcript.rs:195-198]
CHALLENGE_BITS = 192         # a challenge is a 192-bit element of E [V transcript.rs:82-85]
SCALAR_BYTES = 24            # [V transcript.rs:5]
LEAF_WORDS = {0: 64, 1: 48}  # level 0, deeper levels [V whir.rs:350: 1 << fold_count, 3 << fold_count]
NODE_BYTES = 64              # [V merkle.rs:7-10]
RATE_BYTES = 136             # [V hash.rs:7]
RATE_SCALARS = 4             # [V transcript.rs:20]; a scalar is three limbs and a tag, lanes 4i..4i+4 [V :51-58]
POW_LANE = 3                 # [V transcript.rs:93]; challenge lanes 0 to 3 [V :82-85]
MIN_STACKED_LOG, MAX_STACKED_LOG = 16, 32      # [V layout.rs:102-103]
MAX_STACKED_CLAIMS = 512     # [V lib.rs:133]
LEAN_QV_BOUND = 13787        # [V formal/Proofs/lean_vm/LeanVM/Protocol/Verifier/Cost.lean:956-959, Errors.lean:37]
                             # history: 12767 (bc52cb9742), 12770 (f8e8dad18e, #1182), 12745 (345fad6194, #1239),
                             # 13787 (80f9566a8c, #1280: the 2^32 stack)
LEAN_LIST_BOUND = 2 ** 12    # level 0's list bound L0 <= 2^12 [V EndToEnd/Front/Spec.lean:26]
MU_BUS_MAX = 41              # N = L 2^(mu_bus + 2) <= 2^12 2^43 [V EndToEnd/Front/Spec.lean:41]
IV_KECCAK_F = 493448         # Keccak-256 of "leanvm-v1" || 2^23 bytecode words: 67108873 bytes [M, unchanged]
MAX_RECURSIONS = 32          # [V aggregation/src/lib.rs:75]
NODE_BUDGET = 800_000        # [V aggregation/src/node.rs:32,136]; the prover checks it, the guest does not
                             # [V formal Guest/Limits.lean:19-21]
PROTOCOL_VERSION = 20        # [V aggregation/src/lib.rs:78]


def lg(x):
    x = F(x)
    return log2(x.numerator) - log2(x.denominator)


# Front phases: one row per message type; the error is N / |E| with N <= 2^64, hence <= 2^-128 (Lean
# div_card_le_εmsg, Front/Spec.lean). Numerators of params_v03.py except the bus fingerprint, whose slot point and
# beta are one group of 5 calls [V bus.rs:132-134] with N = 2^(mu_bus + 2) [V transcript.rs:97], and the public `r_m`,
# a group of 3 calls [M] whose Lean numerator is the coarser 64 L/|E| (was 9 L/|E|) [V Front/Spec.lean:35,150].
FRONT = [
    ("bus fingerprint (slot point 4 + beta), N = 2^(mu_bus+2)", 2 ** (MU_BUS_MAX + 2), "bus.rs:132-134"),
    ("bus GKR combiner (first layer)", 2, "bus.rs:33"),
    ("bus GKR sumcheck round, eq mode, 2^step+1 coefficients", 5, "bus.rs:37"),
    ("bus GKR y (step 2) + next combiner, merged", 4, "bus.rs:48 then 33"),
    ("bus GKR y (step 1) + next combiner, merged", 3, "bus.rs:48 then 33"),
    ("bus bytecode sumcheck round (x4)", 2, "bus.rs:163"),
    ("table xi (N = n_powers - 1)", 4, "lib.rs:302"),
    ("table sumcheck round (4 coefficients)", 4, "bus.rs:249"),
    ("public r_m (1) + Keccak word weights, Lean's pubLead L = 64 L/|E|", 64, "Front/Spec.lean:35,150; lib.rs:261,326 [M: group m = 3]"),
    ("keccak layer s (PRODUCT_BITS - 1 = 46)", 46, "keccak.rs:391"),
    ("keccak pack/segment sumcheck round (eq mode)", 3, "keccak.rs:398"),
    ("keccak local sumcheck round", 4, "keccak.rs:401"),
    ("keccak beta", 2, "keccak.rs:420"),
    ("keccak opening sumcheck round", 3, "keccak.rs:528"),
]

# PCS (WHIR) messages: Lean checks by kernel evaluation over the admitted shapes that each group is at most 2^-128
# after its grind (Whir/Params/Deployed.lean:35-51). Numerators are not recomputed here.
PCS_TARGET_LOG2 = -128

_here_runs = "work/logs/v11/agg{16,64,256,1024,1300,2048}.log"
RUNS = {
    #            stack_log l(seed+duplex) flush squeeze grind k  m_max multi L(zero-rate run) trees
    #            Merkle Keccak-256 calls, Merkle Keccak-f calls, q_V (Lean units), q_V (perm units)
    "agg16":  dict(stack_log=21, l=773, flush=222, squeeze=546, grind=4, k=430, m_max=21, multi=22, L=20, trees=4,
                    merkle_h=3177, merkle_f=4063, qv=3951, qv_perm=498284),
    "agg64":  dict(stack_log=22, l=822, flush=225, squeeze=592, grind=4, k=469, m_max=22, multi=23, L=21, trees=4,
                    merkle_h=3525, merkle_f=4411, qv=4348, qv_perm=498681),
    "agg256": dict(stack_log=24, l=895, flush=224, squeeze=665, grind=5, k=523, m_max=24, multi=26, L=23, trees=5,
                    merkle_h=4389, merkle_f=5314, qv=5285, qv_perm=499657),
    "agg1024":dict(stack_log=26, l=956, flush=228, squeeze=722, grind=5, k=564, m_max=26, multi=26, L=25, trees=5,
                    merkle_h=5107, merkle_f=6032, qv=6064, qv_perm=500436),
    "agg1300":dict(stack_log=26, l=971, flush=229, squeeze=736, grind=5, k=577, m_max=26, multi=27, L=25, trees=5,
                    merkle_h=5123, merkle_f=6048, qv=6095, qv_perm=500467),
    "agg2048":dict(stack_log=27, l=998, flush=233, squeeze=759, grind=5, k=592, m_max=29, multi=27, L=28, trees=5,
                    merkle_h=5438, merkle_f=6365, qv=6437, qv_perm=500811),
}
# agg4096 (stack_log 28) was not measured: on this 8 GB machine it exceeded the swap limit and was stopped [M].

# The WHIR query table, verbatim from crates/verifier/src/whir.rs:36-41 at 982946bf6b (rate 1..4, stack_log 16..32).
_WHIR_TABLE = """
[&[222,56,30], &[222,56,31], &[222,56,32], &[222,56,32], &[222,56,32,22], &[223,56,32,22], &[223,56,32,22], &[223,56,32,23], &[223,56,32,23,17], &[223,56,32,23,17], &[223,56,32,23,17], &[223,56,32,23,18], &[223,56,32,23,18,14], &[223,56,32,23,18,14], &[223,56,32,23,18,14], &[223,56,32,23,18,14], &[223,56,32,23,18,14,12]],
[&[111,45,27], &[111,45,28], &[112,45,28], &[112,45,28], &[112,45,28,20], &[112,45,28,20], &[112,45,28,21], &[112,45,28,21], &[112,45,28,21,16], &[112,45,28,21,16], &[112,45,28,21,16], &[112,45,28,21,16], &[112,45,28,21,16,13], &[112,45,28,21,16,13], &[112,45,28,21,16,13], &[112,45,28,21,16,14], &[112,45,28,21,16,14,11]],
[&[74,37,24], &[74,37,25], &[75,37,25], &[75,37,25], &[75,37,25,18], &[75,37,25,19], &[75,37,25,19], &[75,38,25,19], &[75,38,25,19,15], &[75,38,25,19,15], &[75,38,25,19,15], &[75,38,25,19,15], &[75,38,25,19,15,13], &[75,38,25,19,15,13], &[75,38,25,19,15,13], &[75,38,25,19,15,13], &[75,38,25,19,15,13,11]],
[&[56,32,22], &[56,32,22], &[56,32,22], &[56,32,23], &[56,32,23,17], &[56,32,23,17], &[56,32,23,17], &[56,32,23,18], &[56,32,23,18,14], &[56,32,23,18,14], &[56,32,23,18,14], &[56,32,23,18,14], &[56,32,23,18,14,12], &[56,32,23,18,14,12], &[56,32,23,18,14,12], &[56,32,23,18,14,12], &[56,32,23,18,14,12,10]],
"""
WHIR_QUERIES = [[[int(x) for x in c.split(",")] for c in re.findall(r"&\[([0-9,]+)\]", line)]
                for line in _WHIR_TABLE.strip().split("\n")]
assert len(WHIR_QUERIES) == 4 and all(len(r) == MAX_STACKED_LOG - MIN_STACKED_LOG + 1 for r in WHIR_QUERIES)


def ladder(log_n, rate):
    """(log_inv_rate, mu, fold) per level, whir.rs:61-74 (WhirConfig::new): level 0 folds 6, later levels 4, a level
    added while more than 5 variables remain; the rate exponent grows by fold - 3 (level 0), fold - 1 (later)."""
    folds, rates, remaining = [6], [rate], log_n - 6
    while remaining > 5:
        reduction = 3 if len(folds) == 1 else 1
        rates.append(rates[-1] + folds[-1] - reduction)
        fold = min(4, remaining)
        remaining -= fold
        folds.append(fold)
    out, mu = [], log_n
    for r, f in zip(rates, folds):
        mu -= f
        out.append((r, mu, f))
    return out


def whir_groups(log_n, rate):
    """(name, calls m) of every WHIR group: the root OOD point (log_n calls), then per level >= 1 the OOD point
    (mu calls) and the query message (ceil(q / floor(192/depth)) samples, plus lambda below the final level)
    [V whir.rs:177-195, 347-398]. Validated against the measured group lists (assert in main)."""
    qs = WHIR_QUERIES[rate - 1][log_n - MIN_STACKED_LOG]
    lv = ladder(log_n, rate)
    out = [("L0 OOD", log_n)]
    for i, ((r, mu, _), q) in enumerate(zip(lv, qs)):
        depth = mu + r
        calls = ceil(q / (192 // depth))
        if i < len(lv) - 1:
            out += [(f"L{i + 1} OOD", mu), (f"L{i + 1} queries+lambda", calls + 1)]
        else:
            out += [(f"L{i} final queries", calls)]
    return out


def tree_shapes(log_n, rate):
    """(depth, leaf_words, opened leaves) per WHIR tree: depth = mu + rate exponent (whir.rs:347)."""
    qs = WHIR_QUERIES[rate - 1][log_n - MIN_STACKED_LOG]
    return [(mu + r, LEAF_WORDS[0 if i == 0 else 1], q)
            for i, ((r, mu, _), q) in enumerate(zip(ladder(log_n, rate), qs))]


def leaf_perms(words):
    return 8 * words // RATE_BYTES + 1       # Keccak-f calls of one leaf hash


RING_SWITCH_CALLS = 17       # 2 * RING_MAP_WIDTH (8) challenges + lambda_0 [V ring_switch.rs:9,73]; [M m = 17]


def main():
    print("=" * 100)
    print("A5'. Error budget, leanVM main 982946bf6b (|E| = 2^192, no grind but 17 bits before each WHIR query message)")
    print("=" * 100)
    eps_front = F(0)
    for name, n, src in FRONT:
        e = F(n) / Q
        eps_front = max(eps_front, e)
        print(f"  front b= 0  N={float(n):>12.6g}  log2(eps)={lg(e):10.6f}  {name}   [{src}]")
    print(f"\n  largest front error (one candidate): 2^{lg(eps_front):.3f}   (Lean, L <= 2^12 candidates: <= 2^-128 by"
          f" div_card_le_εmsg, N <= 2^64)")
    print(f"  PCS groups: <= 2^{PCS_TARGET_LOG2} after grind (Lean shapeOK_all); query messages use the {QUERY_GRINDING_BITS}-bit grind")
    eps_star = F(1, 2 ** (-PCS_TARGET_LOG2))
    print(f"  eps* := 2^{PCS_TARGET_LOG2} (upper bound; the Lean table is not recomputed here)")

    print()
    print("=" * 100)
    print("B'. Counters [M] (release build, --log-inv-rate 1)")
    print("=" * 100)
    for run, c in RUNS.items():
        assert c["l"] == 1 + c["flush"] + c["squeeze"] + c["grind"], run
        assert c["qv"] == 2 + (c["l"] - 1) + c["merkle_h"], run
        assert c["qv_perm"] == IV_KECCAK_F + c["l"] + c["merkle_f"], run
        assert c["L"] == c["m_max"] - 1, run
        # the static group model reproduces the measured longest group
        model = max([m for _, m in whir_groups(c["stack_log"], 1)] + [RING_SWITCH_CALLS])
        assert model == c["m_max"], (run, model, c["m_max"])
        print(f"  {run:8s} stack_log={c['stack_log']}  l={c['l']}  k={c['k']}  m_max={c['m_max']}  L={c['L']}"
              f"  groups m>1={c['multi']}  trees={c['trees']}  Merkle Keccak-256={c['merkle_h']}"
              f"  q_V={c['qv']} (Lean bound {LEAN_QV_BOUND})  q_V(perm)={c['qv_perm']}")
    print("\n  Static, from the code's tables (all admitted shapes, rate 1 to 4, stack_log 16 to 32):")
    worst = max((max([m for _, m in whir_groups(n, r)] + [RING_SWITCH_CALLS]), r, n)
                for r in range(1, 5) for n in range(MIN_STACKED_LOG, MAX_STACKED_LOG + 1))
    print(f"    m_max = {worst[0]} at rate {worst[1]}, stack_log {worst[2]};  L = m_max - 1 = {worst[0] - 1}"
          f"  (a group's first call has a nonempty rate, the rest are zero-rate)")
    trees_max = max(len(ladder(n, r)) for r in range(1, 5) for n in range(MIN_STACKED_LOG, MAX_STACKED_LOG + 1))
    print(f"    Merkle trees per proof: at most {trees_max}, so k_c = {trees_max} roots, {trees_max + 1} counting the IV")
    for n, r in ((32, 1), (32, 4)):
        ts = tree_shapes(n, r)
        leaves = sum(q for _, _, q in ts)
        lperm = sum(q * leaf_perms(w) for _, w, q in ts)
        nodes_ub = sum(q * d for d, _, q in ts)
        print(f"    stack_log {n}, rate {r}: trees (depth, leaf words, opened) = {ts}")
        print(f"      leaf hashes {leaves}, leaf Keccak-f {lperm} (512 B: {leaf_perms(64)} calls, 384 B: {leaf_perms(48)}),"
              f" node hashes <= {nodes_ub} (no path sharing)")
    print(f"    Lean's static bound on the verifier's oracle queries: {LEAN_QV_BOUND} (Keccak-256 or Keccak-f call = 1)")
    ks = [(c["stack_log"], c["k"]) for c in RUNS.values()]
    slope = (ks[-1][1] - ks[0][1]) / (ks[-1][0] - ks[0][0])
    ls = [(c["stack_log"], c["l"]) for c in RUNS.values()]
    lslope = (ls[-1][1] - ls[0][1]) / (ls[-1][0] - ls[0][0])
    print(f"    k grows by about {slope:.0f} per stack_log step (430 at 21, 592 at 27): ~{ks[-1][1] + 5 * slope:.0f} at stack_log 32 [I];"
          f" l by about {lslope:.0f} (773 at 21, 998 at 27): ~{ls[-1][1] + 5 * lslope:.0f} at stack_log 32 [I]")

    print()
    print("=" * 100)
    print("C'. Theorem A_I's leading bit count with eps* = 2^-128")
    print("=" * 100)
    print(f"  (128 - log2 320)/2 = {(-lg(eps_star) - log2(320)) / 2:.6f}   (bc52cb9742: 59.839036)")
    k = LEANVM_PIN_V11["k"]
    lo, hi = 1.0, 2.0 ** 70
    for _ in range(300):
        mid = (lo + hi) / 2
        if 320 * (mid + k + 1) * (mid + k) * float(eps_star) <= 1:
            lo = mid
        else:
            hi = mid
    print(f"  with k = {k} (the static bound below): 320 (t+k+1)(t+k) eps* <= 1 up to t = 2^{log2(lo):.6f}")


# --------------------------------------------------------------------------------------------
# The two parameter dicts of draft v0.11, in exactly the format of theoremA_bounds_v0.10.py's LEANVM_MAIN and
# Q2II_MAIN (same keys, same conventions: k = static bound, q_v = LEAN_QV_BOUND, m = static m_max, L and M as in
# review m7). k_c is not a key of either dict: the scripts take it as an argument; at this pin it is 7 Merkle trees
# (8 with the IV) against 6 (7) at bc52cb9742 [V whir.rs:62-75 with MAX_STACKED_LOG = 32; main() above].
# --------------------------------------------------------------------------------------------
LEANVM_PIN_V11 = dict(           # leanVM main 982946bf6b (#1286), l17-report.md
    log_eps_star=-128,           # [V] anyCert_bound (Sound/Statements.lean:532): every group <= 2^-128 after its grind
    sigma=256,                   # [V] Keccak-256 digests (merkle.rs:7-10, hash.rs)
    k=850,                       # [I] static bound on the number of groups at stack_log 32: measured 592 at stack_log 27,
                                 # +27 per step => about 730 to 740 at 32; margin as in v0.10 (800 for about 700)
    q_v=13787,                   # [V] Lean leanVmQueryBound_eq (Verifier/Cost.lean:959, Errors.lean:37)
    q_pi=1024,                   # [I] upper estimate of opened positions (static maximum 378 leaves, rate 1, stack_log 32)
    log_lmax=36,                 # [I] stack_log <= 32 plus rate <= 4
    r_min=192,                   # [V] a challenge is a 192-bit element of E
)

Q2II_PIN_V11 = dict(
    log_eps_star=-128,           # [V] anyCert_bound: every group <= 2^-128 after its grind
    log_v_g=11,                  # [I] nonzero-rate calls <= transcript calls, about 1,200 < 2^11 at stack_log 32
    m=33,                        # [V static] longest group (level-0 query message, rate 1, stack_log 30 to 32); main() above
    log_L=13,                    # [I] any run bound: 32 is the true longest zero-rate run (m_max - 1), but Lemma D's
                                 # hypothesis is chainLen - 1 + absorbMax <= L, and absorbMax <= transcript calls < 2^13
                                 # (review m7)
    log_M=40,                    # chosen: in-tree cap, robust for L up to about 2^13
    log_cap=576,                 # [V] transcript capacity (lanes 16 to 24, transcript.rs:19-23)
    log_s=1600,                  # [V] Keccak-f state
    log_ell=24,                  # [I] log2 log2 (number of contexts): transcripts of at most 2^24 bits (the check
                                 # passes log_ell = 40 to theorem_A_II_direct, as v0.10 does)
    lam=576.0,                   # chosen: concentration failure 2^-lam
    s0=1,                        # [V] every seed has capacity 0 (transcript.rs:36-48: zero state, 8 lanes written)
)


if __name__ == "__main__":
    main()
