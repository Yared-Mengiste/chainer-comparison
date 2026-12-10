# Comparing three chainers on the Metamath knowledge base

Which chainer can turn a dataset into useful MeTTa facts as the search grows? We tested whether each engine could load the same Metamath rules, prove a ground fact by modus ponens, and recover the implied links in a chain. [Concepts table](../results/concepts_table.md) · [Benchmark settings](../results/engine_settings.txt)

## What the engines could represent

All 500 statements carry `no_inverse` and `(STV 1.0 1.0)`. Implication is the outer connective in 457 statements, and 409 contain implications nested at least two levels deep. Renaming variables leaves 458 distinct structures. In particular, `id` and `idi` both encode “from φ conclude φ”, so this encoding loses the distinction between the theorem and the inference rule. [KB profile](../results/kb_profile.txt)

Both PeTTa engines rejected the original file at `idi`. Patrick held all 500 translated sentences. Its translation turns multiple premises into successive implications and carries `no_inverse` as an evidence label. Roman accepted 396 translated statements, then rejected the free variable in `pm3.24`. Both engines derived `bravo` with proofs naming `ax-mp`. Ben's extracted Python reasoner accepts flat typed triples. Its chain test used a single two-hop pass over translated `is_a` links. [Load tests](../results/kb_load.md) · [Proofs and translations](../results/kb_inference.md)

## What the search returned

Recall is the share of valid indirect endpoint pairs recovered. The table uses `syl` alone for the PeTTa engines and the equivalent ground transitivity test for Ben. Wall time includes startup and loading. Time and peak memory are medians of three runs on one CPU. [Inference results and raw trials](../results/kb_inference.md)

| Engine | Recall, 5 links | Recall, 10 links | Recall, 20 links | 10-link wall time | 10-link peak RSS |
|---|---:|---:|---:|---:|---:|
| Patrick | 0.400 | 0.178 | 0.042 | 0.87 s | 23,888 KiB |
| Roman | 0.400 | 0.022 | 0.000 | 47.69 s | 587,300 KiB |
| Ben | 0.400 | 0.200 | 0.100 | 0.23 s | 29,224 KiB |

Every nonempty set of ground endpoint pairs had precision 1.000. All engines missed the first-to-last link. With 100 KB rules, Roman created 1,010 search rows and computed 100 at each chain length, yielding zero new endpoint pairs. Patrick returned 3, 1 and 6 pairs respectively. With all 500 rules, Patrick returned zero pairs at every length. [Trial scores](../results/inference_trials.tsv) · [Search work and other emitted forms](../results/kb_inference.md)

**Provisional recommendation, to be confirmed by the full benchmark.** Use Patrick's chainer for the next MeTTa compression trial. It held the entire translation, emitted native MeTTa sentences with evidence, and recovered more pairs than Roman on the longer `syl` chains at lower time and memory cost. Its zero recall with the full KB makes search under that rule load the first issue to investigate. [Concepts](../results/concepts_table.md) · [Inference results](../results/kb_inference.md)

## Questions for the mentor

- Which chainer was `compileadd` written for, and are these translations acceptable?
- Should Ben count as a contender given its flat-triple interface?
- What counts as quality for compression beyond endpoint precision and recall?

**Planned for next week.** Sweep chain length, rule count and search budget on a larger KB subset, then plot recall, search work, wall time and peak memory.
