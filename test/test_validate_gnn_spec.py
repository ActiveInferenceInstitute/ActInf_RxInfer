"""Offline tests for the pin-binding checks in ``scripts/validate_gnn_spec.py``.

Standard library only, and no network: remote transport is stubbed, while local
tag resolution uses a real disposable Git store. Source-admission/process
regressions with actual producer resources live in test_gnn_verification_order.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
COMMIT = "a" * 40
OTHER = "b" * 40


def _load():
    spec = importlib.util.spec_from_file_location(
        "validate_gnn_spec_under_test", ROOT / "scripts" / "validate_gnn_spec.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


vgs = _load()


def _pin(**overrides):
    pin = {
        "repository": "https://example.invalid/Generalized_Notation_Notation",
        "tag": "v9.9.9",
        "commit": COMMIT,
        "language_version": "GNN v1.1",
        "parser_files": {"src/gnn/__init__.py": "0" * 64},
    }
    pin.update(overrides)
    return pin


def _ls_remote(stdout, returncode=0):
    def fake_run(command, **_kwargs):
        return subprocess.CompletedProcess(command, returncode, stdout=stdout, stderr="boom")

    return mock.patch.object(vgs.subprocess, "run", fake_run)


class TagBindingTests(unittest.TestCase):
    def test_offline_is_explicitly_unresolved_and_uses_no_network(self):
        with mock.patch.object(vgs.subprocess, "run", side_effect=AssertionError("network")):
            binding = vgs.tag_binding(_pin())
        self.assertEqual(binding["status"], "unresolvable-offline")
        self.assertIsNone(binding["resolved"])
        self.assertEqual(vgs.tag_failures(binding, _pin()), [])

    def test_remote_prefers_the_peeled_commit_of_an_annotated_tag(self):
        listing = f"{OTHER}\trefs/tags/v9.9.9\n{COMMIT}\trefs/tags/v9.9.9^{{}}\n"
        with _ls_remote(listing):
            binding = vgs.tag_binding(_pin(), remote=True)
        self.assertEqual(binding["status"], "verified")
        self.assertEqual(binding["resolved"], COMMIT)
        self.assertEqual(vgs.tag_failures(binding, _pin()), [])

    def test_prepared_tag_store_requires_the_expected_origin_and_exact_tag(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)

            def git(*args):
                return subprocess.run(
                    ["git", "-C", str(store), "-c", "commit.gpgSign=false",
                     "-c", "tag.gpgSign=false", "-c", "core.hooksPath=/dev/null", *args], stdin=subprocess.DEVNULL,
                    capture_output=True, text=True, check=True, timeout=10,
                ).stdout.strip()

            git("init", "-q")
            git("config", "user.name", "Local gate test")
            git("config", "user.email", "test@example.invalid")
            git("commit", "--allow-empty", "-qm", "Pin fixture")
            git("tag", "-a", "v9.9.9", "-m", "Pinned tag")
            commit = git("rev-parse", "HEAD")
            pin = _pin(commit=commit)
            git("remote", "add", "origin", pin["repository"])
            binding = vgs.tag_binding(pin, store=store)
            self.assertEqual(binding["resolved"], commit)
            self.assertEqual(binding["status"], "verified")
            self.assertEqual(vgs.tag_failures(binding, pin), [])
            self.assertTrue(vgs.tag_failures(binding, _pin()))
            self.assertEqual(
                vgs.tag_binding(_pin(tag="v9.9.8"), store=store)["status"], "unresolvable-offline"
            )
            git("remote", "set-url", "origin", "https://example.invalid/other")
            self.assertEqual(vgs.tag_binding(pin, store=store)["status"], "unresolvable-offline")

    def test_a_tag_resolving_elsewhere_fails_by_name(self):
        with _ls_remote(f"{OTHER}\trefs/tags/v9.9.9\n"):
            binding = vgs.tag_binding(_pin(), remote=True)
        failures = vgs.tag_failures(binding, _pin())
        self.assertEqual(len(failures), 1)
        self.assertTrue(failures[0].startswith(vgs.TAG_COMMIT_MISMATCH))

    def test_look_alike_tags_do_not_match(self):
        with _ls_remote(f"{OTHER}\trefs/tags/v9.9.9-rc1\n"):
            binding = vgs.tag_binding(_pin(), remote=True)
        self.assertEqual(binding["status"], "unresolvable-offline")
        self.assertIn("not listed", binding["detail"])

    def test_a_failed_remote_is_unresolved_never_a_pass(self):
        with _ls_remote("", returncode=128):
            binding = vgs.tag_binding(_pin(), remote=True)
        self.assertEqual(binding["status"], "unresolvable-offline")
        self.assertIn("ls-remote failed", binding["detail"])


class RemoteUrlTests(unittest.TestCase):
    def test_owner_name_pins_become_github_urls(self):
        self.assertEqual(
            vgs.remote_url("ActiveInferenceInstitute/Generalized_Notation_Notation"),
            "https://github.com/ActiveInferenceInstitute/Generalized_Notation_Notation",
        )
        self.assertEqual(vgs.remote_url("https://example.invalid/x"), "https://example.invalid/x")

    def test_ls_remote_receives_the_full_url_for_a_normalized_pin(self):
        seen = []

        def fake_run(command, **_kwargs):
            seen.append(command)
            return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

        with mock.patch.object(vgs.subprocess, "run", fake_run):
            vgs.tag_binding(_pin(repository="Org/Repo"), remote=True)
        self.assertIn("https://github.com/Org/Repo", seen[0])




class LanguageVersionTests(unittest.TestCase):
    def test_normalization(self):
        for text in ("GNN v1.1", "v1.1", "1.1", "GNN v1.1 + flags"):
            self.assertEqual(vgs.normalize_language_version(text), "1.1")
        self.assertIsNone(vgs.normalize_language_version("latest"))

    def test_the_committed_document_matches_the_committed_pin(self):
        spec = (ROOT / "specs" / "coin_flip.gnn.md").read_text(encoding="utf-8")
        pin = json.loads((ROOT / "specs" / "gnn-pin.json").read_text(encoding="utf-8"))
        self.assertEqual(
            vgs.language_version_failures(
                pin, document=vgs.document_language_version(spec), parser="1.1"
            ),
            [],
        )

    def test_document_or_parser_disagreeing_with_the_pin_fails(self):
        failures = vgs.language_version_failures(_pin(), document="1.0", parser="2.0")
        self.assertEqual(len(failures), 2)
        self.assertTrue(all(f.startswith(vgs.LANGUAGE_VERSION_MISMATCH) for f in failures))
        self.assertEqual(
            len(vgs.language_version_failures(_pin(), document="1.1", parser="1.0")), 1
        )

    def test_document_language_version_reads_the_section(self):
        self.assertEqual(
            vgs.document_language_version("## GNNVersionAndFlags\n\nGNN v1.1\n\n## ModelName\n"),
            "1.1",
        )
        self.assertIsNone(vgs.document_language_version("## ModelName\n\nx\n"))



class SpecificationSelectionTests(unittest.TestCase):
    def test_the_pin_and_expectations_cover_both_committed_specifications(self):
        pin = json.loads((ROOT / "specs" / "gnn-pin.json").read_text(encoding="utf-8"))
        self.assertEqual(pin["spec_files"], list(vgs.SPEC_EXPECTATIONS))
        for relative, expectation in vgs.SPEC_EXPECTATIONS.items():
            with self.subTest(spec=relative):
                document = (ROOT / relative).read_text(encoding="utf-8")
                self.assertEqual(
                    vgs.document_language_version(document),
                    vgs.normalize_language_version(pin["language_version"]),
                )
                self.assertIn("## ModelName", document)
                self.assertEqual(expectation.path, relative)
                self.assertIs(vgs.expectation_for(ROOT / relative), expectation)

    def test_selection_defaults_to_the_pin_and_accepts_explicit_specs(self):
        pin = {
            "spec_files": ["specs/coin_flip.gnn.md", "specs/static_perception.gnn.md"]
        }
        self.assertEqual(
            [path.name for path in vgs.spec_selection(argparse.Namespace(specs=None), pin)],
            ["coin_flip.gnn.md", "static_perception.gnn.md"],
        )
        explicit = (ROOT / "specs" / "static_perception.gnn.md").absolute()
        self.assertEqual(
            vgs.spec_selection(argparse.Namespace(specs=[explicit]), pin), [explicit]
        )


class ReleaseResourcePinTests(unittest.TestCase):
    def test_recorded_release_resources_match_the_frozen_adapter(self):
        pin = json.loads((ROOT / "specs" / "gnn-pin.json").read_text(encoding="utf-8"))
        resources = pin["release_resources"]
        source = vgs.source
        self.assertEqual((pin["tag"], pin["commit"]), (source.TAG, source.COMMIT))
        self.assertEqual(resources["commit"], source.RESOURCE_COMMIT)
        self.assertNotEqual(resources["commit"], pin["commit"])
        self.assertEqual(
            resources["bootstrap"],
            {"path": "gnn_bootstrap.py", "sha256": source.BOOTSTRAP_SHA256},
        )
        self.assertEqual(
            resources["source_manifest"],
            {
                "commit": "56024aa2ba7a07864eb9c985df2d23dc1914392d",
                "path": "interop/v6.0.0-fe5f9cc0-source-manifest.json",
                "sha256": source.MANIFEST_SHA256,
            },
        )


if __name__ == "__main__":
    unittest.main()
