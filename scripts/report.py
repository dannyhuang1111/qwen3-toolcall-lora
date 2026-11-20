"""Aggregate all runs into results/summary.md and results/summary.json.

Primary numbers are computed on the 145 *unique* test prompts (the generator produced
duplicates; under greedy decoding duplicates just re-weight a few prompts). Full-set
(n=200) numbers are reported alongside. Paired comparison: McNemar exact test and a
paired bootstrap CI on task success, on the unique set.
"""

import json
import random
import re
import sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v2"
RES = ROOT / "results" / VERSION
TEST = ROOT / ("data/v1/test.jsonl" if VERSION == "v1" else "data/test.jsonl")
sys.path.insert(0, str(ROOT / "eval"))
from harness import summarize  # noqa: E402

RUNS = [("base_basic", "Base + basic prompt"), ("base_fewshot", "Base + few-shot"),
        ("base_harness", "Base + schema harness"),
        ("lora200_basic", "LoRA it200 + basic"), ("lora200_harness", "LoRA it200 + harness"),
        ("lora_basic", "LoRA it50 + basic"), ("lora_harness", "LoRA it50 + harness"),
        ("sens_iter150_basic", "LoRA it150 + basic (post-hoc)")]
METRICS = [("task_success", "Task success"), ("tool_selection_acc", "Tool selection acc."),
           ("argument_acc", "Argument acc."), ("schema_validity", "Schema validity"),
           ("no_tool_precision", "No-tool precision"), ("no_tool_recall", "No-tool recall"),
           ("multistep_success", "Multi-step success"), ("latency_median_s", "Median latency (s)")]


def unique_ids():
    seen, keep = set(), []
    for line in open(TEST):
        r = json.loads(line)
        k = json.dumps(r["messages"][1:], ensure_ascii=False)
        if k not in seen:
            seen.add(k)
            keep.append(r["meta"]["id"])
    return keep


ANNOUNCE = re.compile(r"\b(let me|i will|i'll|i am going to|i'm going to)\b", re.I)


def extras(rows, test_meta):
    """Post-hoc diagnostics: lenient multi-step success and announced-but-no-call."""
    from harness import numbers_in
    multi = [r for r in rows if r["category"] == "multistep"]
    lenient = 0
    for r in multi:
        want = [float(k) for k in test_meta[r["id"]]["expect"]["answer_contains"]]
        got = numbers_in(r["grade"].get("final", ""))
        lenient += all(any(abs(g - w) <= max(0.011, abs(w) * 1e-3) for g in got) for w in want)
    announced = 0
    for r in rows:
        t = r["trace"][-1]["raw"]
        if "<tool_call>" not in t and ANNOUNCE.search(t) and r["category"] != "no_tool":
            announced += 1
    return {"multistep_answer_correct": round(lenient / len(multi), 4) if multi else None,
            "announced_without_call": announced}


def load(run):
    return {json.loads(l)["id"]: json.loads(l) for l in open(RES / run / "outputs.jsonl")}


def mcnemar(a, b):
    """Exact two-sided McNemar on paired booleans. Returns (b_only, a_only, p)."""
    a_only = sum(1 for x, y in zip(a, b) if x and not y)
    b_only = sum(1 for x, y in zip(a, b) if y and not x)
    n, k = a_only + b_only, min(a_only, b_only)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n) if n else 1.0
    return b_only, a_only, p


def bootstrap_diff(a, b, n=10000, seed=0):
    r = random.Random(seed)
    idx = range(len(a))
    diffs = sorted(sum(b[i] - a[i] for i in s) / len(a)
                   for s in ([r.choice(idx) for _ in idx] for _ in range(n)))
    return diffs[int(0.025 * n)], diffs[int(0.975 * n)]


def fmt(v, pct=True):
    if v is None:
        return "–"
    return f"{v*100:.1f}%" if pct else f"{v:.2f}"


def main():
    uids = unique_ids()
    data = {run: load(run) for run, _ in RUNS if (RES / run / "outputs.jsonl").exists()}
    data = {run: d for run, d in data.items() if len(d) == 200}  # complete runs only
    out = {"n_full": 200, "n_unique": len(uids), "runs": {}}
    for run in data:
        full = list(data[run].values())
        uniq = [data[run][i] for i in uids if i in data[run]]
        out["runs"][run] = {"full": summarize(full), "unique": summarize(uniq)}

    lines = ["# Results", "",
             f"Test set ({VERSION}): 200 cases, **{len(uids)} unique prompts** (primary numbers below use the unique set; "
             "full-set numbers in parentheses). Greedy decoding, max 256 new tokens, thinking disabled, "
             "identical tools and system prompt in every run.", "",
             "| Metric | " + " | ".join(label for run, label in RUNS if run in data) + " |",
             "|---|" + "---|" * len(data)]
    for key, label in METRICS:
        pct = key != "latency_median_s"
        cells = []
        for run, _ in RUNS:
            if run in data:
                u, f = out["runs"][run]["unique"][key], out["runs"][run]["full"][key]
                cells.append(f"{fmt(u, pct)} ({fmt(f, pct)})" if pct else fmt(u, False))
        lines.append(f"| {label} | " + " | ".join(cells) + " |")

    lines += ["", "## Task success by category (unique prompts)", "",
              "| Category | n | " + " | ".join(label for run, label in RUNS if run in data) + " |",
              "|---|---|" + "---|" * len(data)]
    first = next(iter(data))
    for cat_key in sorted(out["runs"][first]["unique"]["breakdown"]):
        n = out["runs"][first]["unique"]["breakdown"][cat_key]["n"]
        cells = [fmt(out["runs"][r]["unique"]["breakdown"][cat_key]["task_success"]) for r, _ in RUNS if r in data]
        lines.append(f"| {cat_key} | {n} | " + " | ".join(cells) + " |")

    test_meta = {json.loads(l)["meta"]["id"]: json.loads(l)["meta"] for l in open(TEST)}
    lines += ["", "## Post-hoc diagnostics (unique prompts)", "",
              "Multi-step answer correct: the final reply contains the right number, whether or not every "
              "required tool was called (the strict metric also requires `calculate` for arithmetic, as the "
              "system prompt instructs). Announced without call: the reply says \"let me / I'll …\" but emits "
              "no tool call, on prompts where a tool or clarification was expected.", "",
              "| Run | Multi-step success (strict) | Multi-step answer correct (lenient) | Announced without call |",
              "|---|---|---|---|"]
    for run, label in RUNS:
        if run in data:
            ex = extras([data[run][i] for i in uids if i in data[run]], test_meta)
            out["runs"][run]["extras"] = ex
            lines.append(f"| {label} | {fmt(out['runs'][run]['unique']['multistep_success'])} | "
                         f"{fmt(ex['multistep_answer_correct'])} | {ex['announced_without_call']} |")

    lines += ["", "## Error types (unique prompts)", ""]
    for run, label in RUNS:
        if run in data:
            lines.append(f"- **{label}**: " + (", ".join(f"{k} {v}" for k, v in
                         out["runs"][run]["unique"]["errors"].items()) or "none"))

    pairs = [("base_harness", "lora200_harness", "Isolates fine-tuning (same harness), selected it200"),
             ("base_fewshot", "lora200_basic", "Few-shot prompting vs fine-tuning, selected it200"),
             ("base_harness", "lora_harness", "Isolates fine-tuning (same harness)"),
             ("base_basic", "lora_basic", "Same basic prompt"),
             ("base_fewshot", "lora_basic", "Few-shot prompting vs fine-tuning")]
    lines += ["", "## Paired comparison on task success (unique prompts)", "",
              "| A → B | Purpose | A | B | B-only wins | A-only wins | McNemar p | Δ 95% bootstrap CI |",
              "|---|---|---|---|---|---|---|---|"]
    out["paired"] = {}
    for a, b, why in pairs:
        if a in data and b in data:
            sa = [int(data[a][i]["grade"]["success"]) for i in uids]
            sb = [int(data[b][i]["grade"]["success"]) for i in uids]
            bw, aw, p = mcnemar(sa, sb)
            lo, hi = bootstrap_diff(sa, sb)
            out["paired"][f"{a}->{b}"] = {"b_only": bw, "a_only": aw, "p": p, "ci95": [lo, hi]}
            lines.append(f"| {a} → {b} | {why} | {fmt(sum(sa)/len(sa))} | {fmt(sum(sb)/len(sb))} | "
                         f"{bw} | {aw} | {p:.2g} | [{lo*100:+.1f}, {hi*100:+.1f}] pp |")

    (RES / "summary.md").write_text("\n".join(lines) + "\n")
    (RES / "summary.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
