"""Ben's reasoner (Run 30-NESS), extracted from pct_sleep_colab30ness.ipynb.

Only the CPU reasoning stage: relation tables, PLN truth-value formulas (conf, revise, deduce, invert),
and the Knowledge class with its staged derive(). Code is copied unchanged from ness30.py / ness25.py
except where noted with "# EXTRACTED:". Not included: text parsing, entity canonicalization,
alias mining, the LLM judge, premise audit, and all GPT-2 training (Part B).

Input:  a list of typed triples, dict(h=head, r=relation, t=tail), relation from TYPED.
Output: derive() -> (derived, refused). Each derived item records the last stage it passed:
        closure -> pln -> type -> sanity  (the notebook's "audit" stage needs the LLM judge).
"""
import re, math, time, collections
try:                              # EXTRACTED: torch is used only by Knowledge._types (k-means over relation
    import torch                  # slots). Without it a numpy version runs instead; its random start differs
    import torch.nn.functional as F   # from torch's, so type clusters can differ slightly between the two.
except ImportError:
    torch = None
import numpy as np


def now():                        # EXTRACTED: was imported from gpt2cap23
    return time.time()


def K3(e):                        # EXTRACTED: was RD._key from reader23av2.py
    return re.sub(r"\s+", " ", e.strip()).lower()


# ---- relation inventory, from ness25.py (EXTRACTED: was NS.TYPED / NS.INVERSE / NS.COMPOSE)
TYPED = {
    "is_a": "X is a kind of Y", "part_of": "X is part of Y", "subtype_of": "X is a subtype of the disease Y",
    "treats": "X is used to treat Y", "prevents": "X prevents Y", "causes": "X causes Y",
    "increases_risk_of": "X increases the risk of Y", "decreases_risk_of": "X lowers the risk of Y",
    "has_symptom": "the condition X presents with Y", "side_effect_of": "X is an adverse effect of Y",
    "binds": "X physically binds Y", "inhibits": "X inhibits Y", "activates": "X activates or upregulates Y",
    "expressed_in": "X is expressed or found in Y", "measured_by": "X is measured or detected by Y",
    "predicts": "X predicts or is prognostic for Y", "associated_with": "X is statistically associated with Y",
    "occurs_in": "X occurs in the population or setting Y", "interacts_with": "the drug X interacts with the drug Y",
    "more_effective_than": "X is more effective than Y", "administered_with": "X is given together with Y",
    "targets": "the intervention X targets Y", "produced_by": "X is produced or secreted by Y",
    "transmitted_by": "X is transmitted by Y", "diagnoses": "X is used to diagnose Y",
    "contraindicated_in": "X must not be used in Y", "improves": "X improves Y", "worsens": "X worsens Y",
    "correlates_with": "X correlates with Y", "reduces": "X reduces the level or rate of Y",
}
INVERSE = {"treats": "treated_by", "causes": "caused_by", "binds": "binds", "inhibits": "inhibited_by",
           "activates": "activated_by", "produced_by": "produces", "measured_by": "measures",
           "associated_with": "associated_with", "correlates_with": "correlates_with",
           "side_effect_of": "has_side_effect", "targets": "targeted_by", "diagnoses": "diagnosed_by",
           "interacts_with": "interacts_with", "administered_with": "administered_with"}
# (first, second) -> derived, read as: a R1 b and b R2 c therefore a R3 c
COMPOSE = {("is_a", "treats"): "treats", ("is_a", "causes"): "causes", ("is_a", "has_symptom"): "has_symptom",
           ("is_a", "associated_with"): "associated_with", ("is_a", "increases_risk_of"): "increases_risk_of",
           ("subtype_of", "has_symptom"): "has_symptom", ("subtype_of", "treated_by"): "treated_by",
           ("part_of", "part_of"): "part_of", ("is_a", "is_a"): "is_a", ("subtype_of", "subtype_of"): "subtype_of",
           ("inhibits", "causes"): "decreases_risk_of", ("activates", "causes"): "increases_risk_of",
           ("inhibits", "increases_risk_of"): "decreases_risk_of",
           ("treats", "has_symptom"): "improves", ("prevents", "causes"): "decreases_risk_of",
           ("more_effective_than", "more_effective_than"): "more_effective_than",
           ("binds", "part_of"): "binds", ("expressed_in", "part_of"): "expressed_in",
           ("causes", "causes"): "increases_risk_of", ("predicts", "causes"): "predicts"}


# Reliability of each composition, as a multiplier on the evidence that reaches the conclusion. Transitivity of
# class membership is nearly sound; inheriting a treatment down a class is defeasible; "X treats a disease that has
# symptom S, therefore X improves S" is the rule that fired six hundred times in run 25-NESS and was usually wrong,
# so it keeps very little of its evidence and has to earn the rest from the strengths.
# Run 26-NESS's rule table inherited `treats` down a class but had no rule for `prevents`, which went unnoticed
# while the writer was using `treats` for both. Repairing that relation without adding the matching rules would
# have removed the route that derived "Pfizer treats COVID-19" and put nothing in its place, losing a true fact
# along with a mislabelled one. So prophylaxis now inherits exactly as treatment does, and gets the inverse the
# other directed relations already have.
COMPOSE = dict(COMPOSE)
COMPOSE[("is_a", "prevents")] = "prevents"
COMPOSE[("subtype_of", "prevents")] = "prevents"
COMPOSE[("is_a", "prevented_by")] = "prevented_by"
INVERSE = dict(INVERSE)
INVERSE["prevents"] = "prevented_by"
_INV_BACK = {v: k for k, v in INVERSE.items()}

RULE_N = {("is_a", "prevents"): 0.55, ("subtype_of", "prevents"): 0.55,
          ("is_a", "prevented_by"): 0.50,
          ("is_a", "is_a"): 0.90, ("subtype_of", "subtype_of"): 0.90, ("part_of", "part_of"): 0.85,
          ("is_a", "treats"): 0.55, ("is_a", "causes"): 0.60, ("is_a", "has_symptom"): 0.60,
          ("is_a", "associated_with"): 0.55, ("is_a", "increases_risk_of"): 0.55,
          ("subtype_of", "has_symptom"): 0.65, ("subtype_of", "treated_by"): 0.60,
          ("inhibits", "causes"): 0.45, ("activates", "causes"): 0.45,
          ("inhibits", "increases_risk_of"): 0.40, ("prevents", "causes"): 0.40,
          ("treats", "has_symptom"): 0.25, ("causes", "causes"): 0.35,
          ("more_effective_than", "more_effective_than"): 0.70, ("binds", "part_of"): 0.55,
          ("expressed_in", "part_of"): 0.60, ("predicts", "causes"): 0.35}
INVERSE_N = 0.85            # reading a fact backwards keeps most of its evidence, but not all
STATED_S = 0.85             # how far an extracted record is believed before anything else is known
OPPOSITES = [("improves", "worsens"), ("increases_risk_of", "decreases_risk_of"), ("treats", "causes"),
             ("activates", "inhibits"), ("prevents", "causes"), ("treats", "worsens"),
             ("decreases_risk_of", "causes"), ("reduces", "increases_risk_of"), ("improves", "causes")]
OPP = set()
for a, b in OPPOSITES:
    OPP.add((a, b))
    OPP.add((b, a))
ISA = ("is_a", "subtype_of", "part_of")
# Relations that hold in both directions. Inverting one produces the same fact with its ends swapped, which is
# true by construction and carries nothing. Run 27-NESS derived 350 of these and the judge scored them highest
# of any inverse, at 48% for associated_with against 21% for inverses overall -- a tautology is easy to call
# true, and counting them as derivations flattered the whole inverse path.
SYMMETRIC = ("associated_with", "correlates_with", "administered_with", "interacts_with")
# Relations that hold between things of different kinds. A virus causes a disease, a drug treats a disease: in each
# the two ends belong to different categories, so if the store also files one under the other taxonomically, one of
# the two claims is a parse error. Which one is settled by how often each was stated.
ASYM_KIND = ("causes", "treats", "increases_risk_of", "decreases_risk_of", "has_symptom", "improves", "worsens",
             "prevents", "diagnoses", "transmitted_by")

# Relation families, used to pool the judge's calibration when one relation has too few records of its own to
# measure against. Run 28-NESS calibrated once, on multiply-attested records in their stated form, and applied
# the one pair of rates to everything. The hand-scored sixty showed what that costs: solving the judge's rates
# separately for each kind against those verdicts gives roughly tpr 0.88 / fpr 0.20 on compositions and tpr 0.32
# / fpr 0.10 on facts read backwards, so one division by a separation of 0.534 reported the inverse path at 30%
# when a person reading the same statements put it near 87%. The judge is not uniformly good or uniformly bad;
# it is confident about what things ARE and reluctant about what causes or treats what, and the correction has
# to be measured where it will be used.
FAMILY = {}
for _f, _rels in (
        ("taxonomic", ("is_a", "subtype_of", "part_of", "has_part", "expressed_in", "expresses")),
        ("causal", ("causes", "caused_by", "increases_risk_of", "decreases_risk_of", "risk_increased_by",
                    "risk_decreased_by", "has_symptom", "symptom_of", "has_side_effect", "side_effect_of",
                    "predicts", "predicted_by", "transmitted_by", "transmits")),
        ("therapeutic", ("treats", "treated_by", "prevents", "prevented_by", "improves", "improved_by",
                         "worsens", "worsened_by", "reduces", "more_effective_than")),
        ("molecular", ("binds", "bound_by", "inhibits", "inhibited_by", "activates", "activated_by", "targets",
                       "targeted_by", "produces", "produced_by")),
        ("measurement", ("measures", "measured_by", "diagnoses", "diagnosed_by", "assesses", "assessed_by")),
        ("associative", SYMMETRIC)):
    # not `_r`: that is the rounding helper imported at the top of this module, and binding it here leaves it a
    # string for everything defined below. Run 29-NESS carried this and never noticed, because the night it ran
    # lives in ness24 and uses ness24's `_r`; only code written in this module ever sees the clobbered one.
    for _rel in _rels:
        FAMILY[_rel] = _f


def family(rel):
    return FAMILY.get(rel, "other")


# Classes that say how a thing is regarded rather than what it is. "COVID-19 is a health threat" is the kind of
# sentence an abstract opens with, and the parse files it as taxonomy; composing through it turns every disease
# in the store into a health threat. These conclusions are not mostly false -- the judge calls 64% of them true
# and so would a person, since tuberculosis IS a health threat -- they are empty, and a night that rehearses
# eighty of them spends its pool teaching the network a word it already has. They are refused for that reason
# and counted on their own line, not folded into a precision figure they would flatter.
STANCE = frozenset((
    "health threat", "threat", "severe threat", "serious threat", "serious threat to global health", "danger",
    "epidemic", "crisis", "emergency", "public health event", "public health stressor", "public health issue",
    "factor", "risk factor", "contributing factor", "determinant", "topic", "subject", "event", "issue",
    "problem", "concern", "challenge", "phenomenon", "burden", "priority", "consideration", "aspect",
    "characteristic", "feature", "measure", "indicator", "resource", "strategy", "care strategy", "approach",
    "technology", "intervention", "information intervention", "tool", "method", "option", "area", "field"))


# Run 29-NESS matched these exactly, so `public health event` and `concern` were both on the list and `public
# health concern` went through it untouched, taking three survivors with it. A stance word is a stance word
# whatever is bolted to the front of it, so the head noun is what decides.
STANCE_HEAD = frozenset((
    "threat", "epidemic", "crisis", "emergency", "danger", "factor", "determinant", "topic", "subject", "event",
    "issue", "problem", "concern", "challenge", "phenomenon", "burden", "priority", "consideration", "aspect",
    "characteristic", "feature", "measure", "indicator", "resource", "strategy", "approach", "technology",
    "intervention", "tool", "method", "option", "area", "field", "stressor"))


def stance_class(e):
    """A class that says how a thing is regarded rather than what it is: the exact phrase, or any phrase whose
    head noun is one, so that `public health concern` falls with `concern`."""
    s = str(e).strip().lower()
    if s in STANCE:
        return True
    w = re.sub(r"[^a-z ]+", " ", s).split()
    return bool(w) and w[-1] in STANCE_HEAD and len(w) <= 4


def conf(n, k=1.0):
    """PLN's confidence from an evidence count: nothing at zero, half at one abstract, approaching one slowly."""
    return n / (n + k)


def revise(s1, n1, s2, n2):
    """Two estimates of the same link merged by their evidence."""
    n = n1 + n2
    return ((s1 * n1 + s2 * n2) / n if n > 0 else 0.0), n


def deduce(sAB, sBC, sB, sC):
    """PLN deduction: the strength of A->C given A->B and B->C, and the marginal strengths of B and C.

    The formula carries a consistency condition, and that condition is the whole reason this module exists. P(C|B)
    cannot exceed P(C)/P(B): if the middle term B is much broader than the conclusion C, a premise claiming that B
    almost always implies C is impossible, and the deduction is refused rather than computed. That is exactly the
    generic-middle failure of naive transitive closure, caught by arithmetic instead of by a rule of thumb.
    Returns None when the premises are inconsistent."""
    if not (1e-6 < sB < 1 - 1e-6) or sC <= 0:
        return None
    lo = max(0.0, (sAB + sB - 1.0) / max(sAB, 1e-9))
    hi = min(1.0, sC / sB)
    if sBC < lo - 1e-9 or sBC > hi + 1e-9:
        return None
    s = sAB * sBC + (1.0 - sAB) * (sC - sB * sBC) / (1.0 - sB)
    return min(1.0, max(0.0, s))


def invert(sAB, sA, sB):
    """Bayes: P(A|B) from P(B|A) and the two marginals."""
    if sB <= 0:
        return None
    return min(1.0, max(0.0, sAB * sA / sB))


# ------------------------------------------------------------------ the store as something with strengths

class Knowledge:
    """A typed record set with node strengths, learned selectional preferences and a staged derivation.

    Node strength is the share of the store an entity covers: its own mentions plus the mentions of everything
    stated to be a kind of it. A leaf term like molnupiravir covers almost nothing; a category like 'comorbid
    disease' covers whatever has been filed under it. That number is what makes deduction through a broad middle
    term fail its consistency check."""

    def __init__(self, records, max_depth=3, type_count=24, min_type_count=3, seed=0):
        self.records = [dict(r) for r in records]
        self.max_depth = max_depth
        self.stated = {}
        for r in self.records:
            k = (K3(r["h"]), r["r"], K3(r["t"]))
            s, n = self.stated.get(k, (STATED_S, 0.0))
            self.stated[k] = (s, n + 1.0)
        self.by_h = collections.defaultdict(list)
        self.by_hr = collections.defaultdict(list)
        for r in self.records:
            self.by_h[K3(r["h"])].append(r)
            self.by_hr[(K3(r["h"]), r["r"])].append(r)
        self.label = {}
        for r in self.records:
            self.label.setdefault(K3(r["h"]), r["h"])
            self.label.setdefault(K3(r["t"]), r["t"])
        self._audit()
        self._strengths()
        self._types(type_count, min_type_count, seed)

    # -------------------------------------------------- the store against itself
    def _audit(self):
        """Revision applied to what the store already holds, before deriving anything from it.

        A parse of thousands of abstracts contradicts itself. This slice states "SARS-CoV-2 causes COVID-19" five
        times and "SARS-CoV-2 is_a COVID-19" once, which is the virus confused with the disease it causes; it also
        states an is-a in both directions between the same two entities. Composing through the loser of either
        disagreement is where most of run 25-NESS's wrong derivations came from: one bad premise, used over and
        over, produced eleven bad conclusions about which variants are subtypes of a disease.

        So each disagreeing pair is settled the way PLN settles one, by weight of evidence rather than by a rule
        written here: whichever claim the abstracts made more often stands, and the records on the losing side are
        marked and never used as a premise. Two things can disagree:

          direction   A is_a B and B is_a A are both stated
          kind        a taxonomic and a causal relation are both stated between A and B, and a causal relation
                      holds between things of different kinds, so they cannot also be parent and child

        A tie leaves both in place; this removes a premise only when the evidence points one way."""
        self.suspect, self.audit_log = set(), []
        iso = collections.defaultdict(float)       # taxonomic evidence, by ordered pair
        other = collections.defaultdict(float)     # asymmetric non-taxonomic evidence, by unordered pair
        for (h, rel, t), (_s, n) in self.stated.items():
            if rel in ISA:
                iso[(h, t)] += n
            elif rel in ASYM_KIND:
                other[frozenset((h, t))] += n
        for (h, t), n in sorted(iso.items()):
            back = iso.get((t, h), 0.0)
            if back > n:
                self.suspect.add((h, t))
                self.audit_log.append((self.label.get(h, h), self.label.get(t, t), "direction", n, back))
                continue
            cross = other.get(frozenset((h, t)), 0.0)
            if cross > n:
                self.suspect.add((h, t))
                self.audit_log.append((self.label.get(h, h), self.label.get(t, t), "kind", n, cross))

    def trusted(self, r):
        """Whether a stated record may be used as a premise. A record the audit marked is still in the store and
        still trains the model; it is only refused the right to carry a derivation."""
        return r["r"] not in ISA or (K3(r["h"]), K3(r["t"])) not in self.suspect

    # -------------------------------------------------- node strengths
    def _strengths(self):
        cnt = collections.Counter()
        for r in self.records:
            cnt[K3(r["h"])] += 1
            cnt[K3(r["t"])] += 1
        kids = collections.defaultdict(set)
        for r in self.records:
            if r["r"] in ISA:
                kids[K3(r["t"])].add(K3(r["h"]))
        mass = {}
        for e in cnt:
            seen, frontier = {e}, [e]
            for _ in range(self.max_depth):
                nxt = [c for p in frontier for c in kids.get(p, ()) if c not in seen]
                seen.update(nxt)
                frontier = nxt
                if not frontier:
                    break
            mass[e] = sum(cnt[x] for x in seen)
        tot = float(sum(cnt.values())) or 1.0
        self.s_node = {e: min(0.90, max(1.0 / tot, m / tot)) for e, m in mass.items()}
        self.count = cnt
        self.kids = kids

    def node(self, e):
        return self.s_node.get(K3(e), 1.0 / max(1.0, float(sum(self.count.values()))))

    # -------------------------------------------------- what kind of thing fills a slot
    def _types(self, n_types, min_count, seed):
        """Entities clustered by the relation slots they fill, then, for each relation, the distribution over the
        types its tails have had before. A derivation whose tail is of a type the relation has never taken is
        asserting something of the wrong kind of thing."""
        rel_id, prof = {}, collections.defaultdict(collections.Counter)
        for r in self.records:
            for role, e in (("h", r["h"]), ("t", r["t"])):
                k_ = (role, r["r"])
                rel_id.setdefault(k_, len(rel_id))
                prof[K3(e)][rel_id[k_]] += 1
        ents = [e for e, p in prof.items() if sum(p.values()) >= min_count]
        # every attribute this sets has to exist before the early return below, or a store too small to cluster
        # leaves `type_fit` reaching for one that was never created. Run 26-NESS carried this and it never fired
        # because its corpus was always large enough; a smaller one found it immediately.
        self.type_of = {}
        self.tail_types = collections.defaultdict(collections.Counter)
        self.head_types = collections.defaultdict(collections.Counter)
        if len(ents) < n_types * 2:
            return
        if torch is not None:
            X = torch.zeros(len(ents), len(rel_id))
            for i, e in enumerate(ents):
                for j, v in prof[e].items():
                    X[i, j] = math.log1p(v)
            X = F.normalize(X, dim=1)
            g = torch.Generator().manual_seed(seed)
            C = X[torch.randperm(X.size(0), generator=g)[:n_types]].clone()
            for _ in range(25):
                a = (X @ C.t()).argmax(1)
                for k_ in range(n_types):
                    m = a == k_
                    if m.any():
                        C[k_] = F.normalize(X[m].mean(0), dim=0)
            a = (X @ C.t()).argmax(1)
        else:                                    # EXTRACTED: numpy fallback, same algorithm
            X = np.zeros((len(ents), len(rel_id)))
            for i, e in enumerate(ents):
                for j, v in prof[e].items():
                    X[i, j] = math.log1p(v)
            X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
            C = X[np.random.default_rng(seed).permutation(X.shape[0])[:n_types]].copy()
            for _ in range(25):
                a = (X @ C.T).argmax(1)
                for k_ in range(n_types):
                    m = a == k_
                    if m.any():
                        c = X[m].mean(0)
                        C[k_] = c / max(np.linalg.norm(c), 1e-12)
            a = (X @ C.T).argmax(1)
        self.type_of = {e: int(a[i]) for i, e in enumerate(ents)}
        for r in self.records:
            t = self.type_of.get(K3(r["t"]))
            if t is not None:
                self.tail_types[r["r"]][t] += 1
            h = self.type_of.get(K3(r["h"]))
            if h is not None:
                self.head_types[r["r"]][h] += 1

    def _slot_fit(self, table, rel, e):
        t = self.type_of.get(K3(e))
        d = table.get(rel)
        if t is None or not d or sum(d.values()) < 8:
            return None
        return d[t] / sum(d.values())

    def type_fit(self, rel, head, tail):
        """The share of this relation's heads and tails that have been of the same kind as these. A slot the
        relation has never filled with this kind of thing is the signature of "Delta variant has_symptom
        socioeconomic crisis": the relation is being asserted of the wrong sort of entity. An untyped entity, or a
        relation with too few examples to judge, is given the benefit of the doubt.

        A relation nobody writes has no profile at all, and that is not a rare corner: of the fifteen inverse
        names, ten are never stated, because a parse writes "X causes Y" and never "Y is caused by X". Run
        27-NESS therefore ran this check against an empty distribution for every `caused_by`, `prevented_by`,
        `treated_by` and `measures` conclusion it drew, which is why the filter removed a third of the inverses
        and improved their precision by nothing. So a relation with no profile of its own borrows its declared
        partner's, with the slots swapped: a conclusion "Y is caused by X" is tested as the record "X causes Y"
        would be."""
        ft = self._slot_fit(self.tail_types, rel, tail)
        fh = self._slot_fit(self.head_types, rel, head)
        if ft is None and fh is None:
            partner = INVERSE.get(rel) or _INV_BACK.get(rel)
            if partner and partner != rel:
                ft = self._slot_fit(self.tail_types, partner, head)
                fh = self._slot_fit(self.head_types, partner, tail)
        vals = [v for v in (ft, fh) if v is not None]
        return min(vals) if vals else None

    def siblings(self, h, t):
        """Both ends filed under the same parent. Delta and Omicron are both subtypes of SARS-CoV-2, so no chain
        through SARS-CoV-2 makes one a subtype of the other; this is what remains of the generic-middle failure
        once the arithmetic has removed the rest."""
        pa = {K3(r["t"]) for r in self.by_h.get(K3(h), ()) if r["r"] in ISA}
        pb = {K3(r["t"]) for r in self.by_h.get(K3(t), ()) if r["r"] in ISA}
        return bool(pa & pb)

    def same_kind(self, h, t):
        """For a taxonomic link, whether both ends are the same sort of thing. A variant is a kind of variant and a
        drug a kind of drug; "Beta subtype_of covid-19" puts a virus lineage under a disease and is the commonest
        surviving error once the arithmetic has done its work."""
        a, b = self.type_of.get(K3(h)), self.type_of.get(K3(t))
        if a is None or b is None:
            return None
        return a == b

    # -------------------------------------------------- what the store already says
    def contradicts(self, h, rel, t):
        """The reasons to refuse a conclusion that have nothing to do with its strength: the store states the
        opposite, accepting it would close an is-a cycle, it puts a broad class inside a narrow one, or its two
        ends are the same thing under different names."""
        for r in self.by_h.get(K3(h), ()):
            if K3(r["t"]) == K3(t) and (rel, r["r"]) in OPP:
                return "the store says the opposite"
        if rel in ISA:
            for r in self.by_h.get(K3(t), ()):
                if r["r"] in ISA and K3(r["t"]) == K3(h):
                    return "is-a cycle"
            # a class has to be at least as broad as what is filed under it; the reverse is a parse read backwards
            if self.node(t) < 0.6 * self.node(h):
                return "is-a runs the wrong way"
            if self.same_kind(h, t) is False:
                return "a taxonomic link between two different kinds of thing"
            if self.siblings(h, t):
                return "the two ends are siblings, so neither is a parent of the other"
        if naming_variant(h, t):
            return "the two ends are one thing under two names"
        return None

    # -------------------------------------------------- the derivation, in stages
    def derive(self, s_min=0.5, c_min=0.25, fit_min=0.02, cap=400000, log=None):
        """Every composition and inverse the typed inventory allows, each carried as far through the stages as it
        can go and recorded with the last one it passed, so a single pass gives the whole ablation.

          closure   what naive transitive closure produces, which is where run 25-NESS stopped
          pln       the deduction formula's consistency condition, then a floor on strength and confidence
          type      the tail must be of a kind this relation has taken before
          sanity    no contradiction with what is stated, no is-a cycle, no class inside its own member, no
                    restatement of one thing under two names
        """
        out, best, drop = [], {}, collections.Counter()
        t0 = now()

        def admit(h, rel, t, s, n, rule, via=None, via_r=None):
            k = (K3(h), rel, K3(t))
            if k in self.stated or K3(h) == K3(t):
                drop["already known"] += 1
                return
            stage = "closure"
            if s is not None and s >= s_min and conf(n) >= c_min:
                stage = "pln"
                f = self.type_fit(rel, h, t)
                if f is None or f >= fit_min:
                    stage = "type"
                    why = self.contradicts(h, rel, t)
                    if why is None:
                        stage = "sanity"
                    else:
                        drop[why] += 1
                else:
                    drop["wrong kind of tail"] += 1
            elif s is None:
                drop["inconsistent premises"] += 1
            else:
                drop["too weak"] += 1
            d = dict(h=self.label.get(K3(h), h), r=rel, t=self.label.get(K3(t), t),
                     s=round(float(s if s is not None else 0.0), 4), n=round(float(n), 3),
                     c=round(conf(n), 4), rule=rule, via=via, via_r=via_r, stage=stage)
            if k not in best or STAGE_I[stage] > STAGE_I[best[k]["stage"]]:
                best[k] = d

        for r in self.records:
            inv = INVERSE.get(r["r"])
            if not inv:
                continue
            if r["r"] in SYMMETRIC:
                # the ends swap and the fact does not change, so this is the record again, not a derivation
                drop["the inverse of a symmetric relation restates it"] += 1
                continue
            if not self.trusted(r):
                drop["premise the store contradicts"] += 1
                continue
            # the record being inverted has to be a plausible instance of its own relation. Checking only the
            # conclusion let every badly-typed record through, because the conclusion's relation is one the parse
            # never writes and so has nothing to check against.
            pf = self.type_fit(r["r"], r["h"], r["t"])
            if pf is not None and pf < fit_min:
                drop["the record it inverts does not fit its own relation"] += 1
                continue
            s = invert(STATED_S, self.node(r["h"]), self.node(r["t"]))
            admit(r["t"], inv, r["h"], s, INVERSE_N * self.stated[(K3(r["h"]), r["r"], K3(r["t"]))][1], "inverse")
        n_pairs = 0
        for r1 in self.records:
            mid = K3(r1["t"])
            if r1["r"] in ISA and self.node(r1["t"]) < 0.6 * self.node(r1["h"]):
                continue                     # a premise whose is-a runs the wrong way poisons everything after it
            if not self.trusted(r1):
                drop["premise the store contradicts"] += 1
                continue
            for r2 in self.by_h.get(mid, ()):
                if not self.trusted(r2):
                    drop["premise the store contradicts"] += 1
                    continue
                n_pairs += 1
                if n_pairs > cap:
                    break
                rel = COMPOSE.get((r1["r"], r2["r"]))
                if not rel:
                    continue
                if r2["r"] in ISA and self.node(r2["t"]) < 0.6 * self.node(mid):
                    continue
                if rel in ISA and (stance_class(r2["t"]) or stance_class(mid)):
                    # true of almost anything and so worth saying about nothing
                    drop["a class that says how a thing is regarded, not what it is"] += 1
                    continue
                s = deduce(STATED_S, STATED_S, self.node(mid), self.node(r2["t"]))
                nn = RULE_N.get((r1["r"], r2["r"]), 0.4) * min(
                    self.stated[(K3(r1["h"]), r1["r"], mid)][1], self.stated[(mid, r2["r"], K3(r2["t"]))][1])
                admit(r1["h"], rel, r2["t"], s, nn, "compose", via=self.label.get(mid, mid), via_r=r2["r"])
        out = list(best.values())
        if log:
            log(f"    {len(out)} candidates from {len(self.records)} records in {now() - t0:.0f}s; "
                f"{sum(1 for d in out if d['stage'] == 'sanity')} survive every stage. "
                f"Reasons for refusal: {dict(drop.most_common())}")
        return out, dict(drop)


STAGES = ("closure", "pln", "type", "sanity", "audit")
STAGE_I = {s: i for i, s in enumerate(STAGES)}
_WORD = re.compile(r"[a-z0-9]+")
_GENERIC = {"variant", "virus", "disease", "syndrome", "coronavirus", "infection", "vaccine", "patients", "type",
            "severe", "acute", "respiratory", "novel", "new", "2", "19", "sars", "cov", "covid"}
# words an abbreviation normally skips over, so "disease of the lung" abbreviates as "dl" rather than "dotl"
_GENERIC_ACR = {"of", "the", "a", "an", "and", "in", "for", "to", "with", "on", "by"}


def _initials(words):
    """The letters an abbreviation of these words would be built from, digits kept: ["coronavirus", "disease",
    "2019"] gives "cd2019"."""
    out = []
    for w in words:
        if w.isdigit():
            out.append(w)
        elif w not in _GENERIC_ACR and w:
            out.append(w[0])
    return "".join(out)



def abbreviation_of(a, b, loose=False):
    """Whether one of these strings is an abbreviation of the other: COVID-19 of "coronavirus disease 2019",
    SARS-CoV-2 of "severe acute respiratory syndrome coronavirus 2". Entity resolution by match key cannot see
    these, because an abbreviation shares no words with its expansion.

    `loose` adds the subsequence rule, which catches a syllabic contraction like COVID out of "COrona VIrus
    Disease" but is far too permissive to use as a search. Pass it only to check a pair that a gloss in the text
    has already proposed."""
    wa = [w for w in _WORD.findall(str(a).lower())]
    wb = [w for w in _WORD.findall(str(b).lower())]
    for short, long_ in ((wa, wb), (wb, wa)):
        if len(short) > len(long_) or not short or len(long_) < 2:
            continue
        s = "".join(short)
        if len(s) < 3:
            continue
        ini = _initials(long_)
        if s == ini:
            return True
        # an abbreviation that keeps a whole word: "sars-cov-2" against "... syndrome coronavirus 2"
        letters = "".join(ch for ch in s if ch.isalpha())
        head = "".join(ch for ch in ini if ch.isalpha())
        tail_a = "".join(w for w in short if w.isdigit())
        tail_b = "".join(w for w in long_ if w.isdigit())
        if len(letters) >= 3 and letters.startswith(head[:len(letters)]) and head and tail_a == tail_b:
            return True
        # a contraction rather than an initialism: COVID-19 takes syllables out of "coronavirus disease 2019", so
        # its letters are a subsequence of the expansion's rather than its word initials. Only ever used to check a
        # pair a gloss proposed, never to search, because a subsequence of a long string is nearly free.
        long_letters = "".join(ch for ch in "".join(long_) if ch.isalpha())
        if (loose and 4 <= len(letters) <= 10 and len(long_) >= 2
                and len(long_letters) >= 2 * len(letters) and letters[:1] == long_letters[:1]
                and (tail_a == tail_b or (tail_a and tail_b and tail_b.endswith(tail_a)))):
            i = 0
            for ch in long_letters:
                if i < len(letters) and ch == letters[i]:
                    i += 1
            if i == len(letters):
                return True
    return False


def naming_variant(a, b):
    """Two strings that name the same thing. A derivation between them is true and says nothing, and replaying it
    would teach the model a tautology dressed as a fact."""
    wa = {w for w in _WORD.findall(str(a).lower()) if len(w) > 1}
    wb = {w for w in _WORD.findall(str(b).lower()) if len(w) > 1}
    if not wa or not wb:
        return False
    if wa == wb:
        return True
    sa, sb = wa - _GENERIC, wb - _GENERIC
    if sa and sb and (sa <= sb or sb <= sa):
        return True
    return abbreviation_of(a, b)


def stage_counts(derived):
    return collections.Counter(d["stage"] for d in derived)


# EXTRACTED: a small demo, not part of the notebook. Run: python ben_reasoner.py
if __name__ == "__main__":
    names = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot"]
    recs = [dict(h=names[i], r="is_a", t=names[i + 1]) for i in range(len(names) - 1)]
    # the notebook's Part A settings
    K = Knowledge(recs, type_count=24, seed=0)
    derived, refused = K.derive(s_min=0.5, c_min=0.25, fit_min=0.02, log=print)
    for d in derived:
        print(f"  {d['h']} {d['r']} {d['t']}  stage={d['stage']}  s={d['s']}  c={d['c']}  via={d['via']}")
    print("stages:", dict(stage_counts(derived)), " refused:", refused)
