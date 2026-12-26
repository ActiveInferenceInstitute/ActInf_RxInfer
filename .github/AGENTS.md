# CI guidance

Hosted GitHub Actions is currently unavailable for the organization, so this
workflow does not run. The evidence for a change is `./run.sh all` run locally
(see `docs/guides/gate.md`); keep the workflow in step with `run.sh` anyway.

The workflow runs three jobs, and each one runs an arm of `./run.sh` rather than
its own copy of a command:

- `test (julia <version>)` — `./run.sh full`, the `Pkg.test()` suite, on the
  long-term support release (1.10) and on stable.
- `static (lint, docs)` — `./run.sh lint`, then `./run.sh docs`. It uses the
  runner's `python3` and installs nothing.
- `gnn conformance (pinned)` (key `gnn-conformance`) runs `./run.sh gnn` with
  the independently verified release assets. The arm validates the document
  against the parser pinned in `specs/gnn-pin.json` (currently v6.0.0, commit
  `fe5f9cc0`) before calling the producer's shared pin, pointer, and document
  checker. It verifies parser digests, resolves the exact tag, and compares
  the document and parser language versions with the pin. The release assets
  come from the artifact-only commit recorded under `release_resources` in the
  same pin record, distinct from the v6.0.0 source commit; the workflow derives
  their URLs and digests from that record.

Rules:

- `src/spec_reader.jl` must stay dependency free: the conformance job runs it
  with a bare `julia` binary and compares what it reads with the pinned GNN
  parser and the expectations in `scripts/validate_gnn_spec.py`.
- The conformance job installs Python and `uv` through
  `ActiveInferenceInstitute/.github/.github/actions/setup-python-uv@7159e67315330aac8e414aebae0ad1e999a41448`,
  and `./run.sh gnn` provisions the pinned revision (currently v6.0.0, commit
  `fe5f9cc0d`) into `.gate/gnn-runtime`. It is a required check and must not be
  converted into a skip when the runtime cannot be provisioned; an unavailable
  runtime is exit `2`, never a pass.
- The test matrix runs `Pkg.test()`, which resolves dependencies from
  `Project.toml` because `Manifest.toml` is intentionally not committed. A
  failure on either matrix entry is a real failure; do not pin a version to
  hide it.
- Do not add a workflow step that repeats an arm's command. Add an arm to
  `run.sh`, document it in `docs/guides/gate.md`, and call it from the job.
- Actions are pinned by commit. `dependabot.yml` groups `github-actions`
  updates, including the composite action above.
