# Comparing three chainers on the Metamath knowledge base

Which chainer can turn a dataset into useful MeTTa facts as the search grows? We tested whether each engine could load the same Metamath rules, prove a ground fact by modus ponens, and recover the implied links in a chain. [Concepts table](../results/concepts_table.md) · [Benchmark settings](../results/engine_settings.txt)

## Key findings

- Patrick held the full translated KB. On the 10-link chain with 500 rules, putting facts first or enlarging the belief buffer still yielded zero chain pairs. [Load tests](../results/kb_load.md) · [Sensitivity trials](../results/kb_inference.md#sensitivity-to-input-order-and-buffer-size)
- Ben recovered the largest share of implied pairs on the longer flat chains and finished fastest at every tested length. Its interface accepts flat triples and returns Python dictionaries. [Flat-chain results](../results/kb_inference.md#inference-results) · [Output formats](../results/concepts_table.md)
- Importing Roman's library accounted for most of its wall time. With 100 KB rules the engine exhausted its forward search budget without returning a chain pair. [Startup measurements](../results/kb_inference.md#startup-overhead) · [Forward-search counters](../results/runs/roman_10_100/1.out)

## What the engines could represent

All 500 statements carry `no_inverse` and `(STV 1.0 1.0)`. Implication is the outer connective in 457 statements, and 409 contain implications nested at least two levels deep. Renaming variables leaves 458 distinct structures. In particular, `id` and `idi` both encode “from φ conclude φ”, so this encoding loses the distinction between the theorem and the inference rule. [KB profile](../results/kb_profile.txt)

Both PeTTa engines rejected the original file at `idi`. Patrick held all 500 translated sentences. Its translation turns multiple premises into successive implications and carries `no_inverse` as an evidence label. Roman accepted 396 translated statements, then rejected the free variable in `pm3.24`. Both engines derived `bravo` with proofs naming `ax-mp`. Ben's extracted Python reasoner accepts flat typed triples. Its chain test used a single two-hop pass over translated `is_a` links. [Load tests](../results/kb_load.md) · [Proofs and translations](../results/kb_inference.md)

## What the search returned

Recall is the share of valid indirect endpoint pairs recovered. The table uses `syl` alone for the PeTTa engines and the equivalent ground transitivity test for Ben. Wall time and peak memory are medians of three runs on CPU 0. The adjusted column subtracts each engine's import-only median from its end-to-end wall time. The remainder includes loading and output. [Inference results and raw trials](../results/kb_inference.md)

| Engine | Recall, 5 links | Recall, 10 links | Recall, 20 links | 10-link wall time | 10-link wall − startup | 10-link peak RSS |
|---|---:|---:|---:|---:|---:|---:|
| Patrick | 0.400 | 0.178 | 0.042 | 0.87 s | 0.05 s | 23,888 KiB |
| Roman | 0.400 | 0.022 | 0.000 | 47.69 s | 3.69 s | 587,300 KiB |
| Ben | 0.400 | 0.200 | 0.100 | 0.23 s | 0.05 s | 29,224 KiB |

Roman's 44.00 s startup median accounts for most of both its 47.69 s wall time on the 10-link chain and the 51.46 s it took to reject the original file at its first statement. Startup medians were 0.82 s for Patrick and 0.18 s for Ben. [Load tests](../results/kb_load.md) · [Startup measurements](../results/kb_inference.md#startup-overhead)

With their default search settings, Patrick allowed 100 selections, Roman used a budget of 100, and Ben made one pass with a pair cap and no step budget. These different units leave search limits unmatched across engines. [Benchmark settings](../results/engine_settings.txt) · [Search strategies](../results/concepts_table.md)

All engines missed the first-to-last link. Every nonempty baseline set of pairs had precision 1.000. With 100 KB rules, Patrick returned 3, 1 and 6 correct pairs at 5, 10 and 20 links respectively. With 500 rules it returned zero at each length. [Trial scores](../results/inference_trials.tsv)

Patrick's original 10-link, 500-rule trace used the `bravo → charlie` input as evidence and retained all ten input links in the final belief buffer. Neither putting facts first nor raising the belief limit from 100 to 600 recovered a pair, so the input-order and buffer hypothesis was not supported. At 100 rules, putting facts first lost the baseline's one correct pair. A buffer of 600 kept that pair but also emitted `bravo → bravo`, lowering precision to 0.500 at the same 0.022 recall. [Original trace](../results/runs/patrick_10_500/1.out) · [Sensitivity results](../results/kb_inference.md#sensitivity-to-input-order-and-buffer-size) · [Emitted pairs](../results/runs/patrick_10_100_belief600/1.pairs)

## Combinatorial explosion

At a fixed 10 links, search work rose with rule count while useful conclusions fell. Roman created 106 search rows with `syl` alone and 1,010 with 100 KB rules. At every tested length with 100 rules it exhausted its budget of 100 computed rows and returned zero chain pairs. Across `syl` alone, 100 rules and 500 rules, Patrick's distinct non-chain forms rose from 10 to 29 to 30, while correct pairs fell from 8 to 1 to 0 on the same 10-link input. [Search work and other emitted forms](../results/kb_inference.md#inference-results) · [Trial scores](../results/inference_trials.tsv)

## Provisional recommendation

Ben had the best recall at 10 and 20 links and the fastest end-to-end time on flat chains. It cannot express the Metamath KB or emit MeTTa facts through its current interface. Use Patrick for the next compression trial because it held the full translated KB and emitted native MeTTa facts with evidence. It also recovered more pairs than Roman on the longer `syl` chains with lower peak memory. The recommendation is provisional pending the full benchmark, since the cause of Patrick's zero full-KB recall remains open after the order and buffer tests. [Concepts](../results/concepts_table.md) · [Inference results](../results/kb_inference.md)

## Questions for the mentor

- Roman's ingest module defines `compileadd`. It compiled the translated `idi`, but its `compileadd/2` rejected the original `Premises` wrapper with a `rule_syntax` error. Can you confirm the intended chainer and revision for this file, and whether these translations are acceptable? [Implementation](../chainers/roman/pettachainer/metta/runtime/ingest.metta) · [Original error](../results/setup/first_raw_roman.out) · [Translated load](../results/runs/translated_roman_10/1.out)
- Should Ben count as a contender given its flat-triple interface?
- What counts as quality for compression beyond endpoint precision and recall?

**Planned for next week.** Sweep chain length, rule count and search budget on a larger KB subset, then plot recall, search work, wall time and peak memory.
