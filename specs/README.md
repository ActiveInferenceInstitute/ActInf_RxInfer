# `specs/`

- [`coin_flip.gnn.md`](coin_flip.gnn.md) — the GNN declaration of the
  Beta-Bernoulli coin-flip model: prior concentrations, observation model,
  sufficient statistic, and the conjugate posterior. It is the single source of
  truth for the prior, observation count and seed. Validated; not rendered.
- [`static_perception.gnn.md`](static_perception.gnn.md) — the discrete POMDP
  adapted from GNN's `static_perception` exemplar (MIT licence): likelihood
  `A = [0.9 0.2; 0.1 0.8]`, uniform prior `D`, and a two-action `B`. It is the
  single source of truth for [`../examples/generated/static_perception.jl`](../examples/generated/static_perception.jl).
- [`gnn-pin.json`](gnn-pin.json) — the upstream repository, tag `v6.0.0`, commit
  `574a43ed25670d52e1e6c0a8418ab25cb2f47041`, language version, the
  `spec_files` the gate validates, and the SHA-256 of each parser file,
  including the shared `src/gnn/importers.py` reader.

The pin is read by `gnn.importers` from that pinned revision, both models are
checked by [`../scripts/validate_gnn_spec.py`](../scripts/validate_gnn_spec.py),
and the static-perception model is rendered by
[`../scripts/render_gnn_spec.py`](../scripts/render_gnn_spec.py). The coin-flip
parameters and the static-perception matrices are read by
[`../src/spec_reader.jl`](../src/spec_reader.jl).
