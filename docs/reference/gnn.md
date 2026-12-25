# Generalized Notation Notation

[Generalized Notation Notation](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation)
(GNN) is a text format for declaring Active Inference generative models. This
repository declares two models as GNN documents: the Beta-Bernoulli coin flip
it implements in `src/ActInf_RxInfer.jl`, and a discrete static-perception
POMDP that GNN's RxInfer.jl renderer converts to Julia. Both documents are the
single source of truth for their models; the first is validated and read, the
second is validated and rendered.

## Files

* `specs/coin_flip.gnn.md` — the GNN document for the coin-flip model: latent
  bias `theta`, observations `y`, prior concentrations `a` and `b`, the
  sufficient statistic `k = sum(y)`, and the closed-form conjugate posterior
  `theta | y ~ Beta(a + k, b + n - k)`. This conjugate model is validated and
  read by the Julia package; it is not rendered.
* `specs/static_perception.gnn.md` — the discrete POMDP: hidden state `s`,
  observation `o`, likelihood `A = [0.9 0.2; 0.1 0.8]`, uniform prior `D`, and
  a two-action transition tensor `B`. The document is validated and rendered to
  `examples/generated/static_perception.jl`.
* `examples/generated/static_perception.jl` — the committed RxInfer.jl render
  of the static-perception document. Do not edit it by hand; `./run.sh gnn`
  re-renders it and fails on the first byte of drift.
* `specs/gnn-pin.json` — the pin record (`gnn-importer-pin/v1`): upstream
  repository, tag `v6.0.0`, commit `fe5f9cc0d717e71e3855e0029843da4cc98ef3d4`,
  language version, the `spec_files` the arm validates, and SHA-256 digests of
  the parser files that validate the documents, including the shared reader
  `src/gnn/importers.py`. Its `release_resources` block records the reviewed
  bootstrap at artifact-only root commit `e9fc507386259a6d04f45ae0e1e5991d0b0cec28`
  and the complete manifest for the pinned parser at commit
  `56024aa2ba7a07864eb9c985df2d23dc1914392d`. CI derives each resource URL and
  digest check from this record, and the gate verifies both files against
  independently frozen digests.
* `.github/GNN.md` — the pointer that records what the conformance job parses
  and what it deliberately does not scan.
* `src/spec_reader.jl` — the dependency-free reader. `spec_parameters()` returns
  the coin-flip prior, observation count, and seed; `spec_matrix()` reads a
  declared matrix such as the static-perception `A` and `D`. `examples/coin_flip.jl`
  and `test/runtests.jl` use it instead of repeating numbers in code.
* `scripts/validate_gnn_spec.py` and `scripts/gnn_parser_probe.py` — the
  pinned-parser validation of every pin `spec_files` entry, described below.
* `scripts/render_gnn_spec.py` and `scripts/gnn_render_probe.py` — the render
  adapter and its guarded child. They render the static-perception document
  inside the same admitted runtime and drift-check the committed Julia file.

The documents are hand-authored and are the single source of truth for their
models. Changing a model means changing its document, its expectations in
`scripts/validate_gnn_spec.py`, and the recorded output together.

## Julia API

```julia
using ActInf_RxInfer, Random

parameters = spec_parameters(SPEC_PATH)          # declared a, b, theta_true, n, seed
Random.seed!(parameters.seed)
y = coin_data(parameters.theta_true, parameters.n_observations)
posterior = coin_posterior(y; a = parameters.prior_a, b = parameters.prior_b)
reference = analytic_posterior(y; a = parameters.prior_a, b = parameters.prior_b)
spec_model_name(SPEC_PATH)                        # "ActInf_RxInfer Beta-Bernoulli Coin Flip"

A = spec_matrix(STATIC_PERCEPTION_SPEC_PATH, "A") # [0.9 0.2; 0.1 0.8]
D = vec(spec_matrix(STATIC_PERCEPTION_SPEC_PATH, "D"))  # uniform prior
posterior = static_perception_posterior(1, A, D)  # single-observation message passing
```

`spec_section`, `spec_scalar`, `spec_model_name`, `spec_parameters`,
`spec_summary`, `spec_dimensions`, and `spec_matrix` live in `src/spec_reader.jl`,
which has no `using` statements so that a bare Julia binary can read the
documents. `spec_summary` prints the coin-flip `key=value` lines;
`scripts/validate_gnn_spec.py` compares them with the pinned parser's view of
the same document. The static-perception document is read for its name and its
declared matrices; it does not declare the coin-flip parameters.

The fitted Beta belief also feeds [predictive counts and expected information](prediction.md).
These functions analyze the same observation model under a shared bias.

## Commands

See the [GNN conformance guide](../guides/gnn_conformance.md) for the gate
command, its runtime inputs, and the offline tag-store procedure. For a direct
validator call, `--gnn-runtime` overrides `GNN_RUNTIME_PYTHON`; repeat `--spec`
to choose documents, or omit it to validate the pin's `spec_files`. A direct
call without a tag option records `tag_binding.status=unresolvable-offline`.

The gate re-renders the static-perception document after validation:

```sh
python3 scripts/render_gnn_spec.py --gnn-runtime <runtime> --check
```

Without `--check` the same command writes `examples/generated/static_perception.jl`.
The header names the source pin commit and the document's SHA-256, so the render
is self-describing and reproducible across hosts.

## In CI

The [CI mapping](../guides/gate.md#ci-mapping) locates the configured
`gnn-conformance` job. [The repository pointer](../../.github/GNN.md) describes
the exact specification and scope the job checks.

## What the validation checks

1. The standalone producer accepts `specs/gnn-pin.json` as a
   `gnn-importer-pin/v1` record naming the exact upstream release. Its complete
   package manifest and every pin-declared parser digest match the selected source.
2. Each selected document parses with the pinned `gnn` parser with no errors or
   warnings, and the parser version equals the pinned tag. The parser is imported
   from the digest-verified package, the pin's `language_version` equals both the
   document's `GNNVersionAndFlags` and the parser's reported version
   (`language-version-mismatch`). The gate also resolves the tag, either live
   or from a prepared Git store, and rejects a different commit
   (`tag-commit-mismatch`).
3. The declared model name, `StateSpaceBlock` variables and dimensions, the
   connection graph, the `InitialParameterization` scalars and matrices, the
   ontology annotations, and the section list match the per-document
   expectations in `scripts/validate_gnn_spec.py`, and the equation section
   states each model's named posterior.
4. The coin-flip scalars are read three ways — the pinned parser, the Python
   reader, and `src/spec_reader.jl` — and must agree; the static-perception
   matrices are compared with the pinned parser's view.
5. The pinned semantic validator accepts every document and the consistency
   checker reports each as consistent.
6. The static-perception document renders with the pinned RxInfer.jl renderer,
   and the committed `examples/generated/static_perception.jl` is byte-identical
   to the fresh render.

The receipt records one entry per document under `specs`, each with its own
`parser_success`, `semantic_valid`, `consistency_score`, `julia_reader`,
`revision` and `failures`; the top level aggregates them and keeps
`language_version`, `tag_binding`, `revision` and `source_qualification`.
Installed revision is verified only for admitted `installed-vcs` origin; source
mode is explicitly labeled. The receipt is written to
`docs/_build/gnn/validation-receipt.json` (`--receipt` overrides it).

## Validated and rendered models

| Document | Gate | Output |
| --- | --- | --- |
| `specs/coin_flip.gnn.md` | validated; read by `spec_parameters` | none; the conjugate model is implemented directly |
| `specs/static_perception.gnn.md` | validated and rendered | `examples/generated/static_perception.jl` |

GNN's RxInfer.jl renderer targets discrete POMDPs, so the coin-flip conjugate
model stays validated-only while the static-perception POMDP exercises
GNN → Julia code generation. The rendered script's inferred posterior over the
hidden state is checked in `test/runtests.jl` against the analytic update
`q(s) = D .* A[o, :] / sum(D .* A[o, :])`: observation 1 gives
`(0.818182, 0.181818)`, observation 2 gives `(0.111111, 0.888889)`, to `1e-6`.
The generated script depends on GNN's `GnnRxInferModels` package for its
`pomdp_model` definition, so the Julia test runs the same model definition in
the package rather than loading the whole simulation script.

## GNN–FEP migration: adopted

The [GNN–FEP workflow contract](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/main/docs/workflows/gnn-fep.md)
puts pin reading, pin and pointer validation, and specification validation in
one place — `src/gnn/importers.py` upstream — and asks each consumer to call it
from the environment containing its pin, never to carry a copy.

This repository's pin moved from `v5.0.3`
(`8f293d9ba810e6eda5c09842d9c7ed9ffa5f92c1`) to `v5.1.0`
(`75c834bd8519dc7b5adc4d24f16bf393cfd1ecdf`). The old revision predates the
reader and could not import it; `v5.1.0` contains `src/gnn/importers.py`, so
the cutover happened in the same change that advanced the pin:

- The current pin and parser digests remain required. The independently
  checked standalone producer owns pin normalization and shared checking; no
  consumer pin parser was restored.
- The validator retains member-specific model/reader comparisons and consumes
  exit-qualified JSON from selected-runtime children. Obsolete local
  digest/revision admission programs were removed, not kept as fallbacks.
- `run.sh` remains the sole arm implementation. Model conformance precedes the
  standalone producer checker; each real GNN verdict has its own qualified lifetime.
- Canonical installed provisioning rejects `GNN_ROOT` before cache mutation.
  Explicit source admission uses `GNN_ORIGIN_MODE=source` and `GNN_PACKAGE_ROOT`,
  never an implicit fallback.
- `.github/GNN.md` retains the pin, revision, workflow and job identifiers.
  Historical migration and gate receipts retain their original bindings.

## Bootstrap admission boundary

The [adapter](../../scripts/gnn_source.py) executes the checked bootstrap bytes
under a non-GNN module identity and binds the complete manifest before importing
the parser. The model probe and shared importer each guard their imports and
verdict calls. The bootstrap revalidates content, origin and module ownership at
exit, and the adapter rechecks its independent inputs before publishing the
result. The receipt covers parser admission and conformance for the selected
runtime. The [Julia example](../guides/getting_started.md#what-is-available-now)
exercises the scientific calculation.

Installed-distribution qualification is not complete: Git PEP 610 installation
provenance, full tag/Julia GNN-arm acceptance, and hosted release-resource
delivery remain open in [TO-DO R3](../../TO-DO.md). Local explicit-source/process
evidence does not certify an installed runtime, hosted delivery, or scientific
execution.

## Scope

The documents cover the conjugate Beta-Bernoulli model of
`examples/coin_flip.jl` and its observations, prior, seed, and summary
statistics, plus the discrete static-perception POMDP and its rendered RxInfer.jl
script. GNN's framework renderers target discrete POMDPs and linear-Gaussian
state spaces; the conjugate model is validated and consumed directly, and only
the discrete POMDP is rendered. The rendered file is committed as reviewable
evidence of GNN → RxInfer code generation, not as a second scientific model.

## Related work

[GNN](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation)
owns the notation, the parser, and the renderers, including its RxInfer.jl
backend; the
[framework integration guide](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/main/docs/gnn/integration/framework_integration_guide.md)
documents the render and execute pipeline, and
[`docs/gnn/implementations/rxinfer.md`](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/blob/main/docs/gnn/implementations/rxinfer.md)
describes the RxInfer.jl target.
[ActiveBlockference](https://github.com/ActiveInferenceInstitute/ActiveBlockference)
applies the same pattern to a discrete grid-world POMDP, and
[ActiveInferenceImplementations](https://github.com/ActiveInferenceInstitute/ActiveInferenceImplementations)
collects RxInfer.jl notebooks including the same Beta-Bernoulli coin flip.
