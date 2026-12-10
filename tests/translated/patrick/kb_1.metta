(= (benchmark-rules) (quote (
  (Sentence ((Implication ($phi) ($phi)) (stv 1.0 1.0)) ((no_inverse idi)))
)))
!(BenchCount rules (length (benchmark-rules)))
