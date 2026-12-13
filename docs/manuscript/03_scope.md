# Interpretation and replay limits

The agreement is a controlled check of the model definition, data plumbing, and inference on a conjugate case. The demonstration performs posterior inference and computes the information available in prospective batches. The cost criterion is an analytic consequence. No action selection or environmental feedback is implemented. More complex Active Inference models require separate demonstrations for those components.

For a replay, record the checkout revision, the Julia version, and resolved package versions, then run the example and the full gate arm. `Project.toml` constrains dependency versions, while the repository intentionally omits a committed Julia manifest. The example's recorded environment is evidence for that run. Fresh package resolution can choose other compatible versions.

The illustrations use the retained sequence and posterior summaries exported
by `scripts/coin_evidence.jl`. The export records the specification digest
and Julia, RxInfer and Distributions versions. Reversing the sequence
illustrates exchangeability without adding data. The batch forecasts
integrate possible future outcomes analytically. No future observations
were collected. Expected information here quantifies learning about one
latent bias under a fixed experiment. A policy comparison would require
alternative interventions and their observation models.
