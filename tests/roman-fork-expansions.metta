; expand-goal-heap marks each expanded goal once. The query leaves these rows in &goal.
!(BenchMetrics ((query-metric expansions
    (length (collapse (match &goal ($id $depth $goal true $pending) $id))))))
