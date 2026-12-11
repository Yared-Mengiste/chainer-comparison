:- use_module(library(prolog_wrap)).

% Each forward-step-fact call spends one unit of the native forward budget.
% Count entries, preserving the answers and backtracking of the wrapped call.
bench_start_forward(true) :-
    Head = 'forward-step-fact'(_, _, _, _, _),
    predicate_property(Head, number_of_clauses(Count)),
    Count > 0,
    flag(bench_steps, _, 0),
    wrap_predicate(Head, bench_count, Wrapped,
                   (flag(bench_steps, N, N+1), call(Wrapped))),
    at_halt(bench_report_forward).

bench_report_forward :-
    flag(bench_steps, N, N),
    format('(BenchMetrics ((query-metric agenda-steps ~d)))~n', [N]).
