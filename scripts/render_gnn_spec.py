"""Render a committed GNN document to RxInfer.jl and check it for drift.

The renderer itself runs in the selected pinned runtime through
``scripts/gnn_render_probe.py``, after the producer's digest-bound source
admission; the host Python process never imports ``gnn``. This adapter adds the
deterministic provenance header (source pin commit and specification SHA-256)
and either writes the committed artifact or fails when a fresh render differs
from it byte for byte.

Exit codes: 0 rendered/unchanged, 1 drift, 2 admission, runtime or renderer
failure.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "scripts" / "gnn_render_probe.py"
_source_spec = importlib.util.spec_from_file_location(
    "actinf_rxinfer_gnn_source", ROOT / "scripts" / "gnn_source.py"
)
source = importlib.util.module_from_spec(_source_spec)
sys.modules[_source_spec.name] = source
_source_spec.loader.exec_module(source)

HEADER_RULE = "# " + "-" * 75


def _display(path: Path) -> str:
    """Return a repository-relative path so the header is host independent."""

    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def provenance_header(spec: Path, commit: str, digest: str, tag: str) -> str:
    """Return the deterministic header inserted after the shebang line."""

    return "\n".join(
        (
            HEADER_RULE,
            f"# Rendered from {_display(spec)} by GNN's RxInfer.jl renderer.",
            f"# Source pin: Generalized_Notation_Notation {commit} ({tag}).",
            f"# Specification SHA-256: {digest}",
            f"# Render: python -P scripts/gnn_render_probe.py --spec {_display(spec)}",
            "# Drift check: ./run.sh gnn re-renders this file and fails on any change.",
            HEADER_RULE,
        )
    )


def with_header(rendered: str, header: str) -> str:
    """Insert ``header`` after a leading shebang, or at the top without one."""

    lines = rendered.splitlines(keepends=True)
    if lines and lines[0].startswith("#!"):
        return lines[0] + header + "\n" + "".join(lines[1:])
    return header + "\n" + rendered


def render(*, spec: Path, admission: argparse.Namespace) -> dict[str, Any]:
    """Render through the admitted runtime and return the final text."""

    spec_bytes = spec.read_bytes()
    digest = hashlib.sha256(spec_bytes).hexdigest()
    pin = json.loads(admission.pin.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="actinf-rxinfer-render-") as directory:
        raw = Path(directory) / "rendered.jl"
        command = [
            admission.gnn_runtime,
            "-P",
            str(PROBE),
            "--spec", str(spec.absolute()),
            "--pin", str(admission.pin.absolute()),
            "--output", str(raw),
            *source.command_arguments(admission),
        ]
        completed = subprocess.run(
            command, stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False
        )
        if completed.returncode != 0:
            raise source.Unavailable(
                (completed.stderr or completed.stdout).strip()
                or "the render probe produced no report"
            )
        try:
            report = json.loads(completed.stdout)
        except ValueError as exc:
            raise source.Unavailable(f"the render probe printed no JSON report: {exc}") from exc
        qualification = report["source_qualification"]
        if not (
            report.get("ok") is True
            and qualification.get("status") == "qualified"
            and qualification.get("imports_verified") is True
            and qualification.get("preimport") is True
            and qualification.get("commit") == pin["commit"] == source.COMMIT
        ):
            raise source.Unavailable("the render probe did not complete source qualification")
        rendered = raw.read_text(encoding="utf-8")
    header = provenance_header(spec, qualification["commit"], digest, pin["tag"])
    return {"text": with_header(rendered, header), "header": header, "digest": digest}


def main(argv: list[str] | None = None) -> int:
    """Write or drift-check the committed render of one specification."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--gnn-runtime",
        default=os.environ.get("GNN_RUNTIME_PYTHON"),
        help="interpreter with the pinned GNN distribution installed",
    )
    parser.add_argument(
        "--spec", type=Path, default=ROOT / "specs" / "static_perception.gnn.md"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "examples" / "generated" / "static_perception.jl",
    )
    parser.add_argument("--pin", type=Path, default=source.PIN_PATH)
    parser.add_argument(
        "--check",
        action="store_true",
        help="compare with the committed file instead of writing it",
    )
    source.add_arguments(parser)
    args = parser.parse_args(argv)

    if not args.gnn_runtime:
        print(
            "gnn render not run: supply --gnn-runtime/GNN_RUNTIME_PYTHON",
            file=sys.stderr,
        )
        return 2
    try:
        result = render(spec=args.spec, admission=args)
    except (source.Unavailable, OSError, ValueError) as exc:
        print(f"gnn render not run: {exc}", file=sys.stderr)
        return 2

    if args.check:
        try:
            committed = args.output.read_text(encoding="utf-8")
        except OSError as exc:
            print(f"gnn render drift: cannot read {args.output}: {exc}", file=sys.stderr)
            return 1
        if committed != result["text"]:
            print(
                f"gnn render drift: {args.output} differs from a fresh render of "
                f"{args.spec}; re-render and commit the result",
                file=sys.stderr,
            )
            return 1
        print(
            f"gnn render reproduced: {args.output} is byte-identical to a fresh render "
            f"of {args.spec} (spec sha256 {result['digest']})"
        )
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(result["text"], encoding="utf-8")
    print(f"gnn render wrote {args.output} (spec sha256 {result['digest']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
