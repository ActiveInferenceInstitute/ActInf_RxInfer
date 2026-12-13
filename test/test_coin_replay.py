"""The paper's payload and image order stay bound to the declared Julia replay."""

import json
import unittest
from copy import deepcopy
from hashlib import sha256

from scripts.coin_checks import PAPER, check, load


class CoinReplayTests(unittest.TestCase):
    def test_full_payload(self):
        check(load())

    def test_altered_data_are_rejected(self):
        baseline = load()
        for field in ("successes", "seed", "bias"):
            changed = deepcopy(baseline)
            changed[field] += 1
            with self.subTest(field=field), self.assertRaises(ValueError):
                check(changed)
        for field in ("gains", "posterior", "predictive", "inferred", "analytic"):
            changed = deepcopy(baseline)
            changed[field][-1] += 0.001
            with self.subTest(field=field), self.assertRaises(ValueError):
                check(changed)

    def test_figure_manifest(self):
        figures = PAPER / "figures"
        names = ("cover", "sequence", "posterior", "predictive", "information")
        data = json.loads((figures / "hashes.json").read_text())
        self.assertEqual(
            data["inputs"],
            sha256((PAPER / "coin_replay.toml").read_bytes()).hexdigest(),
        )
        self.assertEqual(set(data["images"]), set(names))
        self.assertEqual(len(set(data["images"].values())), len(names))
        config = (PAPER / "config.yaml").read_text()
        self.assertIn("image: figures/cover.png", config)
        modules = [
            x.strip()[2:]
            for x in config.splitlines()
            if x.strip().startswith("- front_")
        ]
        self.assertEqual(modules, [f"front_{name}.md" for name in names[1:]])
        for name in names:
            image = figures / f"{name}.png"
            self.assertEqual(
                sha256(image.read_bytes()).hexdigest(), data["images"][name]
            )
            if name != "cover":
                text = (PAPER / f"front_{name}.md").read_text()
                self.assertEqual(text.count("!["), 1)
                self.assertIn(f"](figures/{name}.png)", text)
