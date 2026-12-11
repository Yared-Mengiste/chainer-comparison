!(import! &self "../../chainers/roman-fork/pettachainer/metta/petta_chainer")
!(compileadd kb (: (no_inverse biid) (↔ ($phi) ($phi)) (STV 1.0 1.0)))
!(BenchCall (forward-chain 100 kb))
