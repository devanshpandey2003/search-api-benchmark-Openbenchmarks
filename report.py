"""Build results/REPORT.md and a CSV for hand-checking the judge."""

import argparse
import csv
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

from bench import load


def wilson(k, n, z=1.96):
    """95% confidence interval for a proportion."""
    p = k / n
    d = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, mid - half), min(1, mid + half)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="results")
    out = Path(ap.parse_args().dir)

    latest = {(r["qid"], r["tool"], r["run"]): r for r in load(out / "results.jsonl")}
    rows = [r for r in latest.values() if "error" not in r]
    errors = [r for r in latest.values() if "error" in r]
    if not rows:
        raise SystemExit("No successful rows yet.")

    by_tool = defaultdict(list)
    for r in rows:
        by_tool[r["tool"]].append(r)

    md = [
        "# Results",
        "",
        "Intervals are over questions (first run only), since repeat runs are not independent.",
        "",
        "| Tool | Correct (all runs) | 95% CI | Grounded | Median latency (s) | Unstable questions | Errors |",
        "|---|---|---|---|---|---|---|",
    ]
    for tool, rs in sorted(by_tool.items()):
        first = {}
        verdicts = defaultdict(set)
        for r in sorted(rs, key=lambda x: x["run"]):
            first.setdefault(r["qid"], r["correct"])
            verdicts[r["qid"]].add(r["correct"])
        lo, hi = wilson(sum(first.values()), len(first))
        md.append(
            f"| {tool} | {sum(r['correct'] for r in rs) / len(rs):.0%} | {lo:.0%} to {hi:.0%} "
            f"| {sum(r['grounded'] for r in rs) / len(rs):.0%} "
            f"| {statistics.median(r['latency'] for r in rs):.2f} "
            f"| {sum(len(v) > 1 for v in verdicts.values())} "
            f"| {sum(e['tool'] == tool for e in errors)} |"
        )

    md += ["", "## By category", "", "| Category | Tool | Correct |", "|---|---|---|"]
    cats = defaultdict(list)
    for r in rows:
        cats[(r["category"], r["tool"])].append(r["correct"])
    md += [f"| {c} | {t} | {sum(v)}/{len(v)} |" for (c, t), v in sorted(cats.items())]

    md += ["", "## Failures", ""]
    md += [
        f"- **{r['tool']} / {r['qid']} (run {r['run']})**: {r['reason']}"
        for r in rows
        if not (r["correct"] and r["grounded"])
    ]
    (out / "REPORT.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    check = out / "human_check.csv"
    if not check.exists():
        sample = random.Random(7).sample(rows, min(30, len(rows)))
        with check.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(
                [
                    "qid",
                    "tool",
                    "run",
                    "question",
                    "reference",
                    "answer",
                    "human_correct(y/n)",
                ]
            )
            w.writerows(
                [
                    r["qid"],
                    r["tool"],
                    r["run"],
                    r["question"],
                    r["reference"],
                    r["answer"],
                    "",
                ]
                for r in sample
            )
    else:
        with check.open(encoding="utf-8-sig") as f:
            pairs = []
            for h in csv.DictReader(f):
                label = h["human_correct(y/n)"].strip().lower()
                key = (h["qid"], h["tool"], int(h["run"]))
                if label in ("y", "n") and key in latest and "correct" in latest[key]:
                    pairs.append((label == "y") == latest[key]["correct"])
        if pairs:
            with (out / "REPORT.md").open("a", encoding="utf-8") as f:
                f.write(
                    f"\n## Judge check\n\nJudge agreed with my hand labels on {sum(pairs)}/{len(pairs)}.\n"
                )
    print((out / "REPORT.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
