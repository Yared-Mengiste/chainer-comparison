(= (benchmark-rules) (quote (
  (Sentence ((Implication (Implication ($r0_phi) ($r0_psi)) (Implication (Implication ($r0_psi) ($r0_chi)) (Implication ($r0_phi) ($r0_chi)))) (stv 1.0 1.0)) ((no_inverse syl)))
)))
!(BenchCount rules (length (benchmark-rules)))
