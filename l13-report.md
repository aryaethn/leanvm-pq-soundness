# L13: seed against Keccak-256 first-block layout (leanVM `ca09ce81`, read-only)

No leanVM code was changed. Nothing in leanVM was executed.

- **[V]** = read directly in the cited file and line.
- **[V:py]** = computed by `l13_check.py` in this repository, a pure-Python model I wrote from the cited Rust. It is not leanVM code.
- **[I]** = inferred, or reasoned from the cited code.

**Source state.** Neither worktree in `work/` has `ca09ce81` checked out. `work/leanVM` is at `1f248ac020` (branch `docs/spec-grinds-and-merged-messages`, with two uncommitted `.tex` edits) and `work/leanVM-pq-bridge` is at `6d386425d5` (branch `scratch/pq-bridge`).
- Rust citations come from `ca09ce81` blobs, read with `git show` and `git grep` without touching either worktree. Paths are relative to the leanVM root.
- Lean citations come from `work/leanVM-pq-bridge/formal/`. `git diff --stat ca09ce81 HEAD` there shows only two added files, `PQBridge.lean` and `PQBridge/Run.lean`, so every other Lean line is the same as at `ca09ce81` [V].

## Short answers

1. **The seed's first permutation input is exactly a legal first Keccak-256 block.** Its bytes are `IV ‖ PI ‖ 0^72`: bytes 0 to 31 hold the IV, bytes 32 to 63 the public input, bytes 64 to 135 are zero [V, V:py]. So `M = IV ‖ PI ‖ 0^72 ‖ T` has this seed as the input of its first Keccak-f, for any tail `T` and any `|M| ≥ 136`.
2. **It is reachable for any Merkle tree at level 1 or deeper.** Such a leaf is 256 B, all prover-chosen, no tag, so `T` is 120 B [V].
3. **It is reachable at level 0 only if `lanes = 64`.** A level-0 leaf starts with `64 − lanes` verifier-inserted zero words, and the seed needs IV word 0, which is nonzero except with probability 2^-64. I did not determine whether `lanes = 64` can be reached [I].
4. **With `lanes = 64`, a 512 B level-0 leaf reproduces three transcript calls, not one.** They are the seed, duplex 1 and duplex 2. The root enters the third duplex, so a leaf cannot contain it [V:py, I].
5. **No digest-producing (final, padded) Keccak-256 call can equal a transcript call.** The padding sets the top byte of lane 16 to `0x80` or `0x81`, and the duplex keeps lane 16. Equality would need a capacity collision [I].
6. **Lean does not assume disjoint inputs.** Its transfer models Keccak-256 as the sponge over the same permutation `π` and the transcript as direct calls to `π`. It requires only a duplex discipline on the honest calls and pays `q²/2^508` [V]. The transfer is classical; I found no quantum analogue [I].

## 1. Seed: byte-to-lane map

**Code.**
- Verifier: `crates/verifier/src/transcript.rs:35-48` (`Sponge::new`):
  - zero state of 25 `u64` lanes;
  - `state[..4] = fiat_shamir_iv.words()`, `state[4..8] = public_input.words()`;
  - one `keccak_f`; the output is the sponge state.
- Prover: `crates/fiat_shamir_prover/src/lib.rs:84-93` does the same. `state[..8]` is `[iv, public_input]` flattened, then `duplex()` calls `keccak_f`. [V]
- Lean: `formal/Statement/Verifier/Transcript.lean:66-68` (`seedInput`): lane `i < 4` is `iv[i]`, lane `4 ≤ i < 8` is `publicInput[i-4]`, else `0`. [V]
- Where the two digests come from, in a proof's verifier:
  - `walk` calls `Transcript::new(proof, bytecode.fiat_shamir_iv, public_input, checked)` at `lib.rs:261-263`.
  - The IV is `Keccak-256("leanvm-v1" ‖ stacked bytecode words, LE)`, at `bytecode.rs:40-47`, tag at `layout.rs:68`.
  - The public input is a caller-supplied 32-byte value, `lib.rs:261`. [V]

**Endianness.** `Digest::words()` is `u64::from_le_bytes` of bytes `8i..8i+8` (`hash.rs:104-106`). So lane `i` holds digest bytes `8i..8i+8` little-endian, and as a 200-byte little-endian state serialization the seed input is [V]:

| State bytes | Lanes | Content |
|---|---|---|
| 0..31 | 0 to 3 | IV, bytes as in the 32-byte digest |
| 32..63 | 4 to 7 | public input, bytes as in the 32-byte digest |
| 64..199 | 8 to 24 | zero |

**Lanes 8 to 24 are zero only in the seed permutation's input.**
- The sponge state after the seed is `f(seed input)`, all 25 lanes pseudo-random.
- The first duplex call keeps lanes 16 to 24 of that output (`transcript.rs:51-52`, `input = self.state; input[..16].fill(0)`) and overwrites lanes 0 to 15 with the waiting scalars (`transcript.rs:53-55`). [V]
- Two sentences read as if the capacity *after* the seed is zero:
  - `report.md` A1 ("Lanes 8 to 24 are zero, so lanes 16 to 24 (the capacity) are all zero") and the v0.9 draft line 150 ("so the capacity starts at zero").
  - They are right only of the input `x_1` of the first permutation, which is how the draft's path argument uses "seed capacity" (draft lines 703 and 790). [I]

**Each duplex call.** Input lane `4i..4i+4` is `[c0, c1, 0, tag]` for waiting scalar `i < 4`, the rest of lanes 0 to 15 is zero, lanes 16 to 24 are kept (`transcript.rs:50-59`; Lean `Transcript.lean:55-61`, `duplexInput`). Tags are `1` (observe) and `4` (nonce) (`transcript.rs:16-17`). [V]

## 2. Keccak-256: byte-to-lane map of absorption

**Code.** `crates/verifier/src/hash.rs:70-96`; prover `crates/keccak256/src/lib.rs:112-136`. [V]
- `xor_block` (`hash.rs:70-74`) zips the 25 lanes with the block's 17 chunks: lane `i`, for `i = 0..16`, is XORed with `u64::from_le_bytes(block[8i..8i+8])`. Lanes 17 to 24 are untouched.
- The state starts at all zero (`hash.rs:79`).
- Every full 136-byte block is XORed then permuted (`hash.rs:80-84`).
- The last block holds the remaining 0 to 135 bytes, then byte `tail.len()` is XORed with `0x01` and byte 135 with `0x80` (`hash.rs:85-90`). So a message of 136 bytes gets a second, all-padding block.
- The digest is lanes 0 to 3 as little-endian bytes (`hash.rs:91-95`).
- Lane 16 is bytes 128 to 135, and byte 135 is its top byte, so the `0x80` pad is `lane16 ^= 0x8000000000000000`.
- Checked against the 512-byte test vector at `hash.rs:145` (one of the two vectors I ran in [V:py]).

**As leanVM calls it** [V]:

| Use | Code | Hashed bytes | Permutations | Padded block |
|---|---|---|---|---|
| Level-0 leaf | `merkle.rs:13-15` (`hash_leaf`), `whir.rs:271-272`, `INITIAL_FOLDING_FACTOR = 6` at `whir.rs:15` | `64` K-words, 8 B each little-endian, 512 B | 4 (3 full blocks, 104 B tail) | `0x01` in lane 13, `0x80` in lane 16 |
| Level-`L ≥ 1` leaf | same, `SUBSEQUENT_FOLDING_FACTOR = 4` (`whir.rs:17`), `2 << 4` | `32` K-words, 256 B | 2 (1 full block, 120 B tail) | `0x01` in lane 15, `0x80` in lane 16 |
| Node | `merkle.rs:6-11` (`hash_pair`), prover `keccak256/src/lib.rs:236-241` | `left ‖ right`, 64 B | 1 | lane 8 = `0x01`, lane 16 = `0x8000000000000000` |
| IV hash | `bytecode.rs:40-47` | `"leanvm-v1"` (9 B) `‖` bytecode words (LE, 8 B each) | `⌊(9 + 8·len)/136⌋ + 1`: 493,448 for the guest (`report.md` A1) | |

- **K-word to lane.** K-word `j` of a leaf is `u64` little-endian at bytes `8j..8j+8`, so for `j < 17` it is lane `j` of the first block (`field.rs:57`, `66-68`, `merkle.rs:14`). Prover side: `fiat_shamir_prover/src/merkle.rs:15-17`.
- **IV hash alignment.** Lane 0 is `0x762d6d766e61656c` (`"leanvm-v"`), the low byte of lane 1 is `'1' = 0x31`, and the bytecode words start at byte 9, so they straddle lanes. [V:py for the constant]
- **Node padding.** A node's lane 8 and lane 16 are nonzero, so a node's single permutation input never equals a seed input [V:py].
- **Level-0 zero prefix.** A level-0 leaf is `leaf_words − row_words = 64 − lanes` zero words, then `lanes` words of row (`transcript.rs:199-201`, `216-218`). The prover side even caches the zero-block prefix state (`keccak256/src/lib.rs:243-248`). [V]

## 3. Is there a message whose first Keccak-f input is the seed input?

**Yes.**

```
M = IV (32 B, as the digest bytes) ‖ PI (32 B, as the digest bytes) ‖ 0x00^72 ‖ T,    |M| ≥ 136
```

- For `|M| ≥ 136` the first block is a full block. `xor_block` into the zero state gives lanes 0 to 3 = IV words, 4 to 7 = PI words, 8 to 16 = 0, and lanes 17 to 24 stay 0. That is `seedInput iv pi` exactly. [V (code), V:py (`l13_check.py`: seed input equals the first Keccak-f input of both a 256 B and a 512 B crafted message)]
- For `|M| < 136` it fails. The padding puts `0x01` at byte `|M|` and `0x80` in lane 16 of the first block, and lane 16 of the seed is 0. At `|M| = 136` it works: the second call is an all-padding block. [V:py]
- The leaf `M` is:
  - a **512 B level-0 leaf**: `T` is 376 B, 4 permutations;
  - a **256 B level-≥1 leaf**: `T` is 120 B, 2 permutations.
- The duplex's lane 16 is capacity and Keccak-256's is rate, and that matters in one direction only. For a first block, lane 16 of `M` must be zero, and it is, since `M` bytes 128 to 135 are zero. [V]

**It extends past the seed (the new finding).** Define `S0 = f(seed input)`, the sponge state after the seed.
- The second Keccak-f of `M` has input `S0 ⊕ (block 2 in lanes 0..16)`, with lanes 17 to 24 of `S0` untouched.
- The first duplex call has input `(slots in lanes 0..15, S0[16..24])`.
- They are equal if block 2 is `(S0[i] ⊕ slot_i for i < 16) ‖ lane 16 = 0`. Since overwriting a rate is XOR with a known value, any duplex call whose input keeps the previous answer's lanes 16 to 24 can be replayed as a non-final Keccak-256 block. [I (derivation), V:py]
- A 512 B leaf has three full blocks. Taking block 2 as the replay of duplex 1 and block 3 as the replay of duplex 2, the first three permutation inputs are the transcript's seed, duplex 1 and duplex 2. [V:py]
- Why not duplex 3: the L0 root is absorbed at `lib.rs:285-286` right after the eight announced scalars (`lib.rs:266`), and the root's first half flushes announced scalars 5 to 8 into duplex 2 (`report.md:186`, `transcript.rs:61-68`). Duplex 3 contains the root, which is a hash of the leaf. [I]

**The final call never coincides.** A padded block ends in byte `0x80` or `0x81`, so its lane 16 is `chain[16] ⊕ 0x80..`. The transcript keeps lane 16 of an earlier answer or of the zero state. Equality needs two distinct states with equal lanes 17 to 24, a 2^-512-type capacity collision. [I; Lean's `not_keccakNF_of_pad` says the same, §5]

**The IV hash.** Its first call has lane 0 = `0x762d6d766e61656c`.
- The IV hash of the verifier's own program is a fixed computation on bytecode the prover does not choose [I].
- For another program `P'` to have a first block equal to a seed, its first 9 bytes would have to equal `"leanvm-v1"`, which forces the 72-bit prefix of `IV'` [I].
- I did not analyze this further.

## 4. Can a malicious prover place such a leaf?

**Level `L ≥ 1`: yes.**
- `leaf_words = row_words = 32` (`whir.rs:271-272`, so no zero prefix), and all 32 words are read from the proof (`transcript.rs:216-218`, `self.back(8 * row_words)`). [V]
- `K` is a bare `u64` (`field.rs:57`) and `K(u64::from_le_bytes(word))` at `transcript.rs:218` does no range check. So every byte string is a valid leaf. [V]
- `hash_leaf` has no tag, no length prefix, no domain byte (`merkle.rs:13-15`). [V]
- The first block of such a leaf is therefore fully prover-chosen. The prover knows both `IV` and `PI`. It places `IV ‖ PI ‖ 0^72` in the first 17 words, any 15 words after. The shape of every tree is fixed before its root (`l10-report.md` §1(b)), so there is no leaf-count or leaf-size field to contradict. [V, I]
- The hash is called by the prover when it builds the tree, whether or not the leaf is ever opened. The verifier hashes only opened leaves (`transcript.rs:222`). [V]
- If the position is opened, the verifier folds the row and compares with the next level's value (`whir.rs:287-292`). That is one field equation, and 15 of the 32 words are free, so the prover can solve it for one of them. [I; I did not check that a free word's fold coefficient is nonzero at every point]

**Level 0: only if `lanes = 64`.**
- A level-0 leaf begins with `64 − lanes` zero words inserted by the verifier (`transcript.rs:216`) and the prover side relies on it (`keccak256/src/lib.rs:243-248`). The seed needs word 0 to equal IV word 0, which is nonzero except with probability 2^-64, so any `lanes < 64` kills it. [V, I]
- `lanes = ceil(placed / 2^(n−6))` (`layout.rs:597-599`), `n = stack_log = max(16, ⌈log2 placed⌉)` (`layout.rs:586`, `multilinear.rs:134-144`).
- So `lanes = 64` needs `placed > 63/64 · 2^n`, a nearly full stack. The prover picks the eight announced scalars within windows (`lib.rs:266-282`), which set `placed`. [V]
- I did not work out whether some choice of announced sizes reaches `lanes = 64`. [open]
- If it does, a 512 B leaf gives the three-call replay of §3.

**What the coincidence gives the prover.** Nothing it could not compute itself: the seed, duplex 1 and duplex 2 outputs are functions of values the prover already holds. So I see no attack. The consequence is formal: the transcript's direct calls and Keccak-256's chain calls are not independent oracles in the real scheme. [I]

## 5. Lean: how the RPM transfer treats coincidences

**It handles shared states and does not assume disjoint inputs.** I found no lemma in `formal/` stating that transcript calls and Keccak-256 calls are disjoint, and no domain-separation lemma. `grep -i "disjoint|domain.sep|coincid|collid"` over `LeanVMRpm.lean`, `KnowledgeSoundness.lean`, `Rpm/*`, `PQBridge.lean`, `PQBridge/Run.lean`, `Statement/Verifier/Transcript.lean` and `common/Common/Duplex` returns nothing. [V]

What it does instead:

- **The model** (`formal/common/Common/Keccak.lean:20-24`; similar text at `Indiff2/Bound.lean:21-27`):
  > "A protocol such as leanVM calls the permutation `π` in two ways: through the sponge hash (`H`), and directly, in a Fiat-Shamir duplex (`F`). Its random-oracle-model (ROM) proofs use two independent oracles: a random oracle `H` and a random function `F` on states, both queried by the honest parties and by the adversary. In the random-permutation model (RPM) `H` is the sponge over `π`, `F` is `π`, and the adversary queries `π` and `π⁻¹`."

- **The ideal world** (`Indiff2/Bound.lean:35-38`, `advS2`):
  > "`H` and `F` independent random oracles, and `π`, `π⁻¹` answered by the simulator `simulator2`, which queries `H` and `F`: a fresh forward query at a rooted node whose path pads a message `m` gets `H m` completed by uniform bits; any other fresh forward query `π x` gets `F x`; a fresh inverse query a uniform state."

  So a Keccak chain call on a non-final block and a transcript call are the same query, answered by the same `F`. Only a *final* (padding) call is answered by `H`.

- **The discipline, and why it is needed** (`Indiff2/Bound.lean:40-44`):
  > "The two worlds are indistinguishable for games in which the honest parties' direct calls follow a *duplex discipline* (`DuplexOK`): each call `F x` is at a state absorbing a non-final block (`NF`, a block that no padding ends with) into the initial state or into an earlier answer of `F`. Without such a discipline the ideal `F` cannot agree with the simulator at the end of a sponge path, where the simulator must answer with `H`."

  Definition (`Indiff2/Bound.lean:72-75`):
  ```lean
  def Admissible (NF : (Dg × E) → Prop) (hist : List (SpState Dg E C)) (x : SpState Dg E C) : Prop :=
    (x.2 = iv.2 ∧ NF (blockTo iv x)) ∨ ∃ y ∈ hist, x.2 = y.2 ∧ NF (blockTo y x)
  ```
  leanVM's instance (`lean_vm/LeanVM/Protocol/Rpm/Duplex.lean:47-48`):
  ```lean
  def AdmissibleVm (hist : List KeccakState) (x : KeccakState) : Prop :=
    (∀ i : Fin 25, 16 ≤ i.val → x[i] = 0) ∨ ∃ y ∈ hist, ∀ i : Fin 25, 16 ≤ i.val → x[i] = y[i]
  ```
  The seed call falls in the first disjunct (zero capacity, zero from lane 8). Every later call falls in the second (`Duplex.lean:26-30`: the seed is `F (seedInput iv publicInput)`, "zero from lane `8` on", each later call "overwrites lanes `0..15` and keeps lanes `16..24`"). `duplexVm_verifier` and `duplexVm_romHonestComp` are cited there as proving it.

- **Why the replay of §3 is inside the discipline** (`Keccak.lean:463`, `468`, `487`):
  ```lean
  def keccakNF (B : KBlock) : Prop := B.2[103] < 0x80
  theorem not_keccakNF_of_pad ... : ¬ keccakNF B
  theorem keccakNF_blockTo (y x : KState) (h : x.1.2[103] = y.1.2[103]) : keccakNF (blockTo y x)
  ```
  A padded last block has byte 135 equal to `0x80` or `0x81`, so it is never non-final. A duplexing that keeps lane 16 absorbs a block with byte 135 zero, so it is non-final. This is exactly the line between the replayable calls and the digest-producing ones in §3. The doc at `Keccak.lean:35-40` says so: "…so the absorbed block is zero in lane 16, the lane of the padding's last byte `0x80`".

- **The cost** (`Keccak.lean:51-52`, `Keccak.lean:513-525`):
  ```lean
  noncomputable def indiffBound2 (nS nC q : ℕ) : ℝ≥0∞ := indiffBound nS nC q + q * (q / (nC : ℝ≥0∞))
  theorem keccak256_transfer2 ... (hpost : ∀ x a, Duplex KState.zero keccakNF (post x a) []) (q : ℕ) ...
  ```
  The transfer costs `q² / 2^508` (`keccak_indiffBound2_le`, `Keccak.lean:495`). The extra `q²/|C|` over the one-oracle bound is the price of the direct calls.

- **leanVM's use** (`LeanVMRpm.lean:29-40`): `Common.keccak256_transfer2` "moves the event to the two-oracle random-oracle model, at a cost of `q² / 2^508`"; the bound is `soundnessErrorAS Q + (Q + 13708 · 2^30)² / 2^508`. Lemmas `admissible_toRpm` (`LeanVMRpm.lean:59`) and `duplex_toRHF` (`LeanVMRpm.lean:74`) turn the lane discipline into the byte discipline.

**Limits [I].**
- The discipline constrains only the honest parties' direct calls. Adversary queries are unconstrained, including a leaf hash that replays the transcript. Those are what the simulator answers consistently.
- The transfer is classical. `simulator2` is a stateful, lazily sampled object, and the extraction side reads the adversary's `H` queries off its logged permutation transcript (`pathsOf_ideal2`, `Keccak.lean:350`). It has no quantum counterpart in this repository, and `PQBridge.lean` makes no claim about it.
- So for the quantum statement, the coincidence of §3 is exactly what Q1 and Q2-P (the permutation case) must absorb.

## 6. What this changes in the v0.9 draft [I]

1. **§7.3, "coincidences ... with Keccak-256 intermediate calls are harmless", is right in direction but narrow.** "Intermediate" should be "non-final". The overlap is not only the seed: a level-0 leaf with `lanes = 64` replays seed, duplex 1 and duplex 2. Final calls never coincide (up to a capacity collision).
2. **The L13 task text ("for example a 512-byte level-0 leaf") needs a caveat.** A level-0 leaf works only for `lanes = 64`. A 256 B level-≥1 leaf always works, for the seed call only.
3. **Q2-P and the QRPM composition should take Lean's discipline as a hypothesis,** in the form "every honest transcript call keeps lanes 16 to 24 of the zero state or of an earlier answer". It holds for leanVM [V: `Duplex.lean:26-30`]. It is also what makes the one-database argument of §7.3 go through.
4. **The model sentence "In Model I and Model II the transcript and Keccak-256 are separate oracles. In leanVM they share Keccak-f"** is confirmed [V]. The classical Lean transfer handles it; a quantum transfer is open.
5. **`report.md` A1 and the draft line 150** should say "the seed permutation's input has capacity zero". The post-seed state's capacity is pseudo-random.

## 7. Not done

- I did not run leanVM. Layout claims come from the code and the Python model.
- I did not decide whether `lanes = 64` is reachable.
- I did not read the aggregation guest's own Merkle verification, which goes through the `KECCAK` precompile rather than `verifier/src/hash.rs`.
- I did not analyze the IV hash's ~493k calls beyond the first block.
- I did not look at the second sponge (LeanDA, `da.rs`), which `report.md` A1 places outside the SNARK.
