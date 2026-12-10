# Inference from Metamath rules

Test A asks for `bravo` from `alpha`, `alpha → bravo` and the KB's `ax-mp`. For Test B, a hit means the chainer emitted the implication from the first node to the last. Precision and recall score **all novel ground endpoint pairs** against the transitive closure. A run can derive intermediate pairs and still miss the endpoint. [Source rules and inputs](../tests/) · [Ground truth and scorer](../chain_tools.py)

| Engine | Test | Links | KB rules | Hit | Wall (s) | Peak RSS (KiB) | Conclusions | Precision | Recall | Longest (hops) | Other forms | Native work | Trials |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Patrick | A | — | ax-mp | Yes | 0.92 | 23,840 | 1 | 1.000 | 1.000 | — | — | 8 selections | [raw](runs/patrick_ax-mp/) |
| Roman | A | — | ax-mp | Yes | 54.35 | 587,284 | 1 | 1.000 | 1.000 | — | — | 100 expansions / 42 created | [raw](runs/roman_ax-mp/) |
| Ben | A | — | ax-mp | Not expressible | — | — | — | — | — | — | — | — | [interface](../chainers/ben_reasoner.py) |
| Patrick | B | 5 | syl | No | 0.82 | 23,864 | 4 | 1.000 | 0.400 | 2 | 5 | 14 selections | [raw](runs/patrick_5_syl/) |
| Patrick | B | 10 | syl | No | 0.87 | 23,888 | 8 | 1.000 | 0.178 | 2 | 10 | 18 selections | [raw](runs/patrick_10_syl/) |
| Patrick | B | 20 | syl | No | 0.84 | 23,852 | 8 | 1.000 | 0.042 | 2 | 20 | 18 selections | [raw](runs/patrick_20_syl/) |
| Patrick | B | 5 | 100 | No | 1.07 | 31,128 | 3 | 1.000 | 0.300 | 4 | 34 | 34 selections | [raw](runs/patrick_5_100/) |
| Patrick | B | 10 | 100 | No | 0.98 | 31,148 | 1 | 1.000 | 0.022 | 2 | 29 | 17 selections | [raw](runs/patrick_10_100/) |
| Patrick | B | 20 | 100 | No | 1.02 | 31,088 | 6 | 1.000 | 0.032 | 2 | 15 | 24 selections | [raw](runs/patrick_20_100/) |
| Patrick | B | 5 | 500 | No | 2.17 | 66,712 | 0 | 0.000 | 0.000 | 0 | 25 | 11 selections | [raw](runs/patrick_5_500/) |
| Patrick | B | 10 | 500 | No | 2.26 | 66,728 | 0 | 0.000 | 0.000 | 0 | 30 | 11 selections | [raw](runs/patrick_10_500/) |
| Patrick | B | 20 | 500 | No | 2.20 | 66,744 | 0 | 0.000 | 0.000 | 0 | 40 | 11 selections | [raw](runs/patrick_20_500/) |
| Roman | B | 5 | syl | No | 57.55 | 580,072 | 4 | 1.000 | 0.400 | 2 | 12 | 38 computed / 34 created | [raw](runs/roman_5_syl/) |
| Roman | B | 10 | syl | No | 47.69 | 587,300 | 1 | 1.000 | 0.022 | 2 | 3 | 100 computed / 106 created | [raw](runs/roman_10_syl/) |
| Roman | B | 20 | syl | No | 43.98 | 587,308 | 0 | 0.000 | 0.000 | 0 | 0 | 100 computed / 112 created | [raw](runs/roman_20_syl/) |
| Roman | B | 5 | 100 | No | 49.75 | 587,276 | 0 | 0.000 | 0.000 | 0 | 0 | 100 computed / 1,010 created | [raw](runs/roman_5_100/) |
| Roman | B | 10 | 100 | No | 49.14 | 587,212 | 0 | 0.000 | 0.000 | 0 | 0 | 100 computed / 1,010 created | [raw](runs/roman_10_100/) |
| Roman | B | 20 | 100 | No | 49.48 | 587,228 | 0 | 0.000 | 0.000 | 0 | 0 | 100 computed / 1,010 created | [raw](runs/roman_20_100/) |
| Roman | B | 5 | 500 requested | Load blocked | — | — | — | — | — | — | — | — | [load](runs/translated_roman_500/) |
| Roman | B | 10 | 500 requested | Load blocked | — | — | — | — | — | — | — | — | [load](runs/translated_roman_500/) |
| Roman | B | 20 | 500 requested | Load blocked | — | — | — | — | — | — | — | — | [load](runs/translated_roman_500/) |
| Ben | B | 5 | is_a translation | No | 0.21 | 29,056 | 4 | 1.000 | 0.400 | 2 | 0 | 4 candidates | [raw](runs/ben_5/) |
| Ben | B | 10 | is_a translation | No | 0.23 | 29,224 | 9 | 1.000 | 0.200 | 2 | 0 | 9 candidates | [raw](runs/ben_10/) |
| Ben | B | 20 | is_a translation | No | 0.30 | 29,112 | 19 | 1.000 | 0.100 | 2 | 0 | 19 candidates | [raw](runs/ben_20/) |

## Sensitivity to input order and buffer size

All rows use the same translated 10-link chain. The original driver passes rules followed by facts as both the initial tasks and the initial beliefs. The facts-first driver reverses those two groups. The larger-buffer driver passes 600 as the belief limit to the same native deriver, preserving the original order and the default selection and task-queue limits. Each row reports medians from three trials. [Original driver](../tests/patrick_derive.metta) · [Facts-first driver](../tests/patrick_factsfirst.metta) · [Larger-buffer driver](../tests/patrick_belief600.metta)

| KB rules | Initial order | Belief limit | Wall (s) | Peak RSS (KiB) | Selections | Input links in final beliefs | Correct / emitted | Precision | Recall | Longest (hops) | Other forms | Trials |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 500 | Rules first | 100 | 2.26 | 66,728 | 11 | 10 | 0 / 0 | 0.000 | 0.000 | 0 | 30 | [raw](runs/patrick_10_500/) |
| 500 | Facts first | 100 | 2.36 | 66,708 | 10 | 0 | 0 / 0 | 0.000 | 0.000 | 0 | 56 | [raw](runs/patrick_10_500_factsfirst/) |
| 500 | Rules first | 600 | 1.94 | 66,664 | 11 | 10 | 0 / 0 | 0.000 | 0.000 | 0 | 31 | [raw](runs/patrick_10_500_belief600/) |
| 100 | Rules first | 100 | 0.98 | 31,148 | 17 | 10 | 1 / 1 | 1.000 | 0.022 | 2 | 29 | [raw](runs/patrick_10_100/) |
| 100 | Facts first | 100 | 0.92 | 31,148 | 10 | 0 | 0 / 0 | 0.000 | 0.000 | 0 | 24 | [raw](runs/patrick_10_100_factsfirst/) |
| 100 | Rules first | 600 | 3.64 | 31,136 | 92 | 10 | 1 / 2 | 0.500 | 0.022 | 2 | 207 | [raw](runs/patrick_10_100_belief600/) |

**The 500-rule results do not support the hypothesis.** Both variants still recovered zero pairs. The original run already retained all ten input links in its final belief buffer. Putting facts first left none of the original links in that buffer at termination. At 100 rules, putting facts first lost the baseline's one correct pair. Raising the buffer retained that pair and added one wrong pair, reducing precision to 0.500 at the same recall. Final-belief counts match the original ground facts and their evidence stamps in each native `BenchResult`. [Trial scores](inference_trials.tsv) · [100-rule larger-buffer pairs](runs/patrick_10_100_belief600/1.pairs)

To reproduce the variants in fresh run directories, use `python tests/run_suite.py sensitivity` and then `python tests/score_runs.py`. The runner requires a new case directory for each measurement.

## Reading the measurements

- All numeric columns are medians of three independent processes. Wall time covers startup, loading, reasoning and output. The runner pins CPU 0, applies `timeout 300`, sets numerical library thread counts to one and collects Linux peak RSS with `/usr/bin/time -v`. Input generation and scoring occur outside the timer. Roman requests PeTTa's cached library import. Runtime initialization is part of these end-to-end times. [Runner](../tests/measure.py) · [Environment](env.txt) · [Trial-level metrics](inference_trials.tsv)
- Test A scores the single requested answer. Both MeTTa engines returned a proof involving the KB's `ax-mp` and also found a direct modus ponens route using the two ground facts. Ben has no input term for a standalone proposition or a nested inference schema. [Patrick evidence stamps](runs/patrick_ax-mp/1.out) · [Roman proof](runs/roman_ax-mp/1.out)
- In Test B, each derived ground implication contributes one `head tail` pair, irrespective of proof multiplicity. Input links are excluded. The scorer assigns zero precision to an empty pair set. **Other forms** counts distinct novel expressions outside the pair task, including schematic implications and conjunctions. All native forms are retained in the raw output. For example, run `python chain_tools.py score 10 results/runs/patrick_10_syl/1.pairs` to reproduce one trial's expected, emitted, correct, wrong, missed, precision, recall and longest path. [Extractor](../tests/score_runs.py) · [Example pair file](runs/patrick_10_syl/1.pairs) · [Example score](runs/patrick_10_syl/1.score)
- Patrick uses the library's `PLN.Derive` defaults of 100 selections, task queue setting 10 and belief buffer setting 100. Rules precede facts in input order. The extractor reads the selected tasks and both returned buffers. Internally discarded candidates are outside the observable output. The translation curries multiple premises and retains `no_inverse` as an evidence label. [Driver](../tests/patrick_derive.metta) · [Translations](../tests/translated/patrick/) · [Settings](engine_settings.txt)
- Roman's translation uses `(Prop name)` for each atomic proposition. A first attempt using singleton predicates reached an internal `SkeletonValue` type error. Test A uses a backward query. Test B uses one forward call seeded with the entire KB, including the compiled chain links, with a budget of 100 and the default forward agenda target of 1,000. Native work counts query expansions or computed rows and also shows rows created. Its full-KB cases all require the rule prefix rejected during loading. [Forward driver](../tests/roman_forward.metta) · [Translations](../tests/translated/roman/) · [Earlier input](../tests/probes/roman_singleton_ax_mp.metta) · [Type error](setup/roman_singleton_ax_mp.out) · [Load results](kb_load.md)
- Ben reads the same chain edges as `is_a` triples. Its built-in composition represents the ground transitivity tested by `syl`. Ben loads zero Metamath rules, so a sweep over rule counts has no meaning for this interface. Each run calls the unchanged `derive()` once, with pair cap 400,000, strength floor 0.5, confidence floor 0.25 and type fit floor 0.02. The scorer includes all returned candidates. Each candidate in these runs reached the sanity stage. [Translations](../tests/translated/ben/) · [Adapter](../tests/ben_chain.py) · [Settings](engine_settings.txt) · [Native output](runs/ben_20/1.out)

From the repository root run `python tests/prepare.py inference`, `python tests/run_suite.py inference` and `python tests/score_runs.py` in a NumPy-enabled Python environment after the load stage. Each case directory holds the command, the native output and timing for each trial. Successful chain trials also have a pair list and the output of the supplied scorer.
