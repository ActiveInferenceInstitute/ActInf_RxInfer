# Gate

Run [`./run.sh`](../../run.sh) from the repository root. The
[CI workflow](../../.github/workflows/ci.yml) calls the same arms. Run an
individual arm to check only the surface you changed.

Hosted GitHub Actions is currently unavailable for the Active Inference Institute organization, so the workflow does not run; the local `./run.sh all` gate (lint, full, docs, gnn) is the evidence for a change, reported arm by arm.

```sh
./run.sh            # default arm: lint, then fast
./run.sh all        # lint, full, docs, gnn
```

`./run.sh --help` prints the arm list and the environment variables. The
measurements for this host live in [the generated record](../_generated/gate.md);
do not copy numbers from it into prose, and do not edit it by hand.

## Arms

| Arm | Command | What it proves | Needs |
| --- | --- | --- | --- |
| `lint` | `python3 scripts/lint.py` | Every tracked and untracked-but-not-ignored `.jl` file parses, every `.py` file compiles, every `.json` file is valid JSON, and every `.sh` file passes `bash -n` and carries the executable bit. | `julia`, `python3`, `bash` |
| `fast` | `ACTINF_RXINFER_TEST_ARM=fast julia --project=. --startup-file=no test/runtests.jl` | The declared GNN models, the reader's error paths, and reproducible data generation. The three testsets that start RxInfer message passing (two coin-flip, one static-perception) are reported as deferred. | `julia` with the project instantiated |
| `full` | `ACTINF_RXINFER_TEST_ARM=full julia --project=. --startup-file=no -e 'using Pkg; Pkg.test()'` | Every testset, through the package's `test` target, even when the caller exports `ACTINF_RXINFER_TEST_ARM=fast`. This is the command CI runs on both Julia versions. | `julia` |
| `docs` | `python3 scripts/check_links.py` then `python3 scripts/gate_report.py --check` | Relative Markdown links resolve, `#fragment` targets exist, `docs/index.md` links every documentation page, `docs/documentation-index.md` lists every long-lived page, and the generated table matches its receipt and the GNN pin comparison. External URLs are not fetched. | `python3` |
| `gnn` | `./run.sh gnn` (sole implementation of model conformance, rendering, standalone producer checking and regressions) | Checked bootstrap and complete exact-pin manifest; guarded imports/verdicts and exit revalidation; genuine installed Git origin or explicitly labeled source artifact; tag binding; unchanged model/reader agreement for both documents; byte-identical re-render of the static-perception script | Selected parser runtime/dependencies, both reviewed resources, Julia reader, and prepared tag store or admitted remote lookup |
| `measure` | `python3 scripts/gate_report.py` | Times every arm once and rewrites `docs/_generated/gate.md` from `docs/_generated/gate-receipt.json`. | Everything the arms need |

There is no `types` arm: this is a Julia repository with no static type checker
and no formatter configured, so `test/runtests.jl` and `scripts/lint.py` are the
checked contract. Add a `types` arm only together with the checker it runs.

## Measurement provenance

The [measurement receipt](../_generated/gate-receipt.json) records the parser
that ran. The [table](../_generated/gate.md) compares the measured version and
full source commit with the top-level tag and commit in
[the pin](../../specs/gnn-pin.json). A tag can stay the same while its commit
changes. When either field differs, the table labels the GNN pass as historical
and `./run.sh docs` reports that the current pin has no measurement in this
receipt. A successful documentation check verifies the comparison only.

After a pin change, `./run.sh measure --render` rebuilds the table from the
saved receipt without running an arm or rewriting any measurements. To obtain
fresh evidence, prepare the [GNN inputs](gnn_conformance.md#prepare-the-shared-inputs)
and run `./run.sh measure`. New successful GNN measurements require a matching
parser identity from the validator's JSON output. The recorded origin distinguishes
an explicit source tree from a verified installation.

## Numerical and illustration checks

The existing Python discovery step in the GNN arm also runs
[the coin replay tests](../../test/test_coin_replay.py). They check the
specification digest, conjugate summaries, count probabilities, information
values, image digests and opening order. Python 3.11 or later supplies the
TOML reader. These tests use no plotting dependencies. The
[paper workflow](../manuscript/README.md) covers regenerating the graphics,
checking the exact Julia environment and comparing PDF and HTML pixels.

## The fast arm

The suite marks its message-passing testsets as expensive. The `fast` arm sets
`ACTINF_RXINFER_TEST_ARM=fast`, and `test/runtests.jl` reports those testsets as
deferred instead of running them. The `full` arm explicitly sets
`ACTINF_RXINFER_TEST_ARM=full`, overriding an inherited `fast` value, so CI
runs everything. Direct test-suite invocation accepts `fast` and `full`
(the default); any other value is an error.

## GNN arm environments

The [GNN conformance guide](gnn_conformance.md) covers the verified release
files, installed and source modes, the offline tag store, and receipt exit
codes. The `gnn-conformance` job downloads and verifies the same inputs before
calling the gate. [`specs/gnn-pin.json`](../../specs/gnn-pin.json) records the
v6.0.0 parser source commit separately from the two `release_resources`
commits: the artifact-only root commit for the bootstrap and a different
commit for the complete manifest of the pinned parser. The workflow derives
each download URL and SHA-256 check from that record; the gate also checks both
files against independently frozen digests.

Installed-distribution qualification (Git PEP 610 installation provenance, full
tag/Julia GNN-arm acceptance, and hosted release-resource delivery) remains open
under [TO-DO R3](../../TO-DO.md); local explicit-source receipts do not establish
it.

## CI mapping

The jobs below are defined but do not run while hosted GitHub Actions is
unavailable for the organization; run the same arms locally with `./run.sh all`.

| Job key | Display name | Runs |
| --- | --- | --- |
| `test` | `test (julia <version>)` | `./run.sh full` on Julia 1.10 and on stable |
| `static` | `static (lint, docs)` | `./run.sh lint`, then `./run.sh docs` |
| `gnn-conformance` | `gnn conformance (pinned)` | `./run.sh gnn` with the pinned runtime and verified release assets |

The `static` job uses the runner's `python3`. The `gnn-conformance` job
installs Python and `uv` through
`ActiveInferenceInstitute/.github/.github/actions/setup-python-uv@7159e67315330aac8e414aebae0ad1e999a41448`,
pinned by commit. Record local and hosted results with the revision and arm
that actually ran.

## Failure propagation

An arm fails if any command in it fails. The dispatcher runs an arm in a tested
context (`run_arm "$arm" || status=$?`), and Bash suppresses `set -e` for a
whole function in that context, so an arm must chain its subcommands explicitly
(`a && b`, or `provision || return $?`) instead of relying on errexit. A command
that succeeds after a failed one must never decide the arm's status: the `docs`
arm returns nonzero as soon as `scripts/check_links.py` fails, and `all` stops at
the first failing arm.

Provisioning invalidates the old success marker before mutating the runtime.
Creation, installation, marker staging and marker publication failures return
nonzero; none may leave a successful marker for a partially changed runtime.
A matching existing runtime is reused without reinstalling. A new marker is
published atomically only after provisioning succeeds.

`python3 -m unittest discover -s test -p test_run_gate.py` exercises these
dispatcher and cache transitions with controlled executables. It does not
qualify Julia inference or an installed GNN parser; use their real arms for that.

## Environment variables

| Variable | Used by | Meaning |
| --- | --- | --- |
| `JULIA_BIN` | all Julia arms, `gnn` | Julia interpreter (default `julia`) |
| `PYTHON` | `lint`, `docs`, `gnn`, `measure` | Python 3 interpreter (default `python3`) |
| `GNN_RUNTIME_PYTHON` | `gnn` | Selected parser interpreter; required explicitly in source mode |
| `GNN_TAG_STORE` | `gnn` | Prepared Git store holding the pinned tag, used instead of a live upstream lookup (offline run) |
| `GNN_BOOTSTRAP` | `gnn` | Independently reviewed bootstrap; fixed digest in `scripts/gnn_source.py` |
| `GNN_SOURCE_MANIFEST` | `gnn` | Independent complete v6.0.0 package manifest; fixed digest in the adapter |
| `GNN_ORIGIN_MODE` | `gnn` | `installed` (default) or explicitly selected `source`; never automatic fallback |
| `GNN_PACKAGE_ROOT` | `gnn` | Expected `gnn` directory; required in source mode |
| `ACTINF_GATE_DIR` | `gnn` | Where a provisioned runtime is cached (default `.gate`, ignored by Git) |
