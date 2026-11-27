# Executable example and evidence

Run `julia --project=. examples/coin_flip.jl` after instantiating the Julia project. In the recorded run, 371 successes are obtained from 500 observations and the declared prior is $\operatorname{Beta}(2,2)$. The resulting distribution is $\operatorname{Beta}(373,131)$ and its mean is $373/504 \approx 0.740079$. The checked-in example output reports that same mean from message passing and the conjugate calculation [@rxinfer-example].

The full Julia test suite compares posterior summaries and exercises the declared model and reader. The faster arm omits the message-passing cases, so its outcome covers a narrower surface. The GNN conformance arm separately checks the specification under the repository's pinned parser admission rules [@rxinfer-gates].
