; Keep the returned tasks and belief buffer, including their evidence stamps.
!(let $kb (append (benchmark-rules) (benchmark-facts))
   (let ($tasks $beliefs) (PLN.Derive $kb $kb)
      (BenchResult $tasks $beliefs)))
