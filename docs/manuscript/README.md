# A Beta–Bernoulli Reference Check for RxInfer and Generalized Notation Notation

**Daniel Ari Friedman**

Active Inference Institute

## Illustrated reading order

The [cover](figures/cover.png) shows the recorded sequence in reading order.
A filled circle represents a success and an open square a failure. The
dashed vertical line marks the posterior mean. The central interval is a
posterior probability statement conditional on the recorded data.

| PDF page | Graphical abstract | Comparison |
|---|---|---|
| 2 | [Reversing the sequence](front_sequence.md) | Prefix estimates and the common endpoint |
| 3 | [Checking the inferred bias](front_posterior.md) | RxInfer summaries and conjugate values |
| 4 | [Predicting a count](front_predictive.md) | Shared uncertain bias and a fixed mean bias |
| 5 | [Measuring expected gain](front_information.md) | Total information and information per toss |

## Source

- [Abstract](00_abstract.md)
- [Model and analytic prediction](01_model.md)
- [Executable example and evidence](02_evidence.md)
- [Interpretation and replay limits](03_scope.md)
- [References](99_references.md)

The [render configuration](config.yaml) enables PDF and HTML. The [bibliography](references.bib) records the sources cited in the text. The [preamble](preamble.md) supplies PDF typesetting.

## Replay the numbers

The [retained replay](coin_replay.toml) contains the specification digest,
the ordered tosses, posterior summaries, predictive count probabilities,
information values and runtime versions. The
[Julia example](../reference/prediction.md) explains the forecast. After
[instantiating the project](../guides/getting_started.md), run the replay
check from the checkout root.

```sh
julia --project=. --startup-file=no scripts/coin_evidence.jl --check
```

The comparison is exact, including package versions. A changed version can
affect the random sequence or numerical rounding. For an intentional refresh,
inspect those differences before running the same command without `--check`
to replace the replay. Regenerate the plates in the pinned template environment
with `scripts/illustrate.py` and review the [figure hashes](figures/hashes.json).
The `--check` mode compares PNG bytes and depends on fonts and rasterizer versions.

## Render and validate

Use a clean checkout of this repository and a separate checkout of the
[pinned docxology template](https://github.com/docxology/template/tree/87704feae0a4490ef7dad9c931d268e8c30273c2).
Install Git, uv, Node.js with npm, Pandoc, pandoc-crossref, XeLaTeX, BibTeX and the dependencies in the
[template setup guide](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/docs/guides/startup-and-setup.md).
Run from the source checkout root.

```bash
slug=ActInf_RxInfer
source_root="$(pwd -P)"
revision="$(git rev-parse HEAD)"
renderer_checkout="$(mktemp -d)/template"
git clone --filter=blob:none --no-checkout https://github.com/docxology/template.git "$renderer_checkout"
git -C "$renderer_checkout" sparse-checkout set infrastructure scripts projects
git -C "$renderer_checkout" checkout --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
cd "$renderer_checkout"
uv sync --locked
npm ci --ignore-scripts --no-audit --no-fund
mkdir -p projects/working
source_checkout="$renderer_checkout/projects/working/$slug"
git clone --no-checkout --no-hardlinks "$source_root" "$source_checkout"
git -C "$source_checkout" checkout --detach "$revision"
"$renderer_checkout/.venv/bin/python" "$source_checkout/scripts/illustrate.py" --check
"$renderer_checkout/.venv/bin/python" "$source_checkout/scripts/paper.py" stage
uv run --no-sync python scripts/pipeline/stage_03_render.py --project "working/$slug"
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project "working/$slug"
"$renderer_checkout/.venv/bin/python" "$source_checkout/scripts/paper.py" verify
```

The staging command checks the retained numerical replay and PNG digests
before writing the template figure registry. The final check compares the
ordered image pixels in PDF and the exact image bytes in HTML with the
committed source assets, then checks the contents and abstract pages.

Check `output/pdf/` and `output/web/` in `$source_checkout` for the assembled
paper. The validation verdict and provenance are recorded in `output/reports/`.

## Reading the equations offline

The renderer installs local math assets beneath its project directory. Stage
the committed revision inside the template checkout as shown above. A
symbolic link to a source directory outside that checkout fails the asset
path check. Keep the full `output/web/` directory together. Serve it on the loopback
interface to load the locally bundled MathJax scripts and fonts, then open
[the local edition](http://127.0.0.1:8000/) in a browser.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory "$source_checkout/output/web"
```

The PDF and HTML use the same numbered displays. To cite a particular
formula, use the stable `eq:` identifier on its Markdown display. The
printed number can change when a section moves.
