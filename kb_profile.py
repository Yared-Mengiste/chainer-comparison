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

path = sys.argv[1] if len(sys.argv) > 1 else "metamath_axioms.metta"
top = parse(tokenize(open(path).read()))
stmts = []
for i, x in enumerate(top):
    if x == "!" and i + 1 < len(top) and isinstance(top[i + 1], list) and top[i + 1][0] == "compileadd":
        _, _kb, (_colon, (_tag, label), formula, tv) = top[i + 1]
        stmts.append((label, formula, tv))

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
