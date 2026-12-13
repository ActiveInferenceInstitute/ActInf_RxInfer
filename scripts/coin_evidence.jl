# Replay the declared experiment and export the numerical inputs for the paper.
using ActInf_RxInfer
using Distributions
using Random
using SHA
using TOML
import RxInfer

const OUTPUT = joinpath(@__DIR__, "..", "docs", "manuscript", "coin_replay.toml")

function replay()
    spec = spec_parameters()
    Random.seed!(spec.seed)
    y = coin_data(spec.theta_true, spec.n_observations)
    a, b = spec.prior_a, spec.prior_b
    reference = analytic_posterior(y; a = a, b = b)
    inferred = coin_posterior(y; a = a, b = b)
    summarize(d) = [mean(d), std(d), quantile(d, 0.025), quantile(d, 0.975)]
    all(isapprox.(summarize(reference), summarize(inferred); atol = 1e-10, rtol = 0)) ||
        error("The RxInfer and conjugate summaries disagree")
    horizon = 100
    law = predictive_count(reference, horizon)
    sizes = [1, 10, 25, 50, horizon, 200, 300, 400, 500]
    return Dict(
        "schema" => 1,
        "spec_sha256" => bytes2hex(sha256(read(SPEC_PATH))),
        "julia" => string(VERSION),
        "rxinfer" => string(pkgversion(RxInfer)),
        "distributions" => string(pkgversion(Distributions)),
        "seed" => spec.seed,
        "bias" => spec.theta_true,
        "prior" => [a, b],
        "count" => length(y),
        "observations" => join(Int.(y)),
        "successes" => sum(y),
        "posterior" => collect(params(reference)),
        "analytic" => summarize(reference),
        "inferred" => summarize(inferred),
        "horizon" => horizon,
        "predictive" => [pdf(law, k) for k in 0:horizon],
        "sizes" => sizes,
        "gains" => [batch_information(reference, m) for m in sizes],
    )
end

function main(args)
    args in (String[], ["--check"]) || error("Usage: coin_evidence.jl [--check]")
    data = replay()
    if isempty(args)
        open(OUTPUT, "w") do io
            TOML.print(io, data; sorted = true)
        end
        println("Exported the declared coin replay")
    else
        data == TOML.parsefile(OUTPUT) || error("Coin replay differs. Check the recorded versions.")
        println("Coin replay matches the recorded environment and values")
    end
end

main(ARGS)
