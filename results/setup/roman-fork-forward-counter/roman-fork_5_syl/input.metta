!(import! &self petta_chainer)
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
; forward-chain returns true and writes results to the main KB.
!(callPredicate (Predicate (consult ../../../../tests/roman-fork-work.pl)))
!(import_prolog_function (superpose (bench_start_forward bench_forward_steps)))
!(bench_start_forward)
!(println! (BenchBefore (collapse (match &kb ($type (kb MAIN Nil) $proof $tv)
                                            ($type (kb MAIN Nil) $proof $tv)))))
!(BenchCall (forward-chain 100 kb))
!(BenchForward (collapse (match &kb ($type (kb MAIN Nil) $proof $tv)
                                    ($type (kb MAIN Nil) $proof $tv))))
!(BenchMetrics ((query-metric agenda-steps (bench_forward_steps))))
