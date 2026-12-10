"""Profile metamath_axioms.metta: statements, premise counts, nesting depth, connectives."""
import re, sys, collections

def tokenize(s):
    s = re.sub(r";[^\n]*", "", s)
    return re.findall(r"\(|\)|[^\s()]+", s)

def parse(tokens):
    stack, cur = [], []
    for t in tokens:
        if t == "(":
            stack.append(cur); cur = []
        elif t == ")":
            done = cur; cur = stack.pop(); cur.append(done)
        else:
            cur.append(t)
    return cur

def depth(x, head="Implication"):
    if not isinstance(x, list):
        return 0
    d = max((depth(c, head) for c in x), default=0)
    return d + (1 if x and x[0] == head else 0)

def heads(x, acc):
    if isinstance(x, list):
        if x and isinstance(x[0], str) and not x[0].startswith("$"):
            acc.add(x[0])
        for c in x:
            heads(c, acc)
    return acc

def shape(x, names):
    """Formula structure with variables renamed in order of first appearance."""
    if isinstance(x, list):
        return "(" + " ".join(shape(c, names) for c in x) + ")"
    if x.startswith("$"):
        names.setdefault(x, f"$v{len(names)}")
        return names[x]
    return x

def statements(source):
    """Yield each original compileadd assertion in file order."""
    top = parse(tokenize(source))
    for i, item in enumerate(top):
        if item == "!" and i + 1 < len(top):
            command = top[i + 1]
            if isinstance(command, list) and command[0] == "compileadd":
                yield command[2]


def profile(source):
    records = list(statements(source))
    stmts = [(tag[1], formula, tv) for _, tag, formula, tv in records]
    print(f"statements: {len(stmts)}")
    outer = collections.Counter(f[0] for _, f, _ in stmts)
    print("outer connective:", dict(outer))
    prem = collections.Counter(len(f[1]) - 1 for _, f, _ in stmts if f[0] == "Implication")
    print("premises per implication:", dict(sorted(prem.items())))
    dep = collections.Counter(depth(f) for _, f, _ in stmts)
    print("Implication nesting depth:", dict(sorted(dep.items())))
    allh = collections.Counter()
    for _, f, _ in stmts:
        for h in heads(f, set()):
            allh[h] += 1
    print("symbols used (statements containing them):", dict(allh.most_common()))
    print("distinct structures (variables renamed):", len({shape(f, {}) for _, f, _ in stmts}))
    labels = [l for l, _, _ in stmts]
    for want in ("idi", "ax-mp", "ax-1", "ax-2", "ax-3", "syl", "id", "a1i", "mpd", "notnot"):
        print(f"  {want:7} {'present' if want in labels else '-'}")
    print("depth >= 2:", sum(count for d, count in dep.items() if d >= 2))
    print("no_inverse tags:", sum(tag[0] == "no_inverse" for _, tag, _, _ in records))
    print("STV 1.0 1.0:", sum(tv == ["STV", "1.0", "1.0"] for _, _, _, tv in records))
    for label, formula, _ in stmts:
        if label in ("id", "idi"):
            print(f"  {label} structure: {shape(formula, {})}")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "metamath_axioms.metta"
    with open(path, encoding="utf-8") as kb:
        profile(kb.read())
