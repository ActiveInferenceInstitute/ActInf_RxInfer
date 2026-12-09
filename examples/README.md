# `examples/`

[`coin_flip.jl`](coin_flip.jl) estimates a coin's bias with a Beta-Bernoulli
model in RxInfer.jl and compares the message-passing posterior with the
closed-form conjugate posterior. Every number comes from
[`../specs/coin_flip.gnn.md`](../specs/coin_flip.gnn.md) through
`spec_parameters`.

Run from the repository root:

```sh
julia --project=. examples/coin_flip.jl
```

[`generated/static_perception.jl`](generated/static_perception.jl) is GNN's
RxInfer.jl render of [`../specs/static_perception.gnn.md`](../specs/static_perception.gnn.md).
Do not edit it by hand: `./run.sh gnn` re-renders the document and fails when
the committed file differs. The script needs GNN's `GnnRxInferModels` package
(`src/gnn/execute/rxinfer/` in the pinned GNN checkout) and its own Julia
environment, so the gate drift-checks it but does not run the simulation; the
package test suite [`../test/runtests.jl`](../test/runtests.jl) runs the same
single-timestep model against the analytic posterior.

[`ants.jl`](ants.jl) is a preserved 2024 exploration merged from the former
`inferants` branch: discrete active-inference ants forage in a T-maze with
pheromone trails, and the script animates the colony into `results/`. It does
not use RxInfer or the GNN document, is not covered by the test suite, and
needs `Plots`, which [`../Project.toml`](../Project.toml) does not declare.
See the header of the file for how to run it.
