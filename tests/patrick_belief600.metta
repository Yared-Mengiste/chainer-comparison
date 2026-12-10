!(let $kb (append (benchmark-rules) (benchmark-facts))
   (let ($tasks $beliefs)
        (PLN.Derive $kb $kb (PLN.Config.MaxSteps) (PLN.Config.TaskQueueSize) 600)
      (BenchResult $tasks $beliefs)))
