### 8.3 Theorem C_I: recursion in Model I with one Fiat-Shamir term, and a direct Theorem A_I [proved here on paper, new in v0.11; not yet reviewed]

*To insert after §8.2. Numbers: `theoremC_I_bounds.py`, which reuses `theoremA_bounds_v0.10.py`.*

**TL;DR**
- **§7.9's direct argument also works in Model I,** with CDHZ's own device in place of Lemma D. Each round's oracle is compressed while the other rounds' oracles are held fixed (CDHZ Lemma 6.7), so the escape relation is a fixed relation. Each query's input holds every Merkle root so far, so the strings to judge it by are read from the input. No valid prefixes or tangles are needed. The price is a union over the round oracles, which moves only a negligible Merkle term.
- **For one proof (N = 1),** this gives a direct Theorem A_I, with Theorem 11.3's coefficient 4 replaced by $(1+\delta)$. The bound stays $\le 1$ up to $2^{60.84}$ queries at `bc52cb9742` ($C = 80$). That is one bit above Theorem A_I through Theorem 11.3 ($2^{59.84}$) and equal to Theorem A_II.
- **For a tree,** running the hybrids once for all nodes, as in §8.2, keeps one Fiat-Shamir term. With 32 children per node the bound stays at $2^{60.84}$ at every depth up to 8. Theorem C's union bound gives $2^{52.32}$ at depth 3.
- **The theorem holds for any BCS-compiled IOR in this model.** That includes Everbit (Rei Sanrin's recursive ML-DSA/SLH-DSA prover). At the parameters of its preprint v0.1.1 it would give $2^{90.34}$ for every batch size (the paper's $\le 1/2$ convention), against the paper's $2^{89.34}$ for one proof and $2^{84.84}$ for 512 proofs. That instance is **provisional** until Rei's details confirm the points listed below.
- **Hypotheses** are the same as Theorem C (H_rel and a node-count bound) and Theorem A_I (O1 to O5). Not yet reviewed.

**Why a separate proof.**
- §7.9 needed a direct proof because a duplex query does not hold the commitment tuple that CDHZ's Lemma 11.10 reads from each Fiat-Shamir query's input.
- In Model I the tuple is there: group $i$'s query is $T(\mathsf{enc}(x, a_1, \mathsf{root}_1, \nu_1, \dots, a_i, \mathsf{root}_i, \nu_i))$ (§3). So Theorem 11.3 applies as a black box (that is Theorem A_I).
- Against a direct proof, the black box loses only its coefficient 4, because Lemma 11.10 pays a separate online-extraction hop. The direct proof folds online extraction into the partition as the $t\,I_H$ term, exactly as in §7.9.
- It is written out here because §7.9's last bullet left it [I: not written out], and because the tree version needs it.
- **What changes against §7.9:** the input holds the prover messages but not the earlier challenges. So an entry's escape status depends on the outputs at its prefixes, and one joint partition of $D_T$ would meet §7.9's tangle problem (an extension recorded before its prefix). CDHZ avoid this by holding the other rounds' oracles fixed, and so does this section.

**Setting and hypotheses.**
- **Model I** (§3) has two independent random oracles.
  - $T$, the transcript oracle on encoded histories, one call per group (Lemma C1). $\mathsf{enc}$ is injective and determines the round (§3; O2's layout facts H1 to H3 for leanVM). So $T$ splits into independent round oracles $T_1, \dots, T_{V_T}$, as in CDHZ Def. 6.1's $\mathsf{rnd}(i, \cdot)$ (O2). $T_i$'s outputs carry at least $r_{\min}$ bits of challenge.
  - $H$, one shared compressed oracle for every Merkle tree and the IV (database $D_{VC}$; O3, O4).
- **The IOR** has relaxed round-by-round knowledge soundness with knowledge state $\mathsf{KState}$ and per-group error $\kappa^*$, grinding counted by Lemma G (O5 for leanVM).
- **The commitment tuple is in the input:** $tic(\hat x)$, the IV commitment and the roots in $\hat x$ in absorption order, is a function of the query input $\hat x$.
- **For the tree** (as in §8.2):
  - **H_rel** [I: the AROM gap];
  - **(nodes):** every tree the analysis extracts has at most $N$ nodes ($N \le N_d$ for fan-out $b$ and depth $d$);
  - **one guest program** for every node [V: `AggregateProof.verify` uses `guestBytecode`], so every node has the same $\mathsf{KState}$, $\kappa^*$, round oracles and $q_V$;
  - **aggregation is sound classically,** digest binding included [I].
- **$V_T$** is the number of round oracles, which is the verifier's $T$-calls per proof. For leanVM $V_T = k$ by Lemma C1.

**The extractor** is §7.9's, with the replay over $T$: query $U_{\mathsf{MultiExtract}}$ once on the proof's tuple, read the challenges from the verifier's replay, and run Thm. 6.10's $E_{\text{RRBR}}$ backwards.

**The partitions, one per round.** Fix a round $i$, and hold the other round oracles $T_j$ ($j \ne i$) fixed as functions. For a database pair $(D_i, D_{VC})$, with $D_i$ the compressed database of $T_i$:
- **Escaping entry:** a recorded entry $(\hat x, y) \in D_i$ is escaping if group $i$ flips $\mathsf{KState}$ from 0 to 1 on output $y$. The flip is judged at the partial transcript that $\hat x$ determines: the prover messages in $\hat x$, the earlier challenges $T_j(\hat x_j)$ from the fixed functions at $\hat x$'s prefixes, and the strings $\Pi := \mathsf{MultiExtract}(tic(\hat x), D_{VC})$.
- **The parts:** $P_i^{(1)}$ means some recorded entry is escaping, and $P_i^{(2)}$ is the complement.
- **Fixed within a block:** inside a $D_{VC}$-block the escape set is a fixed relation on pairs $(\hat x, y)$, so $P_i$ is a relation partition (CDHZ Def. 6.5). This is how CDHZ's Lemma 6.7 makes each round's partition a relation partition.
- **It covers every statement,** so it is the same event for one proof and for a whole tree: every node's round-$i$ query goes to $T_i$.
- **No query-time extraction,** as in §7.9: every change of extraction is a database transition, charged as a flip under an $H$-query.

**Lemma E** (blockwise commutator) holds as in §7.9 for each round, with $O_{T_i}$ (which acts on $D_i$ only) in place of $O_g$.

**Lemma F_I (flip probabilities)**, for round $i$ and databases of size below $q$ [proved here]:
- **(T)** With $D_{VC}$ and the other rounds' oracles fixed: $I_{T_i} \le \kappa^*$. Within a $D_{VC}$-block each input $\hat x$ has a fixed escape set $B(\hat x)$ of outputs. Relaxed round-by-round knowledge soundness, with Lemma G, bounds its density by $\kappa^*$. So each move's set is a fixed classical set of density at most $\kappa^*$, as in Lemma F(g) without Lemma D(3)'s tangle and cycle terms.
- **(H)** With $D_i$ fixed: $I_H^{(i)} \le ((k_c+1)\,|D_i| + 2q)/2^\sigma$, in both directions.
  - An $H$-query moves a pair between the parts only by changing the extraction of a live tuple $tic(\hat x)$, $\hat x \in D_i$. That gives at most $|D_i|$ tuples, each with at most $k_c$ Merkle roots plus the IV. Distinct inputs carry one tuple each, so Lemma D(2) is not needed.
  - Lemma 8.8' (§6.5 (c)) for $j = |D_i|$ fixed tuples gives the bound, as in Lemma F(H).
  - The parse can depend on the IV's extraction through the bytecode length (§6.5 (j)). It changes only when that extraction changes, which the IV-class count charges [I, as in §7.9].
- **(sub-tuples)** $tic(\hat x)$ is a prefix of the full tuple, so its extraction is the restriction of the full tuple's (Def. 7.1(2), §6.5, Def. 7.3').

**Proof for one proof (the direct Theorem A_I).**
1. **Hybrids, as in §7.9 verbatim.** $G_0 \to G_0'$ moves $E$'s $U_{\mathsf{MultiExtract}}$ query before the verifier's $q_V$ Keccak-256 queries, at cost $(1+\delta)$ and $(1+1/\delta)q_V^2\kappa_{\text{com}}$; $T$-queries commute with it exactly. Then $G_0' \to G_1 \to G_2 \to G_2'$: offline extractability ($2\kappa_{\text{offline}}$), extraction correctness ($\kappa_{\text{extract}}$), then drop $b_{VC}$, in that order (review M1). The offline reduction answers $T$-queries from a $T$ it holds itself, which Def. 7.3(4)'s game never sees. In $G_2'$ no Keccak-256 query follows the extraction.
2. **Winning implies some round's bad part.** A failing extracted witness with an accepting IOR verifier means some group $i$ flips $\mathsf{KState}$ at the strings extracted from the final $D_{VC}$. Its query $\hat x_i$ is recorded in $D_i$ (next step), and its earlier challenges are the real ones, $T_j(\hat x_j)$. So $(D_i, D_{VC}) \in P_i^{(1)}$ at the end.
3. **Zhandry, then Cor. 5.8, for each round.** Hold $T_{j \ne i}$ fixed as functions; the game's distribution is unchanged. Zhandry's Lemma 5 for $T_i$ with its replay pairs, then Cor. 5.8 with the interfaces $T_i$ and $H$ and Lemma E, bound the probability of ending in $P_i^{(1)}$. Here $q$ counts the steps that can touch $T_i$ or $H$ (CDHZ p. 34), at most $q := t + V_T$; queries to the fixed $T_j$ touch neither database and commute with the measurement.
4. **Union over rounds.** With $t_i$ the prover's $T_i$-queries ($\sum_i t_i \le t$) and $\sum_i |D_i| \le q$:
$$\Pr[G_2'] \le \sum_i \Big( C(q+1)\big[(t_i + 1)\,\kappa^* + t\,I_H^{(i)}\big] + \frac{q+1}{2^{r_{\min}}} \Big) \le C(q+1)\big[(t+V_T)\,\kappa^* + t\,I_H\big] + \frac{(q+1)V_T}{2^{r_{\min}}},$$
   with $I_H := (k_c + 1 + 2V_T)\,q/2^\sigma$. Only the prover queries $H$ in $G_2'$, so $I_H$ multiplies $t$. There is no $\eta$, $p_{\text{tree}}$ or $2^{-\lambda}$: $T$ is a full random function, with no zero-rate half to fix.

**The tree.** §8.2's tree game and hybrids carry over unchanged, with $T$ in place of $(g, h)$:
- **One swap** moves all $N$ extractions, each past its own node's $q_V$ Keccak-256 queries, so the norm is at most $N q_V\sqrt{\kappa_{\text{com}}}$.
- **Per-node hops:** offline and extraction-correctness hops in breadth-first order, each reduction a valid offline adversary (§8.2, review m1 to m3 of `independent-review-8.2.md`).
- **The decider** reuses each child's bit $b_c$. Its own committed-relation queries come after every swap, and the $\kappa_{\text{extract}}$ hops remove them.
- **The final game:** no Keccak-256 query follows $A$, and every extraction reads $A$'s final $D_{VC}$. A win at any node puts the final pair in some round's bad part $P_i^{(1)}$.
- **The replays** are $N$ classical queries to each $T_i$, so Step 4 holds with $t_i + N$ in place of $t_i + 1$, $q := t + NV_T$, and $N$ pairs per round in Zhandry's term.

**Theorem C_I** (knowledge soundness of a recursive proof in Model I; O1 to O5, H_rel and (nodes) assumed). For every $t$-query adversary and every $\delta > 0$:
$$\Pr[\text{root accepts} \wedge \text{root statement false}] \le (1+\delta)\Big[C(q+1)\big((t+NV_T)\,\kappa^* + t\,I_H\big) + \frac{(q+1)\,NV_T}{2^{r_{\min}}} + N\big(2\kappa_{\text{offline}} + \kappa_{\text{extract}}\big)\Big] + \Big(1 + \frac1\delta\Big)N^2q_V^2\,\kappa_{\text{com}},$$
with $q = t + NV_T$ and $I_H = (k_c + 1 + 2V_T)\,q/2^\sigma$.
- **$N = 1$ is the direct Theorem A_I,** a bound on one proof's knowledge-soundness error in Model I.
- **Against Theorem C_II** the differences are all Model I's:
  - no $\eta$, $p_{\text{tree}}$ or $2^{-\lambda}$;
  - the guessing term over $2^{r_{\min}}$ in place of Zhandry's term over $|S|$;
  - the union over rounds, which adds $2V_T$ to $I_H$'s coefficient.

**Numbers for leanVM** [V: `theoremC_I_bounds.py` with script v0.10's parameters at `bc52cb9742`; $\delta = 2^{-40}$; $\log_2$ of the $t$ at which the bound reaches 1, with $1/2$ in brackets].

One proof:

| | $C = 80$ | $C = 24$ (provisional) |
|---|---|---|
| Theorem A_I, direct (this section) | 60.84 (60.34) | 61.71 (61.21) |
| Theorem A_I, Thm. 11.3 (§6.6) | 59.84 (59.34) | 60.71 (60.21) |
| Theorem A_II, direct (§7.9) | 60.84 (60.34) | 61.71 (61.21) |

The tree, fan-out 32, $C = 80$:

| $d$ | $N_d$ | Theorem C_I | union with direct A_I | Theorem C (union with Thm. 11.3) |
|---|---|---|---|---|
| 0 | 1 | 60.84 | 60.84 | 59.84 |
| 1 | 33 | 60.84 | 58.32 | 57.32 |
| 2 | 1,057 | 60.84 | 55.82 | 54.82 |
| 3 | 33,825 | 60.84 | 53.32 | 52.32 |

- **$C = 24$** (provisional) gives 61.71 at every depth.
- **Fan-out 16** gives the same Theorem C_I column; the Theorem C column is then 57.80 / 55.79 / 53.79.
- **The node count shows only when $NV_T$ approaches $t$:** the loss is 0.001 bits at depth 8 ($NV_T = 2^{49.7}$) and 0.02 bits at depth 9.
- **Robust to the counts:** at depth 3 the figure stays at 60.84 with $V_T = 16k$ or $2^{16}$, and with the unconditional $k_c = 546$.
- **Terms at $t = 2^{58}$, $C = 80$:**
  - one proof: leading term $2^{-5.68}$, Merkle flips $2^{-65.03}$, Merkle offline $2^{-71.68}$, commutation $2^{-123.40}$, guessing $2^{-124.36}$, the rest below $2^{-200}$;
  - depth 3, fan-out 32: leading term $2^{-5.68}$, $N$ Merkle offline hops $2^{-56.63}$, Merkle flips $2^{-65.03}$, commutation $2^{-93.31}$, guessing $2^{-109.31}$, the rest below $2^{-200}$.

**A second instance: Everbit (provisional)** [V: script Section 6, at the parameters of Everbit's preprint v0.1.1, §4.5; I: everything Rei's details must confirm].
- **Parameters used:**
  - $\kappa^* = 2^{-188}$, grinding counted by Lemma G as in its §4.2;
  - $k = V_T = 700$, $q_V = 2^{17}$, $q_\Pi = 1{,}024$, $\ell_{\max} = 2^{34}$, $r_{\min} = 256$, $\sigma = 512$ or $320$;
  - $k_c = 256$, an upper guess;
  - $N = 32, 128, 512$: a binary tree of $2L - 1$ proofs plus one wrap, for $L = 16, 64, 256$ leaves.
- **Result** (Everbit's convention: the largest $t$ with bound $\le 1/2$): $2^{90.34}$ for every batch size, at both $\sigma = 512$ and $320$. The paper's Proposition 7 form (Thm. 11.3 per proof, union over $N$) gives 89.34, 86.84, 85.84 and 84.84 for $N = 1, 32, 128, 512$. So the gain is 1.0 bit for one proof and 5.5 bits for 512 proofs.
- **What Rei's details must confirm** before this instance stands:
  1. **The query inputs.** Every transcript-oracle query's input is an injective encoding of the history so far, Merkle roots included, and determines its round. That makes $tic(\hat x)$ a function of the input and gives the split into round oracles.
  2. **Group collapse.** A round whose randomness takes several draws (the work bits, then the positions) must draw them from inputs fixed by the history with no new prover message between, for example the history plus a counter, with a prefix-free encoding. Then the round is one cell of $T$ (Lemma C1's argument), and $V_T$ counts rounds. Otherwise each draw is its own round oracle, and Lemma G has to be re-checked for work bits and positions drawn from different oracles.
  3. **The counts:** $k$, $V_T$, $q_V$ and $k_c$ per node, and $n_y$, $q_y$, $n'_y$ for the offline term.
  4. **The relaxed round-by-round knowledge error** $\kappa^* \le 2^{-188}$, with its knowledge state and extractor (Everbit's Proposition 7 assumes it).
  5. **The node count:** the verifier rejects every tree shape other than the pinned one for each size, so $N \le 512$.
  6. **H_rel:** how the in-circuit verifier treats its children (Everbit's A3).
  7. **Model I's independence.** Everbit's A1 assumes the transcript hash and the Merkle hash are independent random oracles, although Merkle rows are not prefix-separated from transcript inputs. Theorem C_I inherits that assumption; it does not discharge it.

**Status.**
- Proved here on paper, by §7.9's and §8.2's arguments with Model I's oracle and CDHZ's per-round device. Not yet reviewed by a separate agent or by a human reader.
- **[I] side points:** those of §7.9 and §8.2 (the parse dependence on the IV; each offline reduction's counts), and one new one.
- **The new one, which a reviewer should check first:** Step 3 runs Cor. 5.8 with two compressed interfaces ($T_i$ and $H$) and the other round oracles as fixed functions. It counts only the steps that touch $T_i$ or $H$. That is CDHZ Lemma 6.7's device combined with §7.9's Lemma E, and CDHZ do not state that combination.

**What it does not give.**
- **The permutation model** (Q-transfer, or Q1 with Q2-P) and **the AROM gap** (H_rel). Both stay open.
- **An independent check on §7.9.** The direct Theorem A_I uses the same method as Theorem A_II. So Theorem A_I through Theorem 11.3 ($2^{59.84}$) remains the only figure that does not rest on a direct argument (§4 of the handoff, review m4 of the 2026-12-16 review).

**Changes elsewhere in the draft.**
- **§6.2 and §6.6:** add the direct Theorem A_I ($2^{60.84}$) beside the Theorem 11.3 form, pointing here.
- **§7.9, last bullet:** replace "[I: not written out]" with a pointer here.
- **§8.1:** the union bound remains the figure that does not depend on a direct argument; point to §8.2 (Model II) and §8.3 (Model I) for the global form.
- **§9:** add the rows "Theorem A_I, direct | Model I | proved here on paper, unreviewed | 60.8" and "Theorem C_I, $d \le 8$, $b = 32$ | Model I under H_rel and (nodes) | proved here on paper, unreviewed | 60.8".
- **§10:** "writing out the same direct argument for Theorem A_I" becomes done on paper. OP4 becomes "done on paper in Model I (§8.3) and Model II (§8.2); open in the QRPM".
