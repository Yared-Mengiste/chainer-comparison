!(let $rows (collapse (compileadd kb (: (no_inverse f_alpha) (Prop alpha) (STV 1.0 1.0)))) (trace! (BenchLoaded f_alpha (length $rows)) true))
!(let $rows (collapse (compileadd kb (: (no_inverse f_alpha_bravo) (Implication (Prop alpha) (Prop bravo)) (STV 1.0 1.0)))) (trace! (BenchLoaded f_alpha_bravo (length $rows)) true))
