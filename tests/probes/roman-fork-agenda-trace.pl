:- use_module(library(prolog_wrap)).

% Log only the failing operation, then propagate its original exception.
bench_trace_pending_key(true) :-
    wrap_predicate('forward-pending-state-key'(Fact, _), bench_trace_key, Wrapped,
                   catch(call(Wrapped), Error,
                         (bench_report_pending_key(Fact), throw(Error)))).

bench_report_pending_key(Fact) :-
    'forward-fact-kb'(Fact, KB),
    'forward-current-agenda-scope'(KB, Scope),
    'forward-fact-key'(Fact, Key),
    term_hash([Scope, Key], Hash),
    (var(Hash) -> HashState = unbound ; HashState = Hash),
    swrite(['BenchPendingKeyError', Fact, Scope, Key, HashState], Text),
    writeln(Text).
