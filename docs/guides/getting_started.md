# Getting started

## Prerequisites

- [Julia 1.10 or later](https://julialang.org/downloads/)
- Git

The Julia version requirement is declared in [`Project.toml`](../../Project.toml).
The separate [GNN conformance guide](gnn_conformance.md#prepare-the-shared-inputs)
lists the parser runtime requirements.

## Activate and instantiate

From the repository root, run:

```julia
using Pkg
Pkg.activate(".")
Pkg.instantiate()
Pkg.status()
```

Or use a one-shot shell command:

```sh
julia --project=. -e 'using Pkg; Pkg.instantiate(); Pkg.status()'
```

`Pkg.instantiate()` resolves and installs the dependencies declared by the project. `Pkg.status()` prints the resulting environment so that the installation can be checked.

## What is available now

- [`specs/coin_flip.gnn.md`](../../specs/coin_flip.gnn.md) — the Beta-Bernoulli generative model declared in Generalized Notation Notation (GNN).
- [`specs/static_perception.gnn.md`](../../specs/static_perception.gnn.md) — a discrete static-perception POMDP, also declared in GNN and rendered by the pinned renderer to [`examples/generated/static_perception.jl`](../../examples/generated/static_perception.jl).
- `src/ActInf_RxInfer.jl` — the package: `spec_*` readers, `coin_model`, `coin_data`, `coin_posterior`, `analytic_posterior`, `static_perception_model`, and `static_perception_posterior`.
- `src/spec_reader.jl` — the dependency-free document reader.
- `examples/coin_flip.jl` — the runnable example.
- `test/runtests.jl` — the test suite.
- `test/test_run_gate.py` — offline dispatcher and provisioning-cache regressions; these do not substitute for Julia or pinned-parser qualification.
- `scripts/validate_gnn_spec.py` — the pinned-parser conformance check for both documents.
- `scripts/render_gnn_spec.py` — the pinned-renderer write/drift check for `examples/generated/static_perception.jl`.
- `run.sh` — the gate entry point; see [`gate.md`](gate.md).

Run the example:

```sh
julia --project=. examples/coin_flip.jl
```

Verified output (Julia 1.13.3, RxInfer 6.1.1, ReactiveMP 7.0.1, fixed random seed; the first line prints the absolute path of the document):

```text
Specification:    <repository>/specs/coin_flip.gnn.md
True bias:        0.75
Observations:     500 (371 successes)
Inferred mean:    0.7400793650793651
Inferred std:     0.01951703487781785
95% CI:           [0.7009483694712986, 0.7774057699488053]
Conjugate mean:   0.7400793650793651
Conjugate std:    0.01951703487781785
```

The inferred posterior equals the closed-form conjugate posterior `Beta(a + k, b + n - k)` for these observations; the test suite asserts that equality.

Before the run, read `prior_a`, `prior_b` and `n_observations` in the
[model specification](../../specs/coin_flip.gnn.md). Take the number of
successes `k` from your own output. Compute the posterior mean
`(prior_a + k) / (prior_a + prior_b + n_observations)` and compare it with
both reported means. The sample count and random seed must be exact integers.
A fractional count or seed is rejected before simulation.

The [introductory RxInfer notebook](https://github.com/ActiveInferenceInstitute/ActiveInferenceImplementations/blob/0b58941be82b674f9805ec2d1c650dac2f205193/RxInfer.jl/00_intro.ipynb)
shows how the prior and likelihood messages produce the same update.

Run the tests:

```sh
./run.sh fast        # suite without the message-passing testsets
./run.sh full        # every testset, through Pkg.test()
```

From the repository root, `./run.sh` runs `lint` and then `fast`. The
[gate overview](gate.md) lists every arm. Follow the
[GNN conformance guide](gnn_conformance.md) to validate the committed documents
with the pinned parser, and to re-render the static-perception script, as a
separate check.

Read the [gate measurements](../_generated/gate.md) alongside the
[parser pin](../../specs/gnn-pin.json). A historical GNN pass applies only
to the recorded parser revision. See the [gate guide](gate.md#measurement-provenance)
before using the table as evidence.

For upstream usage documentation and runnable examples, see [RxInfer documentation](https://docs.rxinfer.com/) and [RxInfer examples](https://examples.rxinfer.com/).

## Predict another batch

Use the [Julia prediction example](../reference/prediction.md) to compare
a count forecast and the expected information from more tosses under the
same bias. The [paper guide](../manuscript/README.md) explains how the
recorded sequence supplies the graphics and how to verify the Julia replay.

## Reproducibility note

This repository intentionally does not commit `Manifest.toml`; it is ignored by [`.gitignore`](../../.gitignore). The project-level version bounds in [`Project.toml`](../../Project.toml) describe the supported dependency families, and the recorded example output names the versions it was produced with. Once reproducible application or research runs are added, the repository should decide whether a committed manifest is appropriate for those workflows.
