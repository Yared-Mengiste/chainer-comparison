(= (benchmark-facts) (quote (
  (Sentence ((Implication (alpha) (bravo)) (stv 1.0 1.0)) ((no_inverse f_alpha_bravo)))
  (Sentence ((Implication (bravo) (charlie)) (stv 1.0 1.0)) ((no_inverse f_bravo_charlie)))
  (Sentence ((Implication (charlie) (delta)) (stv 1.0 1.0)) ((no_inverse f_charlie_delta)))
  (Sentence ((Implication (delta) (echo)) (stv 1.0 1.0)) ((no_inverse f_delta_echo)))
  (Sentence ((Implication (echo) (foxtrot)) (stv 1.0 1.0)) ((no_inverse f_echo_foxtrot)))
)))
!(BenchCount facts (length (benchmark-facts)))
