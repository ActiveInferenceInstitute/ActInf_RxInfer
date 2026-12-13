"""Stage checked figures for the locked template or inspect its two outputs."""

import argparse
import json
import re
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

import yaml
from coin_checks import PAPER, REPLAY, ROOT, SPEC, check, load, require
from PIL import Image
from pypdf import PdfReader

OUTPUT = ROOT / "output"
NAMES = ("cover", "sequence", "posterior", "predictive", "information")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def sources():
    data = load()
    check(data)
    hashes = json.loads((PAPER / "figures/hashes.json").read_text())
    require(hashes["inputs"] == digest(REPLAY), "Figures refer to an older replay")
    config = yaml.safe_load((PAPER / "config.yaml").read_text())["paper"]
    require(config["cover"]["image"] == "figures/cover.png", "Wrong cover")
    require(
        config["frontmatter"] == [f"front_{name}.md" for name in NAMES[1:]],
        "Wrong graphic order",
    )
    inputs = [
        SPEC,
        REPLAY,
        ROOT / "src/prediction.jl",
        ROOT / "scripts/coin_evidence.jl",
        ROOT / "scripts/illustrate.py",
        ROOT / "scripts/coin_checks.py",
    ]
    provenance = {str(p.relative_to(ROOT)): digest(p) for p in inputs}
    figures = []
    for name in NAMES:
        path = PAPER / "figures" / f"{name}.png"
        require(digest(path) == hashes["images"][name], f"Image changed for {name}")
        if name == "cover":
            alt = config["cover"]["alt"]
        else:
            text = (PAPER / f"front_{name}.md").read_text(encoding="utf-8")
            (alt,) = re.findall(
                r"!\[([^\]]+)\]\(figures/" + name + r"\.png\)\{#fig:" + name + r"\}",
                text,
            )
        require(alt.strip(), f"No accessible description for {name}")
        figures.append(
            {
                "label": f"fig:{name}",
                "filename": path.name,
                "alt_text": alt,
                "png_sha256": digest(path),
                "source_sha256": provenance,
                "generated_by": "scripts/illustrate.py",
            }
        )
    return data, {"schema_version": "rxinfer_coin_figures_v1", "figures": figures}


def stage(data, registry):
    for sub in ("figures", "data"):
        (OUTPUT / sub).mkdir(parents=True, exist_ok=True)
    for entry in registry["figures"]:
        relative = Path("figures") / entry["filename"]
        (OUTPUT / relative).write_bytes((PAPER / relative).read_bytes())
    for path, item in [
        ("data/coin_replay.json", data),
        ("figures/figure_registry.json", registry),
    ]:
        (OUTPUT / path).write_text(json.dumps(item, sort_keys=True, indent=2) + "\n")
    print("Prepared the verified replay, figures and template registry")


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        if tag == "img":
            fields = dict(attrs)
            require(fields.get("alt", "").strip(), "Missing HTML image description")
            self.paths.append(OUTPUT / "web" / unquote(fields["src"]))


def verify(data, registry):
    report = json.loads((OUTPUT / "reports/validation_report.json").read_text())
    require(report["summary"]["all_passed"], "Template validation did not pass")
    require(not report["summary"]["figure_issues_count"], "Template flagged a figure")
    require(
        json.loads((OUTPUT / "data/coin_replay.json").read_text()) == data,
        "The staged replay differs from the source",
    )
    require(
        json.loads((OUTPUT / "figures/figure_registry.json").read_text()) == registry,
        "The figure registry is stale",
    )
    reader = Reader()
    reader.feed((OUTPUT / "web/index.html").read_text(encoding="utf-8"))
    (pdf,) = (OUTPUT / "pdf").glob("*_combined.pdf")
    pages = PdfReader(pdf, strict=True).pages
    require(len(pages) >= 7, "Expected the complete manuscript")
    for i, (entry, path) in enumerate(
        zip(registry["figures"], reader.paths, strict=True)
    ):
        require(
            digest(path) == entry["png_sha256"],
            f"HTML image mismatch on {entry['label']}",
        )
        (embedded,) = pages[i].images
        with Image.open(path) as png:
            require(
                embedded.image.size == png.size
                and embedded.image.convert("RGB").tobytes()
                == png.convert("RGB").tobytes(),
                f"PDF image mismatch on page {i + 1}",
            )
        print(f"Matched page {i + 1} and HTML to {entry['filename']}")
    require(
        "Contents" in pages[5].extract_text() and "Abstract" in pages[6].extract_text(),
        "The contents and abstract must follow the five opening images",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["stage", "verify"])
    args = parser.parse_args()
    (stage if args.action == "stage" else verify)(*sources())
