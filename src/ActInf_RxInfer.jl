"""
    ActInf_RxInfer

Active Inference and RxInfer.jl.

The generative model of this package is the Beta-Bernoulli coin flip declared
in `specs/coin_flip.gnn.md` (Generalized Notation Notation, GNN). The document
is the single source of truth: [`spec_parameters`](@ref) reads the declared
prior, observation count, and seed from it, [`coin_model`](@ref) is the RxInfer
model, [`coin_data`](@ref) simulates observations, and
[`coin_posterior`](@ref) runs message passing while
[`analytic_posterior`](@ref) gives the closed-form conjugate posterior the
result is compared against. `examples/coin_flip.jl` runs the whole path.
"""
module ActInf_RxInfer

using Distributions
using Random
using RxInfer

include("spec_reader.jl")

export GNNSpecParameters, SPEC_PATH, STATIC_PERCEPTION_SPEC_PATH
export spec_model_name, spec_parameters, spec_scalar, spec_section, spec_summary
export spec_dimensions, spec_matrix
export analytic_posterior, coin_data, coin_model, coin_posterior
export predictive_count, batch_information
export static_perception_model, static_perception_posterior

# The Beta-Bernoulli coin-flip model declared by `specs/coin_flip.gnn.md`: the
# coin bias follows `θ ~ Beta(a, b)` and the observations `y[i]` follow
# `Bernoulli(θ)`. The model documentation is attached after the definition
# because a leading docstring on `@model function` makes the GraphPPL macro
# expansion raise the "does not support positional arguments" error at load
# time (verified on Julia 1.13.3 with GraphPPL 4.9.0).
@model function coin_model(y, a, b)
    θ ~ Beta(a, b)
    for i in eachindex(y)
        y[i] ~ Bernoulli(θ)
    end
end

@doc """
    coin_model(y, a, b)

The model of `specs/coin_flip.gnn.md`. Supply `y` as data and `a`, `b` as the
prior concentrations; the interfaces are passed by name at the call site.
""" coin_model

"""
    coin_data(theta_true, n; rng = Random.default_rng()) -> Vector{Bool}

Simulate `n` independent coin tosses with bias `theta_true`.

Seed `rng` to reproduce a run: `examples/coin_flip.jl` seeds
`Random.default_rng()` with the `seed` declaration of the GNN document.
"""
function coin_data(theta_true::Real, n::Integer; rng::AbstractRNG = Random.default_rng())
    return rand(rng, Bernoulli(Float64(theta_true)), Int(n))
end

"""
    coin_posterior(y; a, b, kwargs...) -> Any

Run RxInfer message passing for [`coin_model`](@ref) on the observations `y`
and return the posterior over the coin bias. Remaining keywords are forwarded
to `RxInfer.infer`.

The returned object is distribution-like: `mean`, `std`, and `quantile` are the
supported summaries.
"""
function coin_posterior(y; a::Real, b::Real, kwargs...)
    result = infer(
        model = coin_model(a = Float64(a), b = Float64(b)),
        data = (y = y,),
        kwargs...,
    )
    return result.posteriors[:θ]
end

"""
    analytic_posterior(y; a, b) -> Beta

Return the closed-form conjugate posterior `Beta(a + k, b + n - k)` for `n`
observations with `k = sum(y)` successes, the target that message passing is
checked against.
"""
function analytic_posterior(y; a::Real, b::Real)
    successes = sum(y)
    return Beta(a + successes, b + length(y) - successes)
end

include("prediction.jl")

# The discrete POMDP declared by `specs/static_perception.gnn.md`. This is the
# model GNN's RxInfer.jl renderer emits from that document: the generated
# script's `GnnRxInferModels.pomdp_model` at a single timestep is exactly the
# two statements below. The comment is attached after the definition for the
# same GraphPPL reason as `coin_model`.
@model function static_perception_model(y, A, D)
    s ~ Categorical(D)
    y ~ DiscreteTransition(s, A)
end

@doc """
    static_perception_model(y, A, D)

The single-observation perception model of `specs/static_perception.gnn.md`:
`s ~ Categorical(D)` and an observation node `y ~ DiscreteTransition(s, A)`
with the likelihood matrix `A` (`A[o, s] = P(o | s)`). Supply `y` as a one-hot
vector.
""" static_perception_model

"""
    static_perception_posterior(observation, A, D; iterations = 10) -> Categorical

Run RxInfer message passing for [`static_perception_model`](@ref) on the
one-hot `observation` (1-based row of `A`) and return the posterior over `s`.

For uniform `D` the result is the analytic update
`q(s) = D .* A[observation, :] / sum(D .* A[observation, :])`.
"""
function static_perception_posterior(
    observation::Integer, A, D; iterations::Integer = 10
)
    states = length(D)
    if !(1 <= observation <= size(A, 1))
        throw(ArgumentError("observation $observation is outside 1:$(size(A, 1))"))
    end
    y = zeros(Float64, states)
    y[observation] = 1.0
    result = infer(
        model = static_perception_model(A = A, D = D),
        data = (y = y,),
        iterations = Int(iterations),
    )
    return last(result.posteriors[:s])
end

end
