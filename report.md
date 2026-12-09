# leanVM transcript facts at `ca09ce81`: report for the soundness draft v0.2, task R1–R3

*2026-12-08. Repository: leanVM at `ca09ce81eb76dde37b5dbd1ddff0e8d75db8d8bf` (2026-12-07, "ci(lean): run Lean formalization jobs on lean-ax162 (#1051)").*

*All citations are `path:line` at `ca09ce81`. Paths without a prefix are under `crates/verifier/src/`.*

**Files produced:**
- `report.md` (this file)
- `params_v02.py`
- `fs-counters.patch`: the instrumentation, committed on the local branch `scratch/fs-counters` of `work/leanVM` (not pushed)
- `work/logs/`: raw outputs of the runs

---

## Summary

1. **Group starts (R2): the assertion holds for Lean's groups but fails for 12 protocol messages per proof.**
   - A Lean group (`Boundary`, `formal/lean_vm/LeanVM/Protocol/Compile/Prog.lean:237`) is a maximal run of challenge permutations after a read or a grind. Every Lean group starts with a nonempty buffer, in every run.
   - In every proof, 12 protocol messages start with an empty buffer and no nonce, so their first permutation absorbs an all-zero rate:
     - 11 (or 10) bus GKR combiners: `bus.rs:43-44` directly follows the previous layer's `y` (`bus.rs:61-62`).
     - The Keccak reduction's first message (`keccak.rs:257-261`, a 0-bit grind) directly follows the public-input challenge $r_m$ (`lib.rs:324`).
   - So the draft's statement "every group-start history ends in a block that carries a scalar" (§5) is true only with Lean's grouping. Under that grouping, two kinds of group merge two RBR messages:
     - $y$ plus the next combiner: $N=4$ (or 3 when the step is 1);
     - $r_m$ plus Keccak's $(r_{\mathrm{seg}}, r_{\mathrm{lane}})$: $N=7$.

     Lean states both explicitly (`EndToEnd/Sound/Theorem.lean:120`, `Front/BusGkr.lean:23-37`). Both are below 8, so $\varepsilon^*$ is unaffected.
2. **$\varepsilon^* = 2^{-125}$ exactly.**
   - It is attained by the bus fingerprint group: error $2^{\mu}/|E|$, ground by $\mu-3$ bits (`bus.rs:14-18`).
   - Across all 60 admitted shapes, the worst WHIR message is $2^{-125.000275}$: the OOD point $\binom{194}{2}\cdot 14 / 2^{128+15}$ at rate 1, $\log n = 24$.
   - Recomputing $(125-\log_2 320)/2$ with the exact $\varepsilon^*$ gives **58.339036**, unchanged.
3. **The longest group is 38 permutation calls in every measured proof, and up to 45 over all admitted shapes**, against the draft's "about two dozen" (§2.1, §7.6).
   - The longest is level 0's query message: query samples plus $\lambda_1$.
   - The L0 OOD point is another long group: $m$ = stack_log ≤ 30.
   - Groups with $m>1$: 39 to 47 per proof.
4. **$q_V$.**
   - Lean's bound is now **13708** (`Verifier/Cost.lean:1011`; v0.1 had 12006). It counts a Keccak-256 call as one query.
   - Measured: 4003 to 5708 in those units.
   - In permutation calls it is about 499,900 ($2^{18.93}$), dominated by the IV hash: 493,448 Keccak-f calls over the guest's $2^{23}$-word bytecode.
5. **$k$ (Lean groups) is 420 to 546** in the measured proofs, not the estimate 4096. Protocol messages: 430 to 558.
6. **Merkle leaves are 256 and 512 bytes, not 384 and 512.**
   - Level-0 leaves are 64 words; later levels are 32 words (two limbs per $E$ element, no longer three).
   - Each root occupies scalar slots 0 and 1 of one transcript block, in lanes 0, 1, 4 and 5. So $s=1$ per transcript input and $s=2$ per node input.
7. **Lean is vendored in-tree, at the same commit as the Rust** (`formal/AGENTS.md:9`). All five names the draft cites exist. `anyCert_bound` now bounds by $\varepsilon_{msg} = 2^{-125}$.

---

## A1. Seed

- **Code** (`transcript.rs:35-48`):
  - Start from the all-zero state.
  - Write the 256-bit IV as four little-endian words into lanes 0 to 3, and the 256-bit public input into lanes 4 to 7 (`hash.rs:104-106`).
  - Apply one Keccak-f. The output is the sponge state.
  - **Lanes 8 to 24 are zero, so lanes 16 to 24 (the capacity) are all zero.**
- **IV** (`bytecode.rs:40-47`, `layout.rs:68`): $\mathrm{IV} = \text{Keccak-256}(\texttt{"leanvm-v1"} \,\|\, \text{bytecode words, little-endian})$.
- **Spec:** `doc/leanvm/body/08-end-to-end-protocol.tex:74` says the same. It adds that the tag has a fixed length and comes first, and that the padding binds the preimage's length.
- **Measured:** the aggregation guest's stacked bytecode has $2^{23}$ words. The IV preimage is 67,108,873 bytes, which costs 493,448 Keccak-f calls.
- The first duplex call then zeroes the rate and keeps this capacity (`transcript.rs:50-59`).
- **Second sponge:** LeanDA's membership challenge seeds its own sponge with $\mathrm{IV} = \text{Keccak-256}(\texttt{"leanDA/rs-membership/v1"})$ and the blob root, grinds 10 bits and squeezes once (`da.rs:12-34`). This runs outside the SNARK and is not part of an execution proof.

## A2. Absorb

- **Lane layout** (`transcript.rs:50-59`, spec `08:76`):
  - At a permutation, waiting scalar $i \in \{0,1,2,3\}$ is written over lanes $4i..4i+3$ as $[c_0, c_1, 0, \mathsf{tag}]$.
  - The rest of the rate (lanes 0 to 15) is zeroed. The capacity (lanes 16 to 24) is kept.
  - A scalar is $E = K[y]/(y^2+xy+1)$ with $K = \mathrm{GF}(2)[x]/(x^{64}+x^4+x^3+x+1)$ (`field.rs:1,57,110-112`). Its limbs $c_0, c_1$ are its coordinates on $1$ and $y$.
- **Tags** (`transcript.rs:16-17`): `DS_OBSERVE = 1` for every prover scalar (Merkle roots included, as two scalars) and `DS_POW_NONCE = 4` for a grinding nonce. There are no other tag values.
- **Buffer and flush** (`transcript.rs:61-68`):
  - At most four scalars wait (`RATE_SCALARS = 4`, `transcript.rs:19`).
  - A fifth scalar first permutes the four waiting ("flush"); the flush output's rate is never read.
  - A challenge permutes whatever waits (`transcript.rs:74-79`).
- **Injectivity:**
  - Within a block, slots fill from 0 and every tag is nonzero, so the number of scalars is the number of nonzero tag lanes (3, 7, 11, 15). Lane $4i+2$ is always zero.
  - Tag 1 and tag 4 separate scalars from nonces.
  - The order of blocks and the flush points are fixed by the protocol: every length follows from what was read (spec `08:82`).
  - The spec states the zero-rate point explicitly (`08:76`): "a sent zero never reads as the zeroed rate."
- **Proof bytes:** the front cursor reads absorbed items, 16 bytes per scalar (`transcript.rs:150-178`). Merkle openings are read from the back and are **not absorbed** (`transcript.rs:5-8,199-261`, spec `08:86`).

## A3. Squeeze, per message type

- **Mechanics:**
  - Every challenge is lanes 0 and 1 of its own permutation output, read as $c_0 + c_1 y \in E$ (`transcript.rs:74-79`).
  - The exception is the challenge right after a grind, which is lanes 0 and 1 of the grind's own permutation (`transcript.rs:83-88`).
  - **A squeeze with nothing waiting writes an all-zero rate: confirmed.** `duplex` zeroes lanes 0 to 15 and writes no scalar when `n_pending = 0` (`transcript.rs:51-55`).
  - Lanes 2 to 24 are never read, except lane 2 for the proof-of-work check.

Calls per message ($m$ = permutation calls in the group, measured on the runs in B):

| Message | Code | Grind $b$ | Calls | How bits become the message |
|---|---|---|---|---|
| OOD point $z_i \in E^{v}$ (L0 and each WHIR level) | `lib.rs:170-175`; `whir.rs:316` | 15 | $v$ (the grind call gives $z_{i,0}$, then $v-1$ zero-rate squeezes); measured L0: 21, 24, 25; later levels: 19, 15, 11, 7 | each coordinate one $E$ element |
| Bus fingerprint (16 weights, $\beta$) | `bus.rs:146-148` | $\mu-3$ | 17 | each $E$ |
| Bus GKR combiner | `bus.rs:43-44` | 0 | 1, merged with the previous layer's $y$ except at the first layer | $E$ |
| Bus GKR $y$ | `bus.rs:61-62` | 0 | step (1 or 2) | $E$ each |
| Sumcheck round (bus bytecode, table, Keccak, WHIR tail) | `transcript.rs:265-286,295-309` | `grinding_bits(deg)` = 0 at every deployed degree | 1 | $E$ |
| Table batch $\xi$ | `lib.rs:298-299` | `grinding_bits(n_powers-1)` = 0 (measured $N=4$) | 1 | $E$ |
| Public input $r_m$ | `lib.rs:324` | none | 1 (merged with the next row) | $E$ |
| Keccak first claim $r_{\mathrm{seg}}\in E^1$, $r_{\mathrm{lane}}\in E^5$ | `keccak.rs:256-261` | `grinding_bits(6)` = 0 | 6 | $E$ each |
| Keccak layer $s$ (×12) | `keccak.rs:160-161` | 3 | 1 | $E$ |
| Keccak layer $\beta$ (×12) | `keccak.rs:191-192` | 0 | 1 | $E$ |
| BATCH: ring map (16) + $\lambda_0$ | `ring_switch.rs:81-82`; `lib.rs:151` | 13 | 17 | $E$ each |
| FOLD $(\alpha,\beta)$ | `whir.rs:256-258` | 7 | 2 | $E$ each |
| QUERY (+ $\lambda_{i+1}$ below the final level) | `whir.rs:95-107,284-285,318-320` | 17 | $\lceil q/\lfloor 128/\delta\rfloor\rceil$ (+1); measured L0: 28+1, 37+1 | see below |

**QUERY detail** (`whir.rs:95-107`):
- $\delta = \log_2(\text{block length}) = \mu_i + \rho_i$.
- Each sample's 128 bits, $w = c_0 + 2^{64}c_1$, yield $\lfloor 128/\delta\rfloor$ indices: chunk $j$ is $(w \gg j\delta) \,\&\, (2^\delta - 1)$.
- The block length is a power of two, so the indices are exactly uniform. There is no rejection and no modular reduction.
- The high $128 - \delta\lfloor 128/\delta\rfloor$ bits of each sample are discarded, and so are the unused chunks of the last sample.
- The counts $q$ come from the table `whir.rs:43-48`, indexed by (rate, stack_log). Duplicate indices are opened once (`transcript.rs:211-213`).

## A4. Grinding

- **Operation order** (`transcript.rs:186-197` with `83-88`):
  1. Read the nonce (a scalar) from the proof.
  2. `absorb(nonce, 4)`. This may first flush four waiting scalars.
  3. Permute.
  4. Check that the low $b$ bits of **lane 2** of that output are zero.
  5. Keep lanes 0 and 1 of the **same output** as the next challenge (`ground`). The next `sample` returns it without permuting.
- **Confirmed:** the grind is checked on lane 2 of the same output whose lanes 0 and 1 give the next challenge. Spec `08:78` says the same.
- **A 0-bit grind sends and permutes nothing** (`transcript.rs:187-189`).
- `absorb` asserts that no scalar is absorbed between a grind and its challenge (`transcript.rs:62`).
- **Multi-call groups:** the grind is always on the group's **first** call. Calls 2 to $m$ are zero-rate squeezes.
- **The nonce shares its block** with whatever waits, up to three prover scalars (`transcript.rs:61-68,83-85`). So a grind input is not in general a nonce-only block. The counters did not record block contents.
- **Grind sizes** (`whir.rs:25-32`, `transcript.rs:96-103`, `bus.rs:16-18`, `keccak.rs:160`, spec `03-proving-primitives.tex:125`):
  - OOD 15, BATCH 13, FOLD 7, QUERY 17;
  - bus $\mu-3$;
  - every other message $\max(0, \lceil\log_2 N\rceil - 3)$: 3 for Keccak's $s$, 0 elsewhere.

## A5. Error budget

**Conventions:**
- $\varepsilon_i = N_i/2^{128}$, and after the grind $N_i\,2^{-b_i}/2^{128}$.
- Every row is held to $2^{-125}$, i.e. $N_i 2^{-b_i} \le 8$ (`transcript.rs:91-103`, spec `03:125`).
- "Front" means the RBR soundness of a reduction, run against **one** candidate ($L_0=1$, after the L0 OOD point separates the list) inside the **knowledge** proof (`EndToEnd/Sound/Theorem.lean:108-124`).
- "PCS" means WHIR's **list-decoding** RBR theorem (spec `b-polynomial-commitment-scheme.tex:138-150`; `tests/whir_table/search.rs:7-29`).

**WHIR decoding regime:**
- Johnson list decoding, not unique decoding. Each level's agreement $t$ satisfies $t^2 > n\,d$.
- Lists: $\ell_0 \le 166$ at level 0 (`search.rs:44-45`, Lean `Whir/Params/Deployed.lean:42`). That is the knowledge extractor's candidate budget: it list-decodes the first commitment.
- Deeper levels have lists up to 274.
- The fold error is the affine-MCA bound of [CWYZ26, Thm 4.10], checked in exact integers (`tests/whir_table/affine_mca.rs:167-199`).

**Front rows (shape-independent):**

| Group | $N$ | $b$ | $N2^{-b}$ | Analysis | Source |
|---|---|---|---|---|---|
| Bus fingerprint $(\text{weights}, \beta)$ | $2^{\mu}$ (measured $\mu$ = 20, 23, 24) | $\mu-3$ | **8** | front | `bus.rs:14-18,146`; spec `05` §gp |
| GKR combiner (first layer) | 2 | 0 | 2 | front | `bus.rs:42-44` |
| GKR sumcheck round (eq mode) | $2^{\text{step}}+1 \le 5$ | 0 | 5 | front | `bus.rs:48` |
| GKR $y$ + next combiner (merged) | $2+2=4$ (step 2), $1+2=3$ (step 1) | 0 | 4 | front | `bus.rs:61,43`; `BusGkr.lean:23-37` |
| GKR last $y$ | $2\cdot\text{step} \le 4$ | 0 | 4 | front | `bus.rs:58-61` |
| Bus bytecode sumcheck round (×4) | 2 | 0 | 2 | front | `bus.rs:178` |
| Table $\xi$ | $n_{\text{powers}}-1$ (measured 4) | 0 | 4 | front | `lib.rs:296-299` |
| Table sumcheck round | 3 (4 on a Keccak coordinate) | 0 | ≤4 | front | `bus.rs:264-279` |
| $r_m$ + Keccak first claim (merged) | $1+6=7$ | 0 | 7 | front | `lib.rs:324`, `keccak.rs:257`; `Theorem.lean:120` |
| Keccak $s$ (×12) | 46 | 3 | 5.75 | front | `keccak.rs:19,160` |
| Keccak pack/segment and bit-position sumcheck rounds | 3 | 0 | 3 | front | `keccak.rs:168,171` |
| Keccak $\beta$ (×12) | 2 | 0 | 2 | front | `keccak.rs:191` |
| Keccak opening sumcheck rounds | 2 | 0 | 2 | front | `keccak.rs:215,291` |

**PCS rows:** formulas from `search.rs:18-25`, values at rate 1, stack_log 25 (the 1300-signature aggregate and the 900-signature children), from the scratch test `scratch_error_budget`.

| Group | $N$ | $b$ | $\log_2(\varepsilon 2^{-b})$ |
|---|---|---|---|
| Ring map + $\lambda_0$: $(J_0+1)\ell_0$, $J_0 \le 512$ | $513\cdot127 = 65151$ | 13 | −125.0085 |
| L0 OOD: $\binom{\ell_0}{2}\mu$ | $\binom{127}{2}\cdot 25 = 200025$ | 15 | −125.3902 |
| Fold: $\ell_B + 2\ell + q\cdot\varepsilon_{\mathrm{aff}}$ remainder | L0: $131+254+5.33$; worst at this shape L3: $239+432+8.40$ | 7 | −126.39; −125.59 |
| L0 queries + $\lambda_1$: $((t-1)/n)^{q}2^{128} + (q+1)\ell_1$ | $2^{19.51} + 219\cdot166 \approx 785490$ | 17 | −125.4168 |
| L1, L2, L3 OOD | $\binom{166}{2}19$, $\binom{187}{2}15$, $\binom{216}{2}11$ | 15 | −125.0107, −125.0071, −125.0375 |
| Tail sumcheck round | 2 | 0 | −127 |

- **Worst WHIR row over all 60 shapes:** $\binom{194}{2}\cdot 14 = 262094 < 2^{18}$ at $b=15$, which is $2^{-125.000275}$ (rate 1, $\log n$ = 24 or 28). Every row for every shape is in `work/logs/budget.log`.
- **$\varepsilon^* = \max_i \varepsilon_i 2^{-b_i} = 2^{-125}$ exactly** (`params_v02.py`). It is attained by the bus fingerprint for every $\mu \ge 3$. Lean says the same: "the bus's fingerprint group, of error $2^{\mu_{bus}}/|E|$, is ground by $\mu_{bus}-3$ bits, and is the lead when it grinds none" (`Theorem.lean:120-124`).

## A6. Merkle

- **Hash:** Ethereum Keccak-256: rate 136 bytes (1088 bits), capacity 512, padding $\texttt{0x01}\,\|\,0^*\,\|\,\texttt{0x80}$ (`hash.rs:7,76-96`). It uses the same `keccak_f` as the transcript (`hash.rs:49-68`).
- **Node:** `hash_pair` hashes 64 bytes, left child then right (`merkle.rs:6-11`). That is one Keccak-f call, with the children in lanes 0 to 3 and 4 to 7, padding in lanes 8 and 16, and zero capacity.
- **Leaf:** `hash_leaf` hashes the leaf's words little-endian (`merkle.rs:13-15`).
  - Level 0: $2^{6} = 64$ words (512 bytes, 4 Keccak-f calls). The row is behind `leaf_words - row_words` zero words (`whir.rs:270-272`, `transcript.rs:216-218`).
  - Levels ≥ 1: `2 << fold` = 32 words (256 bytes, 2 Keccak-f calls).
  - **There are no 384-byte leaves at this commit.**
- **No tree index, level or position tag** enters any hash input. Confirmed.
- **Roots in the transcript:**
  - A root is two scalars, its halves $(w_0 + 2^{64}w_1,\ w_2 + 2^{64}w_3)$ (`hash.rs:109-125`), absorbed with tag 1 (`lib.rs:285`, `whir.rs:313`, `lib.rs:239`).
  - Every root starts a block. The L0 root follows the 8 announced scalars: they fill two blocks exactly, and the root's first half flushes the second. A WHIR level's root follows a sample run, so the buffer is empty. The Keccak batch root follows the seed. So **each root takes scalar slots 0 and 1 of one block** (lanes 0, 1, 4, 5; tags in lanes 3 and 7).
  - Slot count: $s = 1$ root per transcript permutation input, and $s = 2$ child digests per node input. **So $s \le 2$**, not the draft's expected $s \le 4$.
- **Root halves are not contiguous lanes.** The digest $\mathsf{dig}$ of the draft (lanes 0 to 3 of an output) is compared with a root sitting in lanes $\{0,1,4,5\}$ of a transcript input.
- **Padding byte:** `0x01` (Keccak, not SHA-3's `0x06`), with `0x80` in the last rate byte.
- Measured Merkle work per proof: 4 or 5 trees, 330 to 348 leaf hashes, 2,850 to 4,370 node hashes (B).

## A7. Lean

Lean is vendored in-tree and kept in sync with the Rust at the same commit (`formal/AGENTS.md:9`; `formal/README.md:3`). The old separate pin `40f877dc` (leanerVM) no longer applies.

- **Toolchain:** `leanprover/lean4:v4.36.0` (`formal/lean-toolchain`, `formal/lean_vm/lean-toolchain`).
- **Dependencies** (`formal/lean_vm/lake-manifest.json`): mathlib `fc4f59e577`, VCVio `de1c84d6a9`, ArkLib `608f550b89`, CompPoly `afb9b13639`.

| Name | Status at `ca09ce81` |
|---|---|
| `Cert` | `abbrev Cert P := CertG P fun _ ↦ False` (`lean_vm/LeanVM/Protocol/Compile/Prog.lean:298`). `CertG` (`:277-295`) has fields `D`, `ε`, `read`, `grind`, `commit`, `group`, `final`. Groups start at a `Boundary` (`:237-243`: the history ends in a read, a grind or a commit). (`LeanVM/Guest/Check.lean:528` is an unrelated guest `Cert`.) |
| `romSound` | `Compile/Rom/Sound.lean:241`: $\Pr[\text{accept} \wedge \text{Doomed}] \le (Q_A+Q_V)(\varepsilon_{\max} + \mathit{failBound})$, with the hypothesis $2^{-\min(\mathrm{grindBits},64)}\,\varepsilon(h) \le \varepsilon_{\max}$. |
| `anyCert_bound` | `EndToEnd/Sound/Statements.lean:521`: bounds by **`εmsg` $= 2^{-\mathrm{securityBits}} = 2^{-125}$** (`Compile/SpecRules/Grind.lean:41`; `securityBits = 125` at `formal/Statement/LeanVmVerifier.lean:154`). |
| `leanVmQueryBound_eq` | `Verifier/Cost.lean:1011`: **`leanVmQueryBound = 13708`** (`:1008`: $1 + 1 + \mathit{leanVmCost}/4$). Also `verifierQueries := 13708` (`Protocol/Errors.lean:37`), which counts Keccak-256 and Keccak-f calls together. |
| `doomed_of_not_extracted` | `EndToEnd/Sound/Theorem.lean:692`: accepted and not extracted implies `DoomedRun` and not a good run. |

- `LeanVMSound` and `LeanVMRpm` are now module files: `Protocol/LeanVMSound.lean`, `Protocol/LeanVMSoundAS.lean` and `Protocol/LeanVMRpm.lean`.
- The RPM transfer cost is stated as $(Q + 13708\cdot 2^{30})^2/2^{508}$ (`LeanVMRpm.lean:37-40`).
- The end theorems pinned for axiom checks are listed in `formal/lean_vm/axiom-pins.txt`. The list includes `knowledgeSoundness_holds_vcv` and `soundnessRpmAS_le_statement`.

---

## B. Counters

**Method:**
- Branch `scratch/fs-counters` (`fs-counters.patch`). The counters live in `Sponge` and `Transcript`, are printed by `walk` when `LEANVM_FS_COUNT` is set, and only for checked verifications.
- Release build with Rust 1.99.0: the workspace needs `cfg_select!`, which 1.88 lacks.
- `leanvm-bench --prover experimental --log-inv-rate 1`.
- Each run is one native verification of the proof the bench produced.

**Definitions:**
- **$\ell$:** Keccak-f calls of the transcript = the seed + `Sponge::duplex` calls.
- **$k$:** Lean groups.
- **Messages:** `grind_check` calls of any size plus the unground $r_m$.
- **$m$:** permutation calls in a group.

| Run | stack_log | $\ell$ (seed + flush + squeeze + grind) | $k$ | Messages | Merged groups | $m_{\max}$ | Groups with $m>1$ | Grinds (bits: count) | Merkle Keccak-256 (Keccak-f) | $q_V$, Lean units | $q_V$, Keccak-f |
|---|---|---|---|---|---|---|---|---|---|---|---|
| aggregate, 16 XMSS | 21 | 822 = 1+235+546+40 | 420 | 430 | 10 | 29 | 39 | 3:12, 7:18, 13:1, 15:4, 17:5 (incl. bus $\mu$=20) | 3180 (3946) | 4003 | 498,216 |
| **aggregate, 1300 XMSS** | 25 | 1004 = 1+244+713+46 | 546 | 558 | 12 | 38 | 47 | 3:12, 7:22, 13:1, 15:5, 17:5, 21:1 | 4668 (5450) | 5673 | 499,902 |
| recursion leaf (×2), 900 XMSS | 25 | 990 = 1+243+700+46 | 534 | 546 | 12 | 38 | 47 | 3:12, 7:22, 13:1, 15:5, 17:5, 20:1 | 4717 / 4683 | 5708 / 5674 | 499,938 / 499,904 |
| **recursion 2→1** | 24 | 945 = 1+242+656+46 | 498 | 510 | 12 | 38 | 47 | 3:12, 7:22, 13:1, 15:5, 17:5, 20:1 | 4388 (5172) | 5334 | 499,565 |

- **R2 assertion:**
  - "Lean group starts with an empty buffer" is **0 in every run**. This is asserted in code (`fs_report` panics otherwise).
  - "Protocol message starts with an empty buffer and no nonce" is **10 or 12 in every run**: all bus GKR combiners except the first, plus the Keccak first claim.
- **Longest groups** (1300-signature aggregate):
  - L0 queries + $\lambda_1$: 38;
  - L0 OOD: 25;
  - L1 OOD: 19;
  - bus fingerprint: 17;
  - ring map + $\lambda_0$: 17;
  - L2 OOD: 15;
  - L1 queries + $\lambda_2$: 11.
- **Static worst case** over every admitted (rate, stack_log), from `whir.rs:43-48` and `sample_queries`: **$m_{\max} = 45$** at rate 1, stack_log 30. At stack_log 30, rates 2 to 4 give 30, from the OOD point.
- **Bench figures:**
  - 1300 signatures: 289.8 KiB, 1.75 s proving, 2.0 GiB peak.
  - Recursion: 270.9 KiB, 0.37 s.
  - Verification: about 14 ms.

## C. `params_v02.py`

It hardcodes the A5 table and the B counts and recomputes everything with `fractions.Fraction`. Output:

- $\varepsilon^* = 2^{-125}$ exactly; `eps* == 2^-125` evaluates to True.
- $\log_2\varepsilon^* = -125$.
- Groups with $m>1$: 39 (16-signature aggregate), 47 (1300-signature aggregate, leaves, recursion).
- $(125 - \log_2 320)/2$ recomputed with the exact $\varepsilon^*$: **58.339036**. With the measured $k = 546$, $320(t+k+1)(t+k)\varepsilon^* \le 1$ holds up to $t = 2^{58.339036}$.
- $m_{\max}$ over all shapes: 45.

---

## Disagreements: code vs spec vs the draft and this task list

| # | Where | What disagrees | Code (truth) |
|---|---|---|---|
| D1 | Draft §5 "Application", task R2 | "Every group-start history ends in a block that carries a scalar" fails for protocol messages: GKR combiners after $y$, and Keccak's first claim after $r_m$ | True only for Lean groups. Merged errors are 4 and 7 over $|E|$ (A5); the spec does not say these messages are merged, Lean does |
| D2 | Draft §2.1, §7.6 Q2 ("$m \approx 23$"), "about two dozen squeezes" | Group length | 38 measured; 45 worst admitted shape. Long groups also include the OOD points ($m$ = stack_log) and the 17-call bus and ring-map groups |
| D3 | Draft §2.1 ($q_V$ 12006), script `q_v=12006` | Lean bound | 13708 (`Cost.lean:1011`); measured ≤ 5708 |
| D4 | Draft script `k=4096` | Number of groups | Measured 420 to 546 Lean groups (430 to 558 messages) |
| D5 | Draft §2.1 "384- or 512-byte leaves" | Leaf size | 256 (levels ≥ 1) and 512 (level 0) bytes |
| D6 | Draft §7.3 "$s \le 4$ expected" | Slots per input | $s=1$ per transcript input, $s=2$ per node input. Root halves sit in lanes 0,1,4,5, not lanes 0 to 3 |
| D7 | Draft §2.2, §6.3 (Lean pin `40f877dc`, `anyCert_bound` with $2^{-128}$) | Lean location and bound | In-tree at `ca09ce81`, toolchain v4.36.0; `anyCert_bound` uses $\varepsilon_{msg} = 2^{-125}$ |
| D8 | Draft §2.1 "[C]" on the seed | n/a | Confirmed: IV in lanes 0–3, public input in 4–7, lanes 8–24 zero, one permutation |
| D9 | Draft §11 prompt A5 "eps_i = numerator/2^128" | WHIR fold errors | $\varepsilon_{\mathrm{aff}}$ has denominator $2^{256}$, so fold numerators over $2^{128}$ are not integers (e.g. 390.33). The code checks them exactly against the budget |
| D10 | Spec `b-polynomial-commitment-scheme.tex:152` | The "Deployed parameters and grinds" paragraph is a LaTeX comment (`%`), so the built spec never states the PCS grinds (15/13/7/17) or the $(J_0+1)L_0$ batching numerator that `08:104,139` refer to | Code: `whir.rs:25-32`, `search.rs:18-25` |
| D11 | Spec `08:121-139` vs code | The spec lists $r_m$ and the Keccak first claim as separate steps, and does not mention that each GKR layer's combiner directly follows the previous $y$ with no prover message | Consistent with the code's order; only the merge is unstated (Lean states it) |
| D12 | Draft §2.1 "lanes 0 to 1 of an output" | n/a | Confirmed, plus: the challenge right after a grind reuses the grind permutation's lanes 0–1 (no separate call) |
| D13 | Toolchain | `cargo` 1.88 (this machine's default) cannot build `keccak256` (`cfg_select!`) | Built with 1.99.0; no `rust-toolchain` file pins it |

No disagreement was found between the code and the spec on these points:
- tags 1 and 4;
- the lane layout $[c_0,c_1,0,\mathsf{tag}]$;
- the flush on the fifth scalar;
- zero-rate squeezes;
- lane 2 for proof of work;
- the bus grind $\max(0,\mu-3)$;
- 16 ring-map challenges plus $\lambda_0$ under 13 bits;
- $J_0 \le 512$;
- `KECCAK_DEPTH` = 12;
- `grinding_bits`.

## Reproduction

```bash
cd work/leanVM            # branch scratch/fs-counters, or: git apply ../fs-counters.patch on ca09ce81
cargo +1.99.0 build --release -p leanvm-bench
LEANVM_FS_COUNT=1 ./target/release/leanvm-bench --prover experimental --cooldown 0 aggregate --xmss 1300 --log-inv-rate 1
LEANVM_FS_COUNT=1 ./target/release/leanvm-bench --prover experimental --cooldown 0 recursion --n 2 --xmss-per-leaf 900 --log-inv-rate 1
cargo +1.99.0 test --release -p verifier --test whir_table scratch_error_budget -- --ignored --nocapture
python3 ../../params_v02.py
```
