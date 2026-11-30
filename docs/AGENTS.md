# AGENTS.md — `docs/`

- `index.md` is the hub. Every page here is linked from it in the same change
  that adds the page, and every long-lived page is also listed in
  `documentation-index.md`. `./run.sh docs` enforces both.
- Describe only checked-in behavior. Commands and recorded output must match a
  real run; label the GNN check as needing a pinned runtime.
- Measured numbers live in `_generated/gate.md`, which `./run.sh measure`
  writes. Never type a wall time, test count, or coverage number into prose;
  link the generated record.
- Put runnable procedures in [guides/](guides/README.md) and model or API
  descriptions in [reference/](reference/README.md). Keep the [GNN conformance
  guide](guides/gnn_conformance.md) aligned with `run.sh`, the CI workflow, and
  the pin. Update [the GNN reference](reference/gnn.md) when the model or Julia
  reader changes.
- Parent rules: [../AGENTS.md](../AGENTS.md).
