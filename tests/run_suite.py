"""Run a benchmark stage serially from the repository root."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from measure import measure, RUNS, REPEATS


def petta(engine, *files):
    return ["sh", "tests/petta.sh", engine, f"tests/load_{engine}.metta", *map(str, files)]


def fork_case(case, *files):
    measure(case, ["sh", "tests/petta.sh", "roman-fork"],
            metta_files=("tests/load_roman-fork.metta", *files))


def fork_load():
    kb = Path("data/metamath_axioms.metta")
    source = kb.read_bytes()
    for size in (10, 100, 500):
        path = kb if size == 500 else Path(f"tests/kb_{size}.metta")
        if not source.startswith(path.read_bytes()):
            raise ValueError(f"{path} differs from the original KB")
        fork_case(f"load_roman-fork_{size}", path)
        case = RUNS / f"load_roman-fork_{size}"
        labels = re.findall(rb"\(no_inverse ([^\s()]+)\)", path.read_bytes())
        assert len(set(labels)) == len(labels) == size
        trials = [fork_labels((case / f"{n}.out").read_text()) for n in range(1, REPEATS + 1)]
        with (case / "accepted.tsv").open("x") as out:
            print("statement", "label", *(f"trial_{n}" for n in range(1, REPEATS + 1)),
                  sep="\t", file=out)
            for index, label in enumerate(labels, 1):
                name = label.decode()
                print(index, name, *(int(name in trial) for trial in trials), sep="\t", file=out)
    fork_case("roman-fork_startup")


def fork_labels(output):
    """Original proof labels in the native fact and rule additions returned by compileadd."""
    return {label for line in output.splitlines() if line.startswith(("(rules ", "(: "))
            for label in re.findall(r"\(no_inverse ([^\s()]+)\)", line)}


def loads(translated):
    for engine in ("patrick", "roman"):
        for size in (10, 100, 500):
            if translated:
                file = f"tests/translated/{engine}/kb_{size}.metta"
                case = f"translated_{engine}_{size}"
            else:
                file = "data/metamath_axioms.metta" if size == 500 else f"tests/kb_{size}.metta"
                case = f"load_{engine}_{size}"
            measure(case, petta(engine, file))


def load_succeeded(engine, size):
    if engine == "roman-fork":
        case = RUNS / f"load_{engine}_{size}"
        labels = re.findall(r"\(no_inverse ([^\s()]+)\)", Path("data/metamath_axioms.metta").read_text())
        expected = set(labels[:size])
    else:
        case = RUNS / f"translated_{engine}_{size}"
    for trial in range(1, REPEATS + 1):
        if "Exit status: 0\n" not in (case / f"{trial}.time").read_text():
            return False
        out = (case / f"{trial}.out").read_text()
        if engine == "roman-fork":
            accepted = len(expected) == size and fork_labels(out) == expected
        elif engine == "patrick":
            accepted = f"(BenchCount rules {size})" in out
        else:
            loaded = [line for line in out.splitlines() if line.startswith("(BenchLoaded ")]
            accepted = len(loaded) == size and all(not line.endswith(" 0)") for line in loaded)
        if not accepted:
            return False
    return True


def fork_forward(*, seeded=False):
    driver = "tests/roman-fork-forward-seeded.metta" if seeded else "tests/roman-fork-forward.metta"
    suffix = "seeded" if seeded else "agenda"
    for rules in ("syl", 100, 500):
        if isinstance(rules, int) and not load_succeeded("roman-fork", rules):
            print(f"roman-fork {rules} load blocked; see {RUNS}/load_roman-fork_{rules}", flush=True)
            continue
        kb = "data/metamath_axioms.metta" if rules == 500 else f"tests/kb_{rules}.metta"
        for size in (5, 10, 20):
            fork_case(f"roman-fork_{size}_{rules}_{suffix}", kb, f"tests/chain_{size}.metta", driver)


def fork_agenda_hosts():
    for host in ("roman-fork", "roman-fork-mainline"):
        for form in ("biid", "biid-ground"):
            measure(f"{host}_agenda_key_{form}",
                    ["sh", "tests/petta.sh", host, f"tests/probes/roman-fork-agenda-{form}.metta"])


def fork_mainline_full():
    for driver in ("forward", "forward-seeded"):
        measure(f"roman-fork-mainline_agenda_key_500_{driver}", ["sh", "tests/petta.sh", "roman-fork-mainline"],
                metta_files=("tests/probes/roman-fork-mainline-import.metta", "data/metamath_axioms.metta",
                             "tests/chain_5.metta", f"tests/roman-fork-{driver}.metta"))


def fork_agenda_error():
    fork_agenda_hosts()
    fork_mainline_full()
    for rules, driver in ((500, "forward"), (100, "forward-seeded"), (500, "forward-seeded")):
        kb = "data/metamath_axioms.metta" if rules == 500 else "tests/kb_100.metta"
        fork_case(f"roman-fork_agenda_key_{rules}_{driver}", kb, "tests/chain_5.metta",
                  "tests/probes/roman-fork-agenda-trace.metta", f"tests/roman-fork-{driver}.metta")


def backward_endpoint():
    translated = Path("tests/translated/roman")
    for rules in ("syl", 100):
        fork_case(f"roman-fork_backward_10_{rules}", f"tests/kb_{rules}.metta",
                  "tests/chain_10.metta", "tests/roman-fork-endpoint.metta",
                  "tests/roman-fork-expansions.metta")
        measure(f"roman_backward_10_{rules}",
                petta("roman", translated / f"kb_{rules}.metta", translated / "chain_10.metta",
                      "tests/roman_endpoint.metta"))


def fork_backward_probe(case, rule_files, *observers):
    fork_case(case, *rule_files, "tests/chain_10.metta", *observers, "tests/roman-fork-endpoint.metta",
              "tests/roman-fork-expansions.metta", "tests/probes/roman-fork-backward-state.metta")


def fork_backward_rule_control():
    source = Path("tests/kb_100.metta").read_bytes()
    header, *statements = source.split(b"!(compileadd")
    omitted = {b"ax-mp", b"mp2", b"mp2b"}
    labels = [re.search(rb"\(no_inverse ([^ )]+)\)", stmt)[1] for stmt in statements]
    assert len(set(labels)) == len(labels) == 100 and omitted.issubset(labels)
    kept = [stmt for stmt, label in zip(statements, labels) if label not in omitted]
    with TemporaryDirectory() as temp:
        kb = Path(temp) / "kb_without_open_rules.metta"
        kb.write_bytes(b"!(compileadd".join([header, *kept]))
        fork_backward_probe("roman-fork_backward_10_without_ax-mp_mp2_mp2b", [kb])


def fork_backward_diagnostics():
    trace = "tests/probes/roman-fork-backward-trace.metta"
    choices = "tests/probes/roman-fork-backward-choices.metta"
    open_premises = "tests/probes/roman-fork-open-premises.metta"
    first100 = ["tests/kb_100.metta"]
    for rules in (100, "syl"):
        fork_backward_probe(f"roman-fork_backward_trace_10_{rules}", [f"tests/kb_{rules}.metta"], trace)
    fork_backward_probe("roman-fork_backward_choices_10_100", first100, trace, choices)
    fork_backward_probe("roman-fork_backward_open_10_100", first100, trace, open_premises)
    fork_backward_probe("roman-fork_backward_open_10_ax-mp_syl", ["tests/kb_ax-mp.metta", "tests/kb_syl.metta"],
                        trace, open_premises)
    fork_backward_rule_control()


def inference():
    for engine in ("patrick", "roman"):
        translated = Path("tests/translated") / engine
        query = "tests/patrick_derive.metta" if engine == "patrick" else "tests/roman_ax_mp.metta"
        measure(f"{engine}_ax-mp", petta(engine, translated / "kb_ax-mp.metta",
                                        translated / "ax_mp_facts.metta", query))
    for size in (5, 10, 20):
        measure(f"ben_{size}", [sys.executable, "tests/ben_chain.py", f"tests/translated/ben/chain_{size}.json"])
    for engine in ("patrick", "roman"):
        translated = Path("tests/translated") / engine
        query = "tests/patrick_derive.metta" if engine == "patrick" else "tests/roman_forward.metta"
        for rules in ("syl", 100, 500):
            if isinstance(rules, int) and not load_succeeded(engine, rules):
                print(f"{engine} {rules} blocked during the rule load; see {RUNS}/translated_{engine}_{rules}", flush=True)
                continue
            for size in (5, 10, 20):
                measure(f"{engine}_{size}_{rules}",
                        petta(engine, translated / f"kb_{rules}.metta", translated / f"chain_{size}.metta", query))


def sensitivity():
    translated = Path("tests/translated/patrick")
    for rules in (500, 100):
        for variant in ("factsfirst", "belief600"):
            measure(f"patrick_10_{rules}_{variant}",
                    petta("patrick", translated / f"kb_{rules}.metta", translated / "chain_10.metta",
                          f"tests/patrick_{variant}.metta"))


def startup():
    for engine in ("roman", "patrick"):
        measure(f"{engine}_startup", petta(engine))
    measure("ben_startup", [sys.executable, "-c",
                            "from tests.ben_chain import Knowledge; print(Knowledge.__module__)"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["raw", "translated", "inference", "sensitivity", "startup",
                                          "fork-smoke", "fork-load", "fork-inference", "fork-seeded",
                                          "fork-agenda-error", "backward-endpoint", "fork-backward-diagnostics"])
    stage = parser.parse_args().stage
    if stage == "fork-smoke":
        os.environ["PATH"] = str(Path("tests/roman-fork-smoke").resolve()) + os.pathsep + os.environ["PATH"]
        host = subprocess.check_output(["git", "-C", "chainers/roman-fork-petta",
                                        "rev-parse", "--short=7", "HEAD"], text=True).strip()
        measure(f"roman-fork_own_tests_{host}", ["python3", "-u",
                "chainers/roman-fork/pettachainer/metta/metamath/scripts/run_tests.py"])
    elif stage == "fork-load":
        fork_load()
    elif stage == "fork-inference":
        fork_case("roman-fork_ax-mp", "tests/kb_ax-mp.metta", "tests/ax_mp_facts.metta",
                  "tests/roman-fork-ax-mp.metta", "tests/roman-fork-expansions.metta")
        fork_forward()
    elif stage == "fork-seeded":
        fork_forward(seeded=True)
    elif stage == "fork-agenda-error":
        fork_agenda_error()
    elif stage == "backward-endpoint":
        backward_endpoint()
    elif stage == "fork-backward-diagnostics":
        fork_backward_diagnostics()
    elif stage == "inference":
        inference()
    elif stage == "sensitivity":
        sensitivity()
    elif stage == "startup":
        startup()
    else:
        loads(translated=stage == "translated")
