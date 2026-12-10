; The public all_facts() selector supplies the initial agenda.
!(set-backward-query-metrics true)
!(begin-backward-query-metrics!)
!(let $seeds (collapse (match &kb ($type (kb MAIN Nil) $proof $tv)
                                    ($type (kb MAIN Nil) $proof $tv)))
   (BenchForward (forward-chain 100 kb $seeds)))
!(BenchMetrics (backward-query-metrics))
