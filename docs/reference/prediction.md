# Forecasting and learning from another batch

The declared coin has one persistent bias. After observing samples, pass the
[conjugate posterior](gnn.md#julia-api) to either function from
[`src/prediction.jl`](../../src/prediction.jl).

```julia
using ActInf_RxInfer, Distributions, Random
s = spec_parameters()
Random.seed!(s.seed)
y = coin_data(s.theta_true, s.n_observations)
q = analytic_posterior(y; a = s.prior_a, b = s.prior_b)
forecast = predictive_count(q, 100)
mean(forecast), std(forecast), pdf(forecast, 75)
batch_information(q, 100)
```

## A count with a shared bias

`predictive_count(q, m)` returns a `BetaBinomial` on the integers from zero to
`m`. Draw a single bias from `q` and use it for the whole batch. Conditional on
that bias the tosses are independent. Marginally their pairwise covariance
equals the variance of the bias. Fixing the bias at its mean underestimates the
variance of a multi-toss count. See the [predictive plot](../manuscript/front_predictive.md).

## Expected information in nats

`batch_information(q, m)` averages the KL divergence from each possible
updated belief to the current one using its count probability. The result is
the mutual information between the shared bias and a future batch. Every
ordering of a fixed count carries the same evidence. The sum therefore
requires `m + 1` terms even though there are exponentially many sequences.

This is a prospective average. The change in belief for a realized count can
be much smaller or larger. The [mathematical derivation](../manuscript/02_evidence.md)
shows how to cross-check the expected value using entropy. The
[information plot](../manuscript/front_information.md) distinguishes total
information from information per toss.

## Domain and cost

Both functions take a proper `Beta` belief with finite positive shapes and a
nonnegative integer horizon that fits in Julia's `Int`. A Boolean is rejected.
A batch of length zero has a deterministic count and zero information. At
length one the predictive law agrees with a Bernoulli using the mean bias.
The information calculation is linear in batch size and uses floating-point
probabilities and divergences. Use moderate shapes and horizons. Extreme
tails can underflow, and very small divergences can lose precision.

The [tests](../../test/runtests.jl) check the two-toss covariance, moments,
reflection symmetry, decreasing increments and the information chain rule.
The [replay checks](../../scripts/coin_checks.py) also verify the entire
displayed count distribution via integer combinations, and independently
evaluate the expected information using harmonic sums. The latter calculation
uses the integer shapes of this fixture. The Julia functions accept
noninteger shapes as well.
