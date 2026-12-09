# Post-quantum soundness of leanVM's Fiat-Shamir compilation

**Working draft v0.1 (2026-11-11). Theorem A, its proof skeleton, and the Keccak realization lemma.**

Target of the pinned facts: leanVM at commit `64f80302521d8d51a2de03c7f257855b084f57bd`; Lean verifier pin `40f877dc2c858f013c5974ab71ca594b31a7aec9`.

---

## 0. TL;DR

- **Theorem A (ideal-oracle model, hash-agnostic).** For leanVM's parameters the bound is `320·(t+k+1)(t+k)·2^-128` plus terms of order `t^3/2^256`. It stays below 1 up to `t = 2^59.84` quantum queries, 4.16 bits under the heuristic `2^64` (computed, script attached). It holds for leanVM once the obligations O1 to O5 of Section 6 are proved.
- **Grinding is a short lemma, not a research gap.** Treat the proof-of-work bits as extra verifier randomness and the nonce as the salt of the state-restoration game. The per-round error becomes `2^-b · ε` exactly. This corrects what I said earlier.
- **The transcript is exactly an overwrite sponge.** leanVM's duplex with rate 1024 and capacity 576 is the "Msponge" for which the sponge paper proves quantum indifferentiability as an intermediate step, without the extra length factors of its headline theorem. This is better than my earlier estimate.
- **Two realization results, with different quality.**
  - Merkle hash independent of the transcript permutation (the SHA-256 or BLAKE Merkle case): the loss is small; the end-to-end bound stays near `2^59` to `2^60` (indicative).
  - Keccak everywhere, as deployed: a rate mismatch on lane 16 forces a detour that costs a factor `2ℓ` in queries; the bound drops to about `2^47` (indicative).
- **What is proved today vs. open.** Proved from published theorems plus lemmas in this file: Theorem A0 (clean compiler). Still to prove: five bridging obligations (O1 to O5) that connect A0 to leanVM's actual compiler. Open research: a tight permutation-model bound and knowledge soundness there (Section 9). That part is where a strong standalone result sits.
- **Verification work for your Claude Code** is listed in Section 10 (Lean 4, Python/SageMath, Rust). Two Python scripts are attached and already run here.

---

## 1. Conventions

| Tag | Meaning |
|---|---|
| **[V]** | Verified by me against the source named next to it (repo file, paper statement, or a script I ran). |
| **[I]** | Inferred, estimated, or reasoned by me. Not checked against a source or a machine. |
| **LIT** | Proved in the literature; I rely on the published statement. |
| **HERE** | Proved in this file (short proof given, or machine-checked at toy size). |
| **TODO** | Needs a proof; I expect it to be routine. |
| **OPEN** | Research problem; not routine. |

Notation: `t` = adversary's quantum queries; `k` = number of challenge groups; `q_V` = verifier's oracle queries; `σ` = Merkle digest bits; `b_i` = proof-of-work bits before group `i`; `ε_i` = round-by-round (RBR) soundness error of group `i`; `ε* = max_i 2^-b_i · ε_i`; `ℓ` = number of permutation calls in one transcript.

Limits of this sandbox: I could not build leanVM or run `lake build` here (blocked), so nothing in the Lean development was re-checked by machine. All Lean statements below were read from the source files.

---

## 2. Facts the draft stands on

### 2.1 leanVM's transcript [V: `doc/leanvm/body/08-end-to-end-protocol.tex`, `crates/verifier/src/transcript.rs`]

- Duplex sponge in overwrite mode over Keccak-f[1600]. Rate = lanes 0..15 (1024 bits). Capacity = lanes 16..24 (576 bits).
- Seed: from the zero state, write the 256-bit IV in lanes 0..3 and the 256-bit public-input digest in lanes 4..7, permute. IV = Keccak-256(tag `leanvm-v1` ‖ bytecode).
- Absorb: prover scalars (elements of E = GF(2^192)) wait in a buffer of at most four. One permutation call writes scalar `i` over lanes `4i..4i+3` as three limbs plus a tag (1 = sent scalar, 4 = grinding nonce), zeroes the rest of the rate, keeps the capacity. A fifth scalar first flushes the four waiting.
- Squeeze: every challenge is one permutation call that takes whatever waits; the challenge is lanes 0..2 of the output. With nothing waiting, the rate written is all zero.
- Grinding: the nonce is absorbed with tag 4, a challenge is drawn, its low `b` bits of lane 0 must be zero, and that challenge is used for nothing else.
- Merkle openings are not absorbed; only the scalar stream is (`Transcript::merkle` makes no sponge call).
- Merkle trees hash with Keccak-256, same permutation, rate 1088 (lanes 0..16), capacity 512. Nodes hash a 64-byte pair. Leaves hash `leaf_words` 8-byte words: `2^fold` words at level 0 and `3·2^fold` at later levels (`crates/verifier/src/whir.rs`), which is 512 and 384 bytes for folding factors 6 and 4 [I for the factor values]. No tree index or level tag enters any hash input.

Consequence used later [I, from the code above]: every history at which a group of challenges starts ends in a block that contains at least one scalar, hence a nonzero tag, hence a nonzero block.

### 2.2 leanVM's classical proof in Lean [V: files under `formal/lean_vm/LeanVM/Protocol/`]

- `Compile/Prog.lean`, `structure Cert`: a doom predicate `D` on event histories, an escape bound `ε` per history, three "prover moves keep doom" fields (`read`, `grind`, `commit`), a `group` field (from a doomed boundary history, the group of challenges ends outside doom with probability at most `ε h`), and `final` (an accepting verdict is never doomed). The file describes this as round-by-round soundness with the challenges between two prover messages taken together.
- `Compile/Rom/Sound.lean`, `romSound`: for an adversary with `QA` queries and a verifier with `QV`, `Pr[accept and some boundary prefix of the extracted history is doomed] ≤ (QA+QV)·(εmax + failBound)`, under the hypothesis `2^-min(grindBits h, 64) · ε(h) ≤ εmax` for every history. So the Lean development already treats grinding as a multiplicative discount on the group's escape bound.
- `EndToEnd/Sound/Statements.lean`, `anyCert_bound`: that hypothesis holds with `εmax = 2^-128`.
- `LeanVMSound.lean`: knowledge soundness in a two-oracle random-oracle model (Keccak-256 as a random oracle, Keccak-f as a random function): `soundnessError Q = (Q + 12006)·(2^-128 + 5·(Q + 12006)/2^256) + 12006/2^256`. The verifier makes at most 12006 oracle queries. The extractor is straight-line and deterministic: it list-decodes the first committed word at the Johnson threshold (at most `2^12` candidates) and returns a candidate that is a valid execution.
- `EndToEnd/Sound/Theorem.lean`, `doomed_of_not_extracted`: an accepted proof on which that extractor fails has a doomed boundary prefix (the prefix up to the first commitment).
- `LeanVMRpm.lean`: a second step transfers the statement to the random-permutation model at a cost `q^2/2^508`, using that Keccak padding sets the top bit of byte 135 (top byte of lane 16) while duplex blocks leave lane 16 zero.

### 2.3 Published results used

- **CDHZ** (Chiesa, Di, Hu, Zheng; ePrint 2025/2166) [V: statements read from the PDF]:
  - Def. 3.3, 3.4: state function, RBR soundness errors `(ε_1..ε_k)`. Def. 3.5, 3.6: knowledge state function, relaxed RBR knowledge soundness with extractor `E_RRBR`. (Def. 3.3's "prover moves" bullet prints "= 1" where Def. 3.5 prints "= 0"; I read the former as a typo. [I])
  - Def. 6.1: post-quantum state-restoration game; round randomness is `rnd_i(statement, Π_1..Π_i, σ_1..σ_i)` where the `σ_j` are prover-chosen salts.
  - Thm. 6.9: `ε_sr ≤ 80·(t+k+1)(w+k)·ε_RBR + (t+k+1)·k/2^r_min`. Thm. 6.10: same with `κ_RRBR`.
  - Thm. 8.3 (Merkle trees, one oracle per tree): `κ_com ≤ 240(t+1)/2^σ`, `κ_extract ≤ 8·n·ℓ_max/2^σ`, `κ_offline ≤ 160·w·t^2/2^σ + 16·qs·log ℓ_max/2^σ`, `κ_online ≤ 240·w·t^2/2^σ`.
  - Construction 11.7 (BCS): per-round oracles `f_i^FS`, per-commitment oracles `f_i^VC`; challenge `i` is `f_i^FS(x, commitments 1..i, salts 1..i)`.
  - Thm. A.1 (adaptive soundness) and Thm. 11.3 (straight-line knowledge soundness) for that construction.
  - The paper does not discuss grinding.
- **ACMT** (Alagic, Carolan, Majenz, Tokat; ePrint 2025/731) [V: Theorem 7.22 and its proof read from the rendered page]:
  - Thm. 7.22: the full padded sponge over a random permutation with two-way quantum access is indifferentiable from a random oracle with advantage `O(l^2·sqrt(q^9·2^-min(r,c)) + l^3·(q^5·2^-min(r,c))^(1/4))`.
  - Its proof first shows the bound `O(sqrt(q^9·2^-min(r,c)) + l·(q^5·2^-min(r,c))^(1/4))` for the **Msponge**: the sponge that replaces the rate by each input block instead of XORing it (Section 5.2). Lemma 5.4 then converts to the XOR sponge with inputs in `({0,1}^r)^*` and one squeeze at a factor `O(l)`; Claim 3.15 adds padding and long outputs at another factor `O(l)`.
  - Lemma 5.5: for a random `f`, `f∘fix` is again uniformly random, where `fix` is the bijection between XOR-form and overwrite-form inputs. Lemma 5.6: one `l`-block query to `f` costs `O(l)` queries to `f∘fix`.
  - Section 7.6 reports a gap in the earlier Merkle-Damgård quantum indifferentiability proof.
  - The hidden constants are not stated. Every number derived from these bounds below is **indicative**.
- **Chiesa-Orrù** (ePrint 2025/536) [V]: classical security of duplex-sponge Fiat-Shamir in the ideal permutation model; lists post-quantum security as open.
- **Feistel Tools** (Huang, Hülsing, Maram, Ritsch, Saha; ePrint 2026/146) [V]: post-quantum zero knowledge of duplex-sponge Fiat-Shamir; soundness only for 3-round protocols (Appendix G), with a `(4q+1)^8`-type loss.
- **Carolan** (ePrint 2025/1734) [V]: compressed permutation oracle; Thm. 7.5 is a search bound for two-way permutation queries in terms of a sparsity parameter and a distance term `Dist(q)`.
- **Kim** (ePrint 2026/2135) [V: abstract page only]: `Dist(q) ≤ 4q/sqrt(N)` for `q ≤ N/4`.
- **Bünz, Chen, Guan** (ePrint 2026/2326, October 2026) [V: abstract page only]: proofs of work for Fiat-Shamir in the classical random oracle model. No quantum statement in the abstract. Read it before writing the related-work section.

---

## 3. Setup

### 3.1 Protocol class

A **grinding IOP** consists of:

- a public-coin IOP with `k` challenge groups. Before group `i` the prover sends `m_i = (a_i, W_i)`: a plain part `a_i` that the verifier reads in full and an oracle part `W_i` (possibly empty) that it reads at few positions. Group `i` is `r_i` uniformly random bits `ρ_i`;
- a state function with RBR errors `ε_1..ε_k` in the sense of CDHZ Def. 3.4 (or a knowledge state function with errors `κ_i`, Def. 3.6);
- proof-of-work sizes `b_1..b_k ≥ 0`.

### 3.2 Model I (ideal oracles) and the compiled argument

Two independent random oracles:

- `H : {0,1}^* → {0,1}^σ` for Merkle trees and the statement digest;
- `T : {0,1}^* → {0,1}^L`, the **transcript oracle**, called once per group.

Compiled verifier, on statement `x` and proof `(a_i, root_i, ν_i, openings)`:

1. For `i = 1..k`: compute `(τ_i, ρ_i) := T(enc(x, a_1, root_1, ν_1, .., a_i, root_i, ν_i))`, where `ν_i` is the nonce (empty if `b_i = 0`), `τ_i` is the first `b_i` bits and `ρ_i` the next `r_i` bits.
2. Reject unless every `τ_i = 0^b_i`.
3. Run the IOP verifier with challenges `ρ_1..ρ_k`, answering its oracle queries from the openings, each checked against `root_i` with `H`.

`enc` must be injective, and the encoding of a group-`i` input must determine `i`.

The essential design point: **the proof-of-work bits and the group's challenges come out of the same oracle call.** Section 8.1 shows leanVM's chained squeezes satisfy this exactly.

---

## 4. Lemma G (grinding) [HERE]

**Lemma G.** Let an IOP have RBR soundness errors `(ε_i)` with state function `State`. Define IOP' whose group-`i` randomness is `(τ_i, ρ_i)` with `τ_i` uniform in `{0,1}^b_i`, and whose verifier rejects unless all `τ_i = 0`, then runs the original verifier on the `ρ_i`. Then IOP' has RBR soundness errors `(2^-b_i · ε_i)`. The same holds for relaxed RBR knowledge soundness, with the same extractor applied to the transcript with the `τ_i` removed.

*Proof.* Write `strip(tr)` for `tr` with all `τ_j` removed. Put `State'(x, tr) := 0` if some completed `τ_j ≠ 0`, and `State'(x, tr) := State(x, strip(tr))` otherwise.

- Empty transcript: unchanged.
- Prover moves: a nonzero `τ_j` stays in the transcript, and otherwise `State` already has the property.
- Full transcript: `State' = 1` iff all `τ_j = 0` and the original verifier accepts, which is the acceptance condition of IOP'.
- Verifier move `i` from a transcript with `State' = 0`: if an earlier `τ_j ≠ 0` the state stays 0. Otherwise `State(strip(tr)) = 0`, and `State'(tr ‖ (τ_i, ρ_i)) = 1` requires `τ_i = 0` and `State(strip(tr) ‖ ρ_i) = 1`. The two are independent, so the probability is at most `2^-b_i · ε_i`.

For knowledge soundness set `KState'(x, tr, w) := [all completed τ_j = 0] ∧ KState(x, strip(tr), w)` and `E'(x, tr, w) := E(x, strip(tr), w)`; the event of Def. 3.6 for IOP' is contained in `{τ_i = 0}` intersected with the event for IOP on `ρ_i`. ∎

Machine check: exact equality on random toy rounds, `collapse_toy_check.py`, Check 3 [V].

**Why this suffices.** In the state-restoration game the prover may re-query `rnd_i` with a fresh salt as often as its budget allows. That is grinding. So "Fiat-Shamir with grinding" is Fiat-Shamir of IOP' with the nonce in the salt slot, and CDHZ's lifting applies with `ε_RBR = ε*`. The honest prover differs (it searches for a good nonce instead of sampling one salt), which affects completeness and prover time only.

---

## 5. Theorem A

### 5.1 Theorem A0 (clean compiler) [LIT + HERE]

Let a grinding IOP be compiled with CDHZ Construction 11.7 applied to IOP': every prover message Merkle-committed with its own oracle `f_i^VC`, one oracle `f_i^FS` per group, the nonce as the salt. Then for every `t`-query quantum adversary the adaptive soundness error is at most

```
ε_A(t) =   320·(t+k+1)(t+k)·ε*                 (Fiat-Shamir lifting)
         + 4·(t+k+1)·k / 2^r_min                (guessing a group's output)
         + 640·t·(2t+1)^2 / 2^σ                 (Merkle, offline)
         + 64·q_Π·log2(ℓ_max) / 2^σ             (Merkle, offline)
         + 960·(t+1)·(t+1+q_V+k)^2 / 2^σ        (Merkle, online)
         + 480·q_V^2·(t+k+q_V+2) / 2^σ          (extractor commutation)
```

with `ε* = max_i 2^-b_i·ε_i`, `q_Π` the number of opened positions, `ℓ_max` the longest committed oracle, `r_min` the shortest group output.

*Proof.* Lemma G gives IOP' RBR error `ε*`. CDHZ Thm. 6.9 gives `ε_sr ≤ 80(t+k+1)(w+k)ε* + (t+k+1)k/2^r_min`. CDHZ Thm. 8.3 gives the Merkle terms. CDHZ Thm. A.1 combines them as `4ε_sr + 4κ_offline + 4κ_online + 2q_V^2·κ_com` with the argument shifts printed there. I bounded every probability mass (`w_FS`, `w_VC`, `w_MultiExtract`) by `t` or `t+1`, the worst case of the maximum in Thm. A.1. ∎

Two caveats on the constants [I]: the argument order of `κ_online` differs between Thm. 8.3 and Thm. A.1 as printed, so I bounded its mass argument by `t+1` either way; and Thm. A.1 is given in the paper with a proof sketch that points to the proof of Thm. 11.3.

**Knowledge form.** With relaxed RBR knowledge errors `κ_i`, CDHZ Thm. 6.10 and Thm. 11.3 give the same shape with `κ* = max_i 2^-b_i·κ_i` in the first term, `8κ_offline` instead of `4κ_offline`, and a `κ_extract` term that vanishes when there is no committed input. Transcribing the exact argument shifts of Thm. 11.3 is task P3. [I until done]

**Tightness.** When the RBR bound of some round is attained, the first term cannot be improved beyond constants: Grover search over nonces (or over any prover message) for an escaping challenge succeeds with probability of order `t^2·ε*`. So for `ε* = 2^-128` the best possible statement of this kind is "about 64 bits", and A0 gets within `log2(320)/2 = 4.16` bits of it.

### 5.2 Theorem A (leanVM-shaped compiler) [A0 + obligations O1 to O4: TODO]

Same bound, plus `O(t^3/2^σ)` for statement hashing, for the compiled argument of Section 3.2: one transcript oracle `T` for all groups, one hash oracle `H` for all trees and the statement digest, plain messages absorbed in the clear, nonces only in grinding rounds.

Theorem A follows from A0 once O1 to O4 below hold. O5 connects the hypothesis "RBR error `ε_i`" to what leanVM's Lean development proves.

### 5.3 What Theorem A does and does not say

- It **is** a soundness statement against quantum adversaries with superposition access to the oracles (the QROM). In that model it is the quantum counterpart of Step 1 of leanVM's classical Lean proof.
- It is **not** a statement about Keccak-f, SHA-256 or BLAKE as concrete functions, and not yet a statement in the permutation model. That is Section 8.
- It is hash-agnostic by construction: nothing in Model I depends on how `H` and `T` are built.

---

## 6. Bridging obligations

| ID | Statement | Status | Proposed proof | Check with |
|---|---|---|---|---|
| **O1** | Plain messages. CDHZ commits every prover message. A plain message `a_i` is an oracle committed by the identity commitment (`cm = a_i`, opening = comparison). Its multi-extractability errors are all 0. | TODO | Verify CDHZ Def. 7.3 clause by clause for the identity scheme: the extractor outputs `cm` and never touches the oracle database, so the commutation and recording terms vanish. | Paper proof |
| **O2** | One transcript oracle. `T` on encoded histories is equivalent to independent per-round oracles if `enc` is injective and determines the round. Salts are empty in non-grinding rounds. | TODO | Restrictions of one random function to disjoint domains are independent; a query to `T` is a query to the combined oracle `(i, input)` of CDHZ Def. 6.1. Needs "layout determinism": message lengths and the round structure depend on earlier prover messages, never on challenges. | Lean (task L4) |
| **O3** | Statement binding. The transcript sees `IV = H(tag ‖ bytecode)`, not the bytecode. | TODO | Either treat the bytecode as a committed input in CDHZ Thm. 11.3 and add a collision bound, or bound directly the event that two bytecodes with the same IV appear. Cost `O(t^3/2^σ)`, same order as the Merkle terms. | Paper proof |
| **O4** | One hash oracle for all Merkle trees. CDHZ Thm. 8.3 assumes one oracle per tree. leanVM uses Keccak-256 for every tree, with leaves and nodes separated only by input length (384 or 512 bytes against 64) and unsalted. | TODO, medium | Re-prove Thm. 8.3 with a shared database. The extractor reads a tree downward from its root, which does not care what else the database holds; I expect the same bounds with `t` counting all hash queries [I]. Fallback with zero proof-size cost: prefix every hash input with a tree index of a few bytes (a 512-byte leaf stays 4 Keccak blocks, a 384-byte leaf stays 3, a node stays 1). | Paper proof |
| **O5** | The Lean certificate gives CDHZ's hypotheses. | TODO | See 6.1. | Lean (tasks L2, L3) |

### 6.1 O5 in detail: from `Cert` to CDHZ Def. 3.4 and 3.6

Let `h(tr)` be the Lean event history of a transcript: plain scalars as `Ev.read`, committed words as `Ev.commit`, grinding rounds as `Ev.grind b`, challenges as `Ev.sample`, and the query answers computed from the committed words as `Ev.query`.

**Soundness (Def. 3.4).** Put `State(x, tr) := ¬D(h(tr))` for partial transcripts and `[V accepts]` for full ones. `Cert.read/grind/commit` give "prover moves keep doom", `Cert.group` gives the RBR inequality with `ε(h)`, `Cert.final` gives "accept implies not doomed". What is missing for Def. 3.3 is the empty-transcript clause, "doomed iff `x ∉ L`". leanVM's `D` is a knowledge-style predicate that becomes true when the prover commits to a word with no valid candidate, so the clean route is the knowledge form.

**Knowledge soundness (Def. 3.6).** Let `Π_1` be the first prover message (the announced sizes and the first commitment `W`), and `Ext(W)` the Lean extractor's output (list decoding at the Johnson threshold, then the first candidate that is a valid execution). Define

```
KState(x, ⊥, w)        := [(x, w) ∈ R]
KState(x, (Π_1), w)    := [(x, w) ∈ R] ∧ ¬D(h(Π_1))
KState(x, tr, w)       := ¬D(h(tr))          for longer partial transcripts
KState(x, tr, w)       := [V accepts]        for full transcripts
E_RRBR(x, Π_1 ‖ ρ_1, w) := Ext(W)
E_RRBR(x, tr ‖ ρ_i, w)  := w                  for i ≥ 2
```

Checks [I, by hand]:

- Prover moves keep `KState = 0`: from `⊥` because the conjunct `(x,w) ∈ R` persists; later by `Cert.read/grind/commit`.
- Round 1: the bad event is `[(x, Ext(W)) ∉ R or D(h(Π_1))]` and `¬D` after the group. If `(x, Ext(W)) ∉ R` then `D(h(Π_1))` by fact **F4** below, so the event is "doomed before, not doomed after": probability at most `ε(h)`.
- Round `i ≥ 2`: the event is `D(h(tr))` and `¬D` after the group (or acceptance, by `Cert.final`): at most `ε(h)`.
- The state-restoration extractor of CDHZ Thm. 6.10 then outputs `Ext(W)`, which is leanVM's own extractor.

**F4 (needed from Lean, TODO, task L3).** *Pointwise form of `doomed_of_not_extracted`: for every reachable history `h_c = reads ++ [commit W]` at the first commitment, if no Johnson-list candidate of `W` satisfies the leanISA relation, then `D(h_c)`.* The existing lemma assumes the whole proof is accepted; from its proof, acceptance appears to be used only to recover the shape of the run, so the pointwise form should follow by weakening that hypothesis to reachability. This is the one place where the bridge depends on the internals of leanVM's certificate.

A sticky variant of `KState` ("once doomed, always 0") does **not** work: the full-transcript clause forces `KState = [V accepts]`, and after an escape the prover can win. The definition above avoids this by making post-escape transcripts state 1 and charging the escape to the round where it happened.

---

## 7. Instantiation for leanVM

| Parameter | Value | Source |
|---|---|---|
| `ε*` | `2^-128` | [V] `anyCert_bound` |
| `σ` | 256 | [V] Keccak-256 digests |
| `q_V` | 12006 | [V] `leanVmQueryBound_eq` |
| `r_min` | 192 | [V] every group draws at least one challenge |
| `k` | ≤ 4096 | [I] upper estimate; count is task R1 |
| `q_Π` | ≤ 1024 | [I] upper estimate |
| `log2 ℓ_max` | ≤ 28 | [I] upper estimate |

Output of `theoremA_bounds.py` [V: run here]:

| `t` | Theorem A bound | Dominant term |
|---|---|---|
| `2^40` | `2^-39.68` | Fiat-Shamir lifting |
| `2^48` | `2^-23.68` | same |
| `2^56` | `2^-7.68` | same |
| `2^59` | `2^-1.68` | same |
| `2^60` | `2^0.32` (vacuous) | same |

- Bound ≤ 1 up to `t = 2^59.84`; ≤ 1/2 up to `2^59.34`; ≤ `2^-32` up to `2^43.84`.
- All Merkle terms are below `2^-64` at `t = 2^60`. The estimates of `k`, `q_Π`, `ℓ_max` do not move the result.
- Reading: **in Model I, and once O1 to O5 are proved, leanVM has about 59.8 bits of provable post-quantum soundness, against 64 bits heuristic.** The classical Lean theorem gives `2^-63` at `2^64` classical queries; the two statements are the classical and quantum faces of the same `2^-128` per-group bound.

---

## 8. Realization: from Model I to a permutation

### 8.1 Lemma C1 (group collapse) [HERE, exact]

Let `g : B^+ → {0,1}^n` be a random function on nonempty sequences of blocks (`B = {0,1}^1024` for leanVM), and write `0` for the zero block. For a sequence `ĥ` define `T(ĥ) := (g(ĥ), g(ĥ‖0), g(ĥ‖0‖0), ...)`.

**Claim.** Restricted to sequences that end in a nonzero block, `T` is a random oracle with independent outputs, and one query to a cell of `g` is one query to a component of `T`.

*Proof.* If `ĥ ≠ ĥ'` both end in a nonzero block and `ĥ‖0^a = ĥ'‖0^b` with `a ≥ b`, then `ĥ' = ĥ‖0^(a-b)` ends in a nonzero block only if `a = b`, so `ĥ = ĥ'`. Hence the cell sets are pairwise disjoint. ∎ (Exhaustive toy check: `collapse_toy_check.py`, Check 2 [V].)

**Application.** In leanVM, the first challenge of a group is `g(ĥ)[0:192]` where `ĥ` is the block history including the block permuted by that squeeze; challenge `j+1` is `g(ĥ‖0^j)[0:192]`. In a grinding round the proof-of-work bits are the low `b` bits of lane 0 of `g(ĥ)`. By 2.1 every such `ĥ` ends in a nonzero block. So the chained squeezes of one group are exactly one call to `T`, with the proof-of-work bits inside it, as Section 3.2 requires. (If a protocol started with a challenge before any prover message, the first group would start at `seed‖0`; that single history is the only one ending in a zero block and the claim still holds. [I])

### 8.2 Lemma C2 (leanVM's duplex is an overwrite sponge) [HERE, by inspection]

With blocks `n_1 = seed block`, `n_2, ...` as written to the rate, the state after `i` permutation calls is the overwrite sponge ("Msponge" of ACMT Section 5.2) with `(r, c) = (1024, 576)` applied to `(n_1..n_i)`, and the `i`-th output is its first 192 rate bits. This is a direct reading of `Sponge::duplex` in 2.1: fill lanes 0..15, keep lanes 16..24, permute. [V for the code; I for the match with ACMT's definition, to be re-read once more: task P4]

### 8.3 Theorem B-mixed (Merkle hash independent of the permutation) [LIT + HERE; indicative constants]

Model: `φ` a random permutation on 1600 bits with two-way quantum access; the transcript is leanVM's duplex over `φ`; the Merkle hash `H` is a random oracle independent of `φ` (the modelling one would use if Merkle hashing moved to SHA-256 or BLAKE). Then for every adversary with `t` queries

```
ε_real(t)  ≤  ε_A(c_S·t)  +  δ_MSp(t + q_V, ℓ)
δ_MSp(q, l) = O( sqrt(q^9 / 2^576) + l·(q^5 / 2^576)^(1/4) )
```

where `c_S` is the number of ideal-oracle queries ACMT's simulator makes per permutation query.

*Proof sketch.* Build a distinguisher that runs the adversary on the permutation interface, then runs the verifier on the construction interface, and outputs 1 on a soundness break. In the real world its output probability is `ε_real`. In the ideal world the adversary composed with the simulator is a quantum adversary with `c_S·t` queries to `g`, the verifier evaluates `g` directly, Lemma C1 turns `g` into `T`, and Theorem A applies. The gap is the Msponge indifferentiability advantage. Soundness is a single-stage game, so indifferentiability composes. ∎

Open details [I]: (i) ACMT state the Msponge bound inside the proof of Thm. 7.22, in their internal model where the permutation is written as `ω_h∘τ_k'∘π∘σ_k`; moving to plain `φ, φ^-1` access costs a constant factor in `q`. (ii) `c_S` must be read off their Section 7.1 (task P4). (iii) The hidden constant.

Numbers [V: script; indicative because of (iii)]: with constant 1 and `ℓ = 2^12`, `δ_MSp ≤ 1` up to `q = 2^64` and `≤ 2^-32` up to `2^56.9`. End to end, bound ≤ 1 up to `t = 2^59.84` for `c_S = 1`, losing one bit per doubling of `c_S`.

### 8.4 Theorem B-Keccak (Keccak everywhere, as deployed) [LIT + HERE; indicative; loses a factor `2ℓ`]

The obstacle: lane 16 is rate for Keccak-256 (XOR mode, `r = 1088`) and capacity for the transcript (overwrite mode, `r = 1024`). No single overwrite sponge contains both. The available route goes through the XOR sponge:

1. **Common object.** Both are evaluations of the raw XOR sponge `Sp^φ` with `(r, c) = (1088, 512)` and one squeeze. Keccak-256 evaluates it on padded messages. The duplex evaluates it on blocks `(n_(j+1) XOR previous output[0:1024]) ‖ 0^64`: lane 16 of every transcript block is zero.
2. **Indifferentiability.** By ACMT (Msponge bound plus Lemma 5.4), `Sp^φ` is indifferentiable from a random `f : ({0,1}^1088)^* → {0,1}^1088` with advantage `O(l·sqrt(q^9/2^512) + l^2·(q^5/2^512)^(1/4))`.
3. **Domain separation, exact.** Padded messages end in a block whose byte 135 has its top bit set, so lane 16 of the last block is nonzero. Transcript sequences have lane 16 zero in every block. The two sets of sequences are disjoint, so `H := f` on padded messages and `f` on transcript sequences are independent. (Same observation as `keccakNF` in the Lean development.)
4. **Lemma C3 (chain collapse), exact.** On sequences with lane 16 zero, define `G(n_1..n_i) := f(β(n))` with `β_1 = n_1‖0^64`, `β_(j+1) = (n_(j+1) XOR f(β_1..β_j)[0:1024])‖0^64`. The map `f ↦ G` is a bijection of function tables, so `G` is a uniformly random function: it is the `g` of Lemma C1. This is ACMT Lemma 5.5 restricted to lane-16-zero sequences. (Exhaustive toy check: `collapse_toy_check.py`, Check 1, up to 262144 tables [V].)
5. **Cost.** A query to `f` on an `i`-block transcript sequence costs `2i-1` queries to `G` (ACMT Lemma 5.6). The simulator can be restricted to chains of at most `ℓ` blocks, because the verifier never evaluates longer ones [I]. So the adversary in Model I makes up to `2ℓ·c_S·t` transcript queries.

Result:

```
ε_real(t)  ≤  ε_A(2ℓ·c_S·t)  +  O( ℓ·sqrt(q^9/2^512) + ℓ^2·(q^5/2^512)^(1/4) ),   q = t + q_V
```

Numbers [V: script; indicative]: for `ℓ = 2^12`, `c_S = 1`: bound ≤ 1 up to `t = 2^46.84`; for `ℓ = 2^10`: `2^48.84`. The `2ℓ` factor enters squared in the first term and costs about 13 bits. It is an artifact of the black-box detour, not an attack: a real adversary gains nothing from XOR-form queries it cannot place in a history.

For comparison, ACMT's headline Thm. 7.22 with `(1088, 512)` and `ℓ = 2^12` is ≤ 1 up to `q = 2^51.56` (constant 1). My earlier "vacuous near `2^40`" was a rough reading of the informal statement; the numbers here replace it.

### 8.5 Knowledge soundness in the permutation model [OPEN, definitional]

Indifferentiability transfers single-stage games. Straight-line extraction is defined relative to an emulated oracle (CDHZ Def. 10.3): the extractor reads the compressed-oracle database. In the permutation model the natural statement is: the extractor runs the adversary against ACMT's simulator sitting on compressed oracles for `g` and `H`, and reads those databases. Making this precise, and proving that the verifier's view under the emulated permutation matches the real one, is not done. Chiesa-Orrù make the same point classically: indifferentiability alone does not give knowledge soundness.

### 8.6 Status per hash choice

| Instantiation | Realization of `T` | Realization of `H` | Status |
|---|---|---|---|
| Keccak-f duplex + Keccak-256 Merkle (deployed) | 8.4, joint with `H` through the XOR sponge at (1088, 512) | same permutation, separated by lane 16 | Available, indicative, loses `2ℓ`. Tight version: OP2 or OP1. |
| Keccak-f duplex + SHA-256 or BLAKE Merkle | 8.3, overwrite sponge at (1024, 576) directly | Independent primitive modelled as a random oracle | Cleanest case. Modelling the Merkle hash itself from its compression function is a separate question. |
| SHA-256 for the transcript too | Needs quantum indifferentiability of a Merkle-Damgård-type chain. ACMT Section 7.6 reports a gap in the existing proof. A chain that outputs its full state is not indifferentiable at all (length extension), so the transcript design would need a hidden part or prefix-free encoding. | as above | OPEN |
| BLAKE2/3 for the transcript too | No quantum indifferentiability result among the papers I have read. [I] Search before claiming. | as above | OPEN |

Theorem A itself is unaffected by the choice: only the realization lemma changes.

---

## 9. Open problems (where a strong standalone result is)

**OP1. Tight bound directly in the permutation model.** Target: `ε_real(t) = O(t^2·ε* + t^3/2^min(c,σ))` with small constants and no factor `ℓ`, for the deployed all-Keccak protocol. Tools: Carolan's compressed permutation oracle and search bound (Thm. 7.5), with Kim's `Dist(q) ≤ 4q/sqrt(N)`, which is negligible for `N = 2^1600`. Plan [I]:
1. Single-call groups: define the bad relation "the database contains a rooted chain whose last link escapes doom" and bound its sparsity: a forward query at a group boundary completes it for an `ε*` fraction of outputs; inverse queries complete a rooted chain only by hitting a known capacity value, a `t/2^c`-type event.
2. Multi-call groups (leanVM draws query positions over about 23 squeezes [I]): the links between squeezes absorb zero blocks, so the walk depends only on the capacity. Either prove a multi-link version of the lifting lemma, or show that precomputed walks help only through capacity collisions.
3. Knowledge soundness with an extractor reading the compressed permutation database (this also answers 8.5).

**OP2. Indifferentiability for a sponge with mixed absorption.** Overwrite on lanes 0..15, XOR on lane 16, covering Keccak-256 and the duplex at once with one ideal query per permutation query. This would remove the `2ℓ` loss of 8.4. It likely needs a pass through ACMT's proof and not a new idea [I].

**OP3. Shared-oracle Merkle multi-extractability** (O4) and **knowledge soundness in the permutation model** (8.5).

**Side observation [I].** Each squeeze exposes 192 of 1024 rate bits. Reading the full rate per call would cut the sampling calls of a multi-challenge group by about 5 (for example 23 squeezes down to 5) and shorten the chains that OP1 has to handle. It touches verifier time and the recursion guest's Keccak count only marginally, since Merkle hashing dominates the 12006 queries, and it changes the protocol, so it is a note, not a proposal.

---

## 10. Verification tasks for Claude Code

### Python / SageMath

- **P1. Re-run and extend the calculator.** `python3 theoremA_bounds.py`. Then re-evaluate the six terms of `ε_A` with exact rationals (`fractions.Fraction` or Sage `QQ`) at `t = 2^40, 2^56, 2^59, 2^60` and confirm the log2 values of Section 7 to two decimals.
- **P2. Re-run the toy checks.** `python3 collapse_toy_check.py` (under 2 seconds). Optional in Sage: repeat Check 1 for `(r1, r2, L) = (2, 0, 2)` by sampling 10^6 random tables and testing that `f ↦ G` has no collision (full enumeration is `2^40` tables).
- **P3. Transcribe CDHZ Thm. 11.3 exactly** (pages 78 and 79 of ePrint 2025/2166) into a `theorem_A_knowledge(...)` function next to `theorem_A(...)`, and print both.
- **P4. Read ACMT Section 7.1** and report: the number of ideal-oracle queries per simulator query (`c_S`); whether the simulator's queries to the ideal function are bounded in block length; and the exact Msponge initial state and output convention (to close 8.2).

### Rust (leanVM repo, release build)

- **R1. Count the transcript.** Add counters in `crates/verifier/src/transcript.rs`: one in `Sponge::duplex` (permutation calls, gives `ℓ`), one in `Transcript::sample` that tracks runs of consecutive samples (gives `k` and the longest group), one in `grind_check` recording `bits`. Count Keccak-256 calls in the Merkle check. Print them for the XMSS aggregation proof and for a recursion proof at `--log-inv-rate 1`. Expected: Keccak-f calls + Keccak-256 calls ≤ 12006. Report `ℓ`, `k`, longest group, number of grinding rounds.
- **R2. Check 2.1's consequence on real proofs.** In the same run, assert that at every `sample` that starts a group (previous event was a prover scalar or nonce) the pending buffer is nonempty.

### Lean 4 (in `formal/lean_vm`, against the pinned commit)

- **L1. Lemma G, abstract.** State CDHZ Def. 3.4 for a finite public-coin protocol and prove that adding `b` uniformly random bits that must be zero multiplies each round's error by `2^-b`. Self-contained; Mathlib's `PMF` or the repo's `Pr{...}[...]` notation.
- **L2. `Cert` gives RBR.** Define `State h := ¬ C.D h` and derive Def. 3.4 from `Cert.group`, `Cert.read`, `Cert.grind`, `Cert.commit`, `Cert.final`. Mostly repackaging; it fixes the exact correspondence between Lean "groups" and CDHZ "rounds", including `Ev.query` events inside a group.
- **L3. Fact F4.** Prove the pointwise form of `doomed_of_not_extracted` (Section 6.1) with acceptance weakened to reachability of the first commitment. If it fails, report where acceptance is used; the `KState` construction then needs a different first-round clause.
- **L4. Encoding lemma for O2.** For the Lean model of the sponge: (a) the block history determines the scalar stream; (b) every group-start history ends in a nonzero block; (c) for `leanVmVerifierProgram`, the sequence of read/sample/grind/commit steps does not depend on sampled challenges except through rejection.
- **L5. Lemma C3 at finite size.** `f ↦ G` is a bijection on function tables for bounded length (induction on length, as in ACMT Lemma 5.5).

Order of value: L3 and L4 decide whether the bridge to leanVM's actual certificate closes; L1, L2, L5 are safe and make good artifacts.

---

## 11. Candid assessment

- **What Theorem A adds.** A complete chain from a machine-checked classical certificate to a quantum-query bound with explicit constants, for a deployed multi-round duplex-sponge protocol with grinding. The observations that are mine: Lemma G (grinding as salted randomness), the group collapse that makes chained squeezes one oracle call, the identification of the duplex with ACMT's overwrite sponge, and the `KState` bridge of 6.1.
- **What it does not add.** The two heavy theorems are other people's (CDHZ for the lifting, ACMT for the sponge). A referee will read Theorem A plus 8.3/8.4 as a careful application. The soundness-only realization is a composition of known results; I have not found it stated, and Chiesa-Orrù still list post-quantum security of the duplex transform as open, but its weight comes from the instantiation and the constants, not from a new technique.
- **Where the standalone weight is.** OP1 (tight permutation-model bound, no `ℓ` loss, with knowledge soundness) and, smaller, OP2. Theorem A is the right first section of that paper and the right thing to formalize.
- **Corrections to my earlier messages.** (1) Grinding in the QROM is not a gap; it is Lemma G. (2) The sponge bound is not vacuous near `2^40`; see 8.3 and 8.4 for computed values. (3) The transcript alone needs no chain collapse: it is an overwrite sponge already. The collapse (Lemma C3) is needed only to put Keccak-256 and the transcript under one roof.

---

## 12. References

- Chiesa, Di, Hu, Zheng. How to Prove Post-Quantum Security for Succinct Non-Interactive Reductions (CDHZ): https://eprint.iacr.org/2025/2166
- Alagic, Carolan, Majenz, Tokat. The Sponge is Quantum Indifferentiable (ACMT): https://eprint.iacr.org/2025/731
- Chiesa, Manohar, Spooner. Succinct Arguments in the Quantum Random Oracle Model: https://eprint.iacr.org/2019/834
- Chiesa, Orrù. A Fiat-Shamir Transformation From Duplex Sponges: https://eprint.iacr.org/2025/536
- Huang, Hülsing, Maram, Ritsch, Saha. Feistel Tools: Reprogramming and Query-Recording for QRPs: https://eprint.iacr.org/2026/146
- Carolan. Compressed Permutation Oracles: https://eprint.iacr.org/2025/1734
- Kim. Improved Soundness for Compressed Permutation Oracles and Tight Quantum Preimage and Collision Bounds for the Sponge: https://eprint.iacr.org/2026/2135
- Bünz, Chen, Guan. It Takes Two: Proofs of Work for Fiat-Shamir: https://eprint.iacr.org/2026/2326
- leanVM repository (spec in `doc/leanvm`, Lean development in `formal/`): https://github.com/leanEthereum/leanVM

Attached scripts: `theoremA_bounds.py` (all numbers in Sections 7 and 8), `collapse_toy_check.py` (exhaustive toy checks of Lemma G, Lemma C1, Lemma C3).
