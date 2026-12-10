!(compileadd kb 
   (: (no_inverse syl) 
      (Implication 
         (Premises 
            (Implication 
               (Premises ($phi)) 
               (Conclusions ($psi))
            )
            (Implication 
               (Premises ($psi)) 
               (Conclusions ($chi))
            )
         ) 
         (Conclusions 
            (Implication 
               (Premises ($phi)) 
               (Conclusions ($chi))
            )
         )
      ) 
      (STV 1.0 1.0)
   )
)
