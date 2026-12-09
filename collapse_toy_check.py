#!/usr/bin/env python3
"""
Exhaustive toy-size checks of the two exact steps of the realization lemma.

Check 1 (chain collapse).  Model of the duplex written in XOR form.
  A block has r1 "rate" bits and r2 "lane-16" bits.  Z is the set of block
  sequences whose lane-16 bits are all zero.  For a function table
      f : Z^{<=L} -> {0,1}^{r1+r2}
  define, for overwrite-form histories n = (n_1..n_i), n_j in {0,1}^{r1},
      beta_f(n)_1     = n_1 || 0
      beta_f(n)_{j+1} = (n_{j+1} XOR f(beta_f(n)_{1..j})[0:r1]) || 0
      G_f(n)          = f(beta_f(n)).
  Claim: f -> G_f is a bijection between function tables.  Hence G_f is a
  uniformly random function when f is.  (This is Lemma 5.5 of ACMT, ePrint
  2025/731, restricted to Z.)  We enumerate every table and test injectivity.

Check 2 (group collapse).  A group that starts at processed history h reads
  G(h), G(h||0), G(h||0||0), ...  Claim: if h and h' are distinct histories
  that both end in a nonzero block, the index sets {h||0^j} and {h'||0^j}
  are disjoint, so distinct groups read disjoint (hence independent) cells.
  We enumerate all histories up to a length bound over a small alphabet.

Check 3 (grinding lemma).  Exact computation on a random toy state function:
  with b proof-of-work bits as extra verifier randomness, the probability of
  escaping doom in a round is exactly 2^-b times the original one.

Run:  python3 collapse_toy_check.py
"""
import itertools
import random
from fractions import Fraction


# --------------------------------------------------------------------------
# Check 1
# --------------------------------------------------------------------------

def check_chain_collapse(r1, r2, L):
    r = r1 + r2
    blocks = list(range(2 ** r1))                      # overwrite-form blocks
    hist = [h for i in range(1, L + 1) for h in itertools.product(blocks, repeat=i)]
    # Z-type XOR-form sequences are also indexed by tuples of r1-bit values
    # (the lane-16 part is zero), so f's table is indexed by the same set.
    index = {h: i for i, h in enumerate(hist)}
    n_pts = len(hist)
    seen = set()
    n_tables = 0
    for table in itertools.product(range(2 ** r), repeat=n_pts):
        n_tables += 1

        def f(seq):
            return table[index[seq]]

        g = []
        for h in hist:
            beta = (h[0],)
            for j in range(1, len(h)):
                prev_rate = f(beta) >> r2              # first r1 bits of the output
                beta = beta + (h[j] ^ prev_rate,)
            g.append(f(beta))
        g = tuple(g)
        if g in seen:
            return False, n_tables, n_pts
        seen.add(g)
    return len(seen) == (2 ** r) ** n_pts, n_tables, n_pts


# --------------------------------------------------------------------------
# Check 2
# --------------------------------------------------------------------------

def check_group_collapse(alphabet_size, max_len, max_zeros):
    alphabet = list(range(alphabet_size))              # 0 is the zero block
    starts = [h for i in range(1, max_len + 1)
              for h in itertools.product(alphabet, repeat=i) if h[-1] != 0]
    owner = {}
    for h in starts:
        for j in range(max_zeros + 1):
            cell = h + (0,) * j
            if cell in owner and owner[cell] != h:
                return False, len(starts)
            owner[cell] = h
    return True, len(starts)


# --------------------------------------------------------------------------
# Check 3
# --------------------------------------------------------------------------

def check_grinding(b, r_bits, trials, seed=1):
    """Random toy 'round': a doomed state, challenge rho in {0,1}^r_bits, and an
    arbitrary set E of escaping challenges.  With pow bits tau in {0,1}^b drawn
    alongside rho and the rule 'tau != 0 means doomed', the escape probability
    must be exactly 2^-b * |E| / 2^r_bits."""
    rng = random.Random(seed)
    for _ in range(trials):
        escaping = {rho for rho in range(2 ** r_bits) if rng.random() < 0.3}
        eps = Fraction(len(escaping), 2 ** r_bits)
        hits = sum(1 for tau in range(2 ** b) for rho in range(2 ** r_bits)
                   if tau == 0 and rho in escaping)
        eps_ground = Fraction(hits, 2 ** (b + r_bits))
        if eps_ground != eps / 2 ** b:
            return False
    return True


def main():
    print("Check 1: chain collapse f -> G_f is a bijection on function tables")
    # Table counts: 2^6, 2^14, 4^6, 8^6.  Larger cases grow doubly exponentially.
    for (r1, r2, L) in [(1, 0, 2), (1, 0, 3), (1, 1, 2), (1, 2, 2)]:
        ok, n_tables, n_pts = check_chain_collapse(r1, r2, L)
        print(f"  r1={r1} r2={r2} L={L}: {n_pts} cells, {n_tables} tables, bijection = {ok}")
        assert ok

    print("Check 2: zero-extension sets of nonzero-ending histories are disjoint")
    for (a, ml, mz) in [(2, 6, 6), (3, 5, 5), (4, 4, 6)]:
        ok, n = check_group_collapse(a, ml, mz)
        print(f"  alphabet={a} max_len={ml} max_zeros={mz}: {n} group starts, disjoint = {ok}")
        assert ok

    print("Check 3: grinding multiplies the per-round escape probability by 2^-b")
    for (b, r_bits) in [(1, 4), (3, 5), (5, 6)]:
        ok = check_grinding(b, r_bits, trials=200)
        print(f"  b={b} challenge bits={r_bits}: exact equality on 200 random rounds = {ok}")
        assert ok

    print("All checks passed.")


if __name__ == "__main__":
    main()
