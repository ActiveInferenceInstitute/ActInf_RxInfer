# `src/`

- [`ActInf_RxInfer.jl`](ActInf_RxInfer.jl) — the module. Exports
  `GNNSpecParameters`, `SPEC_PATH`, `STATIC_PERCEPTION_SPEC_PATH`,
  `spec_model_name`, `spec_parameters`, `spec_scalar`, `spec_section`,
  `spec_summary`, `spec_dimensions`, `spec_matrix`, `analytic_posterior`,
  `coin_data`, `coin_model`, `coin_posterior`, `predictive_count`,
  `batch_information`, `static_perception_model` and
  `static_perception_posterior`.
- [`spec_reader.jl`](spec_reader.jl) — the dependency-free reader for the
  committed GNN documents; it has no `using` statements.

Load with `julia --project=. -e 'using ActInf_RxInfer'`. The model declarations
are in [`../specs/coin_flip.gnn.md`](../specs/coin_flip.gnn.md) and
[`../specs/static_perception.gnn.md`](../specs/static_perception.gnn.md).
