# Interpretation and replay limits

The agreement is a controlled check of the model definition, data plumbing, and inference on a conjugate case. The example performs posterior inference and uses no preference function, policy search, action selection, or environmental feedback. More complex Active Inference models require separate demonstrations for those components.

For a replay, record the checkout revision, the Julia version, and resolved package versions, then run the example and the full gate arm. `Project.toml` constrains dependency versions, while the repository intentionally omits a committed Julia manifest. The example's recorded environment is evidence for that run. Fresh package resolution can choose other compatible versions.
