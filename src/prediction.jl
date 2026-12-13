"""
    predictive_count(belief::Beta, horizon::Integer) -> BetaBinomial

Distribution of the number of successes in a future batch, with all tosses
sharing a single unknown bias drawn from `belief`. A zero horizon gives
a point mass at zero. Use [`analytic_posterior`](@ref) for a fitted belief.
"""
function predictive_count(belief::Beta, horizon::Integer)
    if horizon isa Bool || !(0 <= horizon <= typemax(Int))
        throw(ArgumentError("horizon must be a nonnegative count representable as Int"))
    end
    a, b = params(belief)
    if !(isfinite(a) && isfinite(b) && a > 0 && b > 0)
        throw(ArgumentError("a proper Beta belief needs finite positive concentrations"))
    end
    return BetaBinomial(Int(horizon), a, b)
end

"""
    batch_information(belief::Beta, horizon::Integer) -> Real

Expected information about the shared bias in a future batch, in nats.
For each possible count, weight the KL divergence from the updated Beta
to the current Beta by the predictive probability of that count.

The count is sufficient for the bias. Summing over counts costs linear time
in the horizon. This finite sum uses floating-point distribution functions
and is intended for moderate batch sizes and concentrations.
"""
function batch_information(belief::Beta, horizon::Integer)
    predictive = predictive_count(belief, horizon)
    m = Int(horizon)
    m == 0 && return 0.0
    a, b = params(belief)
    return sum(0:m) do k
        updated = Beta(a + k, b + (m - k))
        pdf(predictive, k) * kldivergence(updated, belief)
    end
end
