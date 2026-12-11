; forward-chain returns true and writes results to the main KB.
!(import_prolog_functions_from_file "../../../../tests/roman-fork-work.pl" (bench_start_forward))
!(println! (BenchCounterStarted (bench_start_forward)))
!(println! (BenchBefore (collapse (match &kb ($type (kb MAIN Nil) $proof $tv)
                                            ($type (kb MAIN Nil) $proof $tv)))))
!(BenchCall (forward-chain 100 kb))
!(BenchForward (collapse (match &kb ($type (kb MAIN Nil) $proof $tv)
                                    ($type (kb MAIN Nil) $proof $tv))))
