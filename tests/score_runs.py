"""Extract results from completed native runs and score the emitted endpoint pairs."""

from contextlib import redirect_stdout
import csv
from io import StringIO
import json
from pathlib import Path
import re

from measure import RUNS, REPEATS
from prepare import DATA, TESTS, native
from kb_profile import parse, shape, statements, tokenize
import chain_tools


def forms(output, label):
    prefix = "(" + label + " "
    for line in output.splitlines():
        if line.startswith(prefix):
            tokens = tokenize(line)
            if tokens.count("(") != tokens.count(")"):
                raise ValueError(f"Incomplete {label} output")
            yield parse(tokens)[0]


def only(output, label):
    result, = forms(output, label)
    return result


def has_proof(term, label):
    return isinstance(term, list) and (term == ["no_inverse", label]
                                      or any(has_proof(child, label) for child in term))


def endpoint(term, engine):
    if not isinstance(term, list):
        return None
    if engine == "roman" and term[:1] != ["Prop"]:
        return None
    args = term[1:] if engine == "roman" else term
    if len(args) == 1 and isinstance(args[0], str) and not args[0].startswith("$"):
        return args[0]
    return None


def output_pair(term, engine):
    if not isinstance(term, list) or len(term) != 3 or term[0] != "Implication":
        return None
    head, tail = (endpoint(t, engine) for t in term[1:])
    if head is not None and tail is not None:
        return head, tail


def patrick_records(output):
    _, tasks, beliefs = only(output, "BenchResult")
    selected = list(forms(output, "SELECTED"))
    sentences = [s for _, _, s in selected] + tasks + beliefs
    records = [(term, stamp) for name, (term, _tv), stamp in sentences if name == "Sentence"]
    if len(records) != len(sentences):
        raise ValueError("Unexpected Patrick sentence")
    return records, {"units": len(selected)}


def native_results(engine, output, test_a):
    if engine == "patrick":
        return patrick_records(output)
    counters = {name: int(value) for _, name, value in only(output, "BenchMetrics")[1]}
    if test_a:
        answers = only(output, "BenchAnswers")[1]
        records = [(term, proof) for _, proof, term, _tv in answers]
        units = counters["expansions"]
    else:
        changed = only(output, "BenchForward")[1]
        records = [(term, proof) for term, _context, proof, _tv in changed]
        units = counters["row-computes"]
    return records, {"units": units, "rows_created": counters["rows-created"]}


def score_trial(engine, raw, size, inputs):
    if engine == "ben":
        records = json.loads(raw)["derived"]
        if any(r["r"] != "is_a" for r in records):
            raise ValueError("Unexpected Ben output relation")
        return {(r["h"], r["t"]) for r in records}, {"units": len(records)}, 0
    records, work = native_results(engine, raw, False)
    pairs, other = set(), set()
    for term, _proof in records:
        key = shape(term, {})
        if key in inputs:
            continue
        pair = output_pair(term, engine)
        if pair is None:
            other.add(key)
        else:
            pairs.add(pair)
    return pairs - chain_tools.facts(size), work, len(other)


def source_shapes(engine, rules, size):
    kb = list(statements(DATA.read_text()))
    if rules == "syl":
        kb = [s for s in kb if s[1][1] == "syl"]
    else:
        kb = kb[:int(rules)]
    given = list(statements((TESTS / f"chain_{size}.metta").read_text()))
    return {shape(native(s[2], engine), {}) for s in kb + given}


def save_score_file(path, content):
    """Preserve published trials and verify them when rebuilding the TSV."""
    try:
        with path.open("x") as out:
            out.write(content)
    except FileExistsError:
        if path.read_text() != content:
            raise ValueError(f"Saved score file disagrees with raw trial: {path}")


def collect():
    for case in sorted(RUNS.iterdir()):
        match = re.fullmatch(r"(ben|patrick|roman)_(ax-mp|\d+)(?:_(syl|100|500)"
                             r"(?:_(?:factsfirst|belief600))?)?", case.name)
        if not match:
            continue
        engine, test, rules = match.groups()
        size = None if test == "ax-mp" else int(test)
        inputs = source_shapes(engine, rules, size) if size and rules else set()
        for trial in range(1, REPEATS + 1):
            raw = (case / f"{trial}.out").read_text()
            timing = (case / f"{trial}.time").read_text()
            status = int(re.search(r"Exit status: (\d+)", timing)[1])
            base = {"case": case.name, "trial": trial, "exit": status}
            if status:
                # A failed process has no completed answer set.
                if any((case / f"{trial}.{ext}").exists() for ext in ("pairs", "score")):
                    raise ValueError(f"Found a score for failed trial {case}/{trial}")
                yield base
                continue
            if size is None:
                records, work = native_results(engine, raw, True)
                proofs = [proof for term, proof in records if endpoint(term, engine) == "bravo"]
                hit = int(bool(proofs))
                yield dict(base, expected=1, emitted=hit, correct=hit, wrong=0, missed=1-hit,
                           precision=hit, recall=hit, end=hit, **work,
                           ax_mp_proof=int(any(has_proof(proof, "ax-mp") for proof in proofs)))
                continue
            pairs, work, other = score_trial(engine, raw, size, inputs)
            path = case / f"{trial}.pairs"
            save_score_file(path, "".join(f"{a} {b}\n" for a, b in sorted(pairs)))
            score = StringIO()
            with redirect_stdout(score):
                chain_tools.score(size, path)
            save_score_file(case / f"{trial}.score", score.getvalue())
            names = chain_tools.chain(size)
            yield dict(base, **chain_tools.score_pairs(size, pairs), **work,
                       other=other, end=int((names[0], names[-1]) in pairs))


if __name__ == "__main__":
    rows = list(collect())
    with Path("results/inference_trials.tsv").open("w") as out:
        fields = "case trial exit expected emitted correct wrong missed precision recall longest end units rows_created other ax_mp_proof"
        writer = csv.DictWriter(out, fields.split(), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
