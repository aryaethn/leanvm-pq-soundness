# Independent review of draft v0.11 (new), §8.3: Theorem C_I

Scope: `theoremC_I_recursion_section8.3.md` (sha256 `98ec8b27…6ee22`, committed at `fe3128a`) in full, read against
`leanvm_pq_soundness_theoremA_v0.10.md` §3, §4, §5, §6.5, §6.6 and §7.9, and against
`theoremC_II_recursion_section8.2.md` with `independent-review-8.2.md`. CDHZ line numbers refer to
`/Users/aria/Desktop/2025-2166.md` (ePrint 2025/2166): Cor. 5.8 at line 1955 (pp. 33 to 34), Def. 6.1 at 2514,
Def. 6.5, Lemma 6.6 and Lemma 6.7 at 2585 to 2780, Thm. 6.10 at 2941. Script: `python3 -I theoremC_I_bounds.py`
(sha256 `62a3df8a…28c79`), plus my own scratch checks (`rev83.py`, not committed) that import the same two modules.
Date of review: 2026-12-30.

## Result

**No Critical finding. One Major finding (M1), which changes a lower-order term and no printed number. Five Minor findings.**

The central new step, Step 3 (Cor. 5.8 run once per round, with two compressed interfaces $T_i$ and $H$ and the other
round oracles held fixed as classical functions), is **valid**. Details under "Step 3" below. The draft's own "check this
first" point (CDHZ do not state the combination of Lemma 6.7 and §7.9's Lemma E) is answered: the combination needs
nothing beyond Cor. 5.8 as stated (it is for any emulated oracle with any $k$ and any unitaries) and Lemma E's block
argument. What is wrong is the *summation* in Step 4, not Step 3.

**Every number quoted in §8.3 reproduces from the script** (all tables, the depth-8/9 losses, both term breakdowns, the
sensitivity line, the Everbit rows). No quoted number failed to reproduce. M1 says one of those reproduced numbers
(the Merkle-flip term, $2^{-65.03}$) rests on a summation that is not justified, and would read $2^{-62.86}$ once fixed.

## Findings

### Critical

None.

### Major

**M1. Step 4 uses $\sum_i |D_i| \le q$, which does not hold; $I_H$ is too small by a factor of about $V_T(k_c+3)/(k_c+1+2V_T)$
(line 55 and line 57, the theorem at line 66, `theoremC_I_bounds.py` lines 17, 22 and 65).**
- **What the draft does.** Lemma F_I(H) is stated per round: $I_H^{(i)} \le ((k_c+1)|D_i| + 2q)/2^\sigma$. Step 4 then
  sums over rounds, writing "$\sum_i |D_i| \le q$", so $\sum_i t\,I_H^{(i)} \le t\,(k_c+1+2V_T)\,q/2^\sigma$. The script's
  docstring says the union "pays Lemma 8.8''s $2q$ once per round, hence the $2V_T$"; the $(k_c+1)|D_i|$ part is summed as
  if it were one database.
- **Why it fails.** The round-$i$ game is a different experiment from the round-$j$ game: in it $T_j$ ($j \ne i$) is a
  fixed classical function and **has no database**. The relevant size bound is the one in Cor. 5.8's projector
  $P_{\text{size}}^{(q)}$ and in $I(P,q)$ (a maximum over databases of size at most $q$), and in round $i$'s game
  $D_i$ can reach size $q$, because every one of $B_i$'s $q$ steps may be a $T_i$-query. The fact "one query adds at most one
  entry to the *combined* database, so $\sum_i |D_i| \le \#\text{queries}$" is true in the one-experiment game where all of $T$
  is compressed, but that game is exactly the one §8.3 avoids (the joint partition has the tangle problem). Masses do not
  rescue it either: $\sum_i t_i \le t$ is a statement about *masses* (CDHZ's TotalMass), which is why the leading term is
  fine, but the instability $I_H^{(i)}$ is a maximum over database *sizes*, and a branch of the superposition can put all
  its queries on round $i$.
- **The correct per-round bound** is $I_H^{(i)} \le ((k_c+1)q + 2q)/2^\sigma = (k_c+3)q/2^\sigma$, summed over $V_T$
  rounds: $I_H = V_T\,(k_c + 3)\,q/2^\sigma$ in place of $(k_c+1+2V_T)\,q/2^\sigma$.
- **What moves.** Only the Merkle-flip term. At $t = 2^{58}$ ($C = 80$, $N = 1$ or $d = 3$): $2^{-65.03} \to 2^{-62.86}$. The
  leading term is $2^{-5.68}$. I re-solved the whole bound with the corrected $I_H$ (scratch script, patching only that
  term): every crossing is **unchanged to five decimals**: $60.83904$ at $d = 0$ to $3$, $60.83840$ at $d = 8$, $60.81856$
  at $d = 9$ ($C = 80$); $61.70752$, $61.70717$, $61.69633$ ($C = 24$); the sensitivity line (V_T = 800, 12,800, 65,536;
  $k_c$ = 6, 546) stays at 60.84. Everbit: crossing stays $90.33904$ at both $\sigma$ and $N = 1, 512$; the flip term at
  $t = 2^{90}$ moves from $2^{-225.0}$ to $2^{-218.2}$ at $\sigma = 512$ and from $2^{-33.0}$ to $2^{-26.2}$ at $\sigma = 320$.
  So at $\sigma = 320$ the term is not as negligible as the draft implies, though still far below the leading term.
- **Suggested fix.**
  1. Step 4: replace "$\sum_i |D_i| \le q$" by "in round $i$'s game $|D_i| \le q$ (every step may be a $T_i$-query), so
     $I_H^{(i)} \le (k_c+3)\,q/2^\sigma$"; and "$t_i$ the prover's $T_i$-queries" by "$t_i$ the mass of the prover's queries on
     $T_i$ (CDHZ's TotalMass), $\sum_i t_i \le t$" (see m3).
  2. Define $I_H := V_T\,(k_c+3)\,q/2^\sigma$ in Step 4 and in Theorem C_I; adjust the sentence in the TL;DR and the
     "Against Theorem C_II" bullet (the union adds a factor $V_T$ to $I_H$, not "$2V_T$ to its coefficient").
  3. Script: `log_I_H = log2(rounds * (k_c + 3) * q) - sigma`, and the docstring line 17 and 22.
  4. Update the quoted figure: Merkle flips $2^{-62.86}$ at $t = 2^{58}$ (one proof and $d = 3$). The sensitivity line and every
     table stay as printed.

### Minor

**m1. The sentence "Here $q$ counts the steps that can touch $T_i$ or $H$ (CDHZ p. 34 [sic]) ... queries to the fixed $T_j$ touch neither
database and commute with the measurement" (line 54) misdescribes Cor. 5.8, and the Status paragraph (line 121) overstates how
new the point is.**
- Cor. 5.8's multiplier is the total number of steps of $A$ (CDHZ line 1955 onward; Lemma 6.7's proof applies it with $q$ = all of
  $A$'s queries, including those to $f_{i \ne j}$). In round $i$'s game $B_i$ makes exactly $t + NV_T$ steps ($t$ prover
  queries plus $N V_T$ classical replays, of which $N$ go to $T_i$ and the rest to fixed $T_j$). So $q := t + NV_T$ is CDHZ's
  own count and no "only the steps that touch" refinement is used or needed.
- What the commutation of the fixed $T_j$ is for: their unitaries act on the $\mathcal X\mathcal Y$ registers only, so
  $[PU_jP, M] = 0$ exactly and they contribute nothing to Cor. 5.8's sum over oracles. That is also how Lemma 6.7's proof treats
  $U_{FO,i}$, $i \ne j$.
- **Fix.** Reword Step 3 along those lines, and soften "which a reviewer should check first" to say it was checked (this review).

**m2. Prefix-readability is used but not stated as a hypothesis (lines 35 and 37, with §3).**
- The relation in each $D_{VC}$-block is $R(\hat x, y)$ = "group $i$ flips $\mathsf{KState}$ on $y$ at the transcript that $\hat x$ determines".
  Making it a relation on $(\hat x, y)$ with fixed $T_{j<i}$ needs the earlier group inputs $\hat x_j$ to be *functions of $\hat x$*, so
  that $T_j(\hat x_j)$ can be read off. §3 requires only that $\mathsf{enc}$ be injective and determine $i$.
- Prefix-readability follows if $\mathsf{enc}$ is injective on tuples of every length (decode, truncate, re-encode), and for
  leanVM from H3 (`group_start_along`). So it is true where it is needed, but it is the property that distinguishes this
  setting from a transcript that absorbs a running digest of the history, and it should be a named hypothesis, in particular
  in Everbit point 1.
- **Fix.** Add to "Setting": "(prefix) for $j < i$, $\hat x_j$ is a function of $\hat x_i$ (injectivity of $\mathsf{enc}$ on tuples of all lengths; for leanVM, H3)".

**m3. Wording in Step 4 and Lemma F_I about $t_i$, and the expectation over the fixed $T_j$ (lines 55 and 54).**
- A quantum query can have mass on several rounds, so "$t_i$ the prover's $T_i$-queries ($\sum t_i \le t$)" must be "the total mass
  on $T_i$". $\sum_i t_i \le t$ then holds in the real game, and the round-$i$ game's mass is the same in expectation over
  $T_{j \ne i}$ (the reduced state of $A$ is the same under every perfect simulation). CDHZ's Lemma 6.6 does the same thing
  (its $w$), and the bound being linear in the mass is what lets the expectation pass through.
- **Fix.** One sentence stating this at Step 3, citing Lemma 6.6's proof.

**m4. "Equal to Theorem A_II" at $N = 1$ is numerical, not structural, and the script has no check for it (TL;DR line 7, table line 83).**
- I compared `theorem_C_I(N=1)` with `theorem_A_II_direct` pointwise: difference $-3.3\times10^{-9}$ bits at $t = 2^{40}$,
  $-3.2\times10^{-12}$ at $2^{50}$, and $0$ at $2^{58}$, $2^{60}$ and $2^{60.84}$, at both $C = 80$ and $C = 24$; the crossings are
  $60.839036$ and $61.707519$ for both. So the claim holds to every printed digit. But unlike §8.2 (where Theorem C_II at $N = 1$ *is*
  Theorem A_II's formula), the two formulas differ: A_II has $\eta$, $p_{\text{tree}}$, $2^{-\lambda}$ and a Zhandry term over $|S|$; C_I has
  none of these and has a guessing term over $2^{r_{\min}}$. They agree because both are dominated by the same
  $(1+\delta)\,C(q+1)(t+V)\kappa^*$ term and the rest is below $2^{-65}$ at $2^{58}$.
- **Fix.** Say "equal to two decimals, since both are dominated by the same leading term", and add the pointwise comparison
  to the script as an assertion (for example $|\Delta| < 10^{-6}$ bits for $t \ge 2^{40}$, both constants), so a later change to either
  formula is caught.

**m5. Cross-references and consistency with §8.2 (lines 26, 29, 61, 10).**
- Line 61 cites "§8.2, review m1 to m3 of `independent-review-8.2.md`" for each per-node reduction being a valid offline adversary.
  That claim is the reviewer's point (a), not m1 to m3. Of those three, m2 (the decider reuses $b_c$ and its own queries vanish
  after the $\kappa_{\text{extract}}$ hops) applies here; m1 (cross-statement injectivity for Lemma D(2)) and m3 ($\ell$'s scaling) do
  **not**, because Model I has no Lemma D(2) and no $\eta$. That absence is worth one sentence: it is why this section needs no
  cross-statement fact beyond $\mathsf{enc}$'s injectivity.
- Line 29: "digest binding included [I]". §8.2 gives the size of that term (a collision among $t$ queries, $O(t^3/2^{256})$, about
  $2^{-76}$ at $t = 2^{60}$). §8.3 should say the same for $H$ in Model I (for leanVM $\sigma = 256$, so the same figure; for Everbit
  $\sigma \ge 320$, smaller), since it is a term the theorem does not carry.
- The node-count hypothesis is called (depth) in §8.2, Theorem C and §9, and (nodes) here (lines 27, 66, 131). Pick one.

## Step 3 in detail (the draft's own check-first item)

Question 1 of the brief, point by point.

- **Is running Cor. 5.8 per round, with $T_{j \ne i}$ fixed and counting the steps, valid?** Yes.
  - *Distribution unchanged.* $T_1, \dots, T_{V_T}$ are independent (O2, Lemma C1), so sampling $T_{j \ne i}$ as function tables
    and compressing only $T_i$ gives the same game. This is Lemma 6.6/6.7's first move.
  - *Do queries to the fixed $T_j$ commute with the measurement?* Yes, exactly: $U_{FO,j} = \sum_x |x, y + T_j(x)\rangle\langle x, y|$
    acts on $\mathcal X\mathcal Y$ and never on the database registers, while $M = P^{(1)} \otimes I_B + P^{(2)} \otimes X_B$ is diagonal in
    the database basis. So $[P_{\text{size}} U_j P_{\text{size}}, M] = 0$ and these oracles vanish from Cor. 5.8's sum. This is the same
    reason CDHZ's Lemma 6.7 reduces the sum over $i \in [k]$ to the single term $i = j$ (lines 2745 to 2765).
  - *The prover's own $U_{\mathsf{MultiExtract}}$ queries* are diagonal-controlled on $D_{VC}$ and write to other registers, so they
    commute with $M$ too (as in §7.9, review m2).
  - *Cor. 5.8's three conditions* hold for the pair $(D_i, D_{VC})$: (1) all states lie in the image of $P_{\text{size}}$ (sizes at most
    the step count); (2) the empty pair is in $P^{(2)}$ (no recorded entry, so none escaping); (3) $P_{\text{size}}$ and $M$ are both
    diagonal in the database basis, so they commute.
- **Does Lemma E carry over with $O_{T_i}$?** Yes. $M$ is diagonal in $(D_i, D_{VC})$; $O_{T_i}$ acts on $D_i$ and is the identity
  on $D_{VC}$, so it is block diagonal in $D_{VC}$; $O_H$ acts on $D_{VC}$ only, so it is block diagonal in $D_i$. Cor. 5.6 then applies in each
  block, and $\|[M, O]\|^2 \le C\,\max I$. Nothing in 7.9's proof of Lemma E used the role of $g$.
- **Does the escape relation become a fixed relation inside each $D_{VC}$-block (Def. 6.5, Lemma 6.7)?** Yes. In a block,
  $R(\hat x, y)$ depends on $\hat x$, on $y$, on $\Pi = \mathsf{MultiExtract}(\mathit{tic}(\hat x), D_{VC})$ (fixed in the block), and on
  $T_j(\hat x_j)$ for $j < i$ (fixed functions, evaluated at $\hat x$'s prefixes). It does not depend on any *other* entry of $D_i$, so
  $P_i^{(1)}|_{D_{VC}} = \{D_i : \exists(\hat x, y) \in D_i,\ R(\hat x, y)\}$ is exactly CDHZ's relation partition (Def. 6.5 with $f_j^*$ the
  zero function, as in the proof of Lemma 6.7, line 2744). This is why no valid prefixes or tangles are needed, and why
  Lemma D(2) is not needed for (H): each entry carries its own tuple.
  - The needed fact is prefix-readability (m2).
  - The relation is a relation on *outputs* of $T_i$ only through $y$'s $(\tau_i, \rho_i)$ split, so Lemma G's density bound
    $2^{-b_i}\kappa_i \le \kappa^*$ applies per $\hat x$ for any fixed earlier challenges, since RBR errors are worst case over
    the transcript.
- **What is not valid:** the sum in Step 4, M1.

## Items 2 to 5 of the brief

**2. Step 2 (winning implies some round's bad part): correct.**
- The extracted-witness failure with an accepting IOR verifier gives a flip at some round $i^*$ by Thm. 6.10's argument
  (the relation $R_{\text{RRBR}}$ quantifies the witness existentially, so the extractor chain does not enter).
- Its query $\hat x_{i^*}$ is the verifier's round-$i^*$ replay query, made classically **after** $A$ stops. Zhandry's Lemma 5 (CDHZ
  Lemma 6.8, line 2706) turns "$y = T_{i^*}(\hat x)$" into "$y = D_{i^*}(\hat x)$", i.e. the entry is recorded. With $N$ nodes, $B_i$
  records all $N$ round-$i$ replay pairs (duplicates, if two nodes share a statement and proof, are harmless).
- Its earlier challenges are the real ones: the replay computes $T_j(\hat x_j)$ with the same fixed functions that the relation
  uses, and the prefixes of the final proof's round-$i^*$ input are the proof's own earlier round inputs (m2).
- The strings come from the final $D_{VC}$ (no Keccak-256 query follows $A$ in $G_2'$), the same $D_{VC}$ the partition reads. In the
  tree, one pair $(D_i, D_{VC})_{\text{final}}$ serves every node, so "win at any node" is the single event $\bigcup_i P_i^{(1)}$.

**3. Step 4, the three sums.**
- *Leading term:* $\sum_i (t_i + N)\,\kappa^* \le (t + NV_T)\,\kappa^*$, with $C(q+1)$ taken once (the $(q+1)$ factor sits outside the sum
  as in Lemma 6.6's last line). Correct; at $N = 1$ it is Thm. 6.10's $80(t+k+1)(w+k)\kappa^*$ form with $k = V_T$.
- *Merkle flips:* **not correct as written, M1.**
- *Guessing:* $\sum_i (q+1)\,N/2^{r_i} \le (q+1)NV_T/2^{r_{\min}}$. Correct, and conservative: Zhandry's term is over the whole
  output $|Y_i| = b_i + r_i \ge r_{\min}$.
- *The Merkle hops and the swap* carry the $(1+\delta)$ and $N$ factors exactly as in §8.2. In the script, `l_vc = l_fs - 2` rescales
  Thm. 11.3's $8\kappa_{\text{off}}, 4\kappa_{\text{ext}}$ to $(1+\delta)\,2\kappa_{\text{off}}, (1+\delta)\,\kappa_{\text{ext}}$ (the printed label "1280 …" is the base
  label; the value is shifted by $-2$ bits plus $\log_2(1+\delta)$, which I recomputed by hand: $2^{-69.68-2} = 2^{-71.68}$). Correct.

**4. Lemma F_I.**
- (T): $I_{T_i} \le \kappa^*$ with grinding by Lemma G. Correct (see above); this matches CDHZ's Eq. 8 usage.
- (H): the per-round form $I_H^{(i)} \le ((k_c+1)|D_i| + 2q)/2^\sigma$ is correct with $|D_i| \le q$; Lemma 8.8' (§6.5 (c)) holds for any $j$
  fixed tuples, here $j = |D_i|$, each tuple holding at most $k_c$ roots plus the IV, and in both directions. The IV-parse point is
  as in §7.9. The *use* of the bound is M1.

**5. The tree part: carries over, with one clarification.**
- The tree game, the single swap $N q_V\sqrt{\kappa_{\text{com}}}$, the per-node offline and extraction-correctness hops in order
  $u_1, \dots, u_N$, "drop $b_{VC}$" last, and the decider's reuse of $b_c$ are all unchanged in substance from §8.2, with the offline
  reduction answering $T$-queries (its own and the earlier nodes' replays) from a table it holds itself. In Model I this is simpler than
  in Model II: there is no $h$, no $\eta$.
- *$N$ replay queries per round oracle:* each node's replay makes one query to each $T_j$, so $T_i$ receives $N$ replays (all to inputs of
  different statements, hence of different $\hat x$ unless two nodes coincide), and Zhandry's term is $N/2^{r_i}$ per round. Total step count of
  $B_i$ is $t + NV_T$. All consistent with the displayed theorem.
- *$\kappa_{\text{com}}$:* the script takes it at $t + 1 + k + Nq_V$ Keccak-256 queries (`theoremC_I_bounds.py`, `t_com`). That is right: the
  verifier's $T$-queries are not Keccak-256 queries, they commute exactly, and the deciders' queries are removed by the
  $\kappa_{\text{extract}}$ hops before $G_2'$ (as in §8.2, review m2).

## Numbers (script run)

`python3 -I theoremC_I_bounds.py` (default path to `theoremA_bounds_v0.10.py`). **Every quoted figure reproduces exactly.**

- **One proof:** A_I direct 60.84 (60.34), A_I Thm. 11.3 59.84 (59.34), A_II direct 60.84 (60.34) at $C = 80$; 61.71 (61.21), 60.71 (60.21), 61.71
  (61.21) at $C = 24$. Matches the first table.
- **Tree, fan-out 32, $C = 80$:** C_I 60.84 at $d = 0, 1, 2, 3$; union × A_I direct 60.84 / 58.32 / 55.82 / 53.32; Theorem C 59.84 / 57.32 / 54.82 /
  52.32. $N_d = 1, 33, 1{,}057, 33{,}825$. Matches. $C = 24$: 61.71 at every depth. Matches.
- **Fan-out 16:** Theorem C column 57.80 / 55.79 / 53.79 at $d = 1, 2, 3$. Matches.
- **Depth losses:** 0.001 bits at $d = 8$ ($NV_T = 2^{49.69}$, quoted "$2^{49.7}$") and 0.020 bits at $d = 9$. Matches.
- **Robustness at $d = 3$:** 60.84 for $V_T = 800$, 12,800, 65,536 and $k_c = 6, 546$. Matches (the section writes "$16k$" for 12,800).
- **Terms at $t = 2^{58}$:** one proof: $-5.68$, $-65.03$, $-71.68$, $-123.40$, $-124.36$, rest below $-200$ ($-219.00$, $-235.91$). $d = 3$: $-5.68$,
  $-56.63$ (Merkle offline, $N$ hops), $-65.03$, $-93.31$, $-109.31$, rest below $-200$ ($-203.95$, $-220.87$). All match. Only the $-65.03$ is
  affected by M1 (it becomes $-62.86$ in both cases).
- **$N = 1$ against `theorem_A_II_direct`:** agrees (m4), at $C = 80$ and $C = 24$.
- **Everbit** (below): 90.34 at every $N$ and both $\sigma$; paper's form 89.34 / 86.84 / 85.84 / 84.84; gains 1.0 bit and 5.5 bits. All match.

## Item 7: the Everbit instance (script Section 6)

**The inputs are the ones stated.** The script's `ev` dict is $\sigma = 512$ (or 320), $k = 700$, $q_V = 2^{17}$, $q_\Pi = 1{,}024$, $\ell_{\max} = 2^{34}$,
$r_{\min} = 256$; the calls pass $\kappa^* = 2^{-188}$, $k_c = 256$, $C = 80$, and $V_T = k$ by default; $N \in \{1, 32, 128, 512\}$ and
$2L-1+1$ for $L = 16, 64, 256$ gives $32, 128, 512$. One thing is used but not stated in the section: the base defaults $n_y = 1$, $n'_y = 0$, $q_y = 1$,
$q_D = 1$ (leanVM's IV values). Their only effect is on terms below $2^{-200}$, but they should be listed, since they are exactly the
"$n_y, q_y, n'_y$" that point 3 asks Rei to confirm.

**The seven "must confirm" points are not complete.** Missing, in order of importance:
1. **One program at every node.** The tree uses one $\mathsf{KState}$, $\kappa^*$, $V_T$, $q_V$ and relation for all $N$ nodes (the section's own
   hypothesis, line 28). In a recursive ML-DSA/SLH-DSA prover the leaves (signature verification) and the internal nodes
   (verifying children) are very likely different programs, and the "plus one wrap" is probably a different proof system. Point 5 covers only the
   node count. Needed: confirm that leaves, internal nodes and the wrap are the same compiled IOR in Model I, or else state that the bound
   is taken with the maximum of $(\kappa^*, V_T, q_V)$ over node types, and that a wrap outside Model I (for example a pairing SNARK) is not covered, in
   which case $N = 2L$ overstates what the theorem proves.
2. **Merkle-side shape facts (O4 (j), §6.5).** Each tree's depth and leaf size must be fixed by data absorbed before its root, which is what makes
   $\mathsf{MultiExtract}'$ prefix-consistent and Lemma F(H)'s parse well defined, and no tree index may enter a hash input (so the
   shared-oracle constants apply). Point 7 touches the independence of $H$ and $T$ but not this.
3. **Plain messages in the clear (O1)** and **prefix-readability** (m2): the transcript-oracle input must contain each round's plain
   message and the earlier rounds' inputs, not a digest of them. Point 1 says "injective encoding of the history", which is close but does not say that
   a running digest is not enough.
4. **Aggregation soundness and digest binding** as a hypothesis separate from H_rel (the section's own third node hypothesis, line 29), with the
   $O(t^3/2^\sigma)$ term (m5).
5. **Parameters that enter the number but are not on the list:** $q_\Pi = 1{,}024$, $\ell_{\max} = 2^{34}$, $r_{\min} = 256$ (the guessing term and the
   floor of every challenge), and $\sigma = 320$ for the second column.

Also: point 2's alternative ("each draw is its own round oracle, and Lemma G has to be re-checked") would change $V_T$ (more round oracles),
which now matters slightly more, since $I_H$ grows linearly in $V_T$ after M1; the crossing does not move for $V_T$ up to 65,536 at $d = 3$.

## What I verified and what I infer

**Verified against the text:**
- CDHZ Cor. 5.8 (statement and the sum over oracles), Def. 6.1, Def. 6.5, Lemmas 6.6, 6.7 and 6.8 with their proofs, and Thm. 6.10's use of Lemma 6.6;
- the draft's Steps 1 to 4, Lemma F_I, the tree paragraph and the theorem, against §7.9 and §8.2, term by term;
- the script's formulas against the displayed theorem (leading, guessing, Merkle offline and extract, commutation), and its numbers by
  running it and by an independent pointwise comparison with `theorem_A_II_direct`;
- the Everbit inputs against the section.

**Inferred (my judgment):**
- that the Step-4 sum in M1 really is unavailable: I argued from the structure of Cor. 5.8's projector (size bound per round game), not from a counterexample;
- that prefix-readability holds for leanVM through H3 (m2): I did not open the Lean source;
- the list of missing Everbit points: I did not read Everbit's preprint; it is what the section's own hypotheses imply a node-level instance must confirm.

**Not checked:** the Lean formalization; the claims in §8.2's setting that §8.3 reuses by reference (one guest program, `MAX_RECURSIONS = 32`);
Zhandry's Lemma 5 for $N$ pairs (the same step as §8.2, accepted by that review).

## If a step needed to fail, which one and what would survive

If M1 is not fixed by the one-line change above (for example if a reader insists $|D_i|$ must be bounded by the *prover's* $T_i$ mass), the fallback is
the per-round bound with $|D_i| \le q$, which is what I propose. Nothing in Steps 1 to 3, the tree, or the leading term depends on it, and
no printed crossing moves.

## Fixes checked

Checked on 2026-12-30 against commit `14bb1c5` (section sha256 `7d8df5cb…31023`, script sha256 `94c84bd4…5c514`). Line numbers are those
of `theoremC_I_recursion_section8.3.md` (S) and `theoremC_I_bounds.py` (P).

**Script run** (`python3 -I theoremC_I_bounds.py`, exit 0): the new assertion passes (maximum $|\text{A\_I direct} - \text{A\_II direct}| = 3.3\times10^{-9}$ bits
at five points, both constants, asserted $< 10^{-6}$). Merkle-flip term at $t = 2^{58}$: $2^{-62.86}$ for one proof and for $d = 3$. At $t = 2^{90}$ for Everbit:
$2^{-218.21}$ ($\sigma = 512$) and $2^{-26.21}$ ($\sigma = 320$), for $N = 1$ and $N = 512$. Every table and crossing is unchanged from the first run
(60.84 / 61.71 at every depth, losses 0.001 and 0.020 bits at $d = 8, 9$, Everbit 90.34 and 89.34 / 86.84 / 85.84 / 84.84). No stale $(k_c+1+2V_T)$,
"$\sum_i |D_i| \le q$", $2^{-65.03}$, "(nodes)" or "unreviewed" remains in S or P.

- **M1: done.** S 46 to 48 (per-round $I_H^{(i)} \le (k_c+3)q/2^\sigma$ because $|D_i|$ can reach $q$), S 62 and S 74 ($I_H = V_T(k_c+3)q/2^\sigma$, the false sum removed), S 80 (union "multiplies $I_H$ by $V_T$"), S 6 (TL;DR), P 17 to 24 (docstring) and P 67 (`log_I_H`). Quoted figure updated at S 107 and S 108 ($2^{-62.86}$), and the $\sigma = 320$ caveat added at S 118.
- **m1: done.** S 57 (Cor. 5.8's multiplier is the total step count $t + V_T$, CDHZ's own count) and S 58 (fixed $T_j$ commute because they act on the query registers only); the Status paragraph (S 134 to 136) now says Step 3 was checked, in place of "a reviewer should check first".
- **m2: done.** (prefix) added to Setting at S 23, to the theorem's hypotheses at S 72 and S 10, used in Step 2 at S 55, and added to Everbit point 1 (S 120) and to the §3 change list (S 143).
- **m3: done.** S 59: $t_i$ is the prover's total query mass on $T_i$, $\sum_i t_i \le t$, and the expectation over the fixed $T_{j \ne i}$ passes through by linearity, citing Lemma 6.6's proof.
- **m4: done.** S 7 and S 91 now say "equal to two decimals, same leading term dominates", and P 111 to 117 asserts the pointwise agreement.
- **m5: done.** S 66 to 68 (cites point (a) and m2 of the 8.2 review, and says m1 and m3 do not apply in Model I); S 30 (the $O(t^3/2^\sigma)$ digest-collision term, about $2^{-76}$ for leanVM, not carried by the theorem); (depth) used throughout (S 10, S 28, S 72, S 148). One small gap: S 30 does not say that Everbit's larger $\sigma$ makes the term smaller; harmless.
- **Everbit list (item 7): done.** One program at every node (S 122, point 3), Merkle shape facts and no tree index (S 125, point 6), plain messages in the clear and no running digest (S 120, point 1), digest binding with its collision term (S 128, point 9), and $q_\Pi$, $\ell_{\max}$, $r_{\min}$ with the counts (point 4). The base defaults $n_y = 1$, $n'_y = 0$, $q_y = 1$, $q_D = 1$ are stated at S 115 and printed by the script at P 164. The list grew from seven to ten points.

**Not fully addressed:** nothing. The only residue is the small one noted under m5.
