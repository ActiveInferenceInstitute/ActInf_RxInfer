# GNN conformance

`gnn conformance (pinned)` is the display name of the `gnn-conformance` job in
`.github/workflows/ci.yml`. It runs `./run.sh gnn`, the same arm a local run
executes, so the command exists in one place: `run.sh`.

The arm reads `specs/gnn-pin.json` (`gnn-importer-pin/v1`), which pins
`ActiveInferenceInstitute/Generalized_Notation_Notation` at `v6.0.0`
(`fe5f9cc0d717e71e3855e0029843da4cc98ef3d4`), language version GNN v1.1,
with SHA-256 digests for the parser files under `src/gnn/`, including the shared
reader `src/gnn/importers.py`.

The job sets up Python, uv and Julia, then downloads the two reviewed resources
from separate commits recorded under `release_resources` in `specs/gnn-pin.json`.
The bootstrap comes from the artifact-only root commit
`e9fc507386259a6d04f45ae0e1e5991d0b0cec28`; the complete manifest for the pinned
parser comes from `56024aa2ba7a07864eb9c985df2d23dc1914392d`. Neither is the
v6.0.0 parser source commit named above. The workflow derives both download URLs
and digests from the pin and checks both files before passing `GNN_BOOTSTRAP`
and `GNN_SOURCE_MANIFEST` to `./run.sh gnn`. The gate also checks the files
against its independently frozen digests.

The arm first runs model conformance on every pin `spec_files` entry:
`specs/coin_flip.gnn.md` and `specs/static_perception.gnn.md`. The reviewed
producer normalizes the pin, and a fresh selected-runtime probe performs parser
and verdict imports/calls inside source qualification through exit revalidation.
Scalars still agree across the pinned parser, local regex reader and Julia
reader; the static-perception matrices are compared with the pinned parser.
Then the static-perception document is re-rendered with the pinned RxInfer.jl
renderer and compared byte for byte with the committed
`examples/generated/static_perception.jl`. Next, the standalone producer's
shared checker validates this pin and this pointer under its own guarded
lifetime. Last, regressions cover real producer-source/process admission and
dispatch/cache behavior.

Installed mode requires genuine matching Git PEP 610, distribution/module
ownership and complete content. Explicit source mode requires an explicit
runtime/package artifact and reports its narrower scope. Failed installed
admission never falls back to source. `run.sh` owns exact commands and tag selection.

The arm validates exactly the documents named by the pin's `spec_files`; a
document added elsewhere is invisible until the pin names it and
`scripts/validate_gnn_spec.py` carries its expectations. The shared reader's
specification check covers exactly the `*.gnn.md` files the repository carries.

The pin record is validated by that arm, not by the `lint` arm: `lint` checks
syntax only. A `Pkg.test()` run also reads the document, through the Julia
reader, but it never imports the pinned upstream parser.
