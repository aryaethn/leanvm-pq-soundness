# Independent review of draft v0.10, §7.8 (Theorem Q2-II) and §7.9 (Theorem A_II)

Scope: draft lines 859 to 1113, with §2.3, §6.5 (O4, Def. 7.3', Lemma 8.8') and §6.6 as background. CDHZ line numbers refer to `cdhz_2025-2166.md`. Script: `theoremA_bounds_v0.10.py`, run with `python3 -I`.

## Verdict

**Theorem Q2-II is sound as a paper proof.** I found no error in its quantum steps:
- fixing h as in CDHZ Lemma 6.7;
- Zhandry's lemma with V_g pairs;
- Cor. 5.8 and Cor. 5.6 with the h-interface commuting with M;
- the Cauchy-Schwarz count over the steps that touch g;
- the averaging over h.

The classical lemmas are used within their hypotheses. There are three small slips, none of which affects the numbers (finding m8). The one parameter issue is at the `main` pin (m7).

**Theorem A_II holds with coefficient 2 once one gap is closed.** Hybrids G1 and G2 are specified loosely. If they keep the Merkle checks, as CDHZ's G2 does, then H-queries come after E's single U_MultiExtract query. In that case "the win event of G2 reads the final extraction" is false, and step 2 of the proof fails (finding M1). The fix is to drop the VC checks from the win predicates of G1 and G2. That is allowed, it costs nothing, and it makes the numbers slightly better.

With that fix, the rest of the direct route checks out:
- the swap G0 to G0';
- the offline and correctness reductions with g and h simulated locally;
- Lemma E and both halves of Lemma F;
- Cor. 5.8 on a partition of joint databases that is not monotone in D_VC.

The coefficient 4 follows trivially from the coefficient 2. It is not an independent hedge, though, because it rests on the same joint-partition bound (m4). I found no Critical finding.

## Findings

### Critical

None.

### Major

**M1. G1 and G2 are underspecified. Under CDHZ's G2, "win implies D_final ∈ P^(1)" fails.**
- **Draft location.** Lines 1044 to 1049 (G1 and G2), line 1055 ("The win event of G2 reads the final extraction, which is the extractor's"), and lines 1069 to 1072 (steps 2 and 3, with q := t + V_g + q_V and H-mass t + q_V).
- **What is wrong.** In G0', E's U_MultiExtract query is placed before the verifier's q_V Keccak queries. G1 is described as "the verifier checks the opened answers against the extracted strings instead of H ... as in Lemma 11.12". CDHZ's matching hybrid (their G2, after Lemma 11.12) keeps b_VC, the Merkle checks against O_std. The committed-relation decider also makes H-queries (q_D) after E.
  - If any of these H-queries remain in G2, D_VC can change after the extraction Π that the win predicate uses. Cor. 5.8 measures the partition at the end, with the final D_VC. So a win need not put D_final in P^(1).
  - The draft's own count includes the verifier's H-steps: q contains q_V, and the H-mass is t + q_V. That suggests such queries are present in the algorithm being analysed.
- **CDHZ text.**
  - Line 6016 (G2): "Output b_idx = 1 ∧ b_q = 1 ∧ b_VC = 1 ∧ ...". G2 keeps the VC checks.
  - Lines 6240 to 6241: "VC checks are performed after MultiExtract in the adversary".
  - Line 5935 (G0) includes the decider "0 ← D(cx, cw)", which queries O_std.
- **Suggested fix.**
  1. Define G1's win as "the IOR verifier accepts with answers Π_i[Q_i] and the decider rejects", with no b_VC. This is valid because Pr[G0'] ≤ Pr[G1 with b_VC] + Pr[b_VC = 1 ∧ ∃i Π_i[Q_i] ≠ ans_i], and dropping the conjunct b_VC only increases Pr[G1].
  2. After the κ_extract hop, drop the decider's VC check too.
  3. State explicitly that in G2 no H-query follows E's U_MultiExtract query, so D_VC,final is the extraction database. Then q = t + V_g and the H-mass is at most t, so the bound only improves.
  - Alternative: keep the checks, and add a term for "the claim's tuple extraction changes after U_MultiExtract". This is at most q_V times the H-flip count.

### Minor

**m1. Two-sided H-instability is not stated (Lemma F(H), lines 1061 to 1064).**
- The joint P^(1) is not monotone in D_VC: an H-query can also destroy an escape. So Cor. 5.6 needs flip(P^(1) → P^(2)) under H as well as flip(P^(2) → P^(1)).
- CDHZ Def. 5.3, line 1782, defines I as "max_i flip(P^(i) → ∪_{j≠i} P^(j), t)", that is, a maximum over all parts.
- Lemma F(H)'s argument ("the partition changes only if a live tuple's extraction changes") does cover both directions. Say so.
- This also answers the question about removal and overwrite. Lemma 5.9's proof handles |D − x⟩ and |D − x + [x ↦ u]⟩ through the base database D' (CDHZ lines 2170 to 2195). So Def. 5.2's add-only flip is enough once it is maximised over both parts.
- Under g no extra work is needed: for fixed D_VC, P^(1) is monotone in D_g (Claim 1 carries over).

**m2. The adversary's own U_MultiExtract queries are not accounted for (lines 1070 to 1072).**
- CDHZ's adversary has access to U2 = U_MultiExtract (Thm. 11.3, lines 5553 to 5555: "U1 := (O_std,i) ..., U2 := U_MultiExtract").
- These queries contribute nothing, because [U_MultiExtract, M] = 0: both are diagonal-controlled on D_VC, U_MultiExtract writes only to Y, and M writes only to B. State this, together with the fact that such steps have a_j = 0 in the Cauchy-Schwarz count.

**m3. The set of live prefixes must not depend on D_VC (lines 1061 to 1063).** [I]
- Lemma F(H) assumes that the parse of D_g-valid prefixes depends only on (D_g, h).
- §6.5(j) (lines 675 to 678) says the bytecode length is read from the IV's extraction. If any group shape (extra blocks or m_i) depends on the bytecode length, the parse depends on D_IV.
- Either add to (shape) that shapes depend only on absorbed data (the IV, not the bytecode), or note in Lemma F(H) that an IV-class flip may also change the live set. That case is still bounded by (|D_g| + 2|D_VC|)/2^σ, so no number moves.

**m4. The coefficient-4 headline is not an independent hedge (line 1079).**
- The "headline form" uses the same direct FS bound (Lemmas E and F). Thm. 11.3 cannot be used as a black box (lines 1020 to 1023).
- So the headline protects only against an error in the hybrid bookkeeping, not against an error in the joint-partition argument. Say this where the headline is chosen.

**m5. The coefficient 2 is not tight (line 1078).**
- Replace (√a + √b)² ≤ 2a + 2b by (1+δ)a + (1+1/δ)b with δ = 2^-40.
- At `main`, C = 80, t = 2^58: the q_V²κ_com term becomes 2^-123.4 (from 2^-162.4), and the rest of the bound is multiplied by 1 + 2^-40.
- I recomputed this with the script's functions: "≤ 1" moves from 2^60.34 to 2^60.84. This is optional.

**m6. The k_c convention differs between the script and the theorem.**
- The theorem (lines 1063 and 1077) counts k_c Merkle roots plus the IV, which is 7 at k_c = 6.
- `theorem_A_II_direct` uses (k_c + 1) with k_c = 7, which already includes the IV, so it counts 8 roots per tuple (script line 334).
- This is conservative: the H-flip term is 2^-71.36 against 2^-71.51 with k_c = 6.
- The script's offline term also keeps CDHZ's query count (2t+1)², although the modified reduction makes about t queries. That is conservative too.
- Lemma 11.12's factor 2 on κ_offline (CDHZ lines 7156 to 7168) is also conservative here: F2 is vacuous at n'_y = 0, so κ_offline once would do.

**m7. L at `main` and the choice M = 2^24 (lines 874, 929 and 992; script `Q2II_MAIN`).**
- **What is wrong.** Claim 2 requires L ≥ m_i − 1 + absorbMax for every i. At `main` the draft sets L = 33 = m_max − 1. That meets the hypothesis only if absorbMax = 0, or if the hypothesis is restated as "L ≥ the longest zero-rate run". The draft does not state absorbMax at `main`.
- **Why it matters.** With M = 2^24 the bound is very sensitive to L. With the script's q2_model2 at t = 2^58:

  | L | Total bound |
  |---|---|
  | 33, 34, 64 or 100 | 2^-5.68 |
  | 150 | 2^195 (the p_tree term blows up) |

- **Suggested fix.** State absorbMax, and either set L = m_max − 1 + absorbMax or use M = 2^40 at `main`. With M = 2^40 the bound is robust to L up to 2^13, and the concentration term stays near 2^-105 in A_II.

**m8. Small points in Lemma C and step 6 (lines 909 to 916 and 968).** None of them is numerically relevant.
- (i) The bounded-differences step is argued for a one-point change. The multi-point statement needs a direct argument: if the first m−1 orbit points of c under h avoid Δ, then Ψ_h(c) = Ψ_{h'}(c). So the affected c lie in ∪_{c*∈Δ} T^h_{m−2}(c*), and only h ∈ 𝒴 is needed. The claim is true as stated.
- (ii) Absorbing 2p(β_B + m²/(2ρ)) + pM into 2pM needs M ≥ 2 + m²/ρ. The theorem says M ≥ 1, but it is vacuous for small M anyway.
- (iii) In step 6, a cost of p_tree + 2^-λ assumes the good event is the one from Lemma C's proof, 𝒴 ∩ {all extensions concentrate}. Taking a union of the statements of Lemma B and Lemma C would give 2p_tree + 2^-λ.

**m9. G0 omits the decider (lines 1039 and 1049).**
- G0's win in CDHZ (line 5935) is "0 ← D(cx, cw) ∧ 1 ← D(cx', cw')", and the decider makes H-queries after E.
- Say that these queries follow E in G0 and disappear at the G1 → G2 step (κ_extract, CDHZ Lemma 11.14, lines 7221 to 7226).

**m10. Stale or inconsistent status text.**
- Line 996 still says §7.9 has "four [I] steps", while lines 1100 to 1104 say they are closed.
- Line 1099 says "every step proved here or [V]", but step 4 (line 1073) keeps ℓ ≤ 2^40 [I].
- ℓ may be larger if the contexts carry every IOR codeword (up to ℓ_max = 2^34 symbols each). The η term scales as √ℓ, so even ℓ = 2^60 leaves it near 2^-111. Harmless, but mark it [I].

**m11. Wording of Q2-II-K (lines 970 to 975).**
- "Doomed read as KState = 0" is loose. The predicate actually used is CDHZ's R_RRBR: "∃w: KState(tr, E_RRBR(tr‖vr, w)) = 0 ∧ KState(tr‖vr, w) = 1" (lines 2982 to 2998). The proof of the flip is correct: it uses Def. 3.5's prover-move clause (lines 1492 to 1493) together with the extractor chain.
- The standalone statement puts the IOR strings in the claim, while its numbers (V_g ≤ 2^13) assume the duplex absorbs only roots and scalars. Note that Q2-II-K is used only through §7.9.

**m12. "MultiExtract mass w_ME + 1" (line 1047).**
- The +1 comes from Construction 11.13 step 5 (CDHZ line 6857), whose only purpose is to feed tdm to the FS queries in step 6.
- The modified reduction does not need that query. Harmless.

## Steps checked and found correct

**§7.8 (Theorem Q2-II)**
- **Fixing h and compressing only g.** This mirrors CDHZ Lemma 6.7, where the other oracles are fixed classical functions (lines 2616 to 2637). g and h are independent, so Pr = E_h[Pr | h].
- **Step 3 (Zhandry with V_g pairs).** It agrees with the draft's §2.3 statement of Zhandry's Lemma 5, and with CDHZ Lemma 6.8, which is the case k = 1 (lines 2686 to 2700).
- **Step 4 (Cor. 5.8 with Cor. 5.6).**
  - The interface index is in superposition, as Def. 6.1 allows ("If X can be parsed as (i, x)", line 2521).
  - [P O_h P, M] = 0.
  - Cauchy-Schwarz over the steps with a_j ≠ 0 gives T_g (CDHZ lines 2010 to 2022), and TotalMass(g) ≤ T_g.
  - The empty database is in P^(2), and P_size commutes with Q.
  - The final CNOT step contributes 0.
- **Step 5 algebra.** It matches the end of Lemma 6.7 (lines 2775 to 2777).
- **Lemma C concentration.** The Combes parameters are right: c_i = M/ρ, Σc_i² = M²/ρ and c̄ = M. So are the choice of ε for failure 2^{-ℓ-λ}, the bound m_B ≤ (β_B + m²/2ρ)(1+2p), and charging h ∉ 𝒴 once.
- **Lemma D(3), re-derived.** The flip is at most ε_h + ρ_cyc + (|D|(L+1) + s_0 + |D| + 1)M_h/ρ, and the case split is complete.
- **Lemma B arithmetic.** Markov's inequality with ln(1 + 1/(2L)) ≥ 1/(2L+1), then the union bound over j and c.
- **Step 6 averaging.** Linear in I, and E[ρ_cyc] ≤ L(L+1)/(2ρ), apart from the caveat in m8.
- **Q2-II-K.** A failing w_0 together with an accepting w_k = w' yields an R_RRBR flip at some round (Defs. 3.5 and 3.6, lines 1485 to 1514).

**§7.9 (Theorem A_II)**
- **Black-box obstruction.** Construction 11.9 step 2c and Def. 7.2 read tic from the query register (lines 5856 to 5865 and 3194 to 3197).
- **G0 → G0'.**
  - Def. 7.3(2) gives ‖Ψ − Ψ'‖² ≤ κ_com per swap (lines 3238 to 3255). The norm errors add linearly through later unitaries.
  - O_g, O_h and U_MultiExtract act on disjoint registers, so they commute exactly. Def. 7.3(2) still applies with g simulated inside A.
  - The result Pr[G0] ≤ 2Pr[G0'] + 2q_V²κ_com is CDHZ's Eq. (9) hop (lines 6210, 6240 to 6243 and 6301).
- **G0' → G1 (offline).**
  - Construction 11.13 with steps 2(c), 5 and 6 replaced by local simulation is a valid Def. 7.3(4) adversary (lines 3283 to 3315).
  - W = ∅ puts every check after MultiExtract, which matches G0'.
  - The superposed oracle index is handled as in Construction 11.13's "controlled on the oracle index" (line 6834).
- **G1 → G2 (κ_extract).** Lemma 11.14's reduction applies unchanged (lines 7171 to 7260).
- **Coefficients.** CDHZ's 4 is 2 for the swap times 2 for the online hop (lines 6292 to 6301 and 6312). The direct route makes only the first hop, so Pr[G0] ≤ 2(Pr[G2] + 2κ_off + κ_ext) + 2q_V²κ_com is correct bookkeeping.
- **Lemma E.** M and O_g are block diagonal over D_VC (and M and O_H over D_g), and Cor. 5.6 applies in each block.
- **Lemma F(g).** For fixed D_VC, each B is a fixed set of density at most κ*, and Lemma D(3) carries over.
- **Lemma F(H).** The counts are (k_c|D_g| + 2|D_VC|)/2^σ for a Merkle-class query and (|D_g| + 2|D_VC|)/2^σ for an IV-class query. This uses Lemma 8.6 and at most |D_g| live tuples, by Lemma D(2).
- **Prefix consistency.** It holds by Def. 7.1(2) (lines 3173 to 3175).
- **Zhandry for g only.** Zhandry's lemma is needed for g alone. The win event depends on D_VC only through extraction, so no H-recording is needed.
- **Cor. 5.8 on a non-monotone joint partition.** Cor. 5.8 needs only Init ∈ Q and P commuting with Q (lines 1955 to 1966). Thm. 5.4 holds for every partition (line 1789).
- **"No extraction at query time".** Every change of a live tuple's extraction is a transition of the joint database, charged by I_H at whatever time it happens. An adversary gains nothing from KState being judged with the current extraction, beyond I_H. The only timing constraint is at the end of the game (M1).

**Numbers (script run)**
- **§7.8** (lines 984 to 992):
  - lead 2^-2.68, concentration 2^-114.44, links 2^-342.68, cycles 2^-428.68, the rest at most 2^-576;
  - ≤ 1/2 at 2^58.84 (C = 80) and 2^59.71 (C = 24);
  - A_II 58.34 and 59.21, extra FS terms 2^-112.44;
  - `main`: 2^60.84 and 2^61.71, lower-order terms 2^-130.44, A_II 59.84 and 60.71.

  All reproduced.
- **§7.9 table** (lines 1084 to 1087), all eight entries reproduced:

  | Pin | As proved, C = 80 | As proved, C = 24 | Headline, C = 80 | Headline, C = 24 |
  |---|---|---|---|---|
  | `main` | 60.34 | 61.21 | 59.84 | 60.71 |
  | `ca09ce81` | 58.84 | 59.71 | 58.34 | 59.21 |

- **§7.9 breakdown** (lines 1089 to 1094): lead −4.68, offline −70.68, I_H −71.36, η −121.44, the rest below −160 (commute −162.40). Reproduced.
- **`theorem_A_II_direct` against the displayed theorem.** These match: the factor 2 on the FS lead, η, H-flips, Zhandry and bad-h terms; 2κ_extract; 4κ_offline; 2q_V²κ_com unscaled; the online term dropped; I_H = ((k_c+1)T_g + 2(t+q_V))/2^σ; ℓ = 2^40. The only difference is the k_c convention (m6).

## What I verified and what I infer

**Verified against the text:**
- every CDHZ statement and line I quote above;
- the draft's text at the cited lines;
- the script's formulas and printed output, plus my own runs of its functions: the L sensitivity in m7, the k_c = 6 variant in m6, and the δ variant in m5.

**Inferred (my judgment):**
- that the joint-partition argument is sound, and that the fix in M1 suffices;
- that the decider and verifier H-queries are the only post-extraction queries;
- that absorbMax at `main` may be nonzero (m7);
- that leanVM's group shapes might depend on the bytecode length (m3);
- that ℓ may exceed 2^40 (m10).

**Not checked:**
- the Lean formalization claims;
- the original texts of Zhandry (ePrint 2018/276) and Combes (arXiv 1511.05240): I relied on the draft's §2.3 summaries and on CDHZ Lemma 6.8, and used no network;
- protocol facts marked [V] from the code reports.
