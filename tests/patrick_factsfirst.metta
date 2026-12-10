!(let $kb (append (benchmark-facts) (benchmark-rules))
   (let ($tasks $beliefs) (PLN.Derive $kb $kb)
      (BenchResult $tasks $beliefs)))
