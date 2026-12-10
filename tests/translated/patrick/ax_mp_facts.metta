(= (benchmark-facts) (quote (
  (Sentence ((alpha) (stv 1.0 1.0)) ((no_inverse f_alpha)))
  (Sentence ((Implication (alpha) (bravo)) (stv 1.0 1.0)) ((no_inverse f_alpha_bravo)))
)))
!(BenchCount facts (length (benchmark-facts)))
