# Independent review of draft v0.11 (new), §8.2: Theorem C_II

Scope: `theoremC_II_recursion_section8.2.md` in full, with §7.8 and §7.9 of
`leanvm_pq_soundness_theoremA_v0.10.md` (lines 863 to 1134) as background, plus §8
(lines 1136 to 1151) for what §8.2 replaces. CDHZ line numbers refer to
`/Users/aria/Desktop/2025-2166.md` (ePrint 2025/2166, the same file the prior review
used, confirmed by cross-checking several of its line citations). Scripts:
`theoremC_II_bounds.py`, run with `python3 -I theoremC_II_bounds.py
<path-to>theoremA_bounds_v0.10.py`; and `theoremA_bounds_v0.10.py`, the base module it
imports and reuses (`theorem_A_KS`, `q2_model2`, `theorem_A_II_direct`,
`log_kappa_com`).

## Result

**Theorem C_II is sound as a paper proof.** I found no Critical or Major finding. The
central move — run §7.9's hybrids once for the whole tree, so that *all* $N$
extractions happen strictly after $A$'s queries finish, and then apply Zhandry's Lemma
5 **once**, with $N\,V_g$ replayed pairs, instead of $N$ separate times — is correctly
executed:

- **(a) Each per-node offline reduction is a valid Def. 7.3(4) adversary, and no
  Keccak-256 query follows any extraction in $G_2^{T\prime}$.** The per-node reduction
  (§8.2, the "Offline extractability" bullet) matches Construction 11.13 exactly as
  §7.9 adapted it, with the earlier $i-1$ nodes' extractions folded in as extra
  $U_{\mathsf{MultiExtract}}$ queries (within Def. 7.3(4)'s own mass budget) and their
  checks replayed locally against a held compressed $g$ and the fixed $h$. Because the
  hops are applied **in order** $u_1,\dots,u_N$, and "drop every $b_{VC}$" is applied
  **after** every node's $\kappa_{\text{extract}}$ hop (the order review M1 of
  `independent-review-7.8-7.9.md` required for one node), the win condition of
  $G_2^{T\prime}$ ends up depending only on $A$'s final database: no checker, verifier,
  or decider makes a Keccak-256 query afterward. I verified this holds for the
  tree-level decider too (finding m2 below is about how clearly the draft says so, not
  about whether it is true).
- **(b) The one-swap norm bound $N q_V\sqrt{\kappa_{\text{com}}}$.** Moving each
  $E(u_i)$ past only $V(u_i)$'s own $q_V$ queries (never past another node's
  operators) is $N q_V$ independent elementary commutations, each costing
  $\sqrt{\kappa_{\text{com}}}$ by Def. 7.3(2) exactly as in §7.9's single swap; the
  norm differences add by the triangle inequality, and $\kappa_{\text{com}}$ taken at
  the game's total query count bounds every one of them (it is monotone in the query
  bound). The $(1+\delta)/(1+1/\delta)$ conversion reproduces the theorem's
  $(1+1/\delta)N^2q_V^2\kappa_{\text{com}}$ term exactly.
- **(c) $P^{(1)}$, Lemma D(2) and Lemma F(H) need no single-statement assumption.**
  §7.8's definitions (a $D$-valid prefix, $P^{(1)}$) already quantify over "a partial
  replay (statement and moves)" generally, so $P^{(1)}$ was never statement-specific.
  The one place a genuinely *cross*-statement fact is needed is Lemma D(2)'s
  uniqueness claim (at most one valid prefix per recorded start), whose proof
  recursion can now terminate at two **different** nodes' seed blocks; §8.2 closes
  this with "seeds of different statements differ" so the recursion cannot reach a
  shared seed, forcing a tangle instead — a correct and necessary fix (see finding m1
  for a gap in how it is sourced). Given that, Lemma F(H)'s live-tuple count stays
  bounded by $|D_g|$ **globally** (not per node), which is exactly why $I_H$ keeps
  Theorem A_II's form with $q$ in place of $t+V_g$, instead of gaining a factor of $N$.
- **(d) "Root accepts ∧ root false" ⟹ $\bigcup_u F_u$.** The argument is a tree
  induction compressed into one paragraph: no $F_u$ anywhere plus the root accepting
  gives $w_{u_1} \in R_{u_1}$ (no $F_{u_1}$), which by H_rel's definition of $R_{u_1}$
  forces $b_c = 1$ for every child $c$ named in $w_{u_1}$; repeating down the tree
  (terminating by (depth)) puts every reached node's witness in its own relation, and
  "aggregation is sound classically" then gives the root statement. The contrapositive
  is the claimed inequality. I checked this is correct as an induction, modulo stating
  it as one rather than spelling out the recursion (stylistic, not a finding).

**Every quoted number reproduces.** Running the script against the committed base
module reproduces the §8.2 table (all 4 rows, both $C=80$ and $C=24$ columns), the
fan-out-16 restatement, the depth-8/9 loss figures, the $t=2^{58}$ term breakdown, and
the $N=1$ check against `theorem_A_II_direct` (difference $0$). Details below.

## Findings

### Critical

None.

### Major

None.

### Minor

**m1. Cross-statement injectivity is invoked but not tagged, and only half-stated
(line 63).**
- **What's there.** "Seeds of different statements differ (`seedBlock_injective`), and
  all of them have capacity 0, so $s_0 = 1$." This fixes Lemma D(2)'s proof (§7.8,
  lines 938 to 943) at the one place its recursion needs **cross**-node injectivity:
  two different nodes' prefixes that "agree up to" a shared entry must eventually
  disagree at the seed, or else they'd force the same seed block for two different
  statements.
- **What's missing.** Every comparable claim elsewhere in the draft carries a [V] or
  [I] tag (e.g. §7.8 line 880, line 986, line 999). This one does not say whether
  `seedBlock_injective`, as actually stated in the Lean development behind §7.8/§7.9,
  is already proved for inputs from two different statements, or only within one
  statement's own parse (which is all the single-proof setting of §7.8/§7.9 ever
  needed). The companion fact Lemma D(2)'s proof also uses — `absorbGroup_injective`
  — is not discussed at all for the cross-statement case, even though the same
  "agree up to it" recursion in line 941 needs it too (two different nodes' entries
  with the same run and the same role must force the same parse, which is what rules
  out them being distinct non-seed prefixes that happen to coincide).
- **Fix.** Tag the "seeds of different statements differ" sentence [V] or [I], and add
  one sentence on `absorbGroup_injective`'s cross-statement scope (plausibly true,
  since it is a fact about the fixed absorption/parse structure, not about which
  statement labels the bytes — but the draft should say this explicitly rather than
  leave it implicit). This does not move any number; it is a soundness-proof gap, not
  a numerical one.

**m2. The tree-level decider's queries are described three different ways, which
could read as a contradiction of (a) (lines 21, 32, 54 to 57, 99).**
- H_rel (line 21) says a node's decider "runs the verifier $V^{f,H}$ on each child."
  Read literally, that is a fresh Keccak-256 query per child.
- The game (step 3, line 32) instead writes "$b_c = 1$ for each child $c$" — reusing
  the bit already computed in step 2, not re-running $V$. This is the reading that
  makes (a) true: by the time $G_2^{T\prime}$ is reached, step 3 makes no fresh query
  at all.
- The "[I] side points" bullet (line 99) then says "the deciders' own queries would
  add $N q_D$, which moves no number" — which sounds like the deciders *do* make fresh
  queries after all.
- These are reconcilable (the $Nq_D$ remark is about the **intermediate** hybrid at the
  swap step, before the $\kappa_{\text{extract}}$ hops have removed the per-node BCS
  decider's own Keccak-256 queries — not about $G_2^{T\prime}$, where step 3's
  tree-level check is pure reuse of recorded bits), but the draft never says this, and
  a reader checking exactly the property (a) asks about could easily conclude from line
  21 and line 99 together that $G_2^{T\prime}$'s decider still queries $H$.
- **Fix.** One sentence stating explicitly that (i) step 3's $b_c = 1$ check is a reuse
  of step 2's recorded bit, never a fresh query, in every hybrid including
  $G_2^{T\prime}$; and (ii) the $Nq_D$ at line 99 is about the per-node BCS decider
  (CDHZ's own committed-relation check, §7.9's "the decider checks the two committed
  relations"), present only up to the point its own $\kappa_{\text{extract}}$ hop
  removes it, which is why it must be accounted for in the swap's $\kappa_{\text{com}}$
  argument but not in $G_2^{T\prime}$'s win condition.

**m3. $\ell$'s scaling with $N$ is never discussed (not in the draft; $\eta$'s formula,
line 73).**
- §7.9 (line 1090, and review m10 of `independent-review-7.8-7.9.md`) sets
  $\ell \le 2^{40}$ for *one* proof's contexts, noting the bound is robust up to
  $\ell = 2^{60}$. §8.2's "[I] side points" (line 97) explicitly carries over this
  side point from Theorem A_II without re-examining it, but the tree setting has $N$
  times as many (round, context, move) tuples (one set per node), so the natural
  count is $\ell + \log_2 N$, not $\ell$ unchanged. The script (`theoremC_II_bounds.py`
  line 40, default `log_ell=40`) keeps $\ell$ fixed at $2^{40}$ regardless of $N$.
- **Checked, and harmless.** I re-ran `theorem_C_II` at $d=3,\,b=32$ ($N=33{,}825$,
  $\log_2 N \approx 15.05$) with `log_ell` set to 40, 56, 60, 70 and 80: the bound
  stays at $2^{60.84}$ in every case (the square-root dependence on $\ell$ makes this
  term negligible at any of these values, exactly as review m10 found for Theorem
  A_II). So this does not move any number quoted in §8.2.
- **Fix.** Add one line to the "[I] side points" list: "$\ell$ is kept at $2^{40}$,
  unscaled by $N$; the natural count would be $\ell + \log_2 N$, but the bound is
  robust to $\ell$ up to $2^{80}$ even at $N = 33{,}825$ (checked), so nothing moves."
  This is a one-line addition, not a correction.

## Steps checked and found correct

- **The hybrid algebra reproduces the displayed theorem exactly.** Chaining the swap
  ($(1+\delta)\Pr[G_0^{T\prime}] + (1+1/\delta)N^2q_V^2\kappa_{\text{com}}$), the $N$
  offline/correctness hops ($+\,N(2\kappa_{\text{offline}}+\kappa_{\text{extract}})$,
  additive over nodes by the standard telescoping hybrid argument), "winning implies
  the bad part," and Zhandry + Cor. 5.8 with the averaging over $h$, gives precisely
  the displayed Theorem C_II, term by term.
- **$N=1$ is exactly Theorem A_II.** Substituting $N=1$ collapses $N^2q_V^2 \to q_V^2$,
  $N(2\kappa_{\text{offline}}+\kappa_{\text{extract}}) \to
  2\kappa_{\text{offline}}+\kappa_{\text{extract}}$ and $q=t+NV_g\to t+V_g$, matching
  §7.9's Theorem A_II verbatim. Confirmed by the script (difference $0$ at five query
  sizes and both constants).
- **The central batching insight.** Because $G_2^{T\prime}$ has no Keccak-256 query
  after $A$ (property (a)), the whole tree's reduction can be packaged as one
  $t$-query adversary that outputs $N V_g$ replayed $(g\text{-query}, \text{answer})$
  pairs **all at once**, right after $A$ stops. That licenses one application of
  Zhandry's Lemma 5 with $N V_g$ pairs (giving the $\sqrt{NV_g/\Sigma}$-type term that
  appears **linearly** in $NV_g$ in the final bound), instead of $N$ separate
  applications with $V_g$ pairs each (which would cost $O(N\sqrt{V_g/\Sigma})$, a
  factor of roughly $\sqrt N$ worse, before even reaching the union bound's separate
  problem of $N$ full leading terms). This is the mechanism by which $\kappa^*$'s
  coefficient stays $C(q+1)(t+NV_g)$ rather than gaining a factor of $N$, and it is
  stated correctly in the "Zhandry, then Cor. 5.8" section (lines 65 to 70).
- **The "[I] side points" accounting of query counts (lines 97 to 99)** is honest and
  consistent with the precedent set by `independent-review-7.8-7.9.md`'s findings m6
  and m7 (the draft is conservative — e.g. keeping $2\kappa_{\text{offline}}$ rather
  than the $\kappa_{\text{offline}}$ that Lemma 11.12's own slack would allow — in the
  same places it was conservative before).
- **$\eta$'s substitution $T_g \to q$ in the averaging step (line 70)** matches
  `q2_model2`'s internal computation when the script sets `log_v_g = log2(N*V_g)`
  (so its internal $T = t + N V_g = q$) and then extracts only the cycle/link/
  concentration terms, discarding `q2_model2`'s own lead and Zhandry terms (which
  `theorem_C_II` recomputes itself with the right prefactors). No double-counting.
- **$I_H$'s formula** ($((k_c+1)q+2t)/2^\sigma$, line 74) matches the script's
  `log_I_H` exactly, and is the direct, unscaled carry-over of Lemma F(H) once (c) is
  granted — $|D_g|$ stays bounded by $q$ regardless of $N$.
- **$\kappa_{\text{online}}$ is correctly absent.** Theorem C_II, like Theorem A_II,
  has no $\kappa_{\text{online}}$ term; both route "online extraction" through the
  $tI_H$ partition term instead, and the script's filter (`"VC extract"`, `"VC
  offline"`, `"VC commute"` only, never `"VC online"`) matches this.

## Numbers (script run)

Ran `python3 -I theoremC_II_bounds.py theoremA_bounds_v0.10.py`. All of the following
reproduced exactly:

- **Sanity check:** $N=1$ vs. `theorem_A_II_direct`, largest difference $0.00\times10^0$
  bits, at five query sizes and both $C=80,24$.
- **Main table** (§8.2 lines 78 to 83), fan-out 32, $C=80$: C_II $60.84$ at every
  $d=0,1,2,3$; union×A_II $60.84/58.32/55.82/53.32$; union×A_I $59.84/57.32/54.82/
  52.32$. $C=24$: C_II $61.71$ at every depth. All eight quoted figures match.
- **Fan-out 16** (line 85): union×A_II $58.80/56.79/54.79$, union×A_I
  $57.80/55.79/53.79$ at $d=1,2,3$. Matches.
- **Depth-8/9 loss** (line 86): $0.002$ bits at $d=8$ ($NV_g=2^{51.05}$), $0.053$ bits
  at $d=9$ (quoted as "0.05"). Matches.
- **Term breakdown at $t=2^{58}$, $d=3$, $b=32$, $C=80$** (lines 87 to 93): leading
  $2^{-5.68}$, $N\times$ Merkle offline $2^{-56.63}$, Merkle flips $2^{-72.51}$,
  commutation $2^{-93.31}$, $\eta$ $2^{-106.44}$, and every other term below $2^{-200}$
  (VC extract $2^{-203.95}$, VC offline (qs term) $2^{-220.87}$, bad-$h$ $2^{-576}$,
  Zhandry $2^{-1515.95}$). All match exactly.
- **§8's old safe-form restatement** (line 109, "$N_d=(32^{d+1}-1)/31$, giving
  $57.32/54.82/52.32$"): matches the script's union×A_I column at $d=1,2,3$.

I did not find a discrepancy between any quoted figure and the script's output.

## What I verified and what I infer

**Verified against the text:**
- every CDHZ statement I cite above (Def. 7.3 in full, at `2025-2166.md` lines 3227 to
  3317), and that its line numbers in the earlier review's file are consistent with
  this copy;
- the draft's text at the cited lines, and the hybrid algebra against the displayed
  theorem, term by term, by hand;
- the script's formulas against the theorem's displayed formula, and my own runs of
  its functions (the $N=1$ check, the $\ell$-robustness check in m3).

**Inferred (my judgment), and the basis for each:**
- that $G_2^{T\prime}$'s win condition genuinely has no post-$A$ Keccak-256 query,
  given the stated order of hops (finding m2 is about how clearly this is argued, not
  about whether it is true — I believe it is true);
- that `seedBlock_injective` and `absorbGroup_injective` extend across statements, as
  is needed for (c) (finding m1 — I did not check this against the Lean source, which
  is out of this review's stated scope; I infer it is plausible because both facts
  describe a fixed, statement-agnostic parse, but the draft should say so and tag it);
- that $\ell + \log_2 N$ rather than $\ell$ is the "correct" count, though it moves no
  number either way (m3).

**Not checked** (consistent with the task's scope): the Lean formalization; CDHZ
material beyond Def. 7.3 and the background already covered by
`independent-review-7.8-7.9.md` for Def. 6.5, Lemma 6.6, Def. 10.3 and Thm. 10.6
(§8.2's "why the union bound loses" section only restates §8's pre-existing framing,
it does not add a new claim there); the Lean sources behind [V]-tagged facts in §8.2
itself (the one-guest-program claim, `MAX_RECURSIONS = 32`, `NodeStatement`'s shape).

## If a step needed to fail, which one and what would survive

Per the task's fallback: no step failed. If (c)'s cross-statement injectivity (m1)
turned out false in the Lean development, the failure would land at Lemma D(2), and
the fix is local: add a hypothesis that distinct nodes' statements have distinct seeds
(trivial to arrange, since the seed can absorb a node index) and re-derive Lemma D(3)
unchanged. Nothing else in §8.2 depends on m1, and no number in the table would change,
since $s_0$ is already counted by capacity, not by seed value.
