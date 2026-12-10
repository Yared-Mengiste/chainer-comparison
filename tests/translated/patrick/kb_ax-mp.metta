(= (benchmark-rules) (quote (
  (Sentence ((Implication ($r0_phi) (Implication (Implication ($r0_phi) ($r0_psi)) ($r0_psi))) (stv 1.0 1.0)) ((no_inverse ax-mp)))
)))
!(BenchCount rules (length (benchmark-rules)))
