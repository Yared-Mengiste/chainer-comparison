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
!(compileadd kb 
   (: (no_inverse syl) 
      (Implication 
         (Premises 
            (Implication 
               (Premises ($phi)) 
               (Conclusions ($psi))
            )
            (Implication 
               (Premises ($psi)) 
               (Conclusions ($chi))
            )
         ) 
         (Conclusions 
            (Implication 
               (Premises ($phi)) 
               (Conclusions ($chi))
            )
         )
      ) 
      (STV 1.0 1.0)
   )
)
!(compileadd kb (: (no_inverse f_alpha_bravo)
   (Implication (Premises (alpha)) (Conclusions (bravo))) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_bravo_charlie)
   (Implication (Premises (bravo)) (Conclusions (charlie))) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_charlie_delta)
   (Implication (Premises (charlie)) (Conclusions (delta))) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_delta_echo)
   (Implication (Premises (delta)) (Conclusions (echo))) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_echo_foxtrot)
   (Implication (Premises (echo)) (Conclusions (foxtrot))) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_foxtrot_golf)
   (Implication (Premises (foxtrot)) (Conclusions (golf))) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_golf_hotel)
   (Implication (Premises (golf)) (Conclusions (hotel))) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_hotel_india)
   (Implication (Premises (hotel)) (Conclusions (india))) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_india_juliett)
   (Implication (Premises (india)) (Conclusions (juliett))) (STV 1.0 1.0)))
!(compileadd kb (: (no_inverse f_juliett_kilo)
   (Implication (Premises (juliett)) (Conclusions (kilo))) (STV 1.0 1.0)))
!(import_prolog_functions_from_file "../../../../tests/probes/roman-fork-backward-trace.pl" (bench_trace_backward))
!(println! (BenchTraceInstalled (bench_trace_backward)))
!(import_prolog_functions_from_file "../../../../tests/probes/roman-fork-backward-choices.pl" (bench_trace_open_premises))
!(println! (BenchOpenTraceInstalled (bench_trace_open_premises)))
!(BenchAnswers (collapse (query 100 kb
    (: $proof (Implication (Premises (alpha)) (Conclusions (kilo))) $tv))))
; expand-goal-heap marks each expanded goal once. The query leaves these rows in &goal.
!(BenchMetrics ((query-metric expansions
    (length (collapse (match &goal ($id $depth $goal true $pending) $id))))))
!(BenchGoalState (collapse (match &goal ($id $depth $goal $expanded $pending)
                                    ($id $depth $goal $expanded $pending))))
