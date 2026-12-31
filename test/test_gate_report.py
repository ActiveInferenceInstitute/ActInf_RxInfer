"""Offline checks of report provenance. No arm, parser or Julia invocation."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import gate_report as report


class GateReportTest(unittest.TestCase):
    def setUp(self):
        self.pin = json.loads(report.PIN.read_text(encoding="utf-8"))
        self.facts = {
            "version": self.pin["tag"].removeprefix("v"),
            "commit": self.pin["commit"],
        }
        self.arm = {
            "arm": "gnn", "command": "./run.sh gnn", "exit": 0,
            "seconds": 0.0, "gnn": self.facts,
        }
        self.receipt = {
            "schema": report.SCHEMA,
            "recorded": "2026-01-01T00:00:00Z",
            "host": {
                "system": "test", "machine": "test", "julia": None,
                "python": "3.12", "uv": None,
            },
            "repository": {"commit": "a" * 40, "dirty": False},
            "arms": [self.arm],
        }
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        root = Path(work.name)
        paths = patch.multiple(
            report, PIN=root / "pin.json", TABLE=root / "gate.md", RECEIPT=root / "receipt.json",
        )
        paths.start()
        self.addCleanup(paths.stop)
        report.PIN.write_text(json.dumps(self.pin), encoding="utf-8")
        report.write_receipt(self.receipt)

    def invoke(self, option):
        output = io.StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            status = report.main([option])
        return status, output.getvalue()

    def test_repin_detected_even_with_same_tag_and_short_commit(self):
        self.assertEqual(self.invoke("--check")[0], 0)
        original = report.RECEIPT.read_bytes()
        old = self.pin["commit"]
        self.pin["commit"] = old[:-1] + ("0" if old[-1] != "0" else "1")
        report.PIN.write_text(json.dumps(self.pin), encoding="utf-8")
        self.assertEqual(self.invoke("--check")[0], 1)
        self.assertEqual(self.invoke("--render")[0], 0)
        self.assertEqual(report.RECEIPT.read_bytes(), original)
        table = report.TABLE.read_text(encoding="utf-8")
        self.assertIn("historical pass", table)
        self.assertIn(old, table)
        self.assertIn(self.pin["commit"], table)
        status, output = self.invoke("--check")
        self.assertEqual(status, 0)
        self.assertIn("historical GNN result", output)
        report.TABLE.write_text(table.replace("historical pass", "pass"), encoding="utf-8")
        self.assertEqual(self.invoke("--check")[0], 1)

    def test_version_changes_and_missing_identity(self):
        self.pin["tag"] += "-revision"
        report.PIN.write_text(json.dumps(self.pin), encoding="utf-8")
        self.assertEqual(self.invoke("--check")[0], 1)
        for key in ("version", "commit"):
            with self.subTest(key=key):
                facts = dict(self.facts)
                del facts[key]
                with self.assertRaisesRegex(ValueError, "parser version and commit"):
                    report.historical_gnn([dict(self.arm, gnn=facts)])

    def test_incomplete_measurement_does_not_replace_the_receipt(self):
        original = report.RECEIPT.read_bytes()
        self.arm.pop("gnn")
        with self.assertRaisesRegex(ValueError, "parser version and commit"):
            report.write_receipt(self.receipt)
        self.assertEqual(report.RECEIPT.read_bytes(), original)

    def test_partial_measurement_without_gnn_needs_no_parser_input(self):
        self.receipt["arms"] = [dict(arm="lint", command="./run.sh lint", seconds=0.0, exit=0)]
        with patch.object(report, "PIN", report.PIN.with_name("absent.json")):
            report.write_receipt(self.receipt)
            self.assertEqual(self.invoke("--check")[0], 0)

    def test_unavailable_is_not_a_passing_measurement(self):
        self.arm.pop("gnn")
        self.arm["exit"] = 2
        table = report.render(self.receipt)
        self.assertIn("not run (exit 2)", table)
        self.assertNotIn("pass", table)
        self.assertNotIn("historical", table)

    def test_only_validator_identity_is_used(self):
        other = json.dumps(self.pin["release_resources"])
        self.assertFalse(report.gnn_facts(other))
        for kind in ("explicit-source", "installed-vcs"):
            source = {
                "status": "qualified", "ok": True, "imports_verified": True,
                "origin": {"kind": kind, "vcs_verified": kind == "installed-vcs"},
                "commit": self.pin["commit"],
            }
            line = json.dumps({
                "ok": True, "gnn_version": self.facts["version"], "source_qualification": source,
            })
            self.assertEqual(report.gnn_facts(other + "\n" + line), dict(self.facts, origin=kind))
            self.assertFalse(report.gnn_facts(line + "\n" + line))
            incomplete = json.loads(line)
            incomplete["source_qualification"]["imports_verified"] = False
            self.assertFalse(report.gnn_facts(json.dumps(incomplete)))
            self.arm["gnn"] = dict(self.facts, origin=kind)
            self.assertIn(kind, report.render(self.receipt))
