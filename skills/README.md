# Active Inference Skills in RxInfer

Read [Validate a GNN model](aii-validate-gnn/SKILL.md) before comparing
inference from the [coin-flip specification](../specs/coin_flip.gnn.md).
Then use [Compare inference results](aii-compare-inference/SKILL.md) to
compare the model's inferred Beta posterior with the conjugate calculation.

The [RxInfer walkthrough](../docs/guides/getting_started.md) locates the
example and test. Check the declaration's prior and seed, the run's observation
count and sufficient statistic, and the inferred and analytic means and
standard deviations. Record the declaration and source revision, Julia and
RxInfer versions, numeric tolerance, and both observed summaries. Preserve the
distinction between a GNN parser verdict, an analytic calculation, and
executed RxInfer message passing. See the [repository gate](../docs/guides/gate.md)
and [GNN conformance instructions](../docs/guides/gnn_conformance.md).

## Bundle origin

This portable bundle was generated from [Skills revision 5e8317002b02](https://github.com/ActiveInferenceInstitute/aii-active-inference-skills/tree/5e8317002b02f17a1f5b97f458027e85953b4a7d).
The [install receipt](.aii-skills-install.json) records SHA-256 digests for the exported entry points, references, and license files.
The [catalog selection](repository-selection.json) lists the reviewed upstream revisions and
the scope of retained checks. Read each skill's license alongside the enclosing
project's MIT license.

## Install for an agent

The checked-in skills can be read as Markdown. For agent discovery, export
the same selection from a clean Skills checkout at the pinned revision into
your chosen project. Use Python 3.14 or 3.15 and choose `codex`, `claude`, or `portable` as the target.

```sh
skills_source=/path/to/aii-active-inference-skills
project=/path/to/your-project
target=codex
test "$(git -C "$skills_source" rev-parse HEAD)" = "5e8317002b02f17a1f5b97f458027e85953b4a7d" && \
test -z "$(git -C "$skills_source" status --porcelain)" && \
PYTHONPATH="$skills_source/src" python3 -m aii_skills export \
  --target "$target" --out "$project" --repository ActiveInferenceInstitute/ActInf_RxInfer
```

The selection includes its declared prerequisites. Use the local project
documentation above to choose a fixture and runtime before running the procedure.
