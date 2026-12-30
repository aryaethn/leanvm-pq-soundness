"""Theorem C_I (draft section 8.3, new): recursion in Model I with ONE global
Fiat-Shamir term. Model I = CDHZ's own setting: the transcript is a random oracle T on
encoded histories (one call per group, Lemma C1), and one shared compressed oracle H
serves every Merkle tree and the IV. Section 7.9's direct argument, transposed to T,
and run once for the whole aggregation tree as in section 8.2.

Usage:  python3 theoremC_I_bounds.py [path/to/theoremA_bounds_v0.10.py]
(default: theoremA_bounds_v0.10.py next to this file).

Bound (N = number of nodes the analysis extracts; V_T = the verifier's T-calls per node,
which is k after Lemma C1):

  kappa_tree(t) <= (1+delta) [ C (q+1) ((t + N V_T) kappa* + t I_H)
                               + (q+1) N V_T / 2^r_min
                               + N (2 kappa_offline + kappa_extract) ]
                   + (1 + 1/delta) N^2 q_V^2 kappa_com,
  q = t + N V_T,     I_H = V_T (k_c + 3) q / 2^sigma.

The proof is a union over the V_T round oracles T_1..T_{V_T} (Model I's T split by the
round its input encodes, O2), each with the other rounds' oracles held fixed as in CDHZ's
Lemma 6.7. That union leaves the leading term as it is (the masses satisfy
sum_i (t_i + N) <= t + N V_T). The Merkle-flip term is paid once per round in full: in
round i's game D_i can reach size q, so I_H^(i) <= ((k_c+1) q + 2q)/2^sigma
(independent-review-8.3.md, M1), and the sum over rounds is V_T (k_c + 3) q / 2^sigma.

With N = 1 this is a direct proof of Theorem A_I: Theorem 11.3's coefficient 4 becomes
(1+delta), as in Theorem A_II. Section 6 of the output is a PROVISIONAL Everbit
instance, at the parameters of its preprint v0.1.1, to be replaced by Rei's details.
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


def theorem_C_I(tb, log_t, *, N, C, ks, log_eps, k_c=6, v_t=None, log_delta=-40.0, **vc):
    """log2 of Theorem C_I's bound and of each of its terms.

    ks: base-script parameter dict (sigma, k, q_v, q_pi, log_lmax, r_min).
    v_t: the verifier's transcript-oracle calls per node (default k, by Lemma C1).
    vc: optional n_y, n_y_out, q_y for the Merkle offline/extract terms.
    """
    t = 2.0 ** log_t
    k = ks["k"]
    rounds = k if v_t is None else v_t     # V_T: round oracles T_i, one call per node each
    nv = N * rounds                        # every node's replay: N V_T calls to T
    q = t + nv                             # steps that can touch T or H (Cor. 5.8)
    sigma = ks["sigma"]
    d = 2.0 ** log_delta
    l_fs = log2(1.0 + d)
    l_vc = l_fs - 2.0                      # (1+d)(2 k_off + k_ext) against Thm 11.3's 8 k_off, 4 k_ext
    ks_params = {key: v for key, v in ks.items() if key != "log_eps_star"}
    _, base = tb.theorem_A_KS(log_t, log_kappa_star=log_eps, k_c=k_c, C=C, **ks_params, **vc)
    pre = l_fs + log2(C) + log2(q + 1)
    log_I_H = log2(rounds * (k_c + 3) * q) - sigma   # V_T rounds, |D_i| <= q in each (review M1)
    terms = {}
    terms["FS lead   (1+d) C(q+1)(t+N V_T) kappa*"] = pre + log2(q) + log_eps
    terms["H flips   (1+d) C(q+1) t I_H, all rounds"] = pre + log_t + log_I_H
    terms["guess     (1+d) (q+1) N V_T/2^r_min"] = l_fs + log2(q + 1) + log2(nv) - ks["r_min"]
    for n, v in base.items():
        if n.startswith(("VC extract", "VC offline")):
            terms["N x " + n] = v + l_vc + log2(N)
    # One swap of all N extractions past the root verifier's q_V Keccak-256 queries.
    t_com = t + 1 + k + N * ks["q_v"]
    terms["commute   (1+1/d) N^2 qV^2 kappa_com"] = (
        log2(1.0 + 1.0 / d) + 2 * log2(N * ks["q_v"]) + tb.log_kappa_com(t_com, sigma, k_c))
    return tb.lse2(terms.values()), terms


def theorem_A_I_KS(tb, log_t, *, C, ks, log_eps, k_c=6, **vc):
    """Theorem A_I as in the draft: CDHZ Thm. 11.3 as a black box (coefficient 4)."""
    ksm = {key: v for key, v in ks.items() if key != "log_eps_star"}
    return tb.theorem_A_KS(log_t, log_kappa_star=log_eps, k_c=k_c, C=C, **ksm, **vc)[0]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "theoremA_bounds_v0.10.py")
    tb = load_base(path)
    ks, q2, le = tb.LEANVM_MAIN, tb.Q2II_MAIN, -128
    fmt, solve = tb.fmt, tb.solve

    print("=" * 78)
    print("Theorem C_I: recursion in Model I with one global Fiat-Shamir term")
    print("parameters: leanVM bc52cb9742 (LEANVM_MAIN), kappa* = 2^-128, k_c = 6 + IV, V_T = k")
    print("=" * 78)

    # 1. N = 1: the direct Theorem A_I, against Thm. 11.3's A_I and against Theorem A_II.
    print("\n1. One proof (N = 1): log2 t at which the bound reaches 1 (1/2 in brackets)")
    for C in (80.0, 24.0):
        tag = "" if C == 80.0 else "  (PROVISIONAL constant 24)"
        fd = lambda x, C=C: theorem_C_I(tb, x, N=1, C=C, ks=ks, log_eps=le)[0]
        fa = lambda x, C=C: theorem_A_I_KS(tb, x, C=C, ks=ks, log_eps=le)
        f2 = lambda x, C=C: tb.theorem_A_II_direct(x, C=C, q2=q2, ks=ks, log_eps=le)[0]
        print(f"   C = {C:.0f}{tag}")
        print(f"     A_I, direct (this section):   {fmt(solve(fd, 0.0))} ({fmt(solve(fd, -1.0))})")
        print(f"     A_I, Thm. 11.3 (section 6.6): {fmt(solve(fa, 0.0))} ({fmt(solve(fa, -1.0))})")
        print(f"     A_II, direct (section 7.9):   {fmt(solve(f2, 0.0))} ({fmt(solve(f2, -1.0))})")
        # The two direct bounds are different formulas that agree numerically, because both are
        # dominated by the same (1+d) C (q+1)(t+V) kappa* term (review m4). Catch any later drift.
        pts = [40.0, 50.0, 58.0, 60.0, solve(fd, 0.0)]
        dmax = max(abs(fd(x) - f2(x)) for x in pts)
        assert dmax < 1e-6, (C, dmax)
        print(f"     max |A_I direct - A_II direct| at t = 2^40, 2^50, 2^58, 2^60 and the crossing:"
              f" {dmax:.1e} bits (asserted < 1e-6)")

    # 2. Tables by depth.
    for C in (80.0, 24.0):
        tag = "" if C == 80.0 else "  (PROVISIONAL constant 24)"
        print(f"\n2. C = {C:.0f}{tag}: log2 t at which the bound reaches 1 (1/2 in brackets)")
        for b in (16, 32):
            print(f"\n   fan-out b = {b}")
            print("     d      N_d   C_I (new)           union x A_I direct   union x A_I Thm 11.3 (Theorem C)")
            for d in range(0, 7):
                N = n_nodes(b, d)
                fc = lambda x, N=N, C=C: theorem_C_I(tb, x, N=N, C=C, ks=ks, log_eps=le)[0]
                fu = lambda x, N=N, C=C: log2(N) + theorem_C_I(tb, x, N=1, C=C, ks=ks, log_eps=le)[0]
                fi = lambda x, N=N, C=C: log2(N) + theorem_A_I_KS(tb, x, C=C, ks=ks, log_eps=le)
                print(f"     {d}  {N:9d}   {fmt(solve(fc, 0.0))} ({fmt(solve(fc, -1.0))})"
                      f"   {fmt(solve(fu, 0.0))}          {fmt(solve(fi, 0.0))}")

    # 3. Where the node count starts to matter.
    print("\n3. C = 80, fan-out 32: loss against the one-proof figure, by depth")
    a0 = solve(lambda x: theorem_C_I(tb, x, N=1, C=80.0, ks=ks, log_eps=le)[0], 0.0)
    for d in range(0, 10):
        N = n_nodes(32, d)
        x = solve(lambda x, N=N: theorem_C_I(tb, x, N=N, C=80.0, ks=ks, log_eps=le)[0], 0.0)
        print(f"     d = {d}: N_d = 2^{log2(N):5.2f}, N V_T = 2^{log2(N * ks['k']):5.2f},"
              f" bound <= 1 at {fmt(x)}, loss {a0 - x:6.3f} bits")

    # 4. Term breakdowns.
    for N, label in ((1, "N = 1"), (n_nodes(32, 3), "d = 3, b = 32")):
        tot, terms = theorem_C_I(tb, 58.0, N=N, C=80.0, ks=ks, log_eps=le)
        print(f"\n4. Terms at t = 2^58, {label} (N = {N}), C = 80: total = 2^{tot:8.4f}")
        for n, v in sorted(terms.items(), key=lambda kv: -kv[1]):
            print(f"     {n:48s} 2^{v:10.2f}")

    # 5. Sensitivity: V_T larger than k (several transcript calls per group), and k_c.
    print("\n5. Sensitivity at d = 3, b = 32, C = 80 (bound <= 1)")
    N = n_nodes(32, 3)
    for v_t, k_c in ((None, 6), (16 * ks["k"], 6), (None, 546), (2 ** 16, 546)):
        f = lambda x, v_t=v_t, k_c=k_c: theorem_C_I(tb, x, N=N, C=80.0, ks=ks, log_eps=le,
                                                     k_c=k_c, v_t=v_t)[0]
        vt = ks["k"] if v_t is None else v_t
        print(f"     V_T = {vt:6d}, k_c = {k_c:3d}: {fmt(solve(f, 0.0))}")

    # 6. PROVISIONAL Everbit instance (preprint v0.1.1, section 4.5; to be replaced by Rei's
    #    details). Everbit's convention: largest t with bound <= 1/2.
    ev = dict(sigma=512, k=700, q_v=2 ** 17, q_pi=1024, log_lmax=34, r_min=256)
    print("\n6. PROVISIONAL Everbit instance: kappa* = 2^-188, k = 700, q_V = 2^17, r = 256,"
          " V_T = k, k_c <= 256")
    print("   Merkle offline/extract inputs left at the base defaults n_y = 1, n'_y = 0, q_y = 1,"
          " q_D = 1 (leanVM's IV values; they move only terms below 2^-200)")
    print("   log2 t at which the bound reaches 1/2 (the paper's convention)")
    print("     sigma  N    C_I (new)   union x Thm 11.3 (paper's Prop. 7 form)")
    for s in (512, 320):
        evs = dict(ev, sigma=s)
        for N in (1, 32, 128, 512):
            fc = lambda x, N=N, evs=evs: theorem_C_I(tb, x, N=N, C=80.0, ks=evs, log_eps=-188,
                                                     k_c=256)[0]
            fu = lambda x, N=N, evs=evs: log2(N) + theorem_A_I_KS(tb, x, C=80.0, ks=evs,
                                                                  log_eps=-188, k_c=256)
            print(f"     {s:4d} {N:4d}   {fmt(solve(fc, -1.0))}     {fmt(solve(fu, -1.0))}")
    print("   Merkle-flip term at t = 2^90:")
    for s in (512, 320):
        for N in (1, 512):
            _, terms = theorem_C_I(tb, 90.0, N=N, C=80.0, ks=dict(ev, sigma=s), log_eps=-188, k_c=256)
            lead = [v for n, v in terms.items() if n.startswith("FS lead")][0]
            flip = [v for n, v in terms.items() if n.startswith("H flips")][0]
            print(f"     sigma = {s}, N = {N:3d}: Merkle flips 2^{flip:7.2f}, leading term 2^{lead:6.2f}")


if __name__ == "__main__":
    main()
