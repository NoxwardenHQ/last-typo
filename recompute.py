"""Recompute every share and interval in the report from data/totals.json. Standard library only.

    python3 recompute.py

For a group of authors, author i having n_i words and e_i listed misspellings, totals.json holds the sums of n, e, n*n, n*e and e*e.
That is enough to get back the rate and its variance clustered by author, without publishing anything about one author.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).parent
TOTALS = json.loads((HERE / "data" / "totals.json").read_text())
BEFORE = [str(y) for y in range(2016, 2022)]
AFTER = [str(y) for y in range(2022, 2027)]


def rate(cell):
    """Misspellings per word, and the variance of that rate clustered by author."""
    words, errors, authors = cell["words"], cell["errors"], cell["authors"]
    r = errors / words
    squares = cell["sum_e2"] - 2 * r * cell["sum_ne"] + r * r * cell["sum_n2"]
    return r, squares / words**2 * authors / max(1, authors - 1)


def share(now, norm, machine):
    """Share typed by hand and left uncorrected, with its standard error."""
    (r, vr), (p, vp), (q, vq) = now, norm, machine
    h = (r - q) / (p - q)
    return h, math.sqrt(vr + h * h * vp + (1 - h) ** 2 * vq) / (p - q)


def trend(cells):
    """Weighted straight line through 2016-2021; returns rate and variance expected in a later year."""
    years = [int(y) for y in BEFORE]
    points = [rate(c) for c in cells]
    weights = [1 / max(v, 1e-14) for _, v in points]
    total = sum(weights)
    mean_x = sum(w * x for w, x in zip(weights, years)) / total
    mean_y = sum(w * r for w, (r, _) in zip(weights, points)) / total
    spread = sum(w * (x - mean_x) ** 2 for w, x in zip(weights, years))
    slope = sum(w * (x - mean_x) * (r - mean_y) for w, x, (r, _) in zip(weights, years, points)) / spread
    return lambda year: (max(mean_y + slope * (year - mean_x), 1e-6), 1 / total + (year - mean_x) ** 2 / spread)


def norms(platform, strata, year):
    """The two norms for one year: constant, and continuing its earlier trend. Both follow that year's mix of strata."""
    now = platform[year]
    k = {s: now[s]["words"] / now["all"]["words"] for s in strata}
    flat = {s: rate(platform["2016-2021"][s]) for s in strata}
    moving = {s: trend([platform[y][s] for y in BEFORE])(int(year)) for s in strata}
    for norm in (flat, moving):
        yield sum(k[s] * norm[s][0] for s in strata), sum(k[s] ** 2 * norm[s][1] for s in strata)


def text(h, se):
    return f"{100 * h:.0f}% ({100 * (h - 1.96 * se):.0f} to {100 * (h + 1.96 * se):.0f})"


def results():
    machine = rate(TOTALS["machine"]["both_files"])
    out = {}
    news = TOTALS["hacker_news"]
    for y in AFTER:
        out["Hacker News", y] = [text(*share(rate(news[y]["all"]), rate(news["2016-2021"]["all"]), machine))]
    for name, key, strata in (("GitHub issues", "github_issues", ("new_accounts", "old_accounts")),
                              ("Wikipedia talk", "wikipedia_talk", ("article_talk", "project"))):
        for y in AFTER:
            now = rate(TOTALS[key][y]["all"])
            out[name, y] = [text(*share(now, norm, machine)) for norm in norms(TOTALS[key], strata, y)]
    return out


if __name__ == "__main__":
    print(f"machine rate {1e6 * rate(TOTALS['machine']['both_files'])[0]:.1f} per million words\n")
    for key, label in (("hacker_news", "Hacker News"), ("github_issues", "GitHub issues"), ("wikipedia_talk", "Wikipedia talk")):
        yearly = [1e6 * rate(TOTALS[key][y]["all"])[0] for y in BEFORE]
        mean = sum(yearly) / len(yearly)
        worst = max((r / mean - 1 for r in yearly), key=abs)
        print(f"{label}: norm {mean:.0f} per million, largest gap in one year {100 * worst:+.1f}% (limit 15%)")
    print(f"\n{'':24}{'constant norm':22}{'norm keeps its earlier trend'}")
    for (name, year), cells in results().items():
        print(f"{name + ' ' + year:24}" + "".join(f"{c:22}" for c in cells).rstrip())
