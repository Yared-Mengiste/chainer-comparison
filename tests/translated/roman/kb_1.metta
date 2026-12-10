!(let $rows (collapse (compileadd kb (: (no_inverse idi) (Implication (Prop $phi) (Prop $phi)) (STV 1.0 1.0)))) (trace! (BenchLoaded idi (length $rows)) true))
