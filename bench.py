"""Run every tool on every question. Safe to stop and rerun: finished rows are skipped."""

import argparse
import json
import os
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

import llm
from tools import KEYS, TOOLS

CHAR_BUDGET = 6000  # same total context for every tool


def build_context(results):
    if not results:
        return "(no results)"
    share = CHAR_BUDGET // len(results)
    return "\n\n".join(
        f"[{i}] {r['url']}\n{r['text'][:share]}" for i, r in enumerate(results, 1)
    )


def mock_search(query):
    return [{"url": "https://example.com", "title": "mock", "text": "mock text"}], 0.1


def load(path):
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tools", nargs="+", default=list(TOOLS), choices=list(TOOLS))
    ap.add_argument("--questions", default="questions.jsonl")
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument(
        "--mock", action="store_true", help="test the pipeline without API keys"
    )
    args = ap.parse_args()

    if not args.mock:
        needed = [KEYS[t] for t in args.tools] + ["LLM_API_KEY", "LLM_MODEL"]
        missing = [k for k in needed if not os.getenv(k)]
        if missing:
            sys.exit("Missing environment variables: " + ", ".join(missing))

    out = Path(
        "results_mock" if args.mock else "results"
    )  # never mix fake and real data
    out.mkdir(exist_ok=True)
    raw = out / "results.jsonl"
    done = {(r["qid"], r["tool"], r["run"]) for r in load(raw) if "error" not in r}

    jobs = [
        (q, t, n)
        for q in load(Path(args.questions))
        for t in args.tools
        for n in range(args.runs)
    ]
    random.seed(42)
    random.shuffle(jobs)  # avoid running one tool entirely before another

    for i, (q, tool, run) in enumerate(jobs, 1):
        if (q["id"], tool, run) in done:
            continue
        row = {
            "qid": q["id"],
            "category": q["category"],
            "tool": tool,
            "run": run,
            "question": q["question"],
            "reference": q["answer"],
            "time": datetime.now(timezone.utc).isoformat(),
            "answer_model": "mock" if args.mock else os.environ["LLM_MODEL"],
            "judge_model": (
                "mock"
                if args.mock
                else os.getenv("JUDGE_MODEL") or os.environ["LLM_MODEL"]
            ),
        }
        try:
            results, secs = (mock_search if args.mock else TOOLS[tool])(q["question"])
            context = build_context(results)
            row.update(latency=secs, results=results, context=context)
            if args.mock:
                row.update(
                    answer="NOT FOUND", correct=False, grounded=True, reason="mock"
                )
            else:
                row["answer"] = llm.answer(q["question"], context)
                row.update(
                    llm.judge(q["question"], q["answer"], row["answer"], context)
                )
        except Exception as exc:  # record it; rerunning retries this row
            row["error"] = f"{type(exc).__name__}: {exc}"
        with raw.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(f"[{i}/{len(jobs)}] {tool} {q['id']} run{run} {row.get('error', 'ok')}")


if __name__ == "__main__":
    main()
