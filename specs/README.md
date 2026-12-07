# `specs/`

- [`coin_flip.gnn.md`](coin_flip.gnn.md) — the GNN declaration of the
  Beta-Bernoulli coin-flip model: prior concentrations, observation model,
  sufficient statistic, and the conjugate posterior. It is the single source of
  truth for the prior, observation count and seed.
- [`gnn-pin.json`](gnn-pin.json) — the upstream repository, tag `v6.0.0`, commit
  `574a43ed25670d52e1e6c0a8418ab25cb2f47041`, language version, and the SHA-256
  of each parser file, including the shared `src/gnn/importers.py` reader.

The pin is read by `gnn.importers` from that pinned revision and the model is
checked by [`../scripts/validate_gnn_spec.py`](../scripts/validate_gnn_spec.py);
the model is read by [`../src/spec_reader.jl`](../src/spec_reader.jl).
