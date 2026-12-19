"""Theorem C_II (draft section 8.2, new): recursion in Model II with ONE global
Fiat-Shamir term, by running the hybrids of Theorem A_II (section 7.9) once for the
whole aggregation tree.

Usage:  python3 theoremC_II_bounds.py [path/to/theoremA_bounds_v0.10.py]
(default: theoremA_bounds_v0.10.py next to this file).

Bound (N = number of nodes the analysis extracts, N_d = (b^(d+1)-1)/(b-1) for
fan-out b and depth d):

  kappa_tree(t) <= (1+delta) [ C (q+1) ((t + N V_g)(kappa* + eta) + t I_H)
                               + (q+1) N V_g / |S| + p_tree + 2^-lam
                               + N (2 kappa_offline + kappa_extract) ]
                   + (1 + 1/delta) N^2 q_V^2 kappa_com,
  q   = t + N V_g,     I_H = ((k_c+1) q + 2t) / 2^sigma,
  eta = Theorem Q2-II's eta with T_g = q.

With N = 1 this is exactly theorem_A_II_direct (mode "delta"); the script checks it.
Compared with Theorem C's union bound, N moves out of the leading term: it appears
only next to t (as N V_g), in the per-node Merkle hops, and in the commutation term.
"""
import importlib.util
import os
import sys
from math import log2


def load_base(path):
    spec = importlib.util.spec_from_file_location("theoremA_bounds_v0_10", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def n_nodes(b, d):
    """Nodes in a full b-ary tree of depth d (the root has depth 0)."""
    return (b ** (d + 1) - 1) // (b - 1)


def theorem_C_II(tb, log_t, *, N, C, q2, ks, log_eps, k_c=6, log_ell=40, log_delta=-40.0):
    """log2 of Theorem C_II's bound and of each of its terms."""
    t = 2.0 ** log_t
    v_g = 2.0 ** q2["log_v_g"]
    nv = N * v_g                          # every node's replay: N V_g nonzero-rate calls
    q = t + nv                            # steps that can touch g or H (Cor. 5.8)
    sigma = ks["sigma"]
    d = 2.0 ** log_delta
    l_fs = log2(1.0 + d)
    l_vc = l_fs - 2.0                     # (1+d)(2 k_off + k_ext) against Thm 11.3's 8 k_off, 4 k_ext
    # eta, the Zhandry term and the bad-h terms: Theorem Q2-II with V_g -> N V_g, so T_g = q.
    q2p = dict(q2)
    q2p.update(log_eps_star=log_eps, log_ell=log_ell, log_v_g=log2(nv))
    _, q2t = tb.q2_model2(log_t, C=C, **q2p)
    pre_q2 = log2(C) + log2(q + 1) + log2(q)
    eta_terms = [v - pre_q2 for n, v in q2t.items() if n.startswith(("cycle", "link", "conc"))]
    # Per-node Merkle hops: Theorem 11.3's VC extract / offline terms, scaled to (1+d) N (...).
    ks_params = {key: v for key, v in ks.items() if key != "log_eps_star"}
    _, base = tb.theorem_A_KS(log_t, log_kappa_star=log_eps, k_c=k_c, C=C, **ks_params)
    pre = l_fs + log2(C) + log2(q + 1)
    log_I_H = log2((k_c + 1) * q + 2 * t) - sigma
    terms = {}
    terms["FS lead   (1+d) C(q+1)(t+N V_g) kappa*"] = pre + log2(q) + log_eps
    terms["FS eta    (1+d) C(q+1)(t+N V_g) eta"] = pre + log2(q) + tb.lse2(eta_terms)
    terms["H flips   (1+d) C(q+1) t I_H"] = pre + log_t + log_I_H
    terms["zhandry   (1+d) (q+1) N V_g/|S|"] = l_fs + log2(q + 1) + log2(nv) - q2["log_s"]
    terms["bad h     (1+d) (p_tree + 2^-lam)"] = l_fs + tb.lse2(
        [q2t["bad h   p_tree (in-tree tail)"], q2t["bad h   2^-lam (concentration)"]])
    for n, v in base.items():
        if n.startswith(("VC extract", "VC offline")):
            terms["N x " + n] = v + l_vc + log2(N)
    # One swap of all N extractions past the root verifier's q_V Keccak-256 queries:
    # norm e <= N q_V sqrt(kappa_com), cost (1+1/d) e^2. kappa_com at every H query of the game.
    t_com = t + 1 + ks["k"] + N * ks["q_v"]
    terms["commute   (1+1/d) N^2 qV^2 kappa_com"] = (
        log2(1.0 + 1.0 / d) + 2 * log2(N * ks["q_v"]) + tb.log_kappa_com(t_com, sigma, k_c))
    return tb.lse2(terms.values()), terms


def union_A_II(tb, log_t, *, N, C, q2, ks, log_eps):
    """Theorem C's union bound with Theorem A_II per node (Model II): N kappa_A_II(t)."""
    return log2(N) + tb.theorem_A_II_direct(log_t, C=C, q2=q2, ks=ks, log_eps=log_eps)[0]


def union_A_I(tb, log_t, *, N, C, ks, log_eps):
    """Theorem C's union bound as in script section 1f (Model I, Thm 11.3 per node)."""
    ksm = {key: v for key, v in ks.items() if key != "log_eps_star"}
    return log2(N) + tb.theorem_A_KS(log_t, log_kappa_star=log_eps, k_c=6, C=C, **ksm)[0]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "theoremA_bounds_v0.10.py")
    tb = load_base(path)
    ks, q2, le = tb.LEANVM_MAIN, tb.Q2II_MAIN, -128
    le_eps = le
    fmt, solve = tb.fmt, tb.solve

    print("=" * 78)
    print("Theorem C_II: recursion in Model II with one global Fiat-Shamir term")
    print("parameters: leanVM bc52cb9742 (LEANVM_MAIN, Q2II_MAIN), kappa* = 2^-128, k_c = 6 + IV")
    print("=" * 78)

    # 1. Sanity check: N = 1 is Theorem A_II (section 7.9, mode "delta").
    worst = 0.0
    for lt in (50.0, 55.0, 58.0, 60.0, 62.0):
        for C in (80.0, 24.0):
            a = tb.theorem_A_II_direct(lt, C=C, q2=q2, ks=ks, log_eps=le)[0]
            c = theorem_C_II(tb, lt, N=1, C=C, q2=q2, ks=ks, log_eps=le)[0]
            worst = max(worst, abs(a - c))
    print(f"\n1. Check: N = 1 reproduces theorem_A_II_direct; largest |difference| = {worst:.2e} bits")
    assert worst < 1e-9, "Theorem C_II with N = 1 must equal Theorem A_II"

    # 2. Tables: query count up to which each bound stays <= 1 (and <= 1/2).
    for C in (80.0, 24.0):
        tag = "" if C == 80.0 else "  (PROVISIONAL constant 24)"
        print(f"\n2. C = {C:.0f}{tag}: log2 t at which the bound reaches 1 (1/2 in brackets)")
        for b in (16, 32):
            print(f"\n   fan-out b = {b}")
            print("     d      N_d   C_II (new)          union x A_II (Model II)   union x A_I (Model I)")
            for d in range(0, 7):
                N = n_nodes(b, d)
                fc = lambda x, N=N, C=C: theorem_C_II(tb, x, N=N, C=C, q2=q2, ks=ks, log_eps=le)[0]
                fu = lambda x, N=N, C=C: union_A_II(tb, x, N=N, C=C, q2=q2, ks=ks, log_eps=le)
                fi = lambda x, N=N, C=C: union_A_I(tb, x, N=N, C=C, ks=ks, log_eps=le)
                print(f"     {d}  {N:9d}   {fmt(solve(fc, 0.0))} ({fmt(solve(fc, -1.0))})"
                      f"   {fmt(solve(fu, 0.0))} ({fmt(solve(fu, -1.0))})"
                      f"   {fmt(solve(fi, 0.0))}")

    # 3. Where the node count starts to matter: N V_g against t.
    print("\n3. C = 80, fan-out 32: loss against Theorem A_II (60.84) by depth")
    a0 = solve(lambda x: tb.theorem_A_II_direct(x, C=80.0, q2=q2, ks=ks, log_eps=le)[0], 0.0)
    for d in range(0, 10):
        N = n_nodes(32, d)
        fc = lambda x, N=N: theorem_C_II(tb, x, N=N, C=80.0, q2=q2, ks=ks, log_eps=le)[0]
        x = solve(fc, 0.0)
        print(f"     d = {d}: N_d = 2^{log2(N):5.2f}, N V_g = 2^{log2(N) + q2['log_v_g']:5.2f},"
              f" bound <= 1 at {fmt(x)}, loss {a0 - x:6.3f} bits")

    # 4. Term breakdown at t = 2^58 and t = 2^60, d = 3, fan-out 32, C = 80.
    N = n_nodes(32, 3)
    for lt in (58.0, 60.0):
        tot, terms = theorem_C_II(tb, lt, N=N, C=80.0, q2=q2, ks=ks, log_eps=le)
        print(f"\n4. Terms at t = 2^{lt:.0f}, d = 3, b = 32 (N = {N}), C = 80: total = 2^{tot:8.4f}")
        for n, v in sorted(terms.items(), key=lambda kv: -kv[1]):
            print(f"     {n:48s} 2^{v:10.2f}")

    # 5. ell (log2 of the number of (round, context, move) tuples) is counted over all
    #    statements, so it already covers every node; per node it would be ell + log2 N.
    #    Robustness check (review m3): log_ell = log2(ell).
    print(f"\n5. ell robustness at d = 3, b = 32 (N = {N}), C = 80:")
    for label, log_ell in (("ell = 2^40 (as for one proof)", 40.0),
                           ("ell = 2^40 + log2 N (counted per node)", log2(2.0 ** 40 + log2(N))),
                           ("ell = 2^60", 60.0), ("ell = 2^80", 80.0)):
        fe = lambda x, le=log_ell: theorem_C_II(tb, x, N=N, C=80.0, q2=q2, ks=ks, log_eps=le_eps,
                                                log_ell=le)[0]
        print(f"     {label:40s}: bound <= 1 at t <= {fmt(solve(fe, 0.0))}")


if __name__ == "__main__":
    main()
