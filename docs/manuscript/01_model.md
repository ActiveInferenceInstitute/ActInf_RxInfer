# Model and analytic prediction

The hidden probability $\theta$ of a success has prior $\operatorname{Beta}(a,b)$. Conditional on $\theta$, the observations are independent Bernoulli draws. Writing $k=\sum_{i=1}^{n}y_i$, the likelihood is proportional to $\theta^k(1-\theta)^{n-k}$. Multiplication by the prior density gives

$$
  p(\theta \mid y) = \operatorname{Beta}(a+k,b+n-k).
$$ {#eq:beta-posterior}

The sufficient statistics are $n$ and $k$. The reference comparison is grounded in the same observed outcomes passed to the factor graph. The model declaration supplies defaults to the example and tests. The dependency-free reader and the RxInfer package entry point are separate components [@rxinfer-gnn; @rxinfer-reference].
