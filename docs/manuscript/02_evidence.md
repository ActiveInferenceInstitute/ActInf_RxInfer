# Executable example and evidence

Run `julia --project=. examples/coin_flip.jl` after instantiating the Julia project. In the recorded run, the simulator produced 371 successes from 500 observations and the declared prior is $\operatorname{Beta}(2,2)$. The resulting distribution is $\operatorname{Beta}(373,131)$ and its mean is $373/504 \approx 0.740079$. The checked-in example output reports that same mean from message passing and the conjugate calculation [@rxinfer-example].

The full Julia test suite compares posterior summaries and exercises the declared model and reader. The faster arm omits the message-passing cases, so its outcome covers a narrower surface. The GNN conformance arm separately checks the specification under the repository's pinned parser admission rules [@rxinfer-gates].

## Why a future batch has more spread

Let $A=a+k$, $B=b+n-k$, $T=A+B$ and $p=A/T$. Consider $m$ new tosses
$Z_1,\ldots,Z_m$ of the same coin and their success count $X$. The function
`predictive_count` integrates the binomial likelihood against the updated
Beta density. With $\mathrm{B}$ denoting the beta function, this gives

$$
  P(X=x\mid y)=\binom{m}{x}\frac{\mathrm{B}(A+x,B+m-x)}{\mathrm{B}(A,B)}.
$$ {#eq:beta-binomial-prediction}

Conditional on the bias, future tosses are independent. After averaging over
the bias, two distinct outcomes have covariance $\operatorname{Var}(\theta\mid y)
=p(1-p)/(T+1)$. Summing the individual variances and the ordered pair
covariances gives, for $m\geq 1$,

$$
  E[X\mid y]=mp,\qquad
  \operatorname{Var}(X\mid y)=mp(1-p)\left(1+\frac{m-1}{T+1}\right).
$$ {#eq:batch-predictive-moments}

Fixing the bias at $p$ retains the mean and drops the covariance term.
The two forecasts coincide for one toss. For a larger batch the difference
grows with the number of pairs.

## What the count tells us

Let $q$ be the current Beta belief and let $q_x$ be the updated
$\operatorname{Beta}(A+x,B+m-x)$ belief. Given the count, every ordering
of those successes is equally likely for every bias. The count therefore
retains all the information in the sequence about the bias. The
`batch_information` function uses this sufficiency to evaluate the
expected posterior change in nats,

$$
  I_m=\sum_{x=0}^{m}P(X=x\mid y)\,D_{\mathrm{KL}}(q_x\Vert q).
$$ {#eq:batch-information-gain}

At a fixed current dataset $y$, let $H$ denote predictive entropy in nats
and $h$ binary entropy. The chain rule gives
$I_{m+1}-I_m=H(Z_{m+1}\mid Z_{1:m})-E_q[h(\theta)]$.
This increment is conditional mutual information and hence nonnegative.
Removing one conditioning variable can only increase the first entropy.
Exchangeability then identifies that upper bound with the preceding
conditional entropy. Thus the increments are nonincreasing, and their
average $I_m/m$ is nonincreasing for positive $m$.

The replay checks this finite sum independently. Sequence entropy is the
count entropy plus the expected log number of orderings,
$H(X)+E[\log\binom{m}{X}]$. Subtracting $mE_q[h(\theta)]$ yields $I_m$.
For the integer shapes in this example, differentiating the beta integral
gives $E_q[h(\theta)]=L_T-pL_A-(1-p)L_B$, where
$L_j=\sum_{i=1}^j 1/i$. This calculation requires no KL implementation.

## Choosing a batch size under a cost

The count has only $m+1$ possible values, so $I_m\leq H(X)\leq\log(m+1)$.
If one toss costs $c>0$ nats, the net information $I_m-cm$ eventually
becomes negative. Its increments are nonincreasing. The smallest optimal
batch size is therefore the first $m\geq0$ with $I_{m+1}-I_m\leq c$.
A tie permits stopping at the smaller size. This statement applies to a
batch chosen in advance. Choosing when to stop after seeing each outcome
would be a different decision problem.
