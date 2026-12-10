!(compileadd kb 
   (: (no_inverse ax-mp) 
      (Implication 
         (Premises 
            ($phi)
            (Implication 
               (Premises ($phi)) 
               (Conclusions ($psi))
            )
         ) 
         (Conclusions 
            ($psi)
         )
      ) 
      (STV 1.0 1.0)
   )
)
