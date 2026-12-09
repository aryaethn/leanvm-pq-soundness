#!/usr/bin/env python3
"""
leanVM Fiat-Shamir parameters at commit ca09ce81 (2026-12-07), for the post-quantum soundness
draft v0.2 (Section 11, part C). Python 3, no dependencies. Exact rationals throughout.

Sources: report.md (A5 for the error budget, B for the counters). Every row cites file:line at
ca09ce81. "N" is the error numerator: the message's round-by-round error is N / |E|, |E| = 2^128,
and after a grind of b bits it is N * 2^-b / 2^128.

Usage:  python3 params_v02.py
"""
from fractions import Fraction as F
from math import ceil, log2

Q = 2 ** 128                 # |E|, E = GF(2^64)[y]/(y^2 + x y + 1)    [verifier/src/field.rs]
SECURITY_BITS = 125          # [verifier/src/transcript.rs:92]


def grinding_bits(n):
    """crates/verifier/src/transcript.rs:96-103, exactly."""
    log = 0 if n <= 1 else (n - 1).bit_length()
    return max(0, log - (128 - SECURITY_BITS))


# --------------------------------------------------------------------------------------------
# A5: the error budget. One row per verifier-message type ("group" = Lean group, a maximal run
# of challenge permutations after a read or a grind: formal/lean_vm/LeanVM/Protocol/Compile/
# Prog.lean:237). Analysis column:
#   front = RBR soundness of a reduction, run at L0 = 1 candidate inside the knowledge proof
#           (formal/.../EndToEnd/Sound/Theorem.lean:108-124);
#   pcs   = WHIR list-decoding RBR in the Johnson regime (doc b-polynomial-commitment-scheme.tex
#           Thm thm:rbr; crates/verifier/tests/whir_table/search.rs:7-29), the knowledge
#           extractor being list decoding of the first commitment (list <= 166).
# Shape-dependent rows are given at the two measured shapes (rate 1, stack_log 24 and 25)
# from the scratch report `scratch_error_budget` (report.md, A5); the fold rows' fractional
# part (eps_aff's D^2 + I term) is rounded there to 4 significant digits, far below the target.
# --------------------------------------------------------------------------------------------

MU_BUS = {"agg16": 20, "agg1300": 24, "leaf900": 23, "recursion": 23}   # measured push depth

# (name, N (int or Fraction), grind bits b, analysis, source)
FRONT = [
    ("bus fingerprint (16 weights, beta), N = 2^mu", None, None, "front",
     "verifier/src/bus.rs:14-18,146-148; doc 05 sec:gp"),
    ("bus GKR combiner (first layer)", 2, 0, "front", "bus.rs:42-44"),
    ("bus GKR sumcheck round, eq mode, 2^step+1 coefficients", 5, 0, "front", "bus.rs:48; transcript.rs:284"),
    ("bus GKR y (step 2) + next combiner, merged", 4, 0, "front",
     "bus.rs:61-62 then 43-44; Lean Front/BusGkr.lean:23-37"),
    ("bus GKR y (step 1) + next combiner, merged", 3, 0, "front", "bus.rs:61-62 then 43-44"),
    ("bus GKR last y (2 step on the last layer)", 4, 0, "front", "bus.rs:61"),
    ("bus bytecode sumcheck round (x4)", 2, 0, "front", "bus.rs:178"),
    ("table xi (N = n_powers - 1, measured 4)", 4, 0, "front", "lib.rs:296-299"),
    ("table sumcheck round (3, or 4 on a KECCAK coordinate)", 4, 0, "front", "bus.rs:264-279"),
    ("public r_m (1) + Keccak r_seg, r_lane (6), merged", 7, 0, "front",
     "lib.rs:324 then keccak.rs:257-261; Lean EndToEnd/Sound/Theorem.lean:120"),
    ("keccak layer s (PRODUCT_BITS - 1 = 46)", 46, grinding_bits(46), "front", "keccak.rs:160-161"),
    ("keccak pack/segment sumcheck round (eq mode)", 3, 0, "front", "keccak.rs:168"),
    ("keccak bit-position sumcheck round (x11)", 3, 0, "front", "keccak.rs:171"),
    ("keccak beta", 2, 0, "front", "keccak.rs:191-192"),
    ("keccak opening sumcheck round", 2, 0, "front", "keccak.rs:215,291"),
]

# WHIR rows at (rate 1, stack_log 25): N, b. From scratch_error_budget (report.md A5).
PCS_25 = [
    ("L0 batch lambda_0 + ring map, (J0+1) ell0 = 513 * 127", 513 * 127, 13),
    ("L0 OOD, C(127,2) * 25", 127 * 126 // 2 * 25, 15),
    ("L0 fold round 1, ell_B + 2 ell + frac = 131 + 254 + 5.330", F(131 + 254) + F("5.330"), 7),
    ("L0 queries q=218 (+ lambda_1), 2^19.51 + 219 * 166", F(785489.6), 17),
    ("L1 OOD, C(166,2) * 19", 166 * 165 // 2 * 19, 15),
    ("L2 OOD, C(187,2) * 15", 187 * 186 // 2 * 15, 15),
    ("L3 fold round 1, 239 + 432 + 8.403", F(239 + 432) + F("8.403"), 7),
    ("L3 OOD, C(216,2) * 11", 216 * 215 // 2 * 11, 15),
    ("tail sumcheck round", 2, 0),
]
# The worst WHIR message over all 60 admitted shapes (rate 1..4, stack_log 16..30):
# rate 1, log_n 24 (also 28), L2 OOD, C(194,2) * 14, b = 15.
PCS_GLOBAL_MAX = ("WHIR worst over all shapes: OOD C(194,2)*14 (rate 1, log_n 24)", 194 * 193 // 2 * 14, 15)

# --------------------------------------------------------------------------------------------
# B: counters (scratch branch scratch/fs-counters, release build, --log-inv-rate 1,
# experimental prover, one checked verification each). report.md, B.
# --------------------------------------------------------------------------------------------
RUNS = {
    #               stack_log, l (Keccak-f in transcript: seed + duplex), duplex split
    #               (flush, squeeze, grind), k (Lean groups), protocol messages,
    #               merged groups, m_max, groups with m>1, Merkle Keccak-256 calls,
    #               Merkle Keccak-f calls, q_V (Lean units), grinds {bits: count}
    "agg16":     dict(stack_log=21, l=822, flush=235, squeeze=546, grind=40, k=420, msgs=430, merged=10,
                      m_max=29, multi=39, merkle_h=3180, merkle_f=3946, qv=4003,
                      grinds={3: 12, 7: 18, 13: 1, 15: 4, 17: 5}),
    "agg1300":   dict(stack_log=25, l=1004, flush=244, squeeze=713, grind=46, k=546, msgs=558, merged=12,
                      m_max=38, multi=47, merkle_h=4668, merkle_f=5450, qv=5673,
                      grinds={3: 12, 7: 22, 13: 1, 15: 5, 17: 5, 21: 1}),
    "leaf900":   dict(stack_log=25, l=990, flush=243, squeeze=700, grind=46, k=534, msgs=546, merged=12,
                      m_max=38, multi=47, merkle_h=4717, merkle_f=5500, qv=5708,
                      grinds={3: 12, 7: 22, 13: 1, 15: 5, 17: 5, 20: 1}),
    "recursion": dict(stack_log=24, l=945, flush=242, squeeze=656, grind=46, k=498, msgs=510, merged=12,
                      m_max=38, multi=47, merkle_h=4388, merkle_f=5172, qv=5334,
                      grinds={3: 12, 7: 22, 13: 1, 15: 5, 17: 5, 20: 1}),
}
IV_KECCAK_F = 493448          # Keccak-256 of "leanvm-v1" || 2^23 bytecode words: 67108873 bytes
LEAN_QV_BOUND = 13708         # formal/lean_vm/LeanVM/Protocol/Verifier/Cost.lean:1011

# The WHIR query table, verbatim from crates/verifier/src/whir.rs:43-48, to bound m_max over every
# admitted shape (the longest group is level 0's queries plus lambda_1, or the L0 OOD point).
WHIR_QUERIES = [
    [[230,60,42],[225,58,38],[222,57,35],[220,56,34],[219,55,33,27],[218,55,32,25],[218,55,32,24],[218,55,32,23],[218,55,32,23,20],[218,55,32,23,19],[218,55,32,23,18],[218,55,32,23,18],[218,55,32,23,18,16],[218,55,32,23,18,15],[218,55,32,23,18,15]],
    [[112,47,35],[111,46,32],[110,45,31],[110,45,29],[109,44,29,24],[109,44,28,23],[109,44,28,22],[109,44,28,21],[109,44,28,21,18],[109,44,28,21,17],[109,44,28,21,17],[109,44,28,21,17],[109,44,28,21,17,15],[109,44,28,21,17,15],[109,44,28,21,17,15]],
    [[74,39,30],[74,38,28],[73,37,27],[73,37,26],[73,37,25,22],[73,37,25,20],[73,37,25,20],[73,37,25,19],[73,37,25,19,17],[73,37,25,19,16],[73,37,25,19,16],[73,37,25,19,16],[73,37,25,19,16,15],[73,37,25,19,16,14],[73,37,25,19,16,15]],
    [[56,33,27],[55,32,25],[55,32,24],[55,32,23],[55,32,23,20],[55,32,23,19],[55,32,23,18],[55,32,23,18],[55,32,23,18,16],[55,32,23,18,15],[55,32,23,18,15],[55,32,23,18,15],[55,32,23,18,15,14],[55,32,23,18,16,14],[55,32,23,18,16,14]],
]


def ladder(log_n, rate):
    """(log_inv_rate, mu, fold) per level, whir.rs:66-88 (derive_config)."""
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
    """Permutation calls of each level's query group: ceil(q / floor(128/depth)) samples
    (whir.rs:95-107), plus lambda below the final level (whir.rs:320)."""
    qs = WHIR_QUERIES[rate - 1][log_n - 16]
    lv = ladder(log_n, rate)
    out = []
    for i, ((r, mu, _), q) in enumerate(zip(lv, qs)):
        depth = mu + r
        out.append(ceil(q / (128 // depth)) + (1 if i < len(lv) - 1 else 0))
    return out


def lg(x):
    x = F(x)
    return log2(x.numerator) - log2(x.denominator)


def main():
    print("=" * 96)
    print("A5. Error budget (eps_i = N/2^128, after grind: N 2^-b / 2^128)")
    print("=" * 96)
    rows = []
    for name, n, b, kind, src in FRONT:
        if n is None:
            for run, mu in MU_BUS.items():
                rows.append((f"{name} [{run}: mu={mu}]", 2 ** mu, grinding_bits(2 ** mu), kind, src))
        else:
            assert b == grinding_bits(n) or "merged" in name, name
            rows.append((name, n, b, kind, src))
    for name, n, b in PCS_25 + [PCS_GLOBAL_MAX]:
        rows.append((name, n, b, "pcs", "whir.rs / tests/whir_table/search.rs"))
    eps_star = F(0)
    for name, n, b, kind, src in rows:
        e = F(n) / Q / 2 ** b
        eps_star = max(eps_star, e)
        print(f"  {kind:5s} b={b:2d}  N={float(F(n)):>12.6g}  log2(eps 2^-b)={lg(e):10.6f}  {name}")
    print()
    print(f"  eps* = max_i eps_i 2^-b_i = {eps_star}  (= 2^{lg(eps_star):.6f})")
    print(f"  eps* == 2^-125 exactly: {eps_star == F(1, 2 ** 125)}   attained by the bus fingerprint for every mu >= 3")
    worst_pcs = F(PCS_GLOBAL_MAX[1]) / Q / 2 ** PCS_GLOBAL_MAX[2]
    print(f"  worst WHIR message over all 60 shapes: 2^{lg(worst_pcs):.6f} (strictly below 2^-125)")

    print()
    print("=" * 96)
    print("B. Counters (release build, --log-inv-rate 1)")
    print("=" * 96)
    for run, c in RUNS.items():
        assert c["l"] == 1 + c["flush"] + c["squeeze"] + c["grind"], run
        assert c["msgs"] == c["k"] + c["merged"], run
        assert c["qv"] == 2 + (c["l"] - 1) + c["merkle_h"], run
        print(f"  {run:10s} stack_log={c['stack_log']}  l={c['l']}  k={c['k']}  messages={c['msgs']}"
              f"  m_max={c['m_max']}  groups with m>1={c['multi']}  Merkle Keccak-256={c['merkle_h']}"
              f"  q_V={c['qv']} (Lean bound {LEAN_QV_BOUND})  q_V(perm)={IV_KECCAK_F + c['l'] + c['merkle_f']}")
        print(f"  {'':10s} grinds by bits {c['grinds']}")
    print()
    worst = max(((max(query_group_calls(n, r) + [n]), r, n) for r in range(1, 5) for n in range(16, 31)))
    print(f"  m_max over every admitted shape (static, from WHIR_QUERIES): {worst[0]} at rate {worst[1]}, stack_log {worst[2]}")
    print(f"  m_max per rate at stack_log 30: "
          + ", ".join(f"rate {r}: {max(query_group_calls(30, r) + [30])}" for r in range(1, 5)))

    print()
    print("=" * 96)
    print("C. Theorem A_I's bit count with the exact eps*")
    print("=" * 96)
    closed = (-lg(eps_star) - log2(320)) / 2
    print(f"  (125 - log2 320)/2 recomputed = (-log2 eps* - log2 320)/2 = {closed:.6f}")
    # The FS-lifting term alone, 320 (t+k+1)(t+k) eps* <= 1, at the measured k (agg1300, the largest).
    k = RUNS["agg1300"]["k"]
    lo, hi = 1.0, 2.0 ** 70
    for _ in range(300):
        mid = (lo + hi) / 2
        if 320 * (mid + k + 1) * (mid + k) * float(eps_star) <= 1:
            lo = mid
        else:
            hi = mid
    print(f"  with k = {k} (agg1300): 320 (t+k+1)(t+k) eps* <= 1 up to t = 2^{log2(lo):.6f}")
    print(f"  groups with m > 1: " + ", ".join(f"{r} {c['multi']}" for r, c in RUNS.items()))


if __name__ == "__main__":
    main()
