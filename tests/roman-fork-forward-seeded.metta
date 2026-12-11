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
