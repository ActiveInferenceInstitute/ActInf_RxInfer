# Getting started

## Prerequisites

- [Julia 1.10 or later](https://julialang.org/downloads/) (1.10 is the current long-term support release)
- Git
- Python 3.12 or later for the pinned GNN runtime

The Julia version requirement is declared in [`Project.toml`](../../Project.toml).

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

- [`specs/coin_flip.gnn.md`](../../specs/coin_flip.gnn.md) — the generative model declared in Generalized Notation Notation (GNN).
- `src/ActInf_RxInfer.jl` — the package: `spec_*` readers, `coin_model`, `coin_data`, `coin_posterior`, and `analytic_posterior`.
- `src/spec_reader.jl` — the dependency-free document reader.
- `examples/coin_flip.jl` — the runnable example.
- `test/runtests.jl` — the test suite.
- `test/test_run_gate.py` — offline dispatcher and provisioning-cache regressions; these do not substitute for Julia or pinned-parser qualification.
- `scripts/validate_gnn_spec.py` — the pinned-parser conformance check.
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

`../run.sh` is the gate entry point; it runs the commands CI runs, and
[`gate.md`](gate.md) lists every arm. `../run.sh` with no argument runs `lint`
and then `fast`.
The `full` arm overrides an inherited `ACTINF_RXINFER_TEST_ARM=fast`, so it
cannot silently omit message-passing testsets.

Validate the committed document with the pinned GNN v5.3.0 parser:

```sh
./run.sh gnn
```

The arm runs model conformance, the standalone reviewed producer checker and
regressions in that order. Supply the separately verified release resources
through `GNN_BOOTSTRAP` and `GNN_SOURCE_MANIFEST`. Installed mode uses `GNN_RUNTIME_PYTHON`
or canonical-repository `uv` provisioning. Local-checkout provisioning through
`GNN_ROOT` is rejected before cache mutation because it cannot prove that origin.
`GNN_ORIGIN_MODE=source` instead requires an explicit runtime and
`GNN_PACKAGE_ROOT`. Both modes guard all GNN imports and verdict calls through
exit revalidation. Missing resources or unavailable admission exit `2`, never
pass. Installed-origin failure does not enable source mode. See
[`gnn.md`](../reference/gnn.md) and [`gate.md`](gate.md) for resource identities and proof limits.

For upstream usage documentation and runnable examples, see [RxInfer documentation](https://docs.rxinfer.com/) and [RxInfer examples](https://examples.rxinfer.com/).

## Reproducibility note

This repository intentionally does not commit `Manifest.toml`; it is ignored by [`.gitignore`](../../.gitignore). The project-level version bounds in [`Project.toml`](../../Project.toml) describe the supported dependency families, and the recorded example output names the versions it was produced with. Once reproducible application or research runs are added, the repository should decide whether a committed manifest is appropriate for those workflows.
