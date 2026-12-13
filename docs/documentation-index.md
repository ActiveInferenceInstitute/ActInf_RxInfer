# Documentation index

Flat index of the long-lived documentation in this repository. The hub is
[`index.md`](index.md), the folder entry point is [`README.md`](README.md), and
the documentation rules are in [`AGENTS.md`](AGENTS.md).

## Guides

- [Guides overview](guides/README.md)
- [`getting_started.md`](guides/getting_started.md) — prerequisites, activating the
  project, running the example, and running the gates.
- [`gate.md`](guides/gate.md) — the `./run.sh` arms, their environments, and the CI
  mapping.
- [`gnn_conformance.md`](guides/gnn_conformance.md) — runtime selection, verified
  release files, and reading the gate result.

## Reference

- [Reference overview](reference/README.md)
- [`gnn.md`](reference/gnn.md) — the `specs/coin_flip.gnn.md` and
  `specs/static_perception.gnn.md` model declarations, Julia reader, rendered
  RxInfer.jl script, and receipt checks.
- [`resources.md`](reference/resources.md) — upstream RxInfer and Active Inference links.

## Generated records

Files under [`_generated/`](_generated/README.md) are produced by a script and
are never edited by hand.

- [`_generated/gate.md`](_generated/gate.md) — wall time and result per gate
  arm, rendered from `_generated/gate-receipt.json`.

## Repository references

- [Repository overview](../README.md)
- [Active Inference Skills bundle](../skills/README.md)
- [Repository rules for agents](../AGENTS.md)
- [Contribution guide](../CONTRIBUTING.md)
- [Security policy](../SECURITY.md)
- [Citation metadata](../CITATION.cff)
- [Open and completed review items](../TO-DO.md)
- [Documentation review log](../REVIEW_LOG_2026-08-02.md)
- [CI workflow and its job names](../.github/WORKFLOWS.md)

## Manuscript

- [Reversing the observed sequence](manuscript/front_sequence.md)
- [Checking the inferred bias](manuscript/front_posterior.md)
- [Predicting a future count](manuscript/front_predictive.md)
- [Measuring the expected gain](manuscript/front_information.md)
- [Prediction and information in Julia](reference/prediction.md)
- [Manuscript source and rendering](manuscript/README.md)
- [Abstract](manuscript/00_abstract.md)
- [Model and analytic prediction](manuscript/01_model.md)
- [Executable example and evidence](manuscript/02_evidence.md)
- [Interpretation and replay limits](manuscript/03_scope.md)
- [References](manuscript/99_references.md)
- [PDF preamble](manuscript/preamble.md)
