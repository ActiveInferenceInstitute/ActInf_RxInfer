# Test suite for ActInf_RxInfer.
#
# The generative models are declared in specs/coin_flip.gnn.md and
# specs/static_perception.gnn.md, so these tests read the declarations from
# those documents and check that the RxInfer message passing results agree with
# the closed-form conjugate posterior and the analytic perception posterior.
#
# Two arms select the work: `ACTINF_RXINFER_TEST_ARM=fast` runs every testset
# that does not start RxInfer message passing, and `ACTINF_RXINFER_TEST_ARM=full`
# (the default) runs all of them. `./run.sh fast` and `./run.sh full` set the
# variable; CI runs the full arm.

using ActInf_RxInfer
using Distributions
using Random
using Test

const TEST_ARM = get(ENV, "ACTINF_RXINFER_TEST_ARM", "full")
const EXPENSIVE_TESTSETS = (
    "message passing reproduces the conjugate posterior",
    "rendered static-perception model matches the analytic posterior",
    "example script runs against the committed specification",
)
const PARAMETERS = spec_parameters()

if !(TEST_ARM in ("fast", "full"))
    error("ACTINF_RXINFER_TEST_ARM must be `fast` or `full`, got $(repr(TEST_ARM))")
end

@testset "ActInf_RxInfer" begin
    @testset "GNN specification" begin
        @test SPEC_PATH == joinpath(dirname(@__DIR__), "specs", "coin_flip.gnn.md")
        @test isfile(SPEC_PATH)
        @test spec_model_name() == "ActInf_RxInfer Beta-Bernoulli Coin Flip"
        @test PARAMETERS.prior_a == 2.0
        @test PARAMETERS.prior_b == 2.0
        @test PARAMETERS.theta_true == 0.75
        @test PARAMETERS.n_observations == 500
        @test PARAMETERS.seed == 123
        @test occursin(
            "theta | y ~ Beta(a + k, b + n - k)",
            spec_section(SPEC_PATH, "Equations"),
        )
    end

    @testset "spec reader rejects incomplete documents" begin
        path = joinpath(mktempdir(), "incomplete.gnn.md")
        write(path, "# GNN Specification: incomplete\n\n## ModelName\n\nIncomplete\n")
        @test spec_model_name(path) == "Incomplete"
        @test_throws ArgumentError spec_section(path, "InitialParameterization")
        @test_throws ArgumentError spec_scalar(path, "a")
        @test_throws ArgumentError spec_parameters(path)
    end

    @testset "spec reader matches section and key names literally" begin
        path = joinpath(mktempdir(), "literal.gnn.md")
        write(path, """
        # GNN Specification: literal

        ## Model+Name

        Literal

        ## InitialParameterization

        axb={(1.0)}
        """)
        @test strip(spec_section(path, "Model+Name")) == "Literal"
        @test_throws ArgumentError spec_section(path, "Model.Name")
        @test spec_scalar(path, "axb") == 1.0
        @test_throws ArgumentError spec_scalar(path, "a.b")
        @test_throws ArgumentError spec_section(path, "bad\\E")
    end

    @testset "scalar declarations preserve the native numeric contract" begin
        source = read(SPEC_PATH, String)
        function with_scalar(check, key, literal)
            pattern = Regex("(?m)^" * key * "=\\{\\([^)]*\\)\\}")
            changed = replace(source, pattern => "$key={($literal)}")
            @assert changed != source
            mktemp() do path, io
                write(io, changed)
                close(io)
                check(path)
            end
        end
        for (key, field) in (("n_observations", :n_observations), ("seed", :seed))
            for (literal, expected) in (("16.0", 16), ("5e2", 500), (string(typemax(Int)), typemax(Int)))
                with_scalar(key, literal) do path
                    @test getproperty(spec_parameters(path), field) == expected
                end
            end
            for literal in ("16.5", "2.00000000000000000000001", "1e-1000000000000", "1e100", "NaN")
                with_scalar(key, literal) do path
                    @test_throws ArgumentError spec_parameters(path)
                end
            end
        end
        with_scalar("theta_true", "Inf") do path
            @test_throws ArgumentError spec_scalar(path, "theta_true")
            @test_throws ArgumentError spec_parameters(path)
        end
    end

    @testset "declared data generation is reproducible" begin
        Random.seed!(PARAMETERS.seed)
        y = coin_data(PARAMETERS.theta_true, PARAMETERS.n_observations)
        @test length(y) == PARAMETERS.n_observations
        @test sum(y) == 371  # recorded for the declared seed and bias
        Random.seed!(PARAMETERS.seed)
        @test coin_data(PARAMETERS.theta_true, PARAMETERS.n_observations) == y
        @test all(coin_data(PARAMETERS.theta_true, PARAMETERS.n_observations; rng = MersenneTwister(7)) .==
                  coin_data(PARAMETERS.theta_true, PARAMETERS.n_observations; rng = MersenneTwister(7)))
    end

    @testset "shared-bias prediction and expected information" begin
        prior = Beta(PARAMETERS.prior_a, PARAMETERS.prior_b)
        y = Bool[true, true, false]
        updated = analytic_posterior(y; a = PARAMETERS.prior_a, b = PARAMETERS.prior_b)
        a, b = params(updated)
        p = mean(updated)
        @test pdf(predictive_count(prior, 0), 0) == 1
        @test pdf(predictive_count(updated, 1), 1) ≈ p
        pair = predictive_count(updated, 2)
        @test pdf(pair, 2) ≈ p * (a + 1) / (a + b + 1)
        @test pdf(pair, 2) - p^2 ≈ var(updated)
        @test pdf(pair, 1) ≈ 2a * b / ((a + b) * (a + b + 1))
        for m in (3, 12, 50)
            law = predictive_count(updated, m)
            @test sum(pdf(law, x) for x in 0:m) ≈ 1
            @test mean(law) ≈ m * p
            @test var(law) ≈ m * p * (1 - p) * (1 + (m - 1) / (a + b + 1))
        end

        uniform = Beta(1, 1)
        @test all(x -> pdf(predictive_count(uniform, 5), x) ≈ 1/6, 0:5)
        @test batch_information(updated, 0) == 0
        @test batch_information(uniform, 1) ≈ log(2) - 0.5
        gains = [batch_information(updated, n) for n in 0:8]
        @test all(diff(gains) .> 0)
        @test all(gains .<= log.(1:9))
        @test mean(predictive_count(Beta(0.5, 1.5), 4)) ≈ 1
        @test_throws ArgumentError predictive_count(Beta(Inf, 1.0), 2)
        @test all(diff(diff(gains)) .< 0)
        @test gains[end] ≈ batch_information(Beta(b, a), 8)
        # Chain rule after one toss, with both conditional posteriors averaged.
        @test batch_information(updated, 4) ≈ batch_information(updated, 1) +
            p * batch_information(Beta(a + 1, b), 3) +
            (1 - p) * batch_information(Beta(a, b + 1), 3)
        for horizon in (-1, true, big(typemax(Int)) + 1)
            @test_throws ArgumentError predictive_count(updated, horizon)
            @test_throws ArgumentError batch_information(updated, horizon)
        end
        @test_throws MethodError predictive_count(updated, 2.5)
    end

    @testset "count information agrees with ordered coin sequences" begin
        atol = 1e-12
        for (a, b) in ((1//2, 3//2), (5//2, 3//4))
            prior = Beta(Float64(a), Float64(b))
            @testset "Beta($a, $b), horizon $horizon" for horizon in 0:6
                mass = 0//1
                gain = 0.0
                gain_without_multiplicity = 0.0
                # Each bit is a toss, including the single empty string at horizon zero.
                for sequence in 0:((1 << horizon) - 1)
                    heads, tails = a, b
                    weight = 1//1
                    # Multiply the exact conditional probabilities along this prefix.
                    for bit in 0:(horizon - 1)
                        if isodd(sequence >> bit)
                            weight *= heads / (heads + tails)
                            heads += 1
                        else
                            weight *= tails / (heads + tails)
                            tails += 1
                        end
                    end
                    posterior = Beta(Float64(heads), Float64(tails))
                    contribution = weight * kldivergence(posterior, prior)
                    mass += weight
                    gain += contribution
                    # At horizon two, dropping one mixed string keeps one string per count.
                    if horizon == 2 && sequence != 0b10
                        gain_without_multiplicity += contribution
                    end
                end
                @test mass == 1
                @test isapprox(batch_information(prior, horizon), gain; atol, rtol = 0)
                if horizon == 2
                    @test gain - gain_without_multiplicity > atol
                end
            end
        end
    end

    if TEST_ARM == "fast"
        @testset "deferred to the full arm" begin
            for name in EXPENSIVE_TESTSETS
                @test_skip name
            end
        end
    else
        @testset "message passing reproduces the conjugate posterior" begin
            Random.seed!(PARAMETERS.seed)
            y = coin_data(PARAMETERS.theta_true, PARAMETERS.n_observations)
            posterior = coin_posterior(y; a = PARAMETERS.prior_a, b = PARAMETERS.prior_b)
            reference = analytic_posterior(y; a = PARAMETERS.prior_a, b = PARAMETERS.prior_b)
            n = length(y)
            @test reference isa Beta
            @test mean(reference) ==
                  (PARAMETERS.prior_a + sum(y)) / (PARAMETERS.prior_a + PARAMETERS.prior_b + n)
            @test mean(posterior) ≈ mean(reference) atol = 1e-8
            @test std(posterior) ≈ std(reference) atol = 1e-8
            @test map(Base.Fix1(quantile, posterior), [0.025, 0.975]) ≈
                  map(Base.Fix1(quantile, reference), [0.025, 0.975]) atol = 1e-8
            @test quantile(reference, 0.025) <= PARAMETERS.theta_true <=
                  quantile(reference, 0.975)
        end

        @testset "rendered static-perception model matches the analytic posterior" begin
            # GNN renders specs/static_perception.gnn.md to
            # examples/generated/static_perception.jl. The model below is that
            # render's single-timestep perception (`GnnRxInferModels.pomdp_model`
            # with one observation), and A and D are read from the document the
            # renderer consumed.
            rendered = joinpath(
                dirname(@__DIR__), "examples", "generated", "static_perception.jl"
            )
            @test isfile(rendered)
            @test occursin("ActInf_RxInfer Static Perception Model", read(rendered, String))
            A = spec_matrix(STATIC_PERCEPTION_SPEC_PATH, "A")
            D = vec(spec_matrix(STATIC_PERCEPTION_SPEC_PATH, "D"))
            @test A == [0.9 0.2; 0.1 0.8]
            @test D == [0.5, 0.5]
            # The analytic posterior named by the issue: observation 1 is
            # o=0 and observation 2 is o=1, with the update
            # D .* A[o, :] / sum(D .* A[o, :]).
            for (observation, reference) in (
                (1, (0.9 * 0.5, 0.2 * 0.5) ./ 0.55),
                (2, (0.1 * 0.5, 0.8 * 0.5) ./ 0.45),
            )
                posterior = static_perception_posterior(observation, A, D)
                @test posterior.p ≈ collect(reference) atol = 1e-6
                updated = D .* A[observation, :]
                @test posterior.p ≈ updated ./ sum(updated) atol = 1e-6
            end
        end

        @testset "example script runs against the committed specification" begin
            output = Pipe()
            redirect_stdout(output) do
                include(joinpath(dirname(@__DIR__), "examples", "coin_flip.jl"))
            end
            close(output.in)
            printed = read(output, String)
            @test occursin("Inferred mean:", printed)
            @test occursin("Conjugate mean:", printed)
            @test occursin("500 (371 successes)", printed)
        end
    end
end
