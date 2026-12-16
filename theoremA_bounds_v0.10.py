#!/usr/bin/env python3
"""
Bound calculator for the leanVM post-quantum soundness draft, v0.10 (2026-12-15).
Replaces theoremA_bounds_v0.9.py.

What changed from v0.9:
  * Q2II_MAIN: Theorem Q2-II's parameters at leanVM main (l15-report.md):
    eps* = 2^-128, m_max = 34, L = 33, V_g < 2^11, M = 2^24.
  * Section 5c prints Theorem Q2-II and the conditional Theorem A_II at main.
  * theorem_A_II_KS takes the Q2-II and Theorem A_I parameter sets as arguments.
  * Review fixes (2026-12-16): theorem_A_II_direct has no Keccak-256 query after the
    extractor (q = t + V_g), counts 6 trees + IV, and takes mode = delta (as proved), two
    or cdhz; Q2II_MAIN uses L = 2^13 and M = 2^40.
  * theorem_A_II_direct: the direct proof of Theorem A_II (draft section 7.9): one
    partition over both databases, Cauchy-Schwarz over q = t + V_g + q_V steps, the
    Merkle flip term in place of kappa_online, and CDHZ's other Merkle terms kept with
    their Thm 11.3 coefficients. Section 5d prints it, with the coefficients as proved (2)
    and with Thm 11.3's (4).

Kept from v0.9:

What changed from v0.8:
  * The commutator constant C of CDHZ Theorem 5.4 / Corollary 5.6 is now a
    parameter (C = 80 in CDHZ; C = 24 formalized in VCVio,
    VCVio/Quantum/Oracle/Compressed/CommutatorSharp.lean). It enters the
    Fiat-Shamir term through Lemma 6.8 (4 * C in place of 320) and the Merkle
    terms derived from Theorem 5.4 (online, offline sparsity, commutation),
    which scale by C/80. The extraction term (8 n l_max) and the offline
    16 qs log l_max term do not use Theorem 5.4 and are unchanged.
    Section 1d prints C = 24. Those numbers are PROVISIONAL until the CDHZ
    authors confirm the substitution in Theorems 6.9 and 6.10.
  * Section 1e prints the same bound with the per-group target 2^-128 of
    leanVM main (PR #1160), other parameters held.
  * Section 1f prints it with every parameter re-pinned to leanVM main (LEANVM_MAIN, task L15).
  * Section 5 prints the lower-order terms of Theorem Q2-II (Q2 in the
    one-random-function model, draft section 7.7).

What changed from v0.7 (kept from v0.8): k_c = 6, not 5. The code agent's L10 report counts
one tree per WHIR level, 3 to 6 per proof, with 6 at stack_log 28 to 30 (12 of
the 60 shapes; computed on a transcription of derive_config, whir.rs:66-88).
Section 1c now prints k_c = None, 6 and 546.

What changed from v0.4 (kept from v0.7; task Rd6, CDHZ Sections 9 and 11.4 under one shared
Merkle oracle, "Def 7.3'"): two Merkle constants change when every tree hashes
with the same H and no tree index.
  * Online instability (CDHZ Lemma 8.8). A recorded tuple of commitments (tic)
    holds up to k_c Merkle roots, all in the one database, instead of at most
    one root per database. So I(P_online, t) <= (j*k_c + 2t)/2^s with j <= t
    tics, and kappa_online <= 80 (k_c + 2) w t^2 / 2^s (CDHZ: 240 w t^2/2^s).
  * Commutation (CDHZ Lemma 9.2, one tic): kappa_com <= 80 (k_c + 2t + 2)/2^s,
    which equals CDHZ's 240 (t+1)/2^s or less once t + 1 >= k_c.
  * kappa_extract and kappa_offline are unchanged.
  k_c = None reproduces CDHZ's separate-oracle constants (the v0.4 output).
  Section 1c prints k_c = 6 (all 60 shapes, L10 report) and k_c = 546 (one
  root per round, an unconditional ceiling).

What changed from v0.3 (kept from v0.4): Section 1b adds the knowledge-soundness form of
Theorem A_I, transcribed from CDHZ Theorem 11.3 (with Thm 6.10 and Thm 8.3
plugged in), for leanVM's committed statement: n_y = 1 (the bytecode, committed
by the IV hash), n'_y = 0, q_y = 1, decider queries q_D = 1. It also prints the
union-bound cost of recursion over N_d nodes.

What changed from v0.2: parameters are now the values measured or read at leanVM
ca09ce81 by the code agent (report.md, sections A5 and B): k = 546 groups (largest
measured proof), q_V = 13708 in Lean units (one Keccak-256 call = one query, the
right unit for Model I), and q_V = 499,938 permutation calls for the QRPM target
(dominated by the 493,448-call IV hash). log2(l_max) is raised to 34 to cover
stack_log <= 30 at rate <= 4. eps* = 2^-125 exactly (params_v02.py).

What changed from v0.1 (kept from v0.2):
  * Parameters moved to leanVM commit ca09ce81 (2026-12-08 handoff): the
    per-group target is eps* = 2^-125 (SECURITY_BITS = 125) and challenges are
    128-bit field elements (r_min = 128). q_V, k, q_Pi and l_max keep their v0.1
    values or estimates until the code agent recounts them.
  * Section 1 runs Theorem A_I (two independent ideal oracles, CDHZ route) at
    both the v0.1 and the current parameters, so v0.1's 2^59.84 is reproduced.
  * Section 2 adds the QRPM target (Theorem A_P). It is NOT a proved bound:
    it shows what the statement would give under two hypotheses on the lifting
    constant, plus the permutation-only capacity and simulation terms.
  * Section 3 is the Grover attack (a lower bound on any provable statement).
  * Section 4 keeps v0.1's ACMT realization numbers, printed as BLOCKED,
    because leanVM PR #760 reports that Lemma 7.6 of ePrint 2025/731 is false.

Formula sources (see the v0.2 draft for exact statements):
  * CDHZ = Chiesa, Di, Hu, Zheng, ePrint 2025/2166, Thms 6.9, 8.3, A.1.
  * CM26 = Carolan, Majenz, arXiv 2609.28469, Cor. 4.3 (simulation error)
    and Lemma 5.2 (sparsity lemma, constant 2*sqrt(2), increasing properties).
  * ACMT = Alagic, Carolan, Majenz, Tokat, ePrint 2025/731 (blocked route).

Everything is evaluated in log2 space.

Usage:  python3 theoremA_bounds.py
"""
from math import log2, inf, asin, sin, sqrt, pi

# --------------------------------------------------------------------------
# log2 helpers
# --------------------------------------------------------------------------

def lse2(xs):
    """log2 of a sum, given log2 of the summands."""
    xs = [x for x in xs if x != -inf]
    if not xs:
        return -inf
    m = max(xs)
    return m + log2(sum(2.0 ** (x - m) for x in xs))


def solve(f, target_log2, lo=1.0, hi=200.0, iters=200):
    """Largest x in [lo, hi] with f(x) <= target_log2, f increasing in x.
    x is log2 of the query count."""
    if f(lo) > target_log2:
        return None
    if f(hi) <= target_log2:
        return hi
    for _ in range(iters):
        mid = (lo + hi) / 2
        if f(mid) <= target_log2:
            lo = mid
        else:
            hi = mid
    return lo


def fmt(x):
    return "none" if x is None else f"2^{x:6.2f}"

# --------------------------------------------------------------------------
# Theorem A_I: two independent ideal oracles (Model I), CDHZ route.
# Same formula as v0.1, with the Fiat-Shamir constant exposed.
# --------------------------------------------------------------------------

def online_coeff(k_c):
    """Coefficient c with kappa_online <= c * w * t^2 / 2^s.
    CDHZ Thm 8.3 (separate oracles): 80 * 3 = 240.
    Shared oracle (Rd6, Lemma 8.8'): 80 * (k_c + 2)."""
    return 240.0 if k_c is None else 80.0 * (k_c + 2)


def log_kappa_com(t_arg, sigma, k_c):
    """log2 of kappa_com at query bound t_arg.
    CDHZ Thm 8.3: 240 (t+1)/2^s.  Shared oracle (Rd6): 80 (k_c + 2t + 2)/2^s."""
    if k_c is None:
        return log2(240) + log2(t_arg + 1) - sigma
    return log2(80) + log2(k_c + 2 * t_arg + 2) - sigma


def theorem_A(log_t, *, log_eps_star, sigma, k, q_v, q_pi, log_lmax, r_min,
              c_fs=320.0, k_c=None):
    """log2 of the Theorem A_I soundness bound and of each of its terms.

    c_fs = 320 is CDHZ's 4 * 80 (Thm A.1 times Thm 6.9). Every probability
    mass (w_FS, w_VC, w_MultiExtract) is bounded by t (+1), the worst case.
    k_c = None: CDHZ's separate Merkle oracles. k_c = n: one shared oracle with
    at most n Merkle roots per recorded tuple (Rd6).
    """
    t = 2.0 ** log_t
    c_on = online_coeff(k_c)
    terms = {}
    terms["FS lifting   c_fs (t+k+1)(t+k) eps*"] = (
        log2(c_fs) + log2(t + k + 1) + log2(t + k) + log_eps_star)
    terms["FS guess     4(t+k+1)k/2^rmin"] = (
        log2(4) + log2(t + k + 1) + log2(k) - r_min)
    terms["VC offline   640 t(2t+1)^2/2^s"] = (
        log2(640) + log_t + 2 * log2(2 * t + 1) - sigma)
    terms["VC offline   64 qPi log(lmax)/2^s"] = (
        log2(64) + log2(q_pi) + log2(log_lmax) - sigma)
    terms["VC online    4 c_on (t+1)(t+1+qV+k)^2/2^s"] = (
        log2(4 * c_on) + log2(t + 1) + 2 * log2(t + 1 + q_v + k) - sigma)
    terms["VC commute   2 qV^2 kappa_com(t+1+k+qV)"] = (
        log2(2) + 2 * log2(q_v) + log_kappa_com(t + 1 + k + q_v, sigma, k_c))
    return lse2(terms.values()), terms

# --------------------------------------------------------------------------
# Theorem A_I, knowledge-soundness form (CDHZ Thm 11.3 + Thm 6.10 + Thm 8.3)
# --------------------------------------------------------------------------

def theorem_A_KS(log_t, *, log_kappa_star, sigma, k, q_v, q_pi, log_lmax, r_min,
                 n_y=1, n_y_out=0, q_y=1, q_d=1, k_c=None, C=80.0):
    """log2 of CDHZ Thm 11.3's kappa_NRDX,ext for BCS with Merkle commitments.

    kappa_ext <= 4 kappa_sr + 4 kappa_extract + 8 kappa_offline
                 + 4 kappa_online + 2 qV^2 kappa_com, with
      kappa_sr      <= 80 (t+k+1)(w_FS+k) kappa* + (t+k+1) k / 2^rmin      (Thm 6.10)
      kappa_extract <= 8 n l_max / 2^s with n = n_y                        (Thm 8.3)
      kappa_offline <= 160 w_VC t1^2/2^s + 16 qs log l_max/2^s, t1 = 2t+1  (Thm 8.3)
      kappa_online  <= c_on w t2^2/2^s, t2 = t+1+qV+k+q_D                  (Thm 8.3 / Rd6)
      kappa_com     at t3 = t+1+k+qV                                       (Thm 8.3 / Rd6)
    c_on = 240 for separate oracles (k_c = None), 80 (k_c + 2) for one shared
    Merkle oracle with at most k_c roots per recorded tuple.
    Every probability mass is bounded by t; the mass slot of kappa_online,
    whose argument order differs between Def 7.3 and Thm 8.3, is bounded by
    t+1+q_D. q_D = decider queries of the input plus output relaxed relations.
    """
    t = 2.0 ** log_t
    l_max = 2.0 ** log_lmax
    qs = q_y + q_pi + l_max * n_y_out
    c_on = online_coeff(k_c)
    sc = 0.0  # Merkle terms keep CDHZ's constants (see the module docstring)
    terms = {}
    terms["FS lifting   4C (t+k+1)(t+k) kappa*"] = (
        log2(4 * C) + log2(t + k + 1) + log2(t + k) + log_kappa_star)
    terms["FS guess     4(t+k+1)k/2^rmin"] = (
        log2(4) + log2(t + k + 1) + log2(k) - r_min)
    if n_y > 0:
        terms["VC extract   32 n_y l_max/2^s"] = log2(32 * n_y) + log_lmax - sigma
    terms["VC offline   1280 t(2t+1)^2/2^s"] = (
        log2(1280) + sc + log_t + 2 * log2(2 * t + 1) - sigma)
    terms["VC offline   128 qs log(lmax)/2^s"] = (
        log2(128) + log2(qs) + log2(log_lmax) - sigma)
    terms["VC online    4 c_on (t+1+qD)(t+1+qV+k+qD)^2/2^s"] = (
        log2(4 * c_on) + log2(t + 1 + q_d) + 2 * log2(t + 1 + q_v + k + q_d) - sigma)
    terms["VC commute   2 qV^2 kappa_com(t+1+k+qV)"] = (
        log2(2) + sc + 2 * log2(q_v) + log_kappa_com(t + 1 + k + q_v, sigma, k_c))
    return lse2(terms.values()), terms

# --------------------------------------------------------------------------
# Theorem A_P (QRPM target): Theorem A_I's shape with a lifting constant c_fs,
# plus the terms that only exist for one shared two-sided permutation.
# --------------------------------------------------------------------------

N_LOG = 1600            # Keccak-f[1600] domain size N = 2^1600
KCAP = 512              # Keccak-256 capacity: the rooting level shared by all chains


def theorem_AP_target(log_t, *, c_fs, params):
    """log2 of the QRPM target bound. NOT PROVED: conditional on lemmas Q1, Q2.

    Extra terms over Theorem A_I:
      capacity: (32/3) T^3 / 2^512. Lemma K gives per-query flip probability
                at most 3t / 2^512 (forward: 2t+1 targets, inverse: t+1);
                CM26's lifting 8 * (sum_t sqrt(3t/2^512))^2 <= (32/3) T^3/2^512.
      simulation: CM26 Cor. 4.3, 120 T/sqrt(N-T+1) + T(T+1)/(N-2T+1).
    with T = t + q_V, q_V counted in permutation calls (q_v_perm).
    """
    q_v_perm = params.get("q_v_perm", params["q_v"])
    base = {key: v for key, v in params.items() if key != "q_v_perm"}
    tot_I, terms = theorem_A(log_t, c_fs=c_fs, **base)
    T = 2.0 ** log_t + q_v_perm
    log_T = log2(T)
    terms = dict(terms)
    terms["capacity     (32/3) T^3/2^512"] = log2(32 / 3) + 3 * log_T - KCAP
    terms["simulation   120 T/sqrt(N)"] = log2(120) + log_T - N_LOG / 2
    return lse2(terms.values()), terms

# --------------------------------------------------------------------------
# Grover attack: search over (message, nonce) for an escaping, grind-valid output
# --------------------------------------------------------------------------

# --------------------------------------------------------------------------
# Theorem Q2-II (draft section 7.8): Q2 with ONE random function f: S -> S,
# forward queries only (Lean: qromSpec S S). Proof route: split f into
# g (inputs with nonzero rate) and h (zero-rate inputs: squeeze links and zero
# absorb blocks), hold h fixed as a classical function (as CDHZ Lemma 6.7 holds
# the other rounds' oracles fixed), compress only g. A group's whole output
# vector is then a function of the one g-output at its start (Lemma A), so the
# leading term does not depend on the chain lengths.
#
#   eps_sr <= C (T_g+1) T_g (eps* + eta) + (T_g+1) V_g / |S| + p_tree + 2^-lam
#   eta    =  (m^2 + L(L+1)) / (2|Cap|)                       cycles  (Lemma C mean, Lemma D T1)
#           + (T_g (L+2) + s0 + 1) M / |Cap|                  links and tangles (Lemma D)
#           + M sqrt((ell + lam) ln 2 / (2|Cap|)) + 2 p_tree M  concentration (Lemma C)
#   p_tree =  2 L |Cap| exp(-(M-1) / (L (2L+1)))               in-tree tail (Lemma B)
# with T_g = t + V_g, V_g = verifier calls with nonzero rate, L = longest run of
# zero-rate calls, M = in-tree cap, ell = log2(number of (i, ctx, m, n)),
# s0 = number of distinct seed capacities.
# --------------------------------------------------------------------------
Q2II = dict(
    log_eps_star=-125,   # [V] per-group escape + grind target
    log_v_g=13,          # [I] nonzero-rate verifier calls <= transcript calls <= 499,938 - 493,448 < 2^13
    m=45,                # [V] longest group, worst allowed shape (38 measured)
    log_L=13,            # [I] longest zero-rate run <= transcript calls < 2^13
    log_M=40,            # chosen: in-tree cap (free parameter of the theorem)
    log_cap=576,         # [V] transcript capacity (lanes 16 to 24)
    log_s=1600,          # [V] Keccak-f state
    log_ell=24,          # [I] log2 log2 (number of contexts): transcripts of at most 2^24 bits
    lam=576.0,           # chosen: concentration failure 2^-lam
    s0=1,                # [V] every seed has capacity 0
)


def q2_model2(log_t, *, C, log_eps_star, log_v_g, m, log_L, log_M, log_cap, log_s,
              log_ell, lam, s0):
    """log2 of Theorem Q2-II's bound (state-restoration soundness), and its terms."""
    t = 2.0 ** log_t
    v_g = 2.0 ** log_v_g
    T = t + v_g
    L = 2.0 ** log_L
    ln2 = 0.6931471805599453
    log_ptree = (1 + log_L + log_cap
                 - ((2.0 ** log_M - 1) / (L * (2 * L + 1))) / ln2)
    pre = log2(C) + log2(T + 1) + log2(T)
    terms = {}
    terms["lead    C (T_g+1) T_g eps*"] = pre + log_eps_star
    terms["cycle   C(T_g+1)T_g (m^2+L(L+1))/(2|Cap|)"] = (
        pre + log2(m * m + L * (L + 1)) - 1 - log_cap)
    terms["link    C(T_g+1)T_g (T_g(L+2)+s0+1)M/|Cap|"] = (
        pre + log2(T * (L + 2) + s0 + 1) + log_M - log_cap)
    terms["conc    C(T_g+1)T_g M sqrt((ell+lam)ln2/2|Cap|)"] = (
        pre + log_M + 0.5 * (log2((2.0 ** log_ell + lam) * ln2) - 1 - log_cap))
    terms["conc    C(T_g+1)T_g 2 p_tree M"] = pre + 1 + log_ptree + log_M
    terms["zhandry (T_g+1) V_g/|S|"] = log2(T + 1) + log_v_g - log_s
    terms["bad h   p_tree (in-tree tail)"] = log_ptree
    terms["bad h   2^-lam (concentration)"] = -lam
    return lse2(terms.values()), terms


def theorem_A_II_direct(log_t, *, C, q2, ks, log_eps, k_c=6, log_ell=40, mode="delta",
                        log_delta=-40.0):
    """Theorem A_II by the direct route of draft section 7.9 (knowledge soundness),
    after the independent review of 2026-12-16 (independent-review-7.8-7.9.md).

    mode "delta" (as proved): (1+d) [FS part + 2 kappa_offline + kappa_extract]
        + (1 + 1/d) q_V^2 kappa_com, with d = 2^log_delta (review finding m5).
    mode "two": d = 1, the coefficient-2 form of the first v0.10 text.
    mode "cdhz": Thm 11.3's coefficients, 4 [FS part] + 8 kappa_offline + 4 kappa_extract
        + 2 q_V^2 kappa_com (the form v0.10 used as its headline).
    FS part, with no Keccak-256 query after the extractor's (review finding M1):
        C (q+1) ((t+V_g)(kappa* + eta) + t I_H) + (q+1) V_g/|S| + p_tree + 2^-lam,
    q = t + V_g, I_H = ((k_c+1) T_g + 2 t) / 2^sigma, k_c = Merkle trees (6), +1 for the IV
    (finding m6). Contexts carry the extracted IOR strings: ell = 2^log_ell [I].
    """
    t = 2.0 ** log_t
    v_g = 2.0 ** q2["log_v_g"]
    sigma = ks["sigma"]
    q = t + v_g
    T_g = t + v_g
    q2p = dict(q2)
    q2p.update(log_eps_star=log_eps, log_ell=log_ell)
    _, q2t = q2_model2(log_t, C=C, **q2p)
    ks_params = {key: v for key, v in ks.items() if key != "log_eps_star"}
    _, base = theorem_A_KS(log_t, log_kappa_star=log_eps, k_c=k_c, C=C, **ks_params)
    if mode == "cdhz":
        l_fs, l_vc, l_com = 2.0, 0.0, 0.0          # 4 x FS; VC terms as Thm 11.3; 2 q_V^2 k_com
    else:
        d = 1.0 if mode == "two" else 2.0 ** log_delta
        l_fs = log2(1.0 + d)
        l_vc = l_fs - 2.0                          # (1+d)(2 k_off + k_ext) vs Thm 11.3's 8, 4
        l_com = log2(1.0 + 1.0 / d) - 1.0          # (1+1/d) q_V^2 k_com vs 2 q_V^2 k_com
    pre = l_fs + log2(C) + log2(q + 1)
    pre_q2 = log2(C) + log2(T_g + 1) + log2(T_g)
    eta_terms = [v - pre_q2 for n, v in q2t.items()
                 if n.startswith(("cycle", "link", "conc"))]
    log_I_H = log2((k_c + 1) * T_g + 2 * t) - sigma
    terms = {}
    terms["FS lead   c C(q+1)(t+V_g) kappa*"] = pre + log2(t + v_g) + log_eps
    terms["FS eta    c C(q+1)(t+V_g) eta"] = pre + log2(t + v_g) + lse2(eta_terms)
    terms["H flips   c C(q+1) t I_H"] = pre + log_t + log_I_H
    terms["zhandry   c (q+1) V_g/|S|"] = l_fs + log2(q + 1) + q2["log_v_g"] - q2["log_s"]
    terms["bad h     c (p_tree + 2^-lam)"] = l_fs + lse2([q2t["bad h   p_tree (in-tree tail)"],
                                                       q2t["bad h   2^-lam (concentration)"]])
    for n, v in base.items():
        if n.startswith(("VC extract", "VC offline")):
            terms[n] = v + l_vc
        elif n.startswith("VC commute"):
            terms[n] = v + l_com
    return lse2(terms.values()), terms


Q2II_MAIN = dict(Q2II)           # leanVM main bc52cb9742, l15-report.md
Q2II_MAIN.update(
    log_eps_star=-128,           # [V] anyCert_bound: every group <= 2^-128 after its grind
    log_v_g=11,                  # [I] nonzero-rate calls <= transcript calls, about 1,200 < 2^11 at stack_log 30
    m=34,                        # [V static] longest group (level-0 query message, rate 1, stack_log 30)
    log_L=13,                    # [I] any run bound: 33 is the true longest zero-rate run (m_max - 1),
                                 # but Lemma D's hypothesis is chainLen - 1 + absorbMax <= L, and
                                 # absorbMax <= transcript calls < 2^13 (review finding m7)
    log_M=40,                    # chosen: in-tree cap, robust for L up to about 2^13
)


def theorem_A_II_KS(log_t, *, C, k_c=6, ks=None, q2=None, log_eps=None):
    """Conditional composed form (Q2-comp open): CDHZ Thm 11.3 with kappa_sr replaced
    by the knowledge version of Theorem Q2-II. The FS term becomes 4C(T_g+1)T_g kappa*,
    the guess term is replaced by 4 x (Q2-II's lower-order terms); Merkle terms as in 1d."""
    ks = LEANVM if ks is None else ks
    q2p = Q2II if q2 is None else q2
    log_eps = ks["log_eps_star"] if log_eps is None else log_eps
    ks_params = {key: v for key, v in ks.items() if key != "log_eps_star"}
    _, base = theorem_A_KS(log_t, log_kappa_star=log_eps, k_c=k_c, C=C, **ks_params)
    _, q2 = q2_model2(log_t, C=C, **q2p)
    terms = {n: v for n, v in base.items() if not n.startswith(("FS lifting", "FS guess"))}
    terms["FS (Q2-II)  4 C (T_g+1) T_g kappa*"] = 2 + q2["lead    C (T_g+1) T_g eps*"]
    terms["FS (Q2-II)  4 x lower-order terms"] = 2 + lse2(
        [v for n, v in q2.items() if not n.startswith("lead")])
    return lse2(terms.values()), terms


def grover_success(log_q, log_p):
    """Success probability of Grover with q queries (2 per iteration: compute
    and uncompute) on a predicate of density p."""
    theta = asin(sqrt(2.0 ** log_p))
    k = (2.0 ** log_q) / 2.0
    return sin((2 * k + 1) * theta) ** 2


def grover_half(log_p):
    """log2 of the query count at which Grover first reaches success 1/2."""
    theta = asin(sqrt(2.0 ** log_p))
    k = (pi / (4 * theta) - 1) / 2
    return log2(2 * k)

# --------------------------------------------------------------------------
# BLOCKED route (v0.1 Section 8): sponge indifferentiability, ACMT
# --------------------------------------------------------------------------

ACMT_CONST = 1.0


def acmt(log_q, log_l, m, l_power):
    """log2 of  C * l^l_power * ( sqrt(q^9 2^-m) + l (q^5 2^-m)^(1/4) )."""
    a = 4.5 * log_q - m / 2
    b = log_l + 1.25 * log_q - m / 4
    return log2(ACMT_CONST) + l_power * log_l + lse2([a, b])

# --------------------------------------------------------------------------
# Parameters
# --------------------------------------------------------------------------

LEANVM_V01 = dict(           # commit 64f80302, as used in the v0.1 draft
    log_eps_star=-128,       # [V v0.1] Lean anyCert_bound
    sigma=256,               # [V] Keccak-256 digests
    k=4096,                  # [I] upper estimate of challenge groups
    q_v=12006,               # [V v0.1] Lean leanVmQueryBound_eq
    q_pi=1024,               # [I] upper estimate of opened positions
    log_lmax=28,             # [I] upper estimate
    r_min=192,               # [V v0.1] GF(2^192) challenges
)

LEANVM = dict(               # commit ca09ce81, from report.md (code agent, 2026-12-08)
    log_eps_star=-125,       # [V] eps* = 2^-125 exactly (bus fingerprint group); params_v02.py
    sigma=256,               # [V] Keccak-256 digests
    k=546,                   # [V] Lean groups, largest measured proof (1300-signature aggregate)
    q_v=13708,               # [V] Lean leanVmQueryBound_eq (Keccak-256 call = 1 query)
    q_pi=1024,               # [I] upper estimate of opened positions (not measured)
    log_lmax=34,             # [I] stack_log <= 30 plus rate <= 4
    r_min=128,               # [V] challenges are 128-bit field elements
)
Q_V_PERM = 499938            # [V] measured max verifier permutation calls (IV hash 493,448)

LEANVM_MAIN = dict(          # leanVM main bc52cb9742 (PR #1160), l15-report.md; params_v03.py
    log_eps_star=-128,       # [V] SECURITY_BITS = 128, every group <= 2^-128 after its grind (anyCert_bound)
    sigma=256,               # [V] Keccak-256 digests
    k=800,                   # [I] measured 608 at stack_log 27 (4096 signatures); ~700 at 30 by slope; margin
    q_v=12767,               # [V] Lean leanVmQueryBound_eq (Cost.lean:986)
    q_pi=1024,               # [I] upper estimate of opened positions (static maximum 369 leaves)
    log_lmax=34,             # [I] stack_log <= 30 plus rate <= 4
    r_min=192,               # [V] a challenge is a 192-bit element of E
)
Q_V_PERM_MAIN = 505000       # [I] 493,448 IV + 1 + <= 1,250 duplex + <= 10,227 Merkle (static, stack_log 30)

LOG_L = 12                   # [I] transcript length in permutation calls (blocked route only)
TARGETS = [0.0, -1.0, -16.0, -32.0]


def main():
    print("=" * 78)
    print("1. Theorem A_I (two independent ideal oracles, CDHZ route)")
    print("=" * 78)
    for name, params in (("v0.1 parameters (64f80302, eps* = 2^-128)", LEANVM_V01),
                         ("measured parameters (ca09ce81, eps* = 2^-125, k = 546)", LEANVM)):
        f = lambda x, params=params: theorem_A(x, **params)[0]
        print(f"\n {name}")
        for tg in TARGETS:
            print(f"     bound <= 2^{tg:5.0f}  :  t <= {fmt(solve(f, tg))}")
    print("\n 1b. Knowledge-soundness form (CDHZ Thm 11.3), measured parameters,")
    print("     bytecode committed by the IV hash (n_y = 1, q_y = 1, q_D = 1):")
    ks_params = {key: v for key, v in LEANVM.items() if key != "log_eps_star"}
    fks = lambda x: theorem_A_KS(x, log_kappa_star=LEANVM["log_eps_star"], **ks_params)[0]
    for tg in TARGETS:
        print(f"     bound <= 2^{tg:5.0f}  :  t <= {fmt(solve(fks, tg))}")
    tot, terms = theorem_A_KS(58.0, log_kappa_star=LEANVM["log_eps_star"], **ks_params)
    print(f"     at t = 2^58: total = 2^{tot:8.2f}")
    for n, v in terms.items():
        print(f"       {n:46s} 2^{v:9.2f}")
    print("\n     Recursion by union bound over N_d nodes (16 children per node):")
    for d in (1, 2, 3):
        n_d = (16 ** (d + 1) - 1) // 15
        fr = lambda x, n_d=n_d: log2(n_d) + fks(x)
        print(f"       d = {d}: N_d = {n_d:5d}, bound <= 1 at t <= {fmt(solve(fr, 0.0))}")

    print("\n 1c. Shared Merkle oracle (Def 7.3', task Rd6): k_c roots per recorded tuple")
    print("     k_c = None is CDHZ's separate-oracle constants (v0.4 output).")
    for k_c in (None, 6, 546):
        fks_c = lambda x, k_c=k_c: theorem_A_KS(
            x, log_kappa_star=LEANVM["log_eps_star"], k_c=k_c, **ks_params)[0]
        fs_c = lambda x, k_c=k_c: theorem_A(x, k_c=k_c, **LEANVM)[0]
        half_ks, one_ks = solve(fks_c, -1.0), solve(fks_c, 0.0)
        half_s, one_s = solve(fs_c, -1.0), solve(fs_c, 0.0)
        print(f"\n     k_c = {str(k_c):4s}: knowledge form <= 1/2 at t <= {fmt(half_ks)},"
              f" <= 1 at t <= {fmt(one_ks)}")
        print(f"                 soundness form <= 1/2 at t <= {fmt(half_s)},"
              f" <= 1 at t <= {fmt(one_s)}")
        tot, terms = theorem_A_KS(58.0, log_kappa_star=LEANVM["log_eps_star"],
                                  k_c=k_c, **ks_params)
        print(f"       at t = 2^58: total = 2^{tot:8.4f}")
        for n in ("VC online    4 c_on (t+1+qD)(t+1+qV+k+qD)^2/2^s",
                  "VC commute   2 qV^2 kappa_com(t+1+k+qV)",
                  "VC offline   1280 t(2t+1)^2/2^s"):
            print(f"       {n:48s} 2^{terms[n]:9.2f}")
        for d in (1, 2, 3):
            n_d = (16 ** (d + 1) - 1) // 15
            fr = lambda x, n_d=n_d, f=fks_c: log2(n_d) + f(x)
            print(f"       recursion d = {d}: bound <= 1 at t <= {fmt(solve(fr, 0.0))}")

    print("\n 1d. PROVISIONAL: commutator constant C = 24 (VCVio CommutatorSharp.lean)")
    print("     in place of CDHZ's 80, knowledge form, shared Merkle oracle, k_c = 6.")
    for C in (80.0, 24.0):
        fc = lambda x, C=C: theorem_A_KS(
            x, log_kappa_star=LEANVM["log_eps_star"], k_c=6, C=C, **ks_params)[0]
        half, one = solve(fc, -1.0), solve(fc, 0.0)
        print(f"\n     C = {C:4.0f}: bound <= 1/2 at t <= {fmt(half)}, <= 1 at t <= {fmt(one)};"
              f" gap to Grover (1/2 at {fmt(grover_half(LEANVM['log_eps_star']))}):"
              f" {grover_half(LEANVM['log_eps_star']) - half:.2f} bits")
        tot, terms = theorem_A_KS(58.0, log_kappa_star=LEANVM["log_eps_star"], k_c=6, C=C,
                                  **ks_params)
        print(f"       at t = 2^58: total = 2^{tot:8.4f}")
        for d in (1, 2, 3):
            n_d = (16 ** (d + 1) - 1) // 15
            fr = lambda x, n_d=n_d, f=fc: log2(n_d) + f(x)
            print(f"       recursion d = {d}: bound <= 1 at t <= {fmt(solve(fr, 0.0))}")

    print("\n 1e. leanVM main (PR #1160, 2026-12-13): per-group target 2^-128 (anyCert_bound).")
    print("     Other parameters held at their ca09ce81 values (not re-bridged; task L15).")
    for C in (80.0, 24.0):
        fe = lambda x, C=C: theorem_A_KS(x, log_kappa_star=-128, k_c=6, C=C, **ks_params)[0]
        half, one = solve(fe, -1.0), solve(fe, 0.0)
        tag = "" if C == 80.0 else "  (PROVISIONAL constant)"
        print(f"     C = {C:4.0f}: bound <= 1/2 at t <= {fmt(half)}, <= 1 at t <= {fmt(one)};"
              f" Grover 1/2 at {fmt(grover_half(-128))}{tag}")

    print("\n 1f. leanVM main bc52cb9742 (PR #1160), all parameters re-pinned (task L15, l15-report.md):")
    print("     eps* = 2^-128, r_min = 192, k = 800, q_V = 12767 (Lean bound), k_c = 6 trees (7 with the IV).")
    ksm = {key: v for key, v in LEANVM_MAIN.items() if key != "log_eps_star"}
    for C in (80.0, 24.0):
        for k_c in (6, 7):
            ff = lambda x, C=C, k_c=k_c: theorem_A_KS(
                x, log_kappa_star=LEANVM_MAIN["log_eps_star"], k_c=k_c, C=C, **ksm)[0]
            half, one = solve(ff, -1.0), solve(ff, 0.0)
            tag = "" if C == 80.0 else "  (PROVISIONAL constant)"
            print(f"     C = {C:4.0f}, k_c = {k_c}: bound <= 1/2 at t <= {fmt(half)}, <= 1 at t <= {fmt(one)};"
                  f" Grover 1/2 at {fmt(grover_half(-128))}{tag}")
    tot, terms = theorem_A_KS(58.0, log_kappa_star=LEANVM_MAIN["log_eps_star"], k_c=6, C=80.0, **ksm)
    print(f"     at t = 2^58 (C = 80, k_c = 6): total = 2^{tot:8.4f}")
    for n, v in terms.items():
        print(f"       {n:46s} 2^{v:9.2f}")
    f_old = lambda x: theorem_A_KS(x, log_kappa_star=-128, k_c=6, C=80.0, **ks_params)[0]
    f_new = lambda x: theorem_A_KS(x, log_kappa_star=-128, k_c=6, C=80.0, **ksm)[0]
    print(f"     1e (ca09ce81 counts) vs 1f (main counts), C = 80, <= 1: "
          f"{fmt(solve(f_old, 0.0))} vs {fmt(solve(f_new, 0.0))}")
    for d in (1, 2, 3):
        n_d = (16 ** (d + 1) - 1) // 15
        fr = lambda x, n_d=n_d: log2(n_d) + f_new(x)
        print(f"       recursion d = {d}: bound <= 1 at t <= {fmt(solve(fr, 0.0))}")

    print("\n Term breakdown at current parameters:")
    for lt in (48, 56, 58, 60):
        tot, terms = theorem_A(lt, **LEANVM)
        print(f"\n t = 2^{lt}:  total = 2^{tot:8.2f}")
        for n, v in terms.items():
            print(f"     {n:42s} 2^{v:9.2f}")

    print()
    print("=" * 78)
    print("2. Theorem A_P, QRPM TARGET (not proved; conditional on Q1 and Q2)")
    print("=" * 78)
    for c_fs, label in ((320.0, "lifting constant carried over from CDHZ (320)"),
                        (8.0, "single-property CM26 constant (8), no proof supports it")):
        f = lambda x, c_fs=c_fs: theorem_AP_target(
            x, c_fs=c_fs, params=dict(LEANVM, q_v_perm=Q_V_PERM))[0]
        print(f"\n {label}")
        for tg in TARGETS:
            print(f"     bound <= 2^{tg:5.0f}  :  t <= {fmt(solve(f, tg))}")
    tot, terms = theorem_AP_target(58.0, c_fs=320.0, params=dict(LEANVM, q_v_perm=Q_V_PERM))
    print("\n Permutation-only terms at t = 2^58:")
    for n in ("capacity     (32/3) T^3/2^512", "simulation   120 T/sqrt(N)"):
        print(f"     {n:42s} 2^{terms[n]:9.2f}")

    print()
    print("=" * 78)
    print("3. Grover attack on a 2^-125 event (lower bound for any statement)")
    print("=" * 78)
    for lq in (58, 60, 61, 62, 62.5, 63):
        print(f"     q = 2^{lq:5.1f}:  success = {grover_success(lq, -125):.4f}")
    print(f"     success 1/2 first reached at q = 2^{grover_half(-125):.2f}")
    a_i = solve(lambda x: theorem_A(x, **LEANVM)[0], -1.0)
    print(f"     gap to Theorem A_I at success 1/2: {grover_half(-125) - a_i:.2f} bits")

    print()
    print("=" * 78)
    print("4. BLOCKED: v0.1 ACMT realization (PR #760 reports ACMT Lemma 7.6 false)")
    print("=" * 78)
    def f_mixed(x):
        return lse2([theorem_A(x, **LEANVM)[0],
                     acmt(lse2([x, log2(LEANVM["q_v"])]), LOG_L, 576, 0)])
    def f_keccak(x):
        return lse2([theorem_A(x + 1 + LOG_L, **LEANVM)[0],
                     acmt(lse2([x, log2(LEANVM["q_v"])]), LOG_L, 512, 1)])
    print(f"     (for reference only) bound <= 1: mixed-hash t <= {fmt(solve(f_mixed, 0.0))}"
          f", all-Keccak t <= {fmt(solve(f_keccak, 0.0))}")

    print()
    print("=" * 78)
    print("5. Theorem Q2-II: Q2 with one random function (forward queries), draft section 7.8")
    print("=" * 78)
    print(" State-restoration soundness alone (the CDHZ Thm 6.9 / 6.10 analogue).")
    print(" Parameters marked [I] in Q2II are upper estimates; M and lam are free choices.")
    for C in (80.0, 24.0):
        f2 = lambda x, C=C: q2_model2(x, C=C, **Q2II)[0]
        print(f"\n C = {C:4.0f}: bound <= 1/2 at t <= {fmt(solve(f2, -1.0))},"
              f" <= 1 at t <= {fmt(solve(f2, 0.0))}")
        tot, terms = q2_model2(58.0, C=C, **Q2II)
        print(f"   at t = 2^58: total = 2^{tot:8.4f}")
        for n, v in terms.items():
            print(f"     {n:50s} 2^{v:10.2f}")
    print("\n 5b. Conditional composed form (Q2-comp open), knowledge soundness, k_c = 6:")
    for C in (80.0, 24.0):
        fa = lambda x, C=C: theorem_A_II_KS(x, C=C)[0]
        half, one = solve(fa, -1.0), solve(fa, 0.0)
        tag = "" if C == 80.0 else "  (PROVISIONAL constant)"
        print(f"   C = {C:4.0f}: bound <= 1/2 at t <= {fmt(half)}, <= 1 at t <= {fmt(one)}{tag}")
        tot, terms = theorem_A_II_KS(58.0, C=C)
        print(f"     at t = 2^58: total = 2^{tot:8.4f}; lower-order FS terms 2^"
              f"{terms['FS (Q2-II)  4 x lower-order terms']:8.2f}")

    print("\n 5c. leanVM main (bc52cb9742, l15-report.md): Theorem Q2-II and conditional A_II")
    for C in (80.0, 24.0):
        tag = "" if C == 80.0 else "  (PROVISIONAL constant)"
        f2 = lambda x, C=C: q2_model2(x, C=C, **Q2II_MAIN)[0]
        tot, terms = q2_model2(58.0, C=C, **Q2II_MAIN)
        low = lse2([v for n, v in terms.items() if not n.startswith("lead")])
        print(f"   C = {C:4.0f}: Q2-II <= 1/2 at t <= {fmt(solve(f2, -1.0))}, <= 1 at t <= "
              f"{fmt(solve(f2, 0.0))}; lower-order terms at 2^58: 2^{low:8.2f}{tag}")
        fa = lambda x, C=C: theorem_A_II_KS(x, C=C, ks=LEANVM_MAIN, q2=Q2II_MAIN)[0]
        print(f"            A_II  <= 1/2 at t <= {fmt(solve(fa, -1.0))}, <= 1 at t <= "
              f"{fmt(solve(fa, 0.0))}{tag}")

    print("\n 5d. Theorem A_II, direct route (draft section 7.9), knowledge soundness, 6 trees + IV:")
    for mode, label_m in (("delta", "as proved, d = 2^-40"), ("two", "d = 1 (coefficient 2)"),
                          ("cdhz", "Thm 11.3 coefficients (4)")):
        print(f"   {label_m}")
        for label, ks, q2p, le in (("ca09ce81", LEANVM, Q2II, -125), ("main bc52cb9742", LEANVM_MAIN, Q2II_MAIN, -128)):
            for C in (80.0, 24.0):
                tag = "" if C == 80.0 else "  (PROVISIONAL constant)"
                fd = lambda x, C=C, ks=ks, q2p=q2p, le=le, mode=mode: theorem_A_II_direct(
                    x, C=C, q2=q2p, ks=ks, log_eps=le, mode=mode)[0]
                print(f"     {label:16s} C = {C:4.0f}: <= 1/2 at t <= {fmt(solve(fd, -1.0))},"
                      f" <= 1 at t <= {fmt(solve(fd, 0.0))}{tag}")
    tot, terms = theorem_A_II_direct(58.0, C=80.0, q2=Q2II_MAIN, ks=LEANVM_MAIN, log_eps=-128)
    print(f"   main, C = 80, as proved (d = 2^-40), at t = 2^58: total = 2^{tot:8.4f}")
    for n, v in terms.items():
        print(f"     {n:44s} 2^{v:10.2f}")

if __name__ == "__main__":
    main()
