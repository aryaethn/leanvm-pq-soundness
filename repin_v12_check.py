#!/usr/bin/env python3
"""Task L19 check: the draft's headline figures at leanVM main bc52cb9742 (the v0.10 dicts), at 982946bf6b
(params_v04.py's dicts) and at e002d60ef9 (params_v05.py's dicts), from the unedited scripts theoremA_bounds_v0.10.py, theoremC_II_bounds.py and
theoremC_I_bounds.py.

For each parameter set it prints, at C = 80 and C = 24, the largest log2 t at which the bound is at most 1 (and, in
brackets, at most 1/2) for
  * Theorem A_I through CDHZ Thm. 11.3 (theorem_A_KS),
  * Theorem A_II, direct (theorem_A_II_direct),
  * Theorem C_I at N = 1 (theorem_C_I),
and, at fan-out 32 and depths 0 to 3, Theorem C_II and Theorem C_I.

The old-dict rows are asserted against the figures of v0.10 and sections 8.2 and 8.3 (59.84, 60.84, 61.71 ...).
k_c is not a dict key: 6 trees at bc52cb9742, 7 at the two later pins (params_v05.py, main()).

Usage:  python3 repin_v12_check.py
"""
import importlib.util
import os
import sys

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
p5 = load("params_v05", "params_v05.py")

LE = -128
SETS = [
    ("bc52cb9742 (v0.10 dicts LEANVM_MAIN, Q2II_MAIN; k_c = 6)", tb.LEANVM_MAIN, tb.Q2II_MAIN, 6),
    ("982946bf6b (params_v04.py LEANVM_PIN_V11, Q2II_PIN_V11; k_c = 7)", p4.LEANVM_PIN_V11, p4.Q2II_PIN_V11, 7),
    ("e002d60ef9 (params_v05.py LEANVM_PIN_V12, Q2II_PIN_V12; k_c = 7)", p5.LEANVM_PIN_V12, p5.Q2II_PIN_V12, 7),
]
EXPECT_OLD = {   # C -> (A_I Thm 11.3, A_II direct, C_I at N = 1), the v0.10 / 8.3 figures
    80.0: (59.84, 60.84, 60.84),
    24.0: (60.71, 61.71, 61.71),
}
OLD_TREE = {80.0: 60.84, 24.0: 61.71}   # C_II and C_I at every depth 0 to 3, fan-out 32


def fmt2(x):
    return "none" if x is None else f"{x:6.2f}"


def both(f):
    return solve(f, 0.0), solve(f, -1.0)


solve = tb.solve
results = {}
for si, (label, ks, q2, k_c) in enumerate(SETS):
    print("=" * 100)
    print(label)
    print("  " + ", ".join(f"{k}={v}" for k, v in ks.items()))
    print("=" * 100)
    for C in (80.0, 24.0):
        tag = "" if C == 80.0 else "  (PROVISIONAL constant 24)"
        fa = lambda x, C=C: c1.theorem_A_I_KS(tb, x, C=C, ks=ks, log_eps=LE, k_c=k_c)
        f2 = lambda x, C=C: tb.theorem_A_II_direct(x, C=C, q2=q2, ks=ks, log_eps=LE, k_c=k_c)[0]
        f1 = lambda x, C=C: c1.theorem_C_I(tb, x, N=1, C=C, ks=ks, log_eps=LE, k_c=k_c)[0]
        ra, r2, r1 = both(fa), both(f2), both(f1)
        print(f"\n  C = {C:.0f}{tag}: log2 t with bound <= 1 (<= 1/2)")
        print(f"    Theorem A_I, Thm. 11.3 (theorem_A_KS) : {fmt2(ra[0])} ({fmt2(ra[1])})")
        print(f"    Theorem A_II, direct                  : {fmt2(r2[0])} ({fmt2(r2[1])})")
        print(f"    Theorem C_I at N = 1 (= A_I direct)   : {fmt2(r1[0])} ({fmt2(r1[1])})")
        results[(si, C)] = (ra, r2, r1)
        if si == 0:
            want = EXPECT_OLD[C]
            got = (round(ra[0], 2), round(r2[0], 2), round(r1[0], 2))
            assert got == want, (C, got, want)
        print(f"    tree, fan-out 32:   d      N_d    C_II               C_I")
        for d in range(4):
            N = c1.n_nodes(32, d)
            g2 = lambda x, N=N, C=C: c2.theorem_C_II(tb, x, N=N, C=C, q2=q2, ks=ks, log_eps=LE, k_c=k_c)[0]
            g1 = lambda x, N=N, C=C: c1.theorem_C_I(tb, x, N=N, C=C, ks=ks, log_eps=LE, k_c=k_c)[0]
            a2, a1 = both(g2), both(g1)
            print(f"                      {d}  {N:7d}    {fmt2(a2[0])} ({fmt2(a2[1])})   {fmt2(a1[0])} ({fmt2(a1[1])})")
            if si == 0:
                assert round(a2[0], 2) == OLD_TREE[C] and round(a1[0], 2) == OLD_TREE[C], (C, d, a2, a1)

print()
print("old-dict rows reproduce the v0.10 and 8.2/8.3 figures: asserted above (59.84 / 60.84 / 61.71, 60.71, trees 60.84 and 61.71)")
print()
names = ("A_I Thm 11.3", "A_II direct", "C_I, N = 1")
for (a_, b_, lab) in ((0, 1, "bc52cb9742 to 982946bf6b"), (1, 2, "982946bf6b to e002d60ef9"), (0, 2, "bc52cb9742 to e002d60ef9")):
    print(f"change from {lab}, bits at the bound <= 1:")
    for C in (80.0, 24.0):
        old, new = results[(a_, C)], results[(b_, C)]
        print(f"  C = {C:.0f}: " + ", ".join(f"{n} {new[i][0] - old[i][0]:+.4f}" for i, n in enumerate(names)))
        if (a_, b_) == (1, 2):
            assert all(abs(new[i][0] - old[i][0]) < 5e-5 for i in range(3)), (C, old, new)
print()
print("the 982946bf6b to e002d60ef9 change is below 5e-5 bits in every row: asserted above")
