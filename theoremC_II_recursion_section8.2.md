### 8.2 Theorem C_II: recursion in Model II with one Fiat-Shamir term [proved here on paper, new in v0.11; reviewed by an independent agent on 2026-12-19: no Critical or Major finding]

*To insert after §8, which becomes §8.1. Numbers: `theoremC_II_bounds.py`, which reuses `theoremA_bounds_v0.10.py`.*

**TL;DR**
- Theorem C (§8.1) pays a factor $N_d$ on every term, the Fiat-Shamir term included. At leanVM's fan-out of 32 [V: `MAX_RECURSIONS = 32` since leanVM #1223, `55333f2b`] that costs 2.5, 5.0 and 7.5 bits at depths 1, 2 and 3.
- Running §7.9's hybrids once for the whole tree, instead of once per node, keeps a single Fiat-Shamir term. The node count $N$ then appears only next to $t$ (as $N V_g$), in the per-node Merkle hops, and in one commutation term.
- **Result:** in Model II under H_rel and (depth), the recursive bound stays $\le 1$ up to $2^{60.84}$ queries ($C = 80$) at every depth up to 8 with 32 children per node. That is Theorem A_II's figure for one proof. The union bound gives $2^{53.32}$ at depth 3 ($2^{52.32}$ through Theorem A_I).
- It uses the same two hypotheses as Theorem C (H_rel and a depth bound) and the same inferred side points as Theorem A_II. An independent agent review found no Critical or Major issue (`independent-review-8.2.md`); it has no human reader yet.

**Why the union bound loses, and what §8.1 already noted.**
- Theorem C applies Thm. 11.3 to each node's adversary ("$A$, then the extractors on the path to the node", Def. 10.3) and adds up the results. Each summand carries the full leading term $C\,t^2\kappa^*$.
- §8.1, point 1: the Fiat-Shamir part is global. Lemma 6.6 bounds the probability that the database holds *any* escaping pair. §7.9's bad part $P^{(1)}$ is the same kind of event: it ranges over every $D_g$-valid prefix, of every statement.
- §8.1, point 2: what is per node are the extraction hops. Used as a black box, Thm. 11.3 does not separate them from the Fiat-Shamir part. §7.9's direct proof does, so that is where the bound can be made global.

**Setting and hypotheses.**
- Model II with an independent Keccak-256, as in §7.9:
  - the transcript runs on $f = (g, h)$, with $h$ fixed and $g$ compressed (database $D_g$);
  - one shared compressed oracle $H$ serves every Merkle tree and the IV (database $D_{VC}$).
- **One guest program.** Every node proves the same guest program [V: `AggregateProof.verify` in `formal/Spec/Aggregate.lean` uses `guestBytecode`]. So every node's IOR has the same $\mathsf{KState}$, per-group error $\kappa^* = 2^{-128}$, $V_g$ and $q_V$, and satisfies (shape).
- **H_rel** (as in Theorem C) [I: the AROM gap; leanVM's guest computes Keccak-f in circuit]. A node's relation is relativized: it requires $V^{f,H}(x_c, \pi_c) = 1$ for each child $(x_c, \pi_c)$, plus the node's local conditions. In the tree game below, that bit is $b_c$: it is computed once, in step 2, and the decider reuses it (review m2).
- **(depth)** (as in Theorem C). Every tree the analysis extracts has at most $N$ nodes. For fan-out $b$ and depth $d$, $N \le N_d = (b^{d+1}-1)/(b-1)$.
  - A level counter in the node statement would give this. leanVM has none [V: `NodeStatement` is $\langle$claims, deferredClaim$\rangle$ at `55333f2b`].
  - The guest caps the fan-out at $b = 32$ [V: `Guest/Limits.lean`; the prover's 200,000 node budget is not checked by the guest].
- **Aggregation is sound classically** [I: leanVM's classical guest statements, not re-checked here]. If every node's witness is in its relation, the root's claims hold.
  - This includes the binding of the node statement's digest: two node statements with one digest would share a seed, and so one proof. In Model II the digest is a Keccak-256 output, and a collision among the adversary's $t$ queries has probability $O(t^3/2^{256})$ (Zhandry's collision bound), about $2^{-76}$ at $t = 2^{60}$ before constants [I].

**The tree game $G_0^T$.** Fix a breadth-first order $u_1, \dots, u_N$ of the nodes, with $u_1$ the root.
1. $A$ runs ($t$ queries) and outputs $(x_{u_1}, \pi_{u_1})$.
2. For $i = 1, \dots, N$:
   - run $V^{f,H}(x_{u_i}, \pi_{u_i}) \to b_{u_i}$;
   - then run §7.9's extractor, $E(u_i) \to w_{u_i}$. The witness $w_{u_i}$ names the children's statements and proofs, which later rounds of step 2 use.
3. The decider checks each $w_u$:
   - its local conditions, and $b_c = 1$ for each child $c$, reusing step 2's bit with no new query;
   - and, as in §7.9, the two committed relations, which queries Keccak-256 again. The $\kappa_{\text{extract}}$ hops below remove these queries.

Two observations:
- **The real event lives in $G_0^T$.** The real game is step 1 plus the root's verifier. Everything after the root's verifier only adds operations at the end, so $\Pr[\text{root accepts} \wedge \text{root statement false}]$ is the same in $G_0^T$.
- **Node failures cover it.** Put $F_u := [\,b_u = 1 \wedge w_u \notin R_u\,]$.
  - Suppose no $F_u$ occurs and the root accepts. A child is reached only through $b_c = 1$, so every extracted node's witness is in its relation.
  - By the soundness of aggregation, the root statement then holds.
  - So $\Pr[\text{win}] \le \Pr[\bigcup_u F_u]$, with all the $F_u$ in one game.

**Hybrids.** These are §7.9's hops, applied once per node, in the order $u_1, \dots, u_N$.
- **$G_0^T \to G_0^{T\prime}$: move each $E(u_i)$ before the $q_V$ Keccak-256 queries of $V(u_i)$.**
  - The move is allowed: $E(u_i)$ needs only the output of $E(\text{parent})$, which comes earlier.
  - The duplex calls of $V(u_i)$ commute with $E(u_i)$ exactly (§7.9).
  - Each swap past one Keccak-256 query costs at most $\sqrt{\kappa_{\text{com}}}$ in norm (Def. 7.3(2)). There are $N q_V$ swaps, so the two final states are within $e := N q_V\sqrt{\kappa_{\text{com}}}$, with $\kappa_{\text{com}}$ taken at the game's total number of Keccak-256 queries.
  - Converting once: $\Pr[G_0^T] \le (1+\delta)\Pr[G_0^{T\prime}] + (1 + 1/\delta)\,N^2 q_V^2\,\kappa_{\text{com}}$.
- **Offline extractability for $u_1, \dots, u_N$, in order, at cost $2\kappa_{\text{offline}}$ each.** For $u_i$, the game up to $V(u_i)$ is §7.9's $G_0'$ for one proof:
  - The adversary is $A$, followed by $E(u_1), \dots, E(u_{i-1})$ and the checks of $u_1, \dots, u_{i-1}$. The challenger's extraction is $E(u_i)$, and the Merkle checks of $V(u_i)$ come after it.
  - The earlier nodes' checks were replaced in earlier hops, so they make no Keccak-256 query. The reduction answers their duplex calls from a locally held compressed $g$ and the fixed $h$, as in §7.9.
  - The earlier $E$'s are $U_{\mathsf{MultiExtract}}$ queries, which Def. 7.3's adversary may make. They add $i - 1$ to its extraction mass.
  - The deciders run only in step 3, so none of them falls before $V(u_i)$.
  - So the reduction is a valid offline adversary that makes $t$ Keccak-256 queries. After the hop, the checks of $V(u_i)$ are checks against the strings of $E(u_i)$.
- **Extraction correctness for $u_1, \dots, u_N$, at cost $\kappa_{\text{extract}}$ each** (Lemma 11.14, with the same reductions). This removes the deciders' Keccak-256 queries, as in §7.9.
- **Drop every $b_{VC}$.** This comes after the $\kappa_{\text{extract}}$ hops, in the order that M1 of the 2026-12-16 review requires.
- **The final game $G_2^{T\prime}$.**
  - No Keccak-256 query follows $A$, so every $E(u_i)$ reads $A$'s final $D_{VC}$, which is also the game's final $D_{VC}$.
  - The game is won if, at some node, the IOR verifier accepts the extracted strings with that node's replayed challenges and the extracted witness fails.

**Winning implies the one bad part.**
- Suppose $G_2^{T\prime}$ is won at node $u$ and every replayed $g$-value is recorded. By Def. 3.6, some group of $u$'s replay flips $\mathsf{KState}$ at the strings extracted from the final $D_{VC}$.
- That group's prefix is $D_g$-valid and escaping, so $(D_g, D_{VC})_{\text{final}} \in P^{(1)}$, §7.9's partition.
- The event is the same for every $u$, because $P^{(1)}$ ranges over all prefixes of all statements.
- **Lemma D(2) holds across statements** [V: Lean, #1547 at `0879a5c`; review m1]. Its proof compares two prefixes of possibly different statements.
  - `seedBlock_injective` is `Function.Injective seedBlock` over all of `Stmt` (`DuplexStateRestoration.lean`, #1509 at `cc9eba7`). The seed case of the uniqueness proof uses it to equate the two statements (`DuplexSplitDatabase.lean:1043`).
  - `absorbGroup_injective` is per context, which is all the proof needs: `eqv_of_predRel` uses it only after the two predecessors are shown equal, statement included.
- **Lemma F(H)** counts live tuples by recorded starts, not by statement, so it holds as stated. Every seed has capacity 0, so $s_0 = 1$ [V].

**Zhandry, then Cor. 5.8.**
- The replays are $N V_g$ classical $g$-queries.
- Zhandry's Lemma 5 with $N V_g$ pairs, then Cor. 5.8 with Lemma E, give
$$\Pr[G_2^{T\prime} \mid h] \le C(q+1)\big[(t + N V_g)\,I_g + t\,I_H\big] + \frac{(q+1)\,N V_g}{\Sigma}, \qquad q := t + N V_g.$$
- Only $A$ queries $H$, so $I_H$ multiplies $t$. The extractions commute with the partition measurement (§7.9; m2 of the 2026-12-16 review).
- Averaging over $h$ works as in §7.9, with $q$ in place of $T_g$ inside $\eta$.

**Theorem C_II** (soundness of a recursive leanVM proof in Model II plus an independent Keccak-256; (shape), H_rel and (depth) assumed). For every $t$-query adversary and every $\delta > 0$:
$$\Pr[\text{root accepts} \wedge \text{root statement false}] \le (1+\delta)\Big[C(q+1)\big((t+NV_g)(\kappa^*+\eta) + t\,I_H\big) + \frac{(q+1)\,NV_g}{\Sigma} + p_{\text{tree}} + 2^{-\lambda} + N\big(2\kappa_{\text{offline}} + \kappa_{\text{extract}}\big)\Big] + \Big(1 + \frac1\delta\Big)N^2q_V^2\,\kappa_{\text{com}},$$
with $q = t + NV_g$ and $I_H = ((k_c+1)\,q + 2t)/2^\sigma$. With $N = 1$ this is exactly Theorem A_II [V: the script checks it].

**Numbers** [V: `theoremC_II_bounds.py` with script v0.10's parameters at `bc52cb9742`, $\delta = 2^{-40}$, fan-out 32]. Each entry is $\log_2$ of the $t$ at which the bound reaches 1.

| $d$ | $N_d$ | C_II, $C = 80$ | C_II, $C = 24$ (provisional) | union with A_II, $C = 80$ | Theorem C (union with A_I), $C = 80$ |
|---|---|---|---|---|---|
| 0 | 1 | 60.84 | 61.71 | 60.84 | 59.84 |
| 1 | 33 | 60.84 | 61.71 | 58.32 | 57.32 |
| 2 | 1,057 | 60.84 | 61.71 | 55.82 | 54.82 |
| 3 | 33,825 | 60.84 | 61.71 | 53.32 | 52.32 |

- **Fan-out 16** gives the same C_II column. The two union columns are then 58.80 / 56.79 / 54.79 and 57.80 / 55.79 / 53.79.
- **The node count shows only when $N V_g$ approaches $t$.** The loss is 0.002 bits at depth 8 ($N V_g = 2^{51}$) and 0.05 bits at depth 9.
- **Terms at $t = 2^{58}$, $d = 3$, $b = 32$, $C = 80$:**
  - leading term $2^{-5.68}$;
  - the $N$ Merkle offline hops $2^{-56.63}$;
  - Merkle flips $2^{-72.51}$;
  - commutation $2^{-93.31}$;
  - $\eta$ $2^{-106.44}$;
  - everything else below $2^{-200}$.

**Status.**
- Proved here on paper, reusing §7.9 step by step.
- **Independent review** (2026-12-19, a separate agent given only this section, §7.8 and §7.9, CDHZ's text and the scripts; report `independent-review-8.2.md`): no Critical or Major finding. Minors m1 to m3 are folded in above. The reviewer re-ran the script, and every quoted number matched.
- **What it still lacks:** a human reader.
- **[I] side points**, beyond Theorem A_II's two ($\ell \le 2^{40}$, and the parse's dependence on the IV):
  - Each offline reduction's Keccak-256 query count is $t$, and its extraction mass grows by at most $N$. The script bounds both by $t$, as in §7.9.
  - The script takes $\kappa_{\text{com}}$ at $t + k + 1 + N q_V$ Keccak-256 queries. That bounds the database at every swap: all swaps happen before step 3, so the deciders' committed-relation queries never enter $\kappa_{\text{com}}$, and the $\kappa_{\text{extract}}$ hops remove them before $G_2^{T\prime}$ (review m2).
  - $\ell$ counts (round, context, move) tuples over all statements, so it already covers every node. Counting per node instead gives $\ell + \log_2 N$, which moves nothing: at $d = 3$, $b = 32$ the bound stays at $2^{60.84}$ for $\ell$ up to $2^{80}$ [V: script, Section 5; review m3].
- **Hypotheses shared with Theorem C:** H_rel and (depth). Theorem C_II needs (depth) only to bound $N$, and loses less than 0.01 bits for any $N$ with $N V_g \le 2^{51}$.

**What it does not give.**
- **Model I.** Theorem C in Model I uses Thm. 11.3 as a black box. The same global form there needs §7.9's direct argument written out for Theorem A_I (§7.9, last bullet).
- **The permutation model** (Q-transfer, or Q1 with Q2-P) and **the AROM gap** (H_rel). Both stay open, as they are for Theorem C.

**Changes elsewhere in the draft.**
- **§8.1:**
  - replace "A depth-free version would need Thm. 11.3's extraction terms to be global (point 2). That is new work (OP4)." with a pointer to §8.2;
  - update the safe form to fan-out 32: $N_d = (32^{d+1}-1)/31$, giving 57.32 / 54.82 / 52.32 at `bc52cb9742`'s counts.
- **§9:** add the row "Theorem C_II, $d \le 8$, $b = 32$ | Model II plus Keccak-256, under H_rel and (depth) | proved here on paper; reviewed by an independent agent (2026-12-19) | **60.8**".
- **§10:** OP4 becomes "done on paper in Model II (§8.2); open in Model I and in the QRPM".
