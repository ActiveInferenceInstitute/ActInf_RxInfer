# `docs/_generated/`

Machine-owned measurement records. Every file here is written by a script and
checked by the `docs` arm, so a hand edit is a test failure rather than a silent
change.

| File | Producer | Refresh | Verify |
| --- | --- | --- | --- |
| `gate-receipt.json` | [`scripts/gate_report.py`](../../scripts/gate_report.py) | `./run.sh measure` | `./run.sh docs` |
| `gate.md` | [`scripts/gate_report.py`](../../scripts/gate_report.py) | `./run.sh measure` | `./run.sh docs` |

The receipt is the measurement. The table compares the recorded GNN version
and source commit with the [current pin](../../specs/gnn-pin.json). After a
pin change, `./run.sh measure --render` refreshes that comparison while keeping
the original receipt intact. Only `./run.sh measure` runs the arms again.
See [measurement provenance](../guides/gate.md#measurement-provenance).

Measured numbers belong here, not in prose: link [`gate.md`](gate.md) and let
the script state the wall times.
