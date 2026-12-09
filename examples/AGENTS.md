# AGENTS.md — `examples/`

- `coin_flip.jl`: do not hardcode the prior, observation count or seed; read them with
  `spec_parameters`. The specification is the single source of truth.
- Keep the script runnable with `julia --project=.` from the repository root.
- A change in recorded output belongs in the same change as the root
  `README.md` and `docs/guides/getting_started.md` updates.
- `generated/static_perception.jl` is produced by GNN's pinned RxInfer.jl
  renderer. Never edit it by hand; change `specs/static_perception.gnn.md` and
  run `./run.sh gnn`, which re-renders and drift-checks it.
- `ants.jl` is a preserved exploration outside the gate; it needs `Plots`,
  which must not be added to `Project.toml` (see the root README).
- Parent rules: [../AGENTS.md](../AGENTS.md).
