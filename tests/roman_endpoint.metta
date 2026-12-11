!(set-backward-query-metrics true)
!(BenchAnswers (collapse (query 100 kb
    (: $proof (Implication (Prop alpha) (Prop kilo)) $tv))))
!(BenchMetrics (backward-query-metrics))
