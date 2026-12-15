#!/usr/bin/env python3
"""
leanVM Fiat-Shamir parameters at leanVM main bc52cb9742 (2026-12-15, after PR #1160 "192-bit field, plain
WHIR, 128-bit security", c2ca69cbae), for the post-quantum soundness draft v0.9 (task L15). Python 3, no
dependencies. Exact rationals. params_v02.py (ca09ce81) is kept; l15-report.md tabulates old against new.

Tags: [V] read in code at bc52cb9742 (file:line in l15-report.md), [M] measured by an instrumented copy of the
verifier on the repo's own aggregation benchmark (`leanvm-bench aggregate`, release build, Rust 1.99.0; see
l15-report.md section 4), [I] inferred.

Differences from params_v02.py:
  * |E| = 2^192 (a cubic extension of GF(2^64)), SECURITY_BITS = 128 [V transcript.rs:96-99].
  * Grinding is gone except one 17-bit grind before each WHIR query message [V whir.rs:25,263,294]: the
    OOD, batching, fold, sumcheck and GKR grinds were removed; every other message has N/|E| <= 2^64/2^192
    and needs none [V transcript.rs:96-98, Front/Spec.lean:84].
  * The scalar is 3 limbs and a tag per rate slot, a challenge is lanes 0 to 3 (192 bits), the proof of work
    is lane 3 [V transcript.rs:53,79-93].
  * Merkle leaves are 64 words (512 B, level 0) and 48 words (384 B, deeper levels) [V whir.rs:250].
  * Lean's static query bound is 12767, not 13708 [V Protocol/Verifier/Cost.lean:986, Errors.lean:37].

Usage:  python3 params_v03.py
"""
import json
import os
import re
from fractions import Fraction as F
from math import ceil, log2

Q = 2 ** 192                 # |E| [V verifier/src/field.rs, transcript.rs:98]
SECURITY_BITS = 128          # [V verifier/src/transcript.rs:99]
QUERY_GRINDING_BITS = 17     # [V verifier/src/whir.rs:25]; the only grind in the verifier [V whir.rs:263,294]
CHALLENGE_BITS = 192         # a challenge is a 192-bit element of E; one sample draws >= 192 bits
SCALAR_BYTES = 24            # [V transcript.rs:5]
LEAF_WORDS = {0: 64, 1: 48}  # level 0, deeper levels [V whir.rs:250: 1 << fold_count, 3 << fold_count]
RATE_BYTES = 136
MAX_STACKED_CLAIMS = 512     # [V lib.rs:129]
LEAN_QV_BOUND = 12767        # [V formal/lean_vm/LeanVM/Protocol/Verifier/Cost.lean:986, Errors.lean:37]
LEAN_LIST_BOUND = 2 ** 12    # level 0's list bound L0 <= 2^12 [V EndToEnd/Front/Spec.lean:28-30]
MU_BUS_MAX = 41              # [V Front/Spec.lean:~205: N = L * 2^mu_bus <= 2^12 * 2^41]
IV_KECCAK_F = 493448         # Keccak-256 of "leanvm-v1" || 2^23 bytecode words: 67108873 bytes [M, unchanged]


def lg(x):
    x = F(x)
    return log2(x.numerator) - log2(x.denominator)


# --------------------------------------------------------------------------------------------
# A5': the error budget, front phases. One row per message type. On main there is no grind: the
# row's error is N / |E| with N <= 2^64, hence <= 2^-128 (Front/Spec.lean:84 div_card_le_εmsg).
# Numerators are those of params_v02.py, which the code still has (same sumcheck degrees, same
# Keccak PRODUCT_BITS = 47, BUS_BITS = 4), except the merged r_m group (old 7, now 9) and the
# per-level groups of WHIR, which Lean certifies as a block (see PCS below).
# N is for one candidate (L0 = 1, the draft's route); Lean's own bounds multiply by L <= 2^12.
# --------------------------------------------------------------------------------------------
FRONT = [
    ("bus fingerprint (16 weights, beta), N = 2^mu_bus", 2 ** MU_BUS_MAX, "BusSpec/TablePhase abError; bus.rs:132-133"),
    ("bus GKR combiner (first layer)", 2, "bus.rs:33"),
    ("bus GKR sumcheck round, eq mode, 2^step+1 coefficients", 5, "bus.rs:37; transcript.rs:285"),
    ("bus GKR y (step 2) + next combiner, merged", 4, "bus.rs:48 then 33"),
    ("bus GKR y (step 1) + next combiner, merged", 3, "bus.rs:48 then 33"),
    ("bus bytecode sumcheck round (x4)", 2, "bus.rs:163"),
    ("table xi (N = n_powers - 1)", 4, "lib.rs:304"),
    ("table sumcheck round (3, or 4 on a KECCAK coordinate)", 4, "bus.rs:283"),
    ("public r_m (1) + Keccak word weights (7) + segment (1), merged", 9, "lib.rs:330,260; keccak.rs:492; Front/Spec.lean:44 pubLead L = 9L/|E|"),
    ("keccak layer s (PRODUCT_BITS - 1 = 46)", 46, "keccak.rs:373"),
    ("keccak pack/segment sumcheck round (eq mode)", 3, "keccak.rs:380"),
    ("keccak bit-position sumcheck round (x11)", 3, "keccak.rs:383"),
    ("keccak beta", 2, "keccak.rs:402"),
    ("keccak opening sumcheck round", 2, "keccak.rs:510"),
]

# PCS (WHIR) messages: Lean checks, by kernel evaluation over all 60 admissible shapes, that each group is at
# most 2^-128 after its grind (Whir/Params/Deployed.lean:35-51, shapeOK_all). The exact numerators come from
# the Lean certificate table and are NOT recomputed here:
#   fold group           (2 jl + 2^(l-1) excHi)/|E|                <= 2^-128          (no grind)
#   OOD point            C(L',2) kappa/|E|                        <= 2^-128          (no grind)
#   query message + lambda  ((A-1)/n)^t + (t+1)L'/|E|              <= 2^-(128-17)    then 17-bit grind
#   level 0 batching + ring map  (maxStackedClaims+1) L0/|E|       <= 2^64/|E|       (no grind)
PCS_TARGET_LOG2 = -128       # [V] per-group bound after grinding; query messages need the 17-bit grind

# --------------------------------------------------------------------------------------------
# B': counters [M]. Instrumented verifier (a scratch copy of crates/verifier in work/leanVM-main-fs: Sponge
# and Transcript counters, printed when LEANVM_FS_COUNT is set, checked walks only), one native verification of
# the proof `leanvm-bench --prover experimental --log-inv-rate 1 aggregate --xmss N` produced.
# --------------------------------------------------------------------------------------------
_here = os.path.dirname(os.path.abspath(__file__))
RUNS = {
    #            stack_log l(seed+duplex) flush squeeze grind k  m_max multi L(zero-rate run) trees
    #            Merkle Keccak-256 calls, Merkle Keccak-f calls, q_V (Lean units), q_V (perm units)
    "agg16":   dict(stack_log=21, l=781,  flush=220, squeeze=556, grind=4, k=422, m_max=21, multi=22, L=20, trees=4,
                    merkle_h=3204, merkle_f=4093, qv=3986, qv_perm=498322),
    "agg64":   dict(stack_log=22, l=829,  flush=223, squeeze=601, grind=4, k=460, m_max=22, multi=23, L=21, trees=4,
                    merkle_h=3542, merkle_f=4436, qv=4372, qv_perm=498713),
    "agg256":  dict(stack_log=24, l=887,  flush=221, squeeze=660, grind=5, k=501, m_max=24, multi=25, L=23, trees=5,
                    merkle_h=4414, merkle_f=5342, qv=5302, qv_perm=499677),
    "agg1024": dict(stack_log=25, l=953,  flush=224, squeeze=723, grind=5, k=553, m_max=26, multi=26, L=25, trees=5,
                    merkle_h=4769, merkle_f=5697, qv=5723, qv_perm=500098),
    "agg1300": dict(stack_log=26, l=976,  flush=226, squeeze=744, grind=5, k=568, m_max=26, multi=26, L=25, trees=5,
                    merkle_h=5137, merkle_f=6067, qv=6114, qv_perm=500491),
    "agg2048": dict(stack_log=26, l=991,  flush=227, squeeze=758, grind=5, k=581, m_max=26, multi=27, L=25, trees=5,
                    merkle_h=5157, merkle_f=6087, qv=6149, qv_perm=500526),
    "agg4096": dict(stack_log=27, l=1033, flush=232, squeeze=795, grind=5, k=608, m_max=30, multi=27, L=29, trees=5,
                    merkle_h=5473, merkle_f=6406, qv=6507, qv_perm=500887),
}

# The WHIR query table, verbatim from crates/verifier/src/whir.rs:36-41 at bc52cb9742 (rate 1..4, stack_log 16..30).
_WHIR_TABLE = """
[&[223,56,30], &[223,56,31], &[223,56,32], &[223,56,32], &[223,56,32,22], &[223,56,32,22], &[224,56,32,23], &[224,56,32,23], &[224,56,32,23,17], &[224,56,32,23,17], &[224,56,32,23,18], &[225,56,32,23,18], &[225,56,32,23,18,14], &[225,56,32,23,18,14], &[226,56,32,23,18,14]],
[&[112,45,27], &[112,45,28], &[112,45,28], &[112,45,28], &[112,45,28,20], &[112,45,28,20], &[112,45,28,21], &[112,45,28,21], &[112,45,28,21,16], &[112,45,28,21,16], &[112,45,28,21,16], &[112,45,28,21,16], &[112,45,28,21,16,13], &[113,45,28,21,16,14], &[113,45,28,21,17,14]],
[&[75,37,24], &[75,37,25], &[75,38,25], &[75,38,25], &[75,38,25,18], &[75,38,25,19], &[75,38,25,19], &[75,38,25,19], &[75,38,25,19,15], &[75,38,25,19,15], &[75,38,25,19,15], &[75,38,25,19,15], &[75,38,25,19,15,13], &[75,38,25,19,15,13], &[75,38,25,19,16,13]],
[&[56,32,22], &[56,32,22], &[56,32,23], &[56,32,23], &[56,32,23,17], &[56,32,23,17], &[56,32,23,18], &[56,32,23,18], &[56,32,23,18,14], &[56,32,23,18,14], &[56,32,23,18,14], &[56,32,23,18,15], &[56,32,23,18,15,12], &[57,32,23,18,15,12], &[57,33,23,18,15,12]],
"""
WHIR_QUERIES = [[[int(x) for x in c.split(",")] for c in re.findall(r"&\[([0-9,]+)\]", line)]
                for line in _WHIR_TABLE.strip().split("\n")]
assert len(WHIR_QUERIES) == 4 and all(len(r) == 15 for r in WHIR_QUERIES)


def ladder(log_n, rate):
    """(log_inv_rate, mu, fold) per level, whir.rs:61-74 (derive_config): level 0 folds 6, later levels 4, a level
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


def query_group_calls(log_n, rate):
    """Permutation calls of each level's query message: ceil(q / floor(192/depth)) samples (whir.rs:93-108; the grind's
    permutation draws the first), plus lambda below the final level (whir.rs:296)."""
    qs = WHIR_QUERIES[rate - 1][log_n - 16]
    lv = ladder(log_n, rate)
    out = []
    for i, ((r, mu, _), q) in enumerate(zip(lv, qs)):
        depth = mu + r
        out.append(ceil(q / (192 // depth)) + (1 if i < len(lv) - 1 else 0))
    return out


def tree_shapes(log_n, rate):
    """(depth, leaf_words, opened leaves) per WHIR tree: depth = mu + rate exponent (whir.rs:247)."""
    qs = WHIR_QUERIES[rate - 1][log_n - 16]
    return [(mu + r, LEAF_WORDS[0 if i == 0 else 1], q) for i, ((r, mu, _), q) in enumerate(zip(ladder(log_n, rate), qs))]


def leaf_perms(words):
    return 8 * words // RATE_BYTES + 1       # Keccak-f calls of one leaf hash


def main():
    print("=" * 100)
    print("A5'. Error budget, leanVM main (|E| = 2^192, no grind but 17 bits before each WHIR query message)")
    print("=" * 100)
    eps_front = F(0)
    for name, n, src in FRONT:
        e = F(n) / Q
        eps_front = max(eps_front, e)
        print(f"  front b= 0  N={float(n):>12.6g}  log2(eps)={lg(e):10.6f}  {name}   [{src}]")
    print(f"\n  largest front error (one candidate): 2^{lg(eps_front):.3f}   (Lean, L <= 2^12 candidates: <= 2^-128 by"
          f" div_card_le_εmsg, N <= 2^64)")
    print(f"  PCS groups: <= 2^{PCS_TARGET_LOG2} after grind (Lean shapeOK_all); query messages are the ones that use"
          f" the {QUERY_GRINDING_BITS}-bit grind")
    eps_star = F(1, 2 ** (-PCS_TARGET_LOG2))
    print(f"  eps* := 2^{PCS_TARGET_LOG2} (upper bound; the Lean table is not recomputed here)")

    print()
    print("=" * 100)
    print("B'. Counters [M] (release build, --log-inv-rate 1)")
    print("=" * 100)
    for run, c in RUNS.items():
        assert c["l"] == 1 + c["flush"] + c["squeeze"] + c["grind"], run
        assert c["qv"] == 2 + (c["l"] - 1) + c["merkle_h"], run
        assert c["L"] == c["m_max"] - 1, run
        print(f"  {run:8s} stack_log={c['stack_log']}  l={c['l']}  k={c['k']}  m_max={c['m_max']}  L={c['L']}"
              f"  groups m>1={c['multi']}  trees={c['trees']}  Merkle Keccak-256={c['merkle_h']}"
              f"  q_V={c['qv']} (Lean bound {LEAN_QV_BOUND})  q_V(perm)={c['qv_perm']}")
    print()
    print("  Static, from the code's tables (all 60 admitted shapes):")
    worst = max((max(query_group_calls(n, r) + [n, 17]), r, n) for r in range(1, 5) for n in range(16, 31))
    print(f"    m_max = {worst[0]} at rate {worst[1]}, stack_log {worst[2]};  L = m_max - 1 = {worst[0] - 1}"
          f"  (a group's first call has a nonempty rate, the rest are zero-rate)")
    trees_max = max(len(ladder(n, r)) for r in range(1, 5) for n in range(16, 31))
    print(f"    Merkle trees per proof: at most {trees_max} (1 + ceil((stack_log - 11)/4)), so k_c = {trees_max} roots, {trees_max + 1} counting the IV")
    n, r = 30, 1
    ts = tree_shapes(n, r)
    leaves = sum(q for _, _, q in ts)
    lperm = sum(q * leaf_perms(w) for _, w, q in ts)
    nodes_ub = sum(q * d for d, _, q in ts)
    print(f"    largest shape (stack_log 30, rate 1): trees (depth, leaf words, opened) = {ts}")
    print(f"      leaf hashes {leaves}, leaf Keccak-f {lperm} (512 B: {leaf_perms(64)} calls, 384 B: {leaf_perms(48)} calls),"
          f" node hashes <= {nodes_ub} (no path sharing)")
    print(f"      query-message calls m = {query_group_calls(n, r)}; OOD calls m = " + str([mu for _, mu, _ in ladder(n, r)][:-1]))
    print(f"    Lean's static bound on the verifier's oracle queries: {LEAN_QV_BOUND} (Keccak-256 or Keccak-f call = 1)")
    ks = [(c["stack_log"], c["k"]) for c in RUNS.values()]
    slope = (ks[-1][1] - ks[0][1]) / (ks[-1][0] - ks[0][0])
    print(f"    k grows by about {slope:.0f} per stack_log step (422 at 21, 608 at 27): ~{ks[-1][1] + 3 * slope:.0f} at stack_log 30 [I]")

    print()
    print("=" * 100)
    print("C'. Theorem A_I's leading bit count with eps* = 2^-128")
    print("=" * 100)
    closed = (-lg(eps_star) - log2(320)) / 2
    print(f"  (128 - log2 320)/2 = {closed:.6f}   (ca09ce81: 58.339036)")
    k = RUNS["agg4096"]["k"]
    lo, hi = 1.0, 2.0 ** 70
    for _ in range(300):
        mid = (lo + hi) / 2
        if 320 * (mid + k + 1) * (mid + k) * float(eps_star) <= 1:
            lo = mid
        else:
            hi = mid
    print(f"  with k = {k} (largest measured): 320 (t+k+1)(t+k) eps* <= 1 up to t = 2^{log2(lo):.6f}")


if __name__ == "__main__":
    main()
