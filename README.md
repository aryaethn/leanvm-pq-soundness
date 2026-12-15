# Post-quantum soundness of leanVM's Fiat-Shamir transcript

**Status: working draft.** The analysis was pinned to leanVM commit [`ca09ce81`](https://github.com/leanEthereum/leanVM/commit/ca09ce81eb76dde37b5dbd1ddff0e8d75db8d8bf) (2026-12-07); the headline is re-pinned to leanVM main [`bc52cb9742`](https://github.com/leanEthereum/leanVM/commit/bc52cb9742ab423a57ce3322114b0e38b413270f) (v0.10). An ePrint version is in preparation. The current draft is v0.10 (2026-12-15).

This repository holds the draft, the script that computes its numbers, the reports of the code agent's checks of leanVM, and a Lean file connecting leanVM's classical proof to the post-quantum definitions.

## TL;DR

v0.10: headline re-pinned to leanVM main bc52cb9742 (59.84 bits in the two-oracle QROM; 58.34 at ca09ce81)

v0.9: Q2 proved in a one-random-function model (§7.8); provisional 59.21 bits with VCVio's constant 24 (§6.7).

The bullets below are taken from §0 of [the v0.8 draft](archive/leanvm_pq_soundness_theoremA_v0.8.md); the numbers in them are those at `ca09ce81` (58.34 bits); the v0.10 headline at main is 59.84 bits.

- **58.34 bits of knowledge soundness in Model I.** Model I treats Keccak-256 and the transcript as two independent random oracles with quantum access. The bound is about `320 (t+k+1)(t+k) 2^-125` plus negligible terms. It stays at or below 1/2 up to `t = 2^57.84` queries, and at or below 1 up to `2^58.34`.
- **The model is idealized.** Nothing is proved yet for the real setting, where the transcript and Keccak-256 are both built from one Keccak-f[1600] permutation (the quantum random permutation model, QRPM).
- **Grover ceiling.** Grover reaches success 1/2 at `2^62.15` queries, so the proved statement sits about 4.3 bits below the attack.
- **QRPM is open, reduced to two named lemmas.** Q1 is on-the-fly extraction over a two-sided compressed permutation oracle. Q2 is groups drawn over several permutation calls. If both hold with the constants of Chiesa, Di, Hu and Zheng (CDHZ), the same 58.3 bits follow.
- **Recursion.** Under the assumption H_rel, a union bound over nodes gives 56.3, 54.3 and 52.3 bits at recursion depths 1, 2 and 3. H_rel stays an assumption.
- **Shared Merkle oracle.** With one hash oracle for all trees, the online term grows by a factor `(k_c+2)/3`, where `k_c` is the number of Merkle trees in a proof. At most `k_c = 6` over all 60 allowed shapes ([l10-report.md](l10-report.md)). This changes no number.
- **Tree shapes.** Every tree's depth and leaf size are functions of the eight announced scalars, the bytecode length and constants, all absorbed before the tree's root, and the proof has no length fields. So O4 step (j) holds and there is no protocol finding ([l10-report.md](l10-report.md)).
- **Machine-checked part.** O5 (leanVM's doom certificate against CDHZ's round-by-round knowledge soundness) is in Lean: 97 theorems, no `sorry`, only the standard axioms. See below.

## Files

| Path | What it is |
|---|---|
| [leanvm_pq_soundness_theoremA_v0.10.md](leanvm_pq_soundness_theoremA_v0.10.md) | The current draft: statements, proofs, open lemmas, references |
| [theoremA_bounds_v0.10.py](theoremA_bounds_v0.10.py) | Computes every number in the draft (standard library only) |
| [params_v03.py](params_v03.py) | leanVM's Fiat-Shamir parameters at main `bc52cb9742` (192-bit field, 128-bit target), measured counters and static tables |
| [params_v02.py](params_v02.py) | leanVM's Fiat-Shamir parameters at `ca09ce81`, exact rationals, each row citing file and line |
| [collapse_toy_check.py](collapse_toy_check.py) | Exhaustive toy-size checks of the two exact steps of the draft's realization lemma |
| [report.md](report.md) | The code agent's report of transcript facts at `ca09ce81` (sections A1 to A7, B, D1 to D13). It mentions `fs-counters.patch` and `work/logs/`, which are not in this repository |
| [pq-bridge-report.md](pq-bridge-report.md) | Lean bridge, first part (L2, L3, L4) |
| [pq-bridge-report-2.md](pq-bridge-report-2.md) | Lean bridge, second part (L6, L7, L8) |
| [l10-report.md](l10-report.md) | Shape of every Merkle tree in a proof, and the tree count over the 60 allowed shapes |
| [leanvm-pq-soundness-ethresearch-post.md](leanvm-pq-soundness-ethresearch-post.md) | Draft of a post summarizing the result |
| [lean/](lean/) | `PQBridge.lean` as a patch against leanVM `ca09ce81`, with its own [README](lean/README.md) |
| [archive/](archive/) | Superseded drafts v0.1 to v0.9 and their scripts |
| [LICENSE](LICENSE), [LICENSE-CODE](LICENSE-CODE) | See "Licence" |

## Reproduce the numbers

```
python3 theoremA_bounds_v0.10.py
```

It uses the standard library only (`fractions`, `math`, `itertools`, `random`). I ran it with Python 3.14.0. The output is 218 lines. The lines that carry the headline numbers are the "measured parameters" block of Section 1:

```
 measured parameters (ca09ce81, eps* = 2^-125, k = 546)
     bound <= 2^    0  :  t <= 2^ 58.34
     bound <= 2^   -1  :  t <= 2^ 57.84
```

and, in Section 1c at `k_c = 6`, the same two numbers with the recursion depths:

```
     k_c = 6   : knowledge form <= 1/2 at t <= 2^ 57.84, <= 1 at t <= 2^ 58.34
       recursion d = 1: bound <= 1 at t <= 2^ 56.30
       recursion d = 2: bound <= 1 at t <= 2^ 54.29
       recursion d = 3: bound <= 1 at t <= 2^ 52.29
```

The numbers at leanVM main (Sections 1f and 5c) are

```
 1f. ... C =   80, k_c = 6: bound <= 1/2 at t <= 2^ 59.34, <= 1 at t <= 2^ 59.84; Grover 1/2 at 2^ 63.65
 5c. ... A_II  <= 1/2 at t <= 2^ 59.34, <= 1 at t <= 2^ 59.84
```

The Grover line for the `ca09ce81` parameters is `success 1/2 first reached at q = 2^62.15`.

## Machine-checked vs on paper

- **In Lean** (branch [`pq-bridge`](https://github.com/aryaethn/leanVM/tree/pq-bridge) of a fork of leanVM, [lean/README.md](lean/README.md)): O5, which maps leanVM's certificate to CDHZ's round-by-round knowledge soundness clauses, and the three layout facts that O2 uses. `PQBridge.lean` has 97 theorems, no `sorry`, and only `propext`, `Classical.choice` and `Quot.sound`. The permalink is [PQBridge.lean at `fa8ac52eba`](https://github.com/aryaethn/leanVM/blob/fa8ac52eba602f13874bc84b629cae4094363dcb/formal/lean_vm/LeanVM/Protocol/PQBridge.lean). The classical 125-bit proof is leanVM's own Lean proof; it is not part of this repository.
- **On paper only:** everything else in the draft, including the grinding lemma, the group-collapse lemma, the bridging obligations O1, O3 and O4, the knowledge-soundness form, Lemma K, and the recursion statement.
- **Open:** L9, the simulation theorem linking the Lean sponge model to leanVM's real `Compile.run`. It is formalization only; the link already holds clause by clause. Q1 and Q2 (QRPM) are open lemmas.

## Links

- PQBridge.lean at the branch tip: https://github.com/aryaethn/leanVM/blob/fa8ac52eba602f13874bc84b629cae4094363dcb/formal/lean_vm/LeanVM/Protocol/PQBridge.lean
- leanVM at the analysed commit ca09ce81: https://github.com/leanEthereum/leanVM/commit/ca09ce81eb76dde37b5dbd1ddff0e8d75db8d8bf
- How to Prove Post-Quantum Security for Succinct Non-Interactive Reductions: https://eprint.iacr.org/2025/2166
- Post-quantum (QROM/QRPM) soundness of the Fiat-Shamir transcript (coordination issue in the leanVM repository): https://github.com/leanEthereum/leanVM/issues/1056

## Licence

- The `.md` documents (the draft, the reports, the post and the READMEs) are under [CC BY 4.0](LICENSE).
- The `.py` files and the Lean patch `lean/pq-bridge.patch` are under the [MIT licence](LICENSE-CODE).
- leanVM itself is licensed by its own authors; see its repository.
