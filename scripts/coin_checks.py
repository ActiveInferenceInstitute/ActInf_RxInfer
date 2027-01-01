"""Check this paper's positive-integer Beta fixture without Julia or plotting."""

from hashlib import sha256
from math import comb, fsum, isclose, log, sqrt
from pathlib import Path

import tomllib

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs" / "manuscript"
REPLAY = PAPER / "coin_replay.toml"
SPEC = ROOT / "specs" / "coin_flip.gnn.md"


def load():
    return tomllib.loads(REPLAY.read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def count_mass(a, b, m):
    """Beta-binomial probabilities from integer combinations."""
    normalizer = comb(a + b + m - 1, m)
    return [
        comb(a + k - 1, k) * comb(b + m - k - 1, m - k) / normalizer
        for k in range(m + 1)
    ]


def count_information(a, b, m):
    """Use sequence entropy minus conditional entropy, independently of Beta KL."""

    def harmonic(n):
        return fsum(1 / j for j in range(1, n + 1))

    masses = count_mass(a, b, m)
    # Conditional on the count, every order of the successes is equally likely.
    entropy = fsum(p * (log(comb(m, k)) - log(p)) for k, p in enumerate(masses))
    conditional = harmonic(a + b) - (a * harmonic(a) + b * harmonic(b)) / (a + b)
    return entropy - m * conditional


def compare(values, expected, message, *, atol=2e-10):
    require(
        len(values) == len(expected)
        and all(
            isclose(x, y, rel_tol=2e-10, abs_tol=atol)
            for x, y in zip(values, expected, strict=True)
        ),
        message,
    )


def check(row):
    """Validate the fixed replay and the count and information identities."""
    require(
        row["schema"] == 1
        and row["spec_sha256"] == sha256(SPEC.read_bytes()).hexdigest(),
        "Model changed. Rerun the Julia evidence export.",
    )
    # Check the literal inputs in the bound fixture. The Julia reader owns the grammar.
    source = SPEC.read_text(encoding="utf-8")
    a, b = row["prior"]
    for key, value in (
        ("a", a),
        ("b", b),
        ("n_observations", row["count"]),
        ("theta_true", row["bias"]),
        ("seed", row["seed"]),
    ):
        require(
            key + "={(" + str(value) + ")}" in source.splitlines(), f"Changed {key}"
        )
    y = row["observations"]
    require(
        set(y) <= {"0", "1"}
        and len(y) == row["count"]
        and y.count("1") == row["successes"],
        "Invalid replay sequence",
    )
    require(
        all(v > 0 and v.is_integer() for v in (a, b)), "Need positive integer shapes"
    )
    a, b = int(a) + y.count("1"), int(b) + y.count("0")
    require(row["posterior"] == [a, b], "Posterior does not match the observed counts")
    mean = a / (a + b)
    sd = sqrt(mean * (1 - mean) / (a + b + 1))
    compare(row["analytic"][:2], [mean, sd], "Wrong moments")
    compare(row["inferred"], row["analytic"], "RxInfer disagrees with conjugacy")
    # An integer-shape Beta CDF is the tail of a binomial with a+b-1 trials.
    n = a + b - 1
    tails = [
        fsum(comb(n, j) * x**j * (1 - x) ** (n - j) for j in range(a, n + 1))
        for x in row["analytic"][2:]
    ]
    compare(tails, [0.025, 0.975], "Incorrect equal-tail quantiles")
    m = row["horizon"]
    require(type(m) is int and m > 1, "Expected a multi-toss forecast")
    compare(
        row["predictive"], count_mass(a, b, m), "Wrong predictive count law", atol=0
    )
    sizes = row["sizes"]
    require(
        sorted(set(sizes)) == sizes and sizes[0] == 1 and m in sizes,
        "Expected distinct increasing batch sizes",
    )
    compare(
        row["gains"],
        [count_information(a, b, k) for k in sizes],
        "Expected KL does not match entropy reduction",
    )
