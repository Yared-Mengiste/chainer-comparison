:- use_module(library(prolog_wrap)).

% Used after roman-fork-backward-trace.pl. Log the native candidates and the
% queue entries that survive backtracking, including their current goal flags.
bench_trace_choices(true) :-
    wrap_predicate('expand-rule-goal-fold'(_, Candidate, _), bench_candidate, Rule,
                   (bench_line(['BenchRuleCandidate', Candidate]), call(Rule))),
    wrap_predicate('search-agenda-step'(Steps, Rest, Item, _), bench_visit, Visit,
                   (bench_queue_item(Steps, Item, Rest), call(Visit))),
    wrap_predicate('term-confidence'(Term, _), bench_confidence, Confidence,
                   bench_observe_failure(['term-confidence', Term], Confidence)),
    wrap_predicate('leaf-evidence-for-result'(Result, _), bench_evidence, Evidence,
                   bench_observe_failure(['leaf-evidence', Result], Evidence)),
    wrap_predicate('classify-goal-proof-candidate'(ID, Result, _, Score, _), bench_classify, Classify,
                   bench_observe_failure(['classify-proof', ID, Result, Score], Classify)),
    wrap_predicate('commit-proof-candidate-heap'(_, ID, Accepted, Proof, _), bench_commit, Commit,
                   bench_observe_failure(['commit-proof', ID, Accepted, Proof], Commit)).

bench_queue_item(Steps, [qgoal, Score, ID], Rest) :- !,
    findall([Expanded, Pending], 'goal-by-id'(ID, [_, _, Expanded, Pending]), States),
    heap_to_list(Rest, Pairs),
    findall(Item, member(_-Item, Pairs), Items),
    bench_line(['BenchVisit', Steps, ID, Score, States, Items]).
bench_queue_item(Steps, Other, _) :- bench_line(['BenchVisit', Steps, Other]).

% Observe whether scoring a premise with an unbound proposition binds it.
bench_trace_open_premises(true) :-
    wrap_predicate('term-confidence'(Term, Score), bench_open_confidence, Confidence,
                   (bench_open_premise(Term)
                    -> copy_term(Term, Before), call(Confidence),
                       bench_line(['BenchOpenConfidence', Before, Term, Score])
                    ; call(Confidence))),
    wrap_predicate('spawn-frontier-goal-heap'(_, _, ID, Waiter, _), bench_waiter, Spawn,
                   (bench_cpu_waiter(ID, Waiter), call(Spawn))).

bench_open_premise(Term) :-
    is_list(Term), Term = [Type, Context, _, _], var(Type), Context == [kb, 'MAIN', 'Nil'].

bench_cpu_waiter(ID, Waiter) :-
    (once('goal-by-id'(ID, [_, Stored, _, _])), is_list(Stored),
     Stored = [Tag, _, _, _], Tag == 'CPU'
     -> bench_line(['BenchCPUWaiter', ID, Stored, Waiter]) ; true).
