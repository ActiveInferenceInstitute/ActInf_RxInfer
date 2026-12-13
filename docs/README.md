# `docs/`

The [documentation hub](index.md) and [flat index](documentation-index.md)
route to the long-lived pages.

- [Guides](guides/README.md) for running the Julia example and the local gates.
- [Reference](reference/README.md) for the model declaration and Julia reader.

Machine-generated records live in [`_generated/`](_generated/README.md); the
measured gate numbers are in [`_generated/gate.md`](_generated/gate.md).

Authoring rules for this directory are in [`AGENTS.md`](AGENTS.md).

## Manuscript

- [Manuscript source and rendering](manuscript/README.md)

## How does the shared coin bias affect the next batch?

Start with the prior and sufficient statistic in the
[coin model](manuscript/01_model.md). Compare the
[replay evidence](manuscript/02_evidence.md) with the independent Beta update. For the
next batch, integrate over the same uncertain bias for every toss. Substituting the
posterior mean into a binomial law discards variation between possible biases.
