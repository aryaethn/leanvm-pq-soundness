# Post-quantum soundness of leanVM's Fiat-Shamir compilation: Theorem A, v0.3

*Working draft, 2026-12-08. v0.3 is v0.2 with every code fact confirmed at leanVM `ca09ce81`, using the code agent's `report.md` (cited below as "report", with its section names A1 to A7, B and D1 to D13). v0.2 itself merged and replaced:*
- *v0.1 (2026-11-11, leanVM commit `64f80302`, Lean pin `40f877dc`);*
- *the v0 skeleton (2026-12-08, commit `ca09ce81`).*

*Numbers come from `theoremA_bounds_v0.3.py`, with exact parameters from `params_v02.py`. The toy checks in `collapse_toy_check.py` are unchanged from v0.1.*

---

## 0. TL;DR

- **New in v0.3.** The parameters are confirmed at `ca09ce81`, and the bit count is unchanged at 58.34. What the measurements change:
  - $\varepsilon^* = 2^{-125}$ *exactly*, and it is attained by the bus fingerprint group.
  - "Group" must mean Lean's group: a maximal run of challenge calls. This is because 10 to 12 protocol messages per proof start with an all-zero rate block.
  - Q2 now matters more:
    - the longest group is 38 calls (45 at the worst allowed shape);
    - every proof has 39 to 47 groups of more than one call;
    - the group that attains $\varepsilon^*$ is itself a 17-call group.
- **What is proved today (modulo routine obligations).** Theorem A_I is a soundness theorem against quantum adversaries in Model I, where Keccak-256 and the transcript are two independent random oracles with quantum access.
  - The bound is $320(t+k+1)(t+k)\cdot 2^{-125}$ plus negligible terms. It stays $\le 1/2$ up to $t = 2^{57.84}$ and $\le 1$ up to $2^{58.34}$: **about 58.3 bits.**
  - v0.1 gave 59.84 because the per-group target was then $2^{-128}$. The code's target is now $2^{-125}$.
- **Correction to the v0 skeleton: its direct QRPM proof does not work as written.**
  - The Carolan-Majenz sparsity lemma (CM26) only covers *increasing* properties of an *unordered* database.
  - Merkle soundness depends on order: was a preimage queried before or after its root was absorbed? An unordered database cannot record that.
  - So the skeleton's Lemma A.2, its 61.0-bit figure, and its depth-free recursion claim are **withdrawn**.
- **Theorem A_P (QRPM) is reduced to two named open lemmas.**
  - **Q1:** on-the-fly extraction with a two-sided compressed permutation oracle. This is the permutation analogue of the extraction machinery Chiesa, Di, Hu and Zheng (CDHZ) built for random oracles.
  - **Q2:** groups drawn over several permutation calls.
  - Everything leanVM-specific beneath them is proved here as **Lemma K**: classical flip probabilities over one shared permutation, including the classical multi-call case. It reproduces the shape of the EF's classical bound.
- **If Q1 and Q2 hold with CDHZ's constants,** Theorem A_P gives the same 58.3 bits. The terms that only exist for a shared permutation are about $2^{-335}$ at $t = 2^{58}$.
- **Attack ceiling:** Grover reaches success 1/2 at $2^{62.15}$ queries, so the proved statement sits 4.3 bits below the attack.
- **Simplification:** working with one database for the whole adversary removes v0.1's obligations O1, O3 and O4, and the skeleton's domain-separation lemma. This only takes effect once Q1 exists.
- **Recursion:** what is safe today is a union bound over nodes. It costs $\tfrac12\log_2 N_d$ bits, which is 4.05 bits at depth 2.

---

## 1. What changed

| Item | v0.1 (Nov 11) | v0 skeleton (Dec 8) | v0.2 |
|---|---|---|---|
| Per-group target $\varepsilon^*$ | $2^{-128}$ | $2^{-125}$ | $2^{-125}$ [V: `SECURITY_BITS`, handoff] |
| Model I number | 59.84 bits | not computed | **58.34 bits** (script, Section 1) |
| Realization to the permutation | ACMT indifferentiability (v0.1 §8) | not used | **Blocked**: PR #760 reports ACMT Lemma 7.6 false. Kept in the script for reference only. |
| Direct QRPM proof | open problem OP1 | Lemmas A.1 to A.3, "about 61 bits" | Flawed step identified (§7.2). Replaced by Theorem A_P with open lemmas Q1 and Q2. |
| Multi-call groups | free in Model I (Lemma C1) | Lemma A.3, open | Classical case proved (K5). Quantum case is Q2, still open. |
| Recursion | not claimed | "depth-free" | Union bound today; the global version needs Q1 (§8) |

**v0.3 changes, all from report:**
- **$q_V$:** 13708 in Lean units, not 12006 (D3).
- **$k$:** 420 to 546 groups, not the estimate 4096 (D4).
- **Group length:** $m_{\max}$ is 38, or 45 at the worst shape, not about 23 (D2).
- **Leaves:** 256 and 512 bytes, not 384 and 512 (D5).
- **Slots:** $s \le 2$, with root halves in lanes 0, 1, 4 and 5 (D6).
- **Lean:** now in-tree at the same commit, with `anyCert_bound` at $2^{-125}$ (D7).
- **Grouping:** "group" now means Lean's group (D1, §5).
- **Spec gaps found:** D10 and D11 (§10).

---

## 2. Facts the draft stands on

### 2.1 Transcript at `ca09ce81` [V: report A1 to A6; spot-checked in the clone on 2026-12-08]

**Field and duplex.**
- Scalars live in $E = K[y]/(y^2+xy+1)$ with $K = \mathrm{GF}(2^{64})$, so $|E| = 2^{128}$. A scalar is written as $[c_0, c_1, 0, \mathsf{tag}]$ over four lanes.
- The duplex runs in overwrite mode: rate in lanes 0 to 15, capacity in lanes 16 to 24.
- Up to four scalars wait. A fifth one flushes the four waiting first.
- Tag 1 marks every prover scalar, roots included as two scalars. Tag 4 marks a grinding nonce. No other tag values exist.

**Seed.** Start from the all-zero state, write the IV in lanes 0 to 3 and the public input in lanes 4 to 7, and permute once. Lanes 8 to 24 are zero, so the capacity starts at zero. The IV is Keccak-256(`"leanvm-v1"` ‖ bytecode).

**Squeeze.**
- Every challenge is lanes 0 and 1 of its own permutation output.
- A squeeze with nothing waiting writes an all-zero rate.
- Lanes 2 to 24 are never read, except lane 2 for the proof of work.

**Grind.**
1. The nonce is absorbed, possibly sharing its block with up to three waiting scalars.
2. One permutation runs.
3. Its lane 2 must have $b$ low zero bits, and its lanes 0 and 1 become the next challenge.

A 0-bit grind sends and permutes nothing. In a multi-call group, the grind is always on the first call.

**Query indices.** Each 128-bit sample yields $\lfloor 128/\delta \rfloor$ exact $\delta$-bit indices, with no rejection or reduction.

**Merkle trees.**
- They use Ethereum Keccak-256 over the same permutation: rate 1088, capacity 512, padding `0x01`…`0x80`.
- A node is one Keccak-f call on the 64-byte pair.
- Leaves are 512 bytes at level 0 (4 calls) and 256 bytes at later levels (2 calls).
- No tree index, level or position tag enters any hash input.
- Openings are not absorbed.
- Each root takes scalar slots 0 and 1 of one block, so it sits in lanes 0, 1, 4 and 5.

**Per-proof counts** (report B; four proofs at `--log-inv-rate 1`):
- 420 to 546 Lean groups and 430 to 558 protocol messages.
- The longest group is 38 calls (level-0 queries plus $\lambda_1$), or 45 at the worst allowed shape.
- Each proof has 39 to 47 groups with $m > 1$. Among them: the OOD points ($m$ equals stack_log), the bus fingerprint (17 calls) and the ring map (17 calls).

**Verifier cost.**
- Measured: at most 5708 queries in Lean units (one Keccak-256 call counts as one query).
- In permutation calls: about 499,938, or $2^{18.93}$. Of these, 493,448 are the IV hash over the $2^{23}$-word bytecode.

**Error budget** (report A5):
- $\varepsilon^* = 2^{-125}$ exactly, attained by the bus fingerprint group (error $2^\mu/|E|$, ground by $\mu - 3$ bits).
- The worst WHIR message over all 60 allowed shapes is $2^{-125.000275}$.
- WHIR runs in the Johnson list-decoding regime. Lists are at most 166 at level 0, which is the knowledge extractor's candidate budget, and at most 274 deeper.

### 2.2 leanVM's classical proof in Lean [V: report A7; in-tree at `ca09ce81`]

- **Location.** The Lean development is vendored in-tree, at the same commit as the Rust (toolchain v4.36.0). The old separate pin `40f877dc` no longer applies.
- **`CertG` / `Cert`** (`Compile/Prog.lean:277-298`). Fields: `D`, `ε`, `read`, `grind`, `commit`, `group` and `final`. Groups start at a `Boundary` (`:237-243`): a history ending in a read, a grind or a commit.
- **`romSound`** (`Compile/Rom/Sound.lean:241`): $\Pr[\text{accept} \wedge \text{Doomed}] \le (Q_A+Q_V)(\varepsilon_{\max} + \mathit{failBound})$.
- **`anyCert_bound`** (`EndToEnd/Sound/Statements.lean:521`): bounds by $\varepsilon_{msg} = 2^{-125}$.
- **`leanVmQueryBound_eq`** (`Verifier/Cost.lean:1011`): 13708.
- **`doomed_of_not_extracted`** (`EndToEnd/Sound/Theorem.lean:692`).
- **Knowledge soundness** (`Protocol/LeanVMSound.lean`): two random oracles, and a straight-line deterministic extractor that list-decodes the first commitment at the Johnson threshold (at most 166 candidates).
- **`LeanVMRpm`** (`Protocol/LeanVMRpm.lean:37-40`): the transfer to the random-permutation model, at cost $(Q + 13708\cdot 2^{30})^2/2^{508}$.

### 2.3 Published results used

- **CDHZ**, ePrint 2025/2166 [V from the PDF, in v0.1]:
  - Defs. 3.3 to 3.6 (round-by-round soundness and relaxed knowledge soundness);
  - Def. 6.1 (post-quantum state restoration with salts);
  - Thm. 6.9: $\varepsilon_{sr} \le 80(t+k+1)(w+k)\varepsilon_{RBR} + (t+k+1)k/2^{r_{\min}}$;
  - Thm. 8.3 (Merkle multi-extractability, one oracle per tree);
  - Thm. A.1 (adaptive soundness) and Thm. 11.3 (straight-line knowledge soundness).
  - The paper does not discuss grinding.
- **CM26**, Carolan and Majenz, arXiv 2609.28469 [V, Section 5 summary fetched 2026-12-08]:
  - The database is an injective partial function with no record of insertion order (Def. 3.4).
  - Inverse queries are supported (Thm. 4.2, Cor. 4.3).
  - The simulation error is $120q/\sqrt{N-q+1} + q(q+1)/(N-2q+1)$.
  - Sparsity $s_t$ (eq. 84) is a maximum over $h \notin B$ with $|h| \le t$ of the larger of the forward and inverse completion counts.
  - Lemma 5.2: $\sqrt{p_{db}} \le 2\sqrt2 \sum_{t<q} \sqrt{s_t/(N-t)}$, **for increasing $B$ only**.
  - Lemma 5.1: the adversary must output the witnessing pairs itself.
  - No online-extraction result. The paper has a commutator bound $\|[B, \mathsf{cpO}_x]\| \le 2\sqrt{2b/s}$ for projectors onto increasing properties.
- **Carolan**, ePrint 2025/1734 (also arXiv 2509.18586), and **Kim**, ePrint 2026/2135: earlier and concurrent compressed permutation oracles [V: abstracts].
- **ACMT**, ePrint 2025/731: sponge quantum indifferentiability. Its proof is blocked by the Lemma 7.6 issue in PR #760 [V: handoff].
- **Chiesa-Orrù**, ePrint 2025/536 (classical duplex Fiat-Shamir, post-quantum listed as open), **Feistel Tools**, ePrint 2026/146 (3-round soundness only), and **Bünz-Chen-Guan**, ePrint 2026/2326 (classical proof-of-work): context [V, in v0.1].

---

## 3. Setup (from v0.1, unchanged)

**Grinding IOP.**
- A public-coin IOP with $k$ challenge groups. **A group is Lean's group:** a maximal run of challenge calls after a read, a grind or a commit (`Boundary`, `Compile/Prog.lean:237`). It is not a single protocol message; see §5 for why this matters.
- Before group $i$ the prover sends $m_i = (a_i, W_i)$: a plain part and an oracle part.
- Group $i$ is $r_i$ uniform bits $\rho_i$.
- The protocol has round-by-round errors $\varepsilon_i$ (CDHZ Def. 3.4), or knowledge errors $\kappa_i$ (Def. 3.6), and proof-of-work sizes $b_i \ge 0$.
- Write $\varepsilon^* := \max_i 2^{-b_i}\varepsilon_i$.

**Model I and the compiled argument.** There are two independent random oracles: $H$ (Merkle trees and the statement digest) and the transcript oracle $T$, called once per group.
- The group-$i$ output is $(\tau_i, \rho_i) := T(\mathsf{enc}(x, a_1, \mathsf{root}_1, \nu_1, \dots, a_i, \mathsf{root}_i, \nu_i))$, where $\nu_i$ is the nonce.
- The verifier rejects unless every $\tau_i = 0^{b_i}$, then runs the IOP verifier on the $\rho_i$, checking openings with $H$.
- $\mathsf{enc}$ must be injective and must determine $i$.

---

## 4. Lemma G (grinding) [proved here]

**Lemma G.** Let an IOP have RBR errors $(\varepsilon_i)$ with state function $\mathsf{State}$. Let IOP' have group randomness $(\tau_i, \rho_i)$ with $\tau_i$ uniform on $\{0,1\}^{b_i}$, and let its verifier reject unless all $\tau_i = 0$. Then IOP' has RBR errors $(2^{-b_i}\varepsilon_i)$. The same holds for relaxed RBR knowledge soundness, with the same extractor applied after removing the $\tau_i$.

*Proof.* Put $\mathsf{State}'(x, tr) = 0$ if some completed $\tau_j \ne 0$, and $\mathsf{State}(x, \mathsf{strip}(tr))$ otherwise. Check each clause:
- Empty transcript: unchanged.
- Prover moves: they keep the state.
- Full transcripts: $\mathsf{State}' = 1$ exactly when all $\tau_j = 0$ and $V$ accepts.
- A verifier move from state 0 reaches state 1 only if $\tau_i = 0$ and $\mathsf{State}(\mathsf{strip}(tr)\|\rho_i) = 1$. These are independent, so the probability is at most $2^{-b_i}\varepsilon_i$.

For knowledge soundness use $\mathsf{KState}' := [\text{all } \tau_j = 0] \wedge \mathsf{KState}(\mathsf{strip}(\cdot))$ and $E' := E \circ \mathsf{strip}$. ∎

Exact toy check: Check 3 of `collapse_toy_check.py`.

Lemma G shows that Fiat-Shamir with grinding is Fiat-Shamir of IOP' with the nonce in CDHZ's salt slot. Only the honest prover changes: it searches for a good nonce, which affects completeness and prover time only.

---

## 5. Lemma C1 (group collapse, Model I) [proved here]

**Lemma C1.** Let $g$ be a random function on nonempty block sequences, and set $T(\hat h) := (g(\hat h), g(\hat h\|0), g(\hat h\|0\|0), \dots)$. Restricted to sequences that end in a nonzero block, $T$ has independent outputs, and one query to a cell of $g$ is one query to a component of $T$.

*Proof.* Suppose $\hat h \ne \hat h'$ both end in a nonzero block and $\hat h\|0^a = \hat h'\|0^b$ with $a \ge b$. Then $\hat h' = \hat h\|0^{a-b}$, which ends in a nonzero block only if $a = b$. So the cell sets are disjoint. ∎ (Toy check: Check 2.)

**Application.** With Lean's grouping, every group-start history ends in a block that carries a scalar, hence a nonzero tag. The code agent asserted this on every run and found no exception (report B, R2). The later squeezes of a group write zero rate (§2.1). So a whole multi-call group, proof-of-work bits included, is one call to $T$ in Model I.

**Why per-message grouping does not work [V: report A5, B, D1].**
- With one group per protocol message, 10 to 12 messages per proof start with an all-zero rate block:
  - every bus GKR combiner after the first, which directly follows the previous layer's $y$;
  - the Keccak reduction's first message, which directly follows the public-input challenge $r_m$.
- Their histories end in a zero block, so Lemma C1 makes each of them a *continuation* of the previous message's cell. They are therefore not independent rounds.
- Lean merges each such pair into one group, with round-by-round error $4/|E|$ (or $3/|E|$) for $y$ plus the next combiner, and $7/|E|$ for $r_m$ plus Keccak's $(r_{\mathrm{seg}}, r_{\mathrm{lane}})$ (`Theorem.lean:120`, `Front/BusGkr.lean:23-37`).
- Both merged errors are below $8/|E| = 2^{-125}$, so $\varepsilon^*$ is unaffected.
- The spec lists the merged messages as separate steps and never states the merge (D11). An adversary that queries the components one by one is simulated by an adversary that queries $T$ with the same count. This is why multi-call groups cost nothing in Model I, and it is exactly what Q2 must recover in the permutation model.

---

## 6. Theorem A_I (Model I)

### 6.1 Theorem A0 (clean compiler) [LIT + proved here]

Compile a grinding IOP with CDHZ Construction 11.7 applied to IOP' from Lemma G: every prover message gets its own Merkle oracle, each group its own oracle, and the nonce is the salt. Then every $t$-query quantum adversary has adaptive soundness error at most
$$\varepsilon_A(t) = 320(t+k+1)(t+k)\varepsilon^* + \frac{4(t+k+1)k}{2^{r_{\min}}} + \frac{640\,t(2t+1)^2 + 64\,q_\Pi\log_2\ell_{\max}}{2^\sigma} + \frac{960(t+1)(t+1+q_V+k)^2 + 480\,q_V^2(t+k+q_V+2)}{2^\sigma}.$$

*Proof.*
1. Lemma G gives IOP' an RBR error of $\varepsilon^*$.
2. CDHZ Thm. 6.9 bounds the state-restoration error.
3. CDHZ Thm. 8.3 gives the Merkle terms.
4. CDHZ Thm. A.1 combines them as $4\varepsilon_{sr} + 4\kappa_{\text{off}} + 4\kappa_{\text{on}} + 2q_V^2\kappa_{\text{com}}$, with every probability mass bounded by $t$ or $t+1$. ∎

Caveats on constants [I]:
- The argument order of $\kappa_{\text{on}}$ differs between Thm. 8.3 and Thm. A.1 as printed.
- Thm. A.1's proof is only a sketch.

**Knowledge form.** This uses Thm. 6.10 and Thm. 11.3, with $\kappa^* = \max_i 2^{-b_i}\kappa_i$ and $8\kappa_{\text{off}}$ in place of $4\kappa_{\text{off}}$. Transcribing Thm. 11.3 exactly is task Rd1.

### 6.2 Theorem A_I (leanVM's compiler)

**Theorem A_I.** The bound of §6.1 holds for leanVM's compiled argument in Model I, plus an $O(t^3/2^\sigma)$ term for statement hashing, once O1 to O5 below hold.

| ID | Statement | Status | Check with |
|---|---|---|---|
| O1 | Plain messages are oracles under the identity commitment; their multi-extractability errors are 0 | TODO, routine | paper |
| O2 | One transcript oracle on injective encodings is equivalent to per-group oracles ("layout determinism") | TODO, routine | Lean L4 |
| O3 | Statement binding through $\mathrm{IV} = H(\mathsf{tag}\|\mathsf{bytecode})$, at cost $O(t^3/2^\sigma)$ | TODO, routine | paper |
| O4 | One hash oracle for all Merkle trees; CDHZ Thm. 8.3 assumes one oracle per tree | TODO, medium | paper (fallback: tree-index prefix at no proof-size cost) |
| O5 | The Lean certificate supplies CDHZ's hypotheses (§6.3) | TODO | Lean L2, L3 |

### 6.3 O5 in detail (from v0.1 §6.1, unchanged)

Let $h(tr)$ be the Lean event history of a transcript. Let $\mathsf{Ext}(W)$ be the Lean extractor: list decoding of the first commitment $W$ at the Johnson threshold (at most $\ell_0 = 166$ candidates at `ca09ce81`), then the first candidate that is a valid execution. The "front" rows of the error budget are round-by-round soundness against one candidate ($L_0 = 1$, after the L0 OOD point separates the list), inside the knowledge proof (`Theorem.lean:108-124`) [V: report A5]. Define
- $\mathsf{KState}(x,\bot,w) := [(x,w)\in R]$;
- $\mathsf{KState}(x,(\Pi_1),w) := [(x,w)\in R] \wedge \neg D(h(\Pi_1))$;
- $\mathsf{KState}(x, tr, w) := \neg D(h(tr))$ for longer partial transcripts, and $[V \text{ accepts}]$ for full ones;
- $E_{RRBR}(x, \Pi_1\|\rho_1, w) := \mathsf{Ext}(W)$ and $E_{RRBR}(\cdot, w) := w$ afterwards.

How the clauses follow:
- Prover moves keep doom by `Cert.read/grind/commit`.
- Round 1 reduces to "doomed before, not after" by fact F4.
- Later rounds follow from `Cert.group` and `Cert.final`.

**F4 (Lean task L3):** the pointwise form of `doomed_of_not_extracted`, with acceptance weakened to reachability of the first commitment. A sticky "once doomed" state fails, because a full transcript's state must equal acceptance.

### 6.4 Numbers at the measured parameters [V: script Section 1, with $k = 546$, $q_V = 13708$ Lean units, $r_{\min} = 128$]

| $t$ | $\varepsilon_A(t)$ | Dominant term |
|---|---|---|
| $2^{48}$ | $2^{-20.68}$ | Fiat-Shamir lifting |
| $2^{56}$ | $2^{-4.68}$ | same |
| $2^{58}$ | $2^{-0.68}$ | same |

- The bound is $\le 1/2$ up to $2^{57.84}$ and $\le 1$ up to $2^{58.34}$; the closed form is $(125 - \log_2 320)/2$.
- Every Merkle term is below $2^{-64}$ at $t = 2^{60}$.
- With 128-bit challenges, the guessing term is $2^{-56}$ at $t = 2^{58}$.

---

## 7. Theorem A_P (QRPM: one two-sided permutation)

### 7.1 Model

$\pi$ is a uniformly random permutation of $\{0,1\}^{1600}$, with quantum access to $\pi$ and $\pi^{-1}$, and $N = 2^{1600}$. The transcript duplex, every Keccak-256 evaluation (Merkle trees and the IV hash), and the verifier all use this one $\pi$. Write $T := t + q_V$.

### 7.2 Why the skeleton's direct proof fails

1. CM26's Lemma 5.2 bounds $\Pr[D_{\text{final}} \in B]$ only for increasing $B$, and the database records no insertion order [V].
2. Merkle soundness depends on order. The oracle committed by a root $r$ is fixed when $r$ is absorbed only if every preimage below $r$ was queried *before* that point; a preimage queried afterwards is a "hit". A set that contains both a leaf pair and its node pair looks the same in either order.
3. The skeleton defined the escape event $B_{FS}$ with oracles "extracted from $D$". Extraction from a set changes as $D$ grows: a hit fills a $\bot$ subtree, which can turn an earlier doomed round into an escaped one. So $B_{FS}$ is not increasing.
4. Making it increasing (by an upward closure over subsets) means taking a union over exponentially many $\bot$-patterns, which destroys the sparsity bound.
5. In the QROM, this is exactly what CDHZ's on-the-fly extraction handles: the $\kappa_{\text{on}}$, $\kappa_{\text{off}}$ and commutation terms. Their constants (80, 160, 240) come from there. Nothing equivalent exists yet for compressed permutation oracles [V: CM26 has none].

Two things survive from the skeleton: the role-free definitions and counting (now Lemma K), and the Grover tightness argument.

### 7.3 Role-free definitions over one permutation

For a state $s$:
- $\mathsf{rate}(s)$ = lanes 0 to 15;
- $\mathsf{cap}(s)$ = lanes 16 to 24 (576 bits);
- $\mathsf{kcap}(s)$ = lanes 17 to 24 (512 bits, the Keccak-256 capacity);
- $\mathsf{dig}(s)$ = lanes 0 to 3 (256 bits).

A database $D$ is an injective partial function on $\{0,1\}^{1600}$.

- **Rooted pairs** $R(D)$: the least subset of $D$ such that $(x,y) \in R(D)$ whenever $\mathsf{kcap}(x) = 0$, or whenever $\mathsf{kcap}(x) = \mathsf{kcap}(y')$ for some $(x',y') \in R(D)$.
  - Every Keccak-256 evaluation is a rooted chain, since it starts from the zero state.
  - Every transcript path is rooted: the seed has zero capacity [V at `64f80302`], and chaining on 576 bits implies chaining on 512.
- **Transcript path** for statement $x$: pairs $(x_1,y_1),\dots,(x_m,y_m) \in D$ where $x_1$ is the seed of $x$, $\mathsf{cap}(x_{j+1}) = \mathsf{cap}(y_j)$, and each rate is a valid encoding (absorbed items, or zero). It decodes to a view: the prover scalars (nonces included) and the group outputs.
- **Digest of a pair**: $\mathsf{dig}(y)$, taken for *every* pair, whatever role it plays.
- **Slots**: the 256-bit values a rooted input carries.
  - A node input carries two Merkle children, in lanes 0 to 3 and 4 to 7.
  - A transcript input carries at most one absorbed root, in lanes 0, 1, 4 and 5 (tags in lanes 3 and 7). Every root starts a block.
  - So $s \le 2$ per input [V: report A6].
  - A root's halves are not contiguous. Comparing a slot with $\mathsf{dig}(y)$ (lanes 0 to 3 of an output) goes through a fixed lane map, which does not change the counting.

**Why one database removes O1, O3, O4 and domain separation [I; this takes effect once Q1 holds].**
- The extractor reads down from a root, and at each step takes the unique rooted pair with the required digest and format. Digests are role-free, so trees, the IV hash and the transcript need no independent oracles.
- Coincidences between transcript calls and Keccak-256 *intermediate* calls are harmless. For example, the seed has the shape of the first block of a longer Keccak-256 message.
- This corrects the skeleton's Lemma B.3: only digest-producing calls matter, and they are covered without labels.

### 7.4 Lemma K (classical flip probabilities) [proved here]

Fix $D$ with $|D| \le t < N/2$ and put $\nu := N/(N-t)$.

- **K1 (forward, capacity).** For $x \notin \mathrm{dom}(D)$ and $y$ uniform on the unused outputs, $\Pr[\mathsf{kcap}(y) \in \{0\} \cup \mathsf{kcap}(\mathrm{dom}\,D) \cup \mathsf{kcap}(\mathrm{im}\,D)] \le \nu(2t+1)2^{-512}$.
- **K2 (inverse, capacity).** For $y \notin \mathrm{im}(D)$ and $x$ uniform on the unused inputs, $\Pr[\mathsf{kcap}(x) \in \{0\} \cup \mathsf{kcap}(\mathrm{im}\,R(D))] \le \nu(t+1)2^{-512}$. If this event fails, the new pair is unrooted, and it stays unrooted until a forward output hits $\mathsf{kcap}(x)$, which is a K1 event.
- **K3 (forward, digest).** For a rooted fresh $x$, $\Pr[\mathsf{dig}(y) \in \mathsf{dig}(R(D)) \cup \mathsf{Slot}(D)] \le \nu(1+s)t\,2^{-256} \le 3\nu t\,2^{-256}$, using $s \le 2$.
- **K4 (escape, single-call group).** Suppose $x$ is the continuation of a transcript path whose view, with oracles extracted from the current $D$, is at the start of group $i$ in a doomed IOP' state. By K1, $x$ continues at most one path. Then $\Pr_y[(\tau_i(y), \rho_i(y)) \text{ escapes}] \le \nu\,2^{-b_i}\varepsilon_i \le \nu\varepsilon^*$.
- **K5 (classical multi-call group).** Let group $i$ use $m$ calls ($m \le 45$ at every allowed shape), with links 2 to $m$ having inputs $0^{1024}\|\mathsf{cap}(y_{j-1})$. Then a classical adversary with $q$ queries to $\pi$ and $\pi^{-1}$ completes an escaping, grind-valid chain from a doomed group start, with no earlier K1 or K2 event, with probability at most $q\,(N/(N-q))^m\varepsilon^*$.

*Proof.*
- **K1 to K4.** A $w$-bit field of a uniform 1600-bit string hits a fixed set $A$ for at most $|A|\cdot 2^{1600-w}$ strings; dividing by the $N - t$ available values gives $\nu|A|2^{-w}$. For K4, $\tau$ (low bits of lane 2) and $\rho$ (lanes 0 to 1) are disjoint coordinates of $y$, so the escaping set has at most $2^{-b_i}\varepsilon_i N$ elements.
- **K5.** Without capacity events, link $j+1$'s input is determined by $y_j$, and it cannot already be in $D$ (that would be a K1 event on an existing input). So when the first link is queried, the later outputs are fresh values at fixed inputs. The group output is then within a density factor $(N/(N-q))^m$ of uniform, so each first-link query escapes with probability at most that factor times $\varepsilon^*$. A union bound over at most $q$ first links finishes it. ∎

**Sanity check: the classical bound** [I, assembled from K1 to K5 by lazy sampling, in time order]:
$$\Pr[\text{accept} \wedge x \notin L] \le Q\big(\nu^m\varepsilon^* + \nu(1+s)Q\,2^{-256} + \nu(2Q+1)2^{-512}\big), \qquad Q = q + q_V.$$
This has the shape of the EF's classical RPM bound, $(Q+Q_V)\max_i\varepsilon_i 2^{-b_i} + O((Q+Q_V)^2 2^{-256})$. So Lemma K matches the classical proof, and what remains open is only the quantum lifting.

### 7.5 Open lemma Q1 (on-the-fly extraction over a two-sided compressed permutation oracle)

**Q1 [OPEN].** Let $\mathcal O$ be CM26's compressed oracle with forward and inverse queries. The claim is that there are constants $c_1, c_2, c_3, c_4$ such that, for the overwrite duplex and Keccak-256 Merkle trees over the same $\pi$:
- **(a) State restoration.** The error with $t$ queries is at most $c_1(t+k+1)(t+k)\varepsilon^* + c_2(t+k+1)k/2^{r_{\min}} + c_{\text{cap}}T^3/2^{512}$.
- **(b) Online multi-extraction.** Keccak-256 Merkle trees over $\mathcal O$ are multi-extractable in the sense of CDHZ Def. 7.3. The extractor reads the CM26 database, with offline and online errors $c_3 t^3/2^{256}$ and commutation error $c_4 t/2^{256}$.
- **(c) Composition.** CDHZ Thm. A.1 and Thm. 11.3 go through with $\mathcal O$ in place of the compressed function oracle.

Lemma K supplies the classical flip probabilities that (a) and (b) would lift.

What is missing is an online-extraction commutator bound for CM26, analogous to Don, Fehr, Majenz and Schaffner's for random functions. CM26's commutator bound for projectors onto increasing properties is the natural starting point [V that it exists; I that it helps].

### 7.6 Open lemma Q2 (multi-call groups in the permutation model)

**Q2 [OPEN].** For groups whose links 2 to $m$ are squeezes keyed by the previous capacity, the state-restoration contribution is $c(t+k+1)(t+k)\varepsilon^*$, independent of $m$ beyond lower-order terms.

- **Known:** the classical case (K5), and the Model I case (Lemma C1, where later links are independent cells that can be queried in any order).
- **Why it cannot be avoided [V: report B, A5].**
  - Every proof has 39 to 47 multi-call groups. The longest is 38 calls (level-0 queries plus $\lambda_1$), or 45 at rate 1, stack_log 30.
  - The OOD points take stack_log calls (up to 30), and the bus fingerprint and ring map take 17 each.
  - The bus fingerprint group is the one that attains $\varepsilon^* = 2^{-125}$ exactly, so even the leading term of the bound comes from a multi-call group.
  - A QRPM theorem restricted to single-call groups would therefore say nothing about leanVM's leading term.
- **Why it is hard in the QRPM:** sparsity is a worst case over databases. A database holding a lucky prefix of a chain has a constant fraction of responses that complete the last link. Naive transition bounds give about $T^2m^2(\varepsilon^*)^{1/m}$ (additive) or $\binom{T}{m}^2\varepsilon^*$ (product), and both are useless at $m \approx 17$ to $45$.
- **Routes:**
  1. *Weighted lifting.* In K5's proof the escape potential is a martingale along links 2 to $m$. The quantum statement needed is a version of CM26 Lemma 5.2 with a potential operator in place of a projector, which grows only on first-link queries.
  2. *Chain merging.* Use an oracle that answers a first-link query with the whole chain, and show it is close to the real oracle except for capacity-guess events.
  3. *Protocol change (not a fix).* Reading the full rate per call, minus the grind lane, gives about 7 elements of $E$ per call instead of 1. That would cut the 38-call query group to about 6 and the 17-call groups to 3. It shortens the chains but does not remove them.

### 7.7 Theorem A_P (conditional statement)

**Theorem A_P [conditional on Q1 and Q2].** If Q1 and Q2 hold with CDHZ's constants, then for every $t$-query adversary with access to $\pi$ and $\pi^{-1}$:
$$\Pr[V^\pi \text{ accepts} \wedge x \notin L] \le \varepsilon_A(t) + \tfrac{32}{3}\,T^3/2^{512} + \frac{120T}{\sqrt{N-T+1}} + \frac{T(T+1)}{N-2T+1}.$$
Here $t$ counts every permutation query, whether used for hashing or for the transcript, and $T = t + q_V$ with $q_V$ in permutation calls. That is about $2^{18.93}$, mostly the IV hash; Lean's RPM transfer allows $13708\cdot 2^{30}$.
- The capacity term lifts K1 and K2's per-query flip bound $3t/2^{512}$ through CM26's constant: $8(\sum_t \sqrt{3t/2^{512}})^2 \le \tfrac{32}{3}T^3/2^{512}$ [I].
- **Numbers [V: script Section 2]:** 58.34 bits with constant 320. With constant 8, 61.00 bits; but no proof supports a constant of 8. The permutation-only terms are $2^{-334.6}$ and $2^{-735}$ at $t = 2^{58}$.

---

## 8. Theorem C (recursion): status update

- The skeleton's depth-free claim used the global increasing property of §7.2, so it is withdrawn.
- **Safe today, in Model I under H_rel** (with the node relation stated relative to $T$ and $H$): a union bound over the at most $N_d = (16^{d+1}-1)/15$ nodes, applying CDHZ Thm. 11.3 to each extraction step. This costs $\tfrac12\log_2 N_d$ bits: 2.04 at $d=1$, 4.05 at $d=2$, 6.05 at $d=3$ [I: that Thm. 11.3 composes along straight-line extractions is unverified, task Rd2].
- **Global version (no $N_d$ factor):** this needs CDHZ's bad event to be a property of the whole run rather than of the output transcript. In the permutation model it needs Q1 [Rd2].
- The depth counter is still the right fix for the termination of the recursive extractor (the EIP-8288 review point).

---

## 9. Corollary D (updated)

| Statement | Model | Status | Bits |
|---|---|---|---|
| Theorem A_I | two independent random oracles, quantum access | proved, modulo O1 to O5 | **58.3** |
| Theorem A_P | one permutation with quantum two-sided access (QRPM) | target; needs Q1 and Q2 | 58.3 with CDHZ's constants; 61.0 only with constant 8 |
| Theorem C, $d = 2$ | Model I under H_rel | union bound | 54.3 |
| Grover attack | any | attack | ceiling: success 1/2 at $2^{62.15}$ |
| README | "62-bit QROM" | no proof | |

- **What a leanVM issue could say today:**
  - The best proved post-quantum figure is 58.3 bits, in a two-oracle model like step 1 of the Lean proof, and conditional on routine obligations.
  - Nothing is proved yet in the permutation model.
  - 62 bits is the attack ceiling, not a proved number.
- **Context** [V, PR #760]: leanXMSS gets about 59 bits in the QRPM and leanSPHINCS about 52. The proved STARK figure sits about one bit below leanXMSS's.

---

## 10. Open problems

- **OP1 = Q1 + Q2:** a tight QRPM bound with knowledge soundness. This is the standalone paper.
- **OP2:** repair the ACMT route, or prove indifferentiability for a mixed-absorption sponge. This needs a check of whether v0.1's overwrite-sponge (Msponge) bound depends on Lemma 7.6 (task Rd3).
- **OP3:** O4 (shared-oracle Merkle multi-extraction in Model I). It is needed for Theorem A_I itself.
- **OP4:** a global (depth-free) recursion bound.

**Small, immediately useful leanVM contributions found by the code check** [V: report D10, D11, D13]:
- **D10 (spec).** In `doc/leanvm/body/b-polynomial-commitment-scheme.tex:152`, the paragraph "Deployed parameters and grinds" is a LaTeX comment. So the built spec never states the PCS grinds (OOD 15, BATCH 13, FOLD 7, QUERY 17) or the $(J_0+1)L_0$ batching numerator, although section 08 (`08:104`, `08:139`) refers readers to that annex. Fix: uncomment it, after checking it against `whir.rs:25-32` and `search.rs:18-25`.
- **D11 (spec).** Section 08 lists $r_m$ and Keccak's first claim as separate steps, and never says that each GKR combiner directly follows the previous $y$. Lean merges both pairs into single groups (errors $7/|E|$ and $4/|E|$). Fix: one sentence in section 08 stating the merges and their errors.
- **D13 (build).** The workspace needs `cfg_select!`, which Rust 1.88 lacks, and no `rust-toolchain` file pins a version. Fix: add a `rust-toolchain.toml`, or document a minimum Rust version.

---

## 11. Tasks for Claude Code (refreshed after the `ca09ce81` report)

**Done:**
- **R1, R2, R3** (report.md, `params_v02.py`, branch `scratch/fs-counters`).
- **Py2:** the toy checks are unchanged and still apply.

**Lean** (in-tree at `ca09ce81`, toolchain v4.36.0):
- **L1:** Lemma G, abstract.
- **L2:** derive CDHZ's round-by-round definition (Def. 3.4) from `CertG`, using Lean's `Boundary` groups. Record that the merged groups (§5) are single rounds.
- **L3:** fact F4, the pointwise form of `doomed_of_not_extracted` (`Theorem.lean:692`).
- **L4:** the encoding lemma. The block history determines the scalar stream; every `Boundary` group starts in a nonzero block (now confirmed on runs); layout determinism.
- **L5:** Lemma C3 at finite size.

**Python:**
- **Py1:** recompute `theoremA_bounds_v0.3.py` with exact rationals, using `params_v02.py`'s tables.
- **Py3:** count opened positions $q_\Pi$ per proof, to replace the 1024 estimate. It only enters a term of about $2^{-235}$.

**Reading:**
- **Rd1:** transcribe CDHZ Thm. 11.3.
- **Rd2:** in CDHZ, is the bad event of Thm. 6.9 global, and do Thm. 11.3 extractions compose?
- **Rd3:** does ACMT's overwrite-sponge (Msponge) bound use Lemma 7.6?
- **Rd4:** CM26 eq. (84) and its commutator bound.
- **Rd5:** Kim 2026/2135 vs CM26.

**Spec PRs** (§10): D10, D11, D13. These are small, and safe to propose now.

---

## 12. References

- How to Prove Post-Quantum Security for Succinct Non-Interactive Reductions (Chiesa, Di, Hu, Zheng): https://eprint.iacr.org/2025/2166
- Compressed Permutation Oracles Revisited (Carolan, Majenz): https://arxiv.org/abs/2609.28469
- Compressed Permutation Oracles (Carolan): https://eprint.iacr.org/2025/1734
- Improved Soundness for Compressed Permutation Oracles and Tight Quantum Preimage and Collision Bounds for the Sponge (Kim): https://eprint.iacr.org/2026/2135
- Permutation Superposition Oracles for Quantum Query Lower Bounds (Majenz, Malavolta, Walter): https://eprint.iacr.org/2024/1140
- Online-Extractability in the Quantum Random-Oracle Model (Don, Fehr, Majenz, Schaffner): https://eprint.iacr.org/2021/280
- Succinct Arguments in the Quantum Random Oracle Model (Chiesa, Manohar, Spooner): https://eprint.iacr.org/2019/834
- On the Compressed-Oracle Technique, and Post-Quantum Security of Proofs of Sequential Work (Chung, Fehr, Huang, Liao): https://eprint.iacr.org/2020/1305
- The Sponge is Quantum Indifferentiable (Alagic, Carolan, Majenz, Tokat): https://eprint.iacr.org/2025/731
- A Fiat-Shamir Transformation From Duplex Sponges (Chiesa, Orrù): https://eprint.iacr.org/2025/536
- Feistel Tools: Reprogramming and Query-Recording for QRPs: https://eprint.iacr.org/2026/146
- It Takes Two: Proofs of Work for Fiat-Shamir (Bünz, Chen, Guan): https://eprint.iacr.org/2026/2326
- Proof-Carrying Data From Arithmetized Random Oracles: https://eprint.iacr.org/2023/587
- leanVM repository: https://github.com/leanEthereum/leanVM
- leanVM PR #760: https://github.com/leanEthereum/leanVM/pull/760
- EthLib Fiat-Shamir soundness in the RPM (#3206): https://github.com/ethereum/EthLib/issues/3206
