# `scripts/`

The [gate guide](../docs/guides/gate.md) documents the arms of
[`run.sh`](../run.sh). The separate [manuscript guide](../docs/manuscript/README.md)
covers the optional render workflow.

## Paper

- [`coin_evidence.jl`](coin_evidence.jl) runs Julia inference and exports the seeded replay.
- [`coin_checks.py`](coin_checks.py) checks the replay through independent identities.
- [`illustrate.py`](illustrate.py) generates and compares the opening illustrations.
- [`paper.py`](paper.py) stages template inputs and verifies the rendered paper.

## Gate

- [`lint.py`](lint.py) — the `lint` arm. Parses every tracked `.jl` file (a
  `:incomplete` or `:error` node fails), compiles every `.py` file, loads every
  `.json` file, and checks every `.sh` file with `bash -n` plus the executable
  bit. No third-party imports, nothing rewritten.
- [`check_links.py`](check_links.py) — the first half of the `docs` arm.
  Validates relative Markdown links and `#fragment` anchors offline, and
  requires `docs/index.md` to link every documentation page and
  `docs/documentation-index.md` to list every long-lived one.
- [`gate_report.py`](gate_report.py) — the `measure` arm and the second half of
  `docs`. It times each arm once, writes `docs/_generated/gate-receipt.json`,
  and renders `docs/_generated/gate.md`. `--check` verifies the table against
  the receipt and current parser pin. `--render` refreshes the comparison
  without running an arm or writing the receipt.
- [`gnn_source.py`](gnn_source.py) — binds the independently reviewed bootstrap
  and complete v6.0.0 manifest. It executes the same checked bytes as a non-GNN
  module and delegates pin normalization, source/origin admission and checking
  to the producer; it is not a second validator.
- [`validate_gnn_spec.py`](validate_gnn_spec.py) — orchestrates checked pin and
  guarded parser-probe children in the selected runtime for every pin
  `spec_files` entry, then compares JSON with the per-document expectations.
  Tag/store, language-version and optional Julia-reader checks remain.
- [`gnn_parser_probe.py`](gnn_parser_probe.py) — imports no GNN at consumer
  module load. Direct Python and CLI entries keep real GNN imports and verdict
  calls inside the producer lifetime and publish only exit-revalidated JSON.
- [`render_gnn_spec.py`](render_gnn_spec.py) — renders a document through
  `gnn_render_probe.py` in the selected runtime, prepends the deterministic
  pin-commit/spec-SHA-256 header, and writes the committed artifact or fails on
  drift.
- [`gnn_render_probe.py`](gnn_render_probe.py) — imports no GNN at consumer
  module load; performs the pinned RxInfer.jl render inside the producer's
  qualified source lifetime and revalidates it on scope exit.

Run through the entry point, which supplies the environment:

```sh
./run.sh lint
./run.sh docs
./run.sh gnn
```

`--gnn-runtime`/`GNN_RUNTIME_PYTHON` selects the target interpreter. Both
independent resources are required. Installed mode requires genuine matching
distribution/PEP 610/full-content admission; explicit source mode requires a
named package artifact and runtime. Missing resources/runtime/admission exit
`2`. Local-checkout provisioning through `GNN_ROOT` is rejected before cache
mutation; explicit source admission uses `GNN_PACKAGE_ROOT`, never a fallback.
