#!/usr/bin/env python3
"""Numbers for draft v0.11 (leanvm_pq_soundness_theoremA_v0.11.md), at leanVM main 982946bf6b (task L17).

This script holds no formulas of its own. It imports, without editing them:
  * theoremA_bounds_v0.10.py   Theorem A_I through CDHZ Thm. 11.3 (theorem_A_KS), Theorem Q2-II (q2_model2),
                               Theorem A_II (theorem_A_II_direct), the Grover ceiling (grover_half);
  * theoremC_II_bounds.py      Theorem C_II (draft section 8.2);
  * theoremC_I_bounds.py       Theorem C_I and the direct Theorem A_I (draft section 8.3);
  * params_v04.py              the parameters at 982946bf6b (LEANVM_PIN_V11, Q2II_PIN_V11), from l17-report.md.
theoremA_bounds_v0.10.py stays the reference for v0.10 and the public posts.

Every table is printed for both pins: bc52cb9742 (v0.10's LEANVM_MAIN and Q2II_MAIN, k_c = 6 trees) and
982946bf6b (k_c = 7 trees). The bc52cb9742 rows are asserted against v0.10 and sections 8.2 and 8.3.
k_c counts Merkle trees; each formula adds the IV itself.

Usage:  python3 theoremA_bounds_v0.11.py      (all five files in the same directory)
"""
import importlib.util
import os
import sys
from math import log2

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, filename))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


tb = load("theoremA_bounds_v0_10", "theoremA_bounds_v0.10.py")
c2 = load("theoremC_II_bounds", "theoremC_II_bounds.py")
c1 = load("theoremC_I_bounds", "theoremC_I_bounds.py")
p4 = load("params_v04", "params_v04.py")

solve, fmt, LE = tb.solve, tb.fmt, -128
PINS = [
    ("bc52cb9742", tb.LEANVM_MAIN, tb.Q2II_MAIN, 6),
    ("982946bf6b", p4.LEANVM_PIN_V11, p4.Q2II_PIN_V11, 7),
]
CS = ((80.0, ""), (24.0, "  (PROVISIONAL constant 24)"))


def both(f):
    return solve(f, 0.0), solve(f, -1.0)


def show(r):
    return f"{fmt(r[0])} ({fmt(r[1])})"


def a_ks(ks, k_c, C):
    return lambda x: c1.theorem_A_I_KS(tb, x, C=C, ks=ks, log_eps=LE, k_c=k_c)


def a_i_direct(ks, k_c, C, N=1):
    return lambda x: c1.theorem_C_I(tb, x, N=N, C=C, ks=ks, log_eps=LE, k_c=k_c)[0]


def a_ii(ks, q2, k_c, C, mode="delta"):
    return lambda x: tb.theorem_A_II_direct(x, C=C, q2=q2, ks=ks, log_eps=LE, k_c=k_c, mode=mode)[0]


def c_ii(ks, q2, k_c, C, N):
    return lambda x: c2.theorem_C_II(tb, x, N=N, C=C, q2=q2, ks=ks, log_eps=LE, k_c=k_c)[0]


def q2ii(q2, C):
    return lambda x: tb.q2_model2(x, C=C, **q2)[0]


# v0.10 and sections 8.2 / 8.3 figures at bc52cb9742 (bound <= 1), asserted below
EXPECT_OLD = {
    80.0: dict(a_ks=59.84, a_i=60.84, a_ii=60.84, a_ii_two=60.34, q2=60.84, union=(57.32, 54.82, 52.32), tree=60.84),
    24.0: dict(a_ks=60.71, a_i=61.71, a_ii=61.71, q2=61.71, union=(58.19, 55.68, 53.18), tree=61.71),
}


def main():
    print("=" * 96)
    print("Draft v0.11 numbers. Pins: bc52cb9742 (v0.10) and 982946bf6b (v0.11, l17-report.md)")
    print("=" * 96)
    print(f"Grover ceiling (success 1/2 on a 2^-128 event): {fmt(tb.grover_half(-128))}")

    for label, ks, q2, k_c in PINS:
        print("\n" + "-" * 96)
        print(f"{label}: " + ", ".join(f"{k}={v}" for k, v in ks.items()) + f", k_c = {k_c} trees (+ IV)")
        print(f"   Q2-II: m = {q2['m']}, log2 L = {q2['log_L']}, log2 M = {q2['log_M']}, log2 V_g = {q2['log_v_g']}")
        print("-" * 96)
        for C, tag in CS:
            r_ks, r_i, r_ii = both(a_ks(ks, k_c, C)), both(a_i_direct(ks, k_c, C)), both(a_ii(ks, q2, k_c, C))
            r_q2 = both(q2ii(q2, C))
            print(f"\n C = {C:.0f}{tag}: log2 t at which the bound reaches 1 (1/2 in brackets)")
            print(f"   Theorem A_I, Thm. 11.3 (section 6.6) : {show(r_ks)}")
            print(f"   Theorem A_I, direct (section 8.3)    : {show(r_i)}")
            print(f"   Theorem Q2-II alone (section 7.8)    : {show(r_q2)}")
            print(f"   Theorem A_II, direct (section 7.9)   : {show(r_ii)}")
            got = dict(a_ks=r_ks[0], a_i=r_i[0], a_ii=r_ii[0], q2=r_q2[0])
            if C == 80.0:
                r_two, r_4 = both(a_ii(ks, q2, k_c, C, "two")), both(a_ii(ks, q2, k_c, C, "cdhz"))
                print(f"     A_II with delta = 1 (coefficient 2) : {show(r_two)}")
                print(f"     A_II with Thm. 11.3's coefficient 4 : {show(r_4)}")
                got["a_ii_two"] = r_two[0]
            unions = []
            print("   Theorem C (union over N_d nodes of Theorem A_I, Thm. 11.3), fan-out 32 [16 in brackets]:")
            for d in (1, 2, 3):
                fu = lambda x, d=d: log2(c1.n_nodes(32, d)) + a_ks(ks, k_c, C)(x)
                fu16 = lambda x, d=d: log2(c1.n_nodes(16, d)) + a_ks(ks, k_c, C)(x)
                u = solve(fu, 0.0)
                unions.append(u)
                print(f"     d = {d}: {fmt(u)} [{fmt(solve(fu16, 0.0))}]")
            got["union"] = tuple(unions)
            print("   Theorems C_II and C_I, fan-out 32 (bound <= 1):")
            print("     d        N_d    C_II         C_I")
            trees = []
            for d in range(0, 9):
                N = c1.n_nodes(32, d)
                x2, x1 = solve(c_ii(ks, q2, k_c, C, N), 0.0), solve(a_i_direct(ks, k_c, C, N), 0.0)
                trees += [x2, x1]
                print(f"     {d}  {N:12d}    {fmt(x2)}     {fmt(x1)}")
            got["tree"] = trees
            if label == "bc52cb9742":
                want = EXPECT_OLD[C]
                for key, w in want.items():
                    g = got[key]
                    if key == "union":
                        assert tuple(round(v, 2) for v in g) == w, (C, key, g, w)
                    elif key == "tree":
                        assert all(round(v, 2) == w for v in g[:8]), (C, key, g)   # depths 0 to 3
                    else:
                        assert round(g, 2) == w, (C, key, g, w)

        # term breakdowns at t = 2^58, C = 80
        print(f"\n Terms at t = 2^58, C = 80, {label}:")
        tot, terms = tb.theorem_A_KS(58.0, log_kappa_star=LE, k_c=k_c, C=80.0,
                                     **{k: v for k, v in ks.items() if k != "log_eps_star"})
        print(f"   Theorem A_I, Thm. 11.3: total 2^{tot:8.4f}")
        for n, v in terms.items():
            print(f"     {n:50s} 2^{v:9.2f}")
        for name, fn in (("Theorem A_II, direct", lambda: tb.theorem_A_II_direct(
                             58.0, C=80.0, q2=q2, ks=ks, log_eps=LE, k_c=k_c)),
                         ("Theorem A_I, direct (C_I, N = 1)", lambda: c1.theorem_C_I(
                             tb, 58.0, N=1, C=80.0, ks=ks, log_eps=LE, k_c=k_c)),
                         ("Theorem C_I, d = 3, b = 32", lambda: c1.theorem_C_I(
                             tb, 58.0, N=c1.n_nodes(32, 3), C=80.0, ks=ks, log_eps=LE, k_c=k_c)),
                         ("Theorem C_II, d = 3, b = 32", lambda: c2.theorem_C_II(
                             tb, 58.0, N=c1.n_nodes(32, 3), C=80.0, q2=q2, ks=ks, log_eps=LE, k_c=k_c))):
            tot, terms = fn()
            print(f"   {name}: total 2^{tot:8.4f}")
            for n, v in sorted(terms.items(), key=lambda kv: -kv[1]):
                print(f"     {n:50s} 2^{v:9.2f}")
        tot, terms = tb.q2_model2(58.0, C=80.0, **q2)
        low = tb.lse2([v for n, v in terms.items() if not n.startswith("lead")])
        print(f"   Theorem Q2-II: total 2^{tot:8.4f}; lower-order terms together 2^{low:8.2f}")

    print("\nbc52cb9742 rows reproduce v0.10 and sections 8.2 / 8.3: asserted.")


if __name__ == "__main__":
    main()
