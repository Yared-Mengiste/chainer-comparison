:- use_module(library(prolog_wrap)).
:- use_module(library(heaps)).

% Observe the native heap at entry and the goal selected for each expansion.
% Record a failed fold only when it produced no answer on any branch.
bench_trace_backward(true) :-
    wrap_predicate('search-agenda-heap'(Steps, Heap, _), bench_search, Search,
                   (bench_heap_size(Heap, Size),
                    bench_line(['BenchSearch', Steps, Size]), call(Search))),
    wrap_predicate('expand-goal-heap'(Rest, Remaining, Score, ID, Next), bench_expand, Expand,
                   (once('goal-by-id'(ID, [Depth, Goal, _, _])),
                    bench_heap_size(Rest, Before),
                    bench_line(['BenchExpand', ID, Depth, Goal, Remaining, Score, Before]),
                    bench_observe_failure(['expand-goal', ID], Expand),
                    bench_heap_size(Next, After), bench_line(['BenchExpanded', ID, After]))),
    wrap_predicate('expand-rule-goal-fold'(_, Candidate, _), bench_rule, Rule,
                   bench_observe_failure(['rule-fold', Candidate], Rule)),
    wrap_predicate('expand-direct-goal-step'(ID, _, _, Result, _), bench_direct, Direct,
                   bench_observe_failure(['direct-step', ID, Result], Direct)).

bench_heap_size(Heap, Size) :-
    (nonvar(Heap), heap_size(Heap, N) -> Size = N ; Size = invalid_heap).

bench_line(Fields) :- swrite(Fields, Text), writeln(Text).

bench_observe_failure(Label, Wrapped) :-
    Seen = seen(false),
    setup_call_catcher_cleanup(true, (call(Wrapped), nb_setarg(1, Seen, true)), Why,
        ((Why == fail, Seen == seen(false)) -> bench_line(['BenchFailed', Label]) ; true)).
