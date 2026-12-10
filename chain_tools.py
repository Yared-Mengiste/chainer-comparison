"""Chain test helper for the Metamath-KB inference tests.

  python chain_tools.py gen 10 > tests/chain_10.metta     # facts alpha -> bravo -> ... (10 links)
  python chain_tools.py truth 10                          # every correct conclusion (transitive closure)
  python chain_tools.py score 10 conclusions.txt          # precision / recall of an engine's output

conclusions.txt: one derived implication per line, "head tail" (e.g. "alpha charlie"), taken from the
engine's output. Lines that merely restate an input fact are ignored, so only derivations are scored.
"""
import sys

NAMES = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel", "india", "juliett",
         "kilo", "lima", "mike", "november", "oscar", "papa", "quebec", "romeo", "sierra", "tango",
         "uniform", "victor", "whiskey", "xray", "yankee", "zulu"]


def chain(n):
    if not 1 <= n <= len(NAMES) - 1:
        sys.exit(f"chain length must be 1..{len(NAMES) - 1}")
    return NAMES[:n + 1]


def facts(n):
    c = chain(n)
    return {(c[i], c[i + 1]) for i in range(n)}


def truth(n):
    """All derivable implications of length >= 2 hops."""
    c = chain(n)
    return {(c[i], c[j]) for i in range(n + 1) for j in range(i + 2, n + 1)}


def gen(n):
    # Mirrors the KB's own format; check it against what each engine accepts.
    for a, b in sorted(facts(n), key=lambda p: NAMES.index(p[0])):
        print(f"!(compileadd kb (: (no_inverse f_{a}_{b})\n"
              f"   (Implication (Premises ({a})) (Conclusions ({b}))) (STV 1.0 1.0)))")


def score(n, path):
    given, want = facts(n), truth(n)
    got = set()
    for line in open(path):
        p = line.split()
        if len(p) == 2 and tuple(p) not in given:
            got.add(tuple(p))
    correct = got & want
    precision = len(correct) / len(got) if got else 0.0
    recall = len(correct) / len(want) if want else 0.0
    print(f"chain length      {n}")
    print(f"expected          {len(want)}")
    print(f"emitted           {len(got)}")
    print(f"correct           {len(correct)}")
    print(f"wrong             {len(got - want)}")
    print(f"missed            {len(want - got)}")
    print(f"precision         {precision:.3f}")
    print(f"recall            {recall:.3f}")
    print(f"longest found     {max((NAMES.index(b) - NAMES.index(a) for a, b in correct), default=0)} hops")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd, n = sys.argv[1], int(sys.argv[2])
    if cmd == "gen":
        gen(n)
    elif cmd == "truth":
        for a, b in sorted(truth(n), key=lambda p: (NAMES.index(p[0]), NAMES.index(p[1]))):
            print(a, b)
    elif cmd == "score":
        score(n, sys.argv[3])
    else:
        sys.exit(__doc__)
