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

[`ants.jl`](ants.jl) is a preserved 2024 exploration merged from the former
`inferants` branch: discrete active-inference ants forage in a T-maze with
pheromone trails, and the script animates the colony into `results/`. It does
not use RxInfer or the GNN document, is not covered by the test suite, and
needs `Plots`, which [`../Project.toml`](../Project.toml) does not declare.
See the header of the file for how to run it.
