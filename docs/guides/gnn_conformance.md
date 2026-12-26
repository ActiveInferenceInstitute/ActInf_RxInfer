# Run the GNN conformance gate

Run `./run.sh gnn` from the checkout root to check both committed models
against their pinned parser and the dependency-free Julia reader, and to
re-render the static-perception script. Select an installed runtime to verify
canonical Git installation provenance, or a source checkout to verify the files
from a named source tree.

## Prepare the shared inputs

The v6.0.0 source pin is `fe5f9cc0d717e71e3855e0029843da4cc98ef3d4`.
The [pin record](../../specs/gnn-pin.json) lists separate download locations and
digests under `release_resources`; CI derives its URLs and checksum checks
from that record.

Download the [bootstrap script](https://raw.githubusercontent.com/ActiveInferenceInstitute/Generalized_Notation_Notation/e9fc507386259a6d04f45ae0e1e5991d0b0cec28/gnn_bootstrap.py)
from the artifact-only root commit and the matching
[source manifest](https://raw.githubusercontent.com/ActiveInferenceInstitute/Generalized_Notation_Notation/56024aa2ba7a07864eb9c985df2d23dc1914392d/interop/v6.0.0-fe5f9cc0-source-manifest.json)
from its separately pinned commit. Verify each file against the SHA-256 in
the pin and the independent value in [`scripts/gnn_source.py`](../../scripts/gnn_source.py).
The gate checks these digests again before it runs the bootstrap or imports
the parser. Use absolute paths, a Python 3.12–3.14 parser runtime, and Julia.
The gate looks for `julia` on `PATH` or uses `JULIA_BIN` when set.

[Upstream release record](https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation/releases/tag/v6.0.0)

```sh
export GNN_BOOTSTRAP=/path/to/verified/gnn_bootstrap.py
export GNN_SOURCE_MANIFEST=/path/to/verified/v6.0.0-fe5f9cc0-source-manifest.json
```

## Check an installed runtime

```sh
GNN_RUNTIME_PYTHON=/path/to/runtime/bin/python ./run.sh gnn
```

The installed package must match the pin's canonical Git repository, exact
revision and full manifest. The bootstrap checks both the PEP 610 installation
record and ownership of the selected `gnn` module. If you leave
`GNN_RUNTIME_PYTHON` unset, `uv` provisions that canonical Git dependency in
the gate cache, which defaults to `.gate/`. Fresh provisioning requires the
[uv version pinned in `uv.toml`](../../uv.toml). Check it with `uv --version`.
Use a separate `ACTINF_GATE_DIR` to provision a fresh cache. The gate refuses
`GNN_ROOT` checkout provisioning and an installed-origin failure ends the
installed-mode run.

## Check an explicit source checkout

```sh
GNN_ORIGIN_MODE=source GNN_PACKAGE_ROOT=/path/to/checkout/src/gnn \
  GNN_RUNTIME_PYTHON=/path/to/runtime/bin/python ./run.sh gnn
```

Choose a runtime with the parser's dependencies and name the `gnn` package
directory in the exact release checkout. This reports `explicit-source`
qualification. Choose installed mode when the receipt must prove a VCS
installation.

## Use an offline tag store

While online, fetch the exact tag into a Git store with its `origin` pointing
to the repository named in the pin. Compare the tag's peeled commit with the
pin and the live origin advertisement. For the offline check, retain that Git
store and the verified assets, then add `GNN_TAG_STORE` to your selected mode.

```sh
GNN_TAG_STORE=/path/to/prepared/store \
  GNN_RUNTIME_PYTHON=/path/to/runtime/bin/python ./run.sh gnn
```

The receipt identifies the local tag store. A missing tag, different origin,
or different commit fails the check.

## Read the result

The gate checks each document in the pin's `spec_files` and the Julia reader,
re-renders `examples/generated/static_perception.jl` and fails on any byte of
drift, runs the shared importer check, and then runs the regressions. The JSON
receipt is written to `docs/_build/gnn/validation-receipt.json` with one entry
per document under `specs`. Exit `0` means conformance passed,
`1` means a check failed, and `2` means qualification could not run with the
selected prerequisites. Run `./run.sh full` to exercise message passing and
the comparison with the analytic posterior. See the [validation reference](../reference/gnn.md#what-the-validation-checks)
and the [gate overview](gate.md).

Installed-distribution qualification (Git PEP 610 installation provenance, full
tag/Julia GNN-arm acceptance, and hosted release-resource delivery) remains open
under [TO-DO R3](../../TO-DO.md); local explicit-source receipts do not establish
it.
