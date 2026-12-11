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
; The link statements are executable implications. Assert the first proposition
; as a ground fact, as in the fork's test_two_step_implication_chain.metta.
!(compileadd kb (: (no_inverse f_alpha) (alpha) (STV 1.0 1.0)))
!(import_prolog_functions_from_file "../../../../tests/roman-fork-work.pl" (bench_start_forward))
!(println! (BenchCounterStarted (bench_start_forward)))
!(println! (BenchBefore (collapse (match &kb ($type (kb MAIN Nil) $proof $tv)
                                            ($type (kb MAIN Nil) $proof $tv)))))
; Mirror PeTTaChainer.forward_chain_from_facts: select an existing fact and
; run one call on that list. An unresolved seed is a failed selection.
!(let $seed (forward-select-fact kb (alpha))
   (progn (println! (BenchSeed $seed))
          (BenchCall (if (== $seed ()) false (forward-chain-from-facts 100 kb ($seed))))))
!(BenchForward (collapse (match &kb ($type (kb MAIN Nil) $proof $tv)
                                    ($type (kb MAIN Nil) $proof $tv))))
