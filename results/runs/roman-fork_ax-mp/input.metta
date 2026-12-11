!(import! &self petta_chainer)
!(compileadd kb 
   (: (no_inverse ax-mp) 
      (Implication 
         (Premises 
            ($phi)
            (Implication 
               (Premises ($phi)) 
               (Conclusions ($psi))
            )
         ) 
         (Conclusions 
            ($psi)
         )
      ) 
      (STV 1.0 1.0)
   )
)
!(compileadd kb (: (no_inverse f_alpha) (alpha) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_alpha_bravo)
   (Implication (Premises (alpha)) (Conclusions (bravo))) (STV 1.0 1.0)))
!(BenchAnswers (collapse (query 100 kb (: $proof (bravo) $tv))))
; expand-goal-heap marks each expanded goal once. The query leaves these rows in &goal.
!(BenchMetrics ((query-metric expansions
    (length (collapse (match &goal ($id $depth $goal true $pending) $id))))))
