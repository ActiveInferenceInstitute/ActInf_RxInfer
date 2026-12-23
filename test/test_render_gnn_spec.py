"""The rendered provenance header names the tag supplied by the pin, not a literal."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_renderer():
    path = ROOT / "scripts" / "render_gnn_spec.py"
    spec = importlib.util.spec_from_file_location("actinf_render_gnn_spec", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ProvenanceHeaderTest(unittest.TestCase):
    def test_header_uses_the_supplied_pin_tag(self):
        module = _load_renderer()
        header = module.provenance_header(
            ROOT / "specs" / "coin_flip.gnn.md", "0123456789abcdef", "a" * 64, "v9.9.9"
        )
        self.assertIn("Generalized_Notation_Notation 0123456789abcdef (v9.9.9).", header)
        self.assertNotIn("v6.0.0", header)


if __name__ == "__main__":
    unittest.main()
