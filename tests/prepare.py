"""Generate benchmark inputs from the supplied KB and chain_tools, from the repo root."""

import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import chain_tools
from kb_profile import statements

TESTS = ROOT / "tests"
DATA = ROOT / "data/metamath_axioms.metta"


def metta(term, scope=None):
    if isinstance(term, list):
        return "(" + " ".join(metta(part, scope) for part in term) + ")"
    if scope is not None and term.startswith("$"):
        return f"$r{scope}_{term[1:]}"
    return term


def native(term, engine):
    """Map the source connectives, retaining proposition shells and variable sharing."""
    if not isinstance(term, list):
        return term
    head, *args = term
    if engine == "roman" and not args:
        # Keep singleton propositions out of the chainer's internal predicate namespace.
        return ["Prop", head]
    if head == "Implication":
        premises, conclusions = args
        assert premises[0] == "Premises" and conclusions[0] == "Conclusions"
        assert len(premises) >= 2 and len(conclusions) == 2
        lhs = [native(p, engine) for p in premises[1:]]
        rhs = native(conclusions[1], engine)
        if engine == "patrick":
            # A -> (B -> C) encodes discharge of A and B in the classical source KB.
            for premise in reversed(lhs):
                rhs = ["Implication", premise, rhs]
            return rhs
        return ["Implication", lhs[0] if len(lhs) == 1 else ["And", *lhs], rhs]
    heads = {"↔": "Equivalence" if engine == "patrick" else "BiImplication", "∧": "And"}
    return [heads.get(head, head), *(native(arg, engine) for arg in args)]


def translate(records, engine, group, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for index, (colon, tag, formula, tv) in enumerate(records):
        assert colon == ":" and tag[0] == "no_inverse" and tv == ["STV", "1.0", "1.0"]
        # Patrick reads a whole list in one equation. Each source assertion
        # nevertheless has its own variable scope, as in separate compileadd calls.
        value = metta(native(formula, engine), scope=index if engine == "patrick" else None)
        if engine == "patrick":
            lines.append(f"  (Sentence ({value} (stv {tv[1]} {tv[2]})) ({metta(tag)}))")
        else:
            addition = f"(compileadd kb (: {metta(tag)} {value} {metta(tv)}))"
            lines.append(f"!(let $rows (collapse {addition}) (trace! (BenchLoaded {tag[1]} (length $rows)) true))")
    if engine == "patrick":
        lines = [f"(= (benchmark-{group}) (quote (", *lines, ")))",
                 f"!(BenchCount {group} (length (benchmark-{group})))"]
    path.write_text("\n".join(lines) + "\n")


def load_inputs(source, records):
    preamble, *raw = source.split("!(compileadd")
    assert len(raw) == len(records)
    for count in (1, 10, 100, len(records)):
        if count < len(records):
            (TESTS / f"kb_{count}.metta").write_text("!(compileadd".join([preamble, *raw[:count]]))
        for engine in ("patrick", "roman"):
            translate(records[:count], engine, "rules", TESTS / "translated" / engine / f"kb_{count}.metta")


def inference_inputs(source, records):
    by_name = {row[1][1]: row for row in records}
    _, *forms = source.split("!(compileadd")
    for label in ("syl", "ax-mp"):
        index = records.index(by_name[label])
        (TESTS / f"kb_{label}.metta").write_text("!(compileadd" + forms[index])
        for engine in ("patrick", "roman"):
            translate([by_name[label]], engine, "rules", TESTS / "translated" / engine / f"kb_{label}.metta")
    for size in (1, 5, 10, 20):
        path = TESTS / ("ax_mp_facts.metta" if size == 1 else f"chain_{size}.metta")
        with path.open("w") as stream, redirect_stdout(stream):
            if size == 1:
                print("!(compileadd kb (: (no_inverse f_alpha) (alpha) (STV 1.0 1.0)))")
            chain_tools.gen(size)
        facts = list(statements(path.read_text()))
        for engine in ("patrick", "roman"):
            translate(facts, engine, "facts", TESTS / "translated" / engine / path.name)
        if size > 1:
            triples = []
            for _, _, (_, (_, (head,)), (_, (tail,))), _ in facts:
                triples.append({"h": head, "r": "is_a", "t": tail})
            out = TESTS / "translated/ben"
            out.mkdir(parents=True, exist_ok=True)
            (out / f"chain_{size}.json").write_text(json.dumps(triples, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["load", "inference"])
    step = parser.parse_args().step
    source = DATA.read_text()
    records = list(statements(source))
    if step == "load":
        load_inputs(source, records)
    else:
        inference_inputs(source, records)
