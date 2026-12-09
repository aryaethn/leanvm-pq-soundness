# Post-quantum soundness of leanVM: a 58-bit bound in a two-oracle QROM, and what is still open

*Draft for feedback. Analysis at leanVM commit `ca09ce81` (2026-12-08). Working draft, scripts and reports: https://github.com/aryaethn/leanvm-pq-soundness. An ePrint version is in preparation.*

## TL;DR

- leanVM's README states "125-bit ROM (62-bit QROM) soundness". The 125 bits have a classical proof in Lean. As far as I can find, the 62 bits have no proof. It is the generic Grover ceiling, $\approx 125/2$.
- I prove a concrete post-quantum **knowledge-soundness** bound for one leanVM proof, against quantum adversaries with superposition access to the oracles:
$$\varepsilon(t) \approx 320\,t^2\cdot 2^{-125},$$
  plus terms that are $2^{-58}$ or smaller at the relevant $t$. The bound stays below $1/2$ up to $t = 2^{57.84}$ queries: **about 58 bits.**
- **The model is idealized.** The Fiat-Shamir transcript and Keccak-256 are two *independent* random oracles. This is the same model as the first step of leanVM's own Lean proof. Nothing is proved yet for the real setting, where both are built from one Keccak-f[1600] permutation (the quantum random permutation model, QRPM).
- **The gap to the attack is 4.3 bits.** Grover reaches success $1/2$ at $2^{62.15}$ queries. The constant 320 ($\approx 2^{8.3}$) comes from the post-quantum Fiat-Shamir machinery of Chiesa, Di, Hu and Zheng (CDHZ, ePrint 2025/2166).
- **How the proof works:**
  - it applies CDHZ's straight-line knowledge-soundness theorem for the BCS transformation (their Thm. 11.3);
  - it adds five bridging lemmas from leanVM's real transcript to CDHZ's idealized construction;
  - one of them is machine-checked in Lean against leanVM's own classical soundness certificate.
- **A finding on Merkle domain separation.** leanVM's Merkle trees share one hash oracle with no tree index, whereas CDHZ give every tree its own oracle.
  - I re-derived the relevant parts of CDHZ (Sections 8.3, 9 and 11.4) for one shared oracle. Exactly one error term changes: online extraction grows by a factor $(k_c+2)/3$, with $k_c \le 6$ trees per proof.
  - For leanVM that is $2^{-72.1} \to 2^{-70.7}$, so no tree index is needed.
- **Recursion.** A union bound over the aggregation tree gives 56.3, 54.3 and 52.3 bits at depths 1, 2 and 3, under one modeling assumption (below). A depth-free bound is open.
- **What is open:** two lemmas for the permutation model, Q1 and Q2, described below. Help is welcome.

## 1. Setting

**The transcript** [verified in code at `ca09ce81`]:
- It is an overwrite-mode duplex sponge over Keccak-f[1600]: rate in lanes 0 to 15, capacity in lanes 16 to 24 (576 bits).
- Prover scalars live in a 128-bit extension field $E$ and are absorbed with a domain tag (1 for scalars, 4 for proof-of-work nonces).
- Each challenge is lanes 0 and 1 of its own permutation output. A grind checks the low $b$ bits of lane 2 of the same output.
- The sponge is seeded with $\mathrm{IV} = \text{Keccak-256}(\texttt{"leanvm-v1"}\,\|\,\text{bytecode})$ and the public input.

**Merkle trees:**
- They use Ethereum Keccak-256 over the same permutation. Nodes hash 64 bytes; leaves are 512 bytes at level 0 and 256 bytes deeper.
- No tree index, level or position enters any hash input.
- There is one tree per WHIR level: 3 to 6 per proof, depending on the shape.

**Error budget:**
- Every challenge group is ground so that its round-by-round error times $2^{-b}$ is at most $\varepsilon^* = 2^{-125}$. This is `SECURITY_BITS = 125`, and the bus fingerprint group attains it exactly.
- WHIR runs in the Johnson list-decoding regime, with lists of at most 166 at level 0.
- The largest measured proof has $k = 546$ challenge groups; $k$ enters the bound only negligibly. The verifier makes $q_V \le 13708$ hash calls (Lean's `leanVmQueryBound_eq`).

**What leanVM already proves classically (in Lean, in-tree):**
- a knowledge-soundness theorem with two random oracles and a straight-line extractor that list-decodes the first commitment;
- a transfer to the random-permutation model at cost $(Q + 13708\cdot 2^{30})^2/2^{508}$.

The question here is what survives against a quantum adversary.

## 2. The model (Model I)

- **Two independent random oracles**, both with quantum query access:
  - $H$: Keccak-256 as a random function on byte strings (Merkle trees and the IV);
  - $T$: the transcript, as a random function of the absorbed block sequence. Each squeeze is $T$ of the history so far.
- **$t$ counts** all of the adversary's quantum queries to $H$ and $T$.
- **Why this model:** it is the model of step 1 of leanVM's classical proof, and the one CDHZ's theorems are stated in. Moving to one shared permutation is the open part (§6).

## 3. The result

**Theorem A (Model I, knowledge soundness).** For every $t$-query quantum prover, the probability that the verifier accepts while leanVM's extractor fails to output a valid witness is at most
$$
\begin{aligned}
\kappa(t) \le{}& 320\,(t+k+1)(t+k)\,\varepsilon^* + \frac{4(t+k+1)\,k}{2^{128}} \\
&+ \frac{32\,\ell_{\max} + 1280\,t(2t+1)^2 + 128\,(1+q_\Pi)\log_2\ell_{\max}}{2^{256}} \\
&+ \frac{320\,(k_c+2)(t+2)(t+2+q_V+k)^2 + 160\,q_V^2\,(k_c + 2(t+1+k+q_V) + 2)}{2^{256}}.
\end{aligned}
$$

The four lines are:
1. **Fiat-Shamir state restoration.** CDHZ Thm. 6.10, with a factor 4 from Thm. 11.3.
2. **Guessing a 128-bit challenge.**
3. **Merkle extraction and offline binding.** This line also includes the statement binding through the IV.
4. **Merkle online extraction and commutation**, with the shared-oracle constants of §5.

**Parameters:** $\varepsilon^* = 2^{-125}$, $k = 546$, $q_V = 13708$, $k_c = 6$, $q_\Pi \le 1024$ and $\ell_{\max} \le 2^{34}$ (the last two are upper estimates).

| $t$ | bound | dominant term |
|---|---|---|
| $2^{48}$ | $2^{-20.7}$ | Fiat-Shamir |
| $2^{56}$ | $2^{-4.7}$ | Fiat-Shamir |
| $2^{57.84}$ | $1/2$ | Fiat-Shamir |
| $2^{58}$ | $2^{-0.68}$ | Fiat-Shamir. Merkle terms $\le 2^{-69.7}$, guessing $2^{-58.9}$ |

The adaptive-soundness form (CDHZ Thm. A.1) gives the same numbers.

**Reading the number.** For $t \gg k$ the bound is $t^2/2^{116.7}$. A generic attack (Grover on one $2^{-125}$ event) reaches success $1/2$ at $2^{62.15}$ queries, so no statement of this kind can go above about 62. The 4.3-bit gap is the constant 320.

## 4. How the proof goes

The route is CDHZ's Thm. 11.3: straight-line knowledge soundness of BCS for interactive oracle reductions, with relaxed round-by-round knowledge soundness and post-quantum Merkle multi-extraction. Five pieces connect it to leanVM.

**Grinding is salted randomness (Lemma G).**
- If a group's randomness is extended by $b$ uniform bits that the verifier requires to be zero, every round-by-round (knowledge) error is multiplied by $2^{-b}$.
- The nonce then sits in CDHZ's salt slot.
- This is a short, exact argument on the state function. CDHZ do not discuss grinding.

**Multi-call groups collapse (Lemma C1).**
- Some challenge groups span many permutation calls: up to 38 calls, or 45 at the worst shape. Later calls in a group squeeze with an all-zero rate.
- If $T$ is a random function on block sequences, the cells $T(h), T(h\|0), T(h\|0\|0), \dots$ are disjoint across group starts, provided every group start ends in a nonzero block. Every group start does, because of the domain tag (machine-checked; see below).
- So a whole group is one oracle call.
- One subtlety:
  - With one group per *protocol message*, 10 to 12 messages per proof start with an all-zero block. They continue the previous message's cell, so they are not independent rounds.
  - leanVM's Lean proof already merges these pairs, with errors $4/|E|$ and $7/|E|$, both below $2^{-125}$. The spec lists them as separate steps.

**The bridging obligations O1 to O5:**
- **O1, plain messages.** Prover scalars absorbed in the clear are commitments under the identity scheme, multiplied with Merkle. Its extraction errors are Merkle's.
- **O2, one transcript oracle.** One oracle over histories equals CDHZ's per-round oracles. The proof is an encoding argument, using three layout facts that are lemmas in Lean (determinism, injectivity, round separation by nonzero group-start blocks).
- **O3, statement binding.** The IV is exactly CDHZ's *committed relation*: the bytecode is the implicit instance, committed by a one-leaf Merkle tree on its own input-length class. No separate argument is needed.
- **O4, one shared Merkle oracle.** See §5.
- **O5, leanVM's certificate gives CDHZ's hypothesis.**
  - leanVM's Lean development has a classical "doom" certificate: per-group escape bounds, with `anyCert_bound` at $2^{-125}$ for every history.
  - I define a knowledge state function `KState` from it and machine-checked, in Lean, CDHZ's three clauses of relaxed round-by-round knowledge soundness:
    - prover moves keep the state;
    - a group moves it from 0 to 1 with probability at most the certificate's $\varepsilon(h)$;
    - acceptance with no good list-decoding candidate is an escape.
  - That is 97 theorems, with no `sorry` and only standard axioms: https://github.com/aryaethn/leanVM/blob/fa8ac52eba602f13874bc84b629cae4094363dcb/formal/lean_vm/LeanVM/Protocol/PQBridge.lean.
  - One correction came out of the formalization. The certificate's doom holds at the first commitment *always*, so the extractor's failure has to enter through the last group, not the first.

**What is machine-checked and what is on paper:**
- O5 and O2's layout facts are in Lean. The other steps are paper proofs.
- One formalization step remains: a simulation theorem from Lean's sponge model to the real run, which today holds clause by clause.

## 5. Shared Merkle oracle: what changes

- **The difference.** CDHZ domain-separate the commitment oracle into one oracle per commitment, attaching an index to each root and rejecting repeated indices. They say this is "for better bounds". leanVM hashes every tree with the same Keccak-256 and no tree index.
- **The re-derivation.** I went through every step of CDHZ Sections 8.3, 9 and 11.4 that uses separate oracles or distinct indices. The full list is in the write-up. Results:
  - Binding, commutation, extraction correctness and offline extractability keep CDHZ's bounds.
    - With one database, Merkle binding becomes "no collision in the shared database". Collisions across trees count, and the instability $t/2^{256}$ is unchanged.
    - The commutation error becomes $80(k_c+2t+2)/2^{256}$, which is no larger than CDHZ's $240(t+1)/2^{256}$ once $t \ge k_c$.
  - **Online extraction changes.** Each Fiat-Shamir query records the whole tuple of earlier commitments.
    - With separate oracles, a tuple puts at most one root into each database.
    - With one oracle, it puts all $k_c$ roots into the same database.
    - So the online error grows from $240\,w\,t^2/2^{256}$ to $80(k_c+2)\,w\,t^2/2^{256}$.
- **Cost for leanVM:** a factor $8/3$, so $2^{-72.1} \to 2^{-70.7}$ at $t = 2^{58}$. Even the unconditional $k_c = 546$ gives $2^{-64.6}$.
- **A side condition.** CDHZ fix each tree's length in advance, but leanVM's depths depend on the proof shape (60 shapes). I checked in the code that every tree's depth and leaf size depend only on three things, all absorbed before that tree's root:
  - the eight announced sizes;
  - the bytecode length;
  - constants.
- The proof format has no length fields, so a prover cannot pick a depth after seeing challenges. The extractor reads the bytecode length from the IV's preimage. This costs nothing, because CDHZ's proofs already hold the other oracle's database fixed.

## 6. What this does not show

**The real permutation model is open.** In leanVM the transcript and Keccak-256 share one Keccak-f[1600] permutation, and a quantum adversary can query it both forward and backward. A proof needs two lemmas that, as far as I know, do not exist:
- **Q1, online extraction for compressed permutation oracles.**
  - CDHZ's Merkle machinery uses Zhandry's compressed *function* oracle.
  - The recent two-sided compressed *permutation* oracle of Carolan and Majenz (arXiv 2609.28469) has a sparsity lemma only for *increasing* database properties, and no online extraction.
  - Merkle extraction is not increasing: a preimage queried after its root was absorbed fills in a subtree and can turn a doomed round into an escaped one.
  - So the "direct" route, a sparsity bound on one bad event, does not go through.
- **Q2, multi-call groups in the permutation model.**
  - In Model I a 17-call group is one call (Lemma C1). With a real permutation, the later links are keyed by the previous capacity, and naive bounds degrade with the chain length $m$.
  - This cannot be avoided: the group that attains $\varepsilon^* = 2^{-125}$ (the bus fingerprint) is itself a 17-call group. A permutation-model theorem restricted to single-call groups would say nothing about leanVM's leading term.
  - I have the classical multi-call case (a martingale argument), but not the quantum one.
- **Consistency check.** If Q1 and Q2 hold with CDHZ's constants, the permutation-only terms (capacity guesses, simulation) are about $2^{-335}$ at $t = 2^{58}$, and the result would still be 58.3 bits.

**Recursion uses a union bound.**
- CDHZ's extractability definition lets the adversary call the extractor, so "adversary plus the extractors on the path to a node" is a legitimate adversary. Thm. 11.3 then applies at every node of the aggregation tree.
- With $N_d$ nodes (assuming up to 16 children per node), this gives 56.3, 54.3 and 52.3 bits at depths 1, 2 and 3.
- Two caveats:
  - **The AROM gap.** The node relation ("each child proof verifies") computes Keccak inside the circuit, while CDHZ's relations may query the oracle. I *assume* the relativized node relation (H_rel); this is the arithmetized-random-oracle gap.
  - **A depth-free bound** would need CDHZ's extraction terms to be global events. Their Fiat-Shamir term already is, but the Merkle terms are not.

## 7. Suggested wording for the README

Something like:

> 125-bit soundness in the ROM (Lean). Post-quantum: about 58-bit knowledge soundness proved against quantum adversaries in a two-oracle model (transcript and Keccak-256 as independent random oracles) https://github.com/aryaethn/leanvm-pq-soundness; 62 bits is the generic Grover ceiling, not a proved bound. A proof for the single-permutation setting is open.

## 8. Open problems, and where help would be useful

1. **Q1:** online extraction (a commutator bound in the style of Don-Fehr-Majenz-Schaffner) for a two-sided compressed permutation oracle, enough to run CDHZ's Merkle multi-extraction.
2. **Q2:** a state-restoration bound for chained squeezes in the QRPM whose loss does not grow with the chain length. Two candidate routes:
   - a potential-operator version of the Carolan-Majenz sparsity lemma;
   - an oracle that answers a group's first call with the whole chain.
3. **A depth-free recursion bound.**
4. **Closing the AROM gap** for the node relation.
5. **Tighter constants.** The 4.3 bits between 58 and 62 come from CDHZ's factor 320. Is it inherent to state restoration with quantum queries?

Comments, corrections and collaborators are very welcome. The coordination issue in the leanVM repository is https://github.com/leanEthereum/leanVM/issues/1056.

## References

- How to Prove Post-Quantum Security for Succinct Non-Interactive Reductions (Chiesa, Di, Hu, Zheng): https://eprint.iacr.org/2025/2166
- Compressed Permutation Oracles Revisited (Carolan, Majenz): https://arxiv.org/abs/2609.28469
- Compressed Permutation Oracles (Carolan): https://eprint.iacr.org/2025/1734
- Improved Soundness for Compressed Permutation Oracles and Tight Quantum Preimage and Collision Bounds for the Sponge (Kim): https://eprint.iacr.org/2026/2135
- Online-Extractability in the Quantum Random-Oracle Model (Don, Fehr, Majenz, Schaffner): https://eprint.iacr.org/2021/280
- On the Compressed-Oracle Technique, and Post-Quantum Security of Proofs of Sequential Work (Chung, Fehr, Huang, Liao): https://eprint.iacr.org/2020/1305
- Succinct Arguments in the Quantum Random Oracle Model (Chiesa, Manohar, Spooner): https://eprint.iacr.org/2019/834
- A Fiat-Shamir Transformation From Duplex Sponges (Chiesa, Orrù): https://eprint.iacr.org/2025/536
- The Sponge is Quantum Indifferentiable (Alagic, Carolan, Majenz, Tokat): https://eprint.iacr.org/2025/731
- Proof-Carrying Data From Arithmetized Random Oracles: https://eprint.iacr.org/2023/587
- leanVM repository: https://github.com/leanEthereum/leanVM
- leanVM PR #760: https://github.com/leanEthereum/leanVM/pull/760
