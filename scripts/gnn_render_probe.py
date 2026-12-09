"""Render one document with GNN's RxInfer.jl renderer inside the producer's
qualified source lifetime.

Run with the selected runtime and ``-P``. ``GNN_BOOTSTRAP`` and
``GNN_SOURCE_MANIFEST`` select independently reviewed, digest-bound producer
resources; the renderer is imported only after admission and the package is
revalidated on scope exit. Importing this consumer module imports no GNN.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
_source_spec = importlib.util.spec_from_file_location(
    "actinf_rxinfer_gnn_source", ROOT / "scripts" / "gnn_source.py"
)
source = importlib.util.module_from_spec(_source_spec)
sys.modules[_source_spec.name] = source
_source_spec.loader.exec_module(source)


def render(
    spec: Path, output: Path, *, admission: argparse.Namespace
) -> dict[str, Any]:
    """Render ``spec`` to ``output`` and return JSON data only."""

    output.parent.mkdir(parents=True, exist_ok=True)
    with source.qualified_runtime(admission) as qualification:
        from gnn.render.rxinfer.rxinfer_renderer import RxInferRenderer

        renderer = RxInferRenderer({})
        ok, message = renderer.render_file(spec, output)
        if not ok:
            raise source.Unavailable(f"renderer refused {spec.name}: {message}")
        module = str(__import__("gnn").__file__)
    return {
        "ok": True,
        "message": message,
        "gnn_module": module,
        "source_qualification": qualification,
    }


def main(argv: list[str] | None = None) -> int:
    """Render one specification and print the JSON report."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pin", type=Path, default=source.PIN_PATH)
    source.add_arguments(parser)
    args = parser.parse_args(argv)
    try:
        payload = render(args.spec, args.output, admission=args)
    except source.Unavailable as exc:
        print(f"gnn render not run: {exc}", file=sys.stderr)
        return 2
    sys.stdout.write(json.dumps(payload, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
