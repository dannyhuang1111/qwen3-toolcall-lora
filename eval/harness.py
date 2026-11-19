"""Evaluate a (base or LoRA) Qwen3 model on data/test.jsonl under one ablation condition.

Conditions
  basic    native tool template + system prompt
  fewshot  basic + 3 worked examples appended to the system prompt
  harness  basic + schema validation; an invalid output gets one corrective retry

Everything else is fixed across runs: greedy decoding, max_tokens=256,
enable_thinking=False, identical tools/system prompt (scripts/tools.py).
Raw outputs are appended to results/<run>/outputs.jsonl so an interrupted run resumes.

  python eval/harness.py --run base_basic --condition basic
  python eval/harness.py --run lora_harness --condition harness --adapter adapters/r1
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

import mlx.core as mx
from mlx_lm import generate, load

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from tools import SYSTEM_PROMPT, TOOLS, check_args, parse_output, validate_call  # noqa: E402

MODEL = "mlx-community/Qwen3-8B-4bit"
MAX_TOKENS = 256

FEWSHOT = SYSTEM_PROMPT + """

Examples (illustrative, not part of the current conversation):
User: Find marketing coordinator roles in Dubai.
Assistant: <tool_call>
{"name": "search_jobs", "arguments": {"query": "marketing coordinator", "location": "Dubai"}}
</tool_call>
User: Find me a job.
Assistant: Sure. What role are you looking for, and in which city?
User: Explain what a variable is.
Assistant: A variable is a named place to store a value so the program can use or change it later."""


def chat(tok, msgs, condition):
    msgs = [dict(m) for m in msgs]
    if condition == "fewshot" and msgs[0]["role"] == "system":
        msgs[0]["content"] = FEWSHOT
    text = tok.apply_chat_template(msgs, tools=TOOLS, tokenize=False,
                                   add_generation_prompt=True, enable_thinking=False)
    return tok.encode(text, add_special_tokens=False)


def run_model(model, tok, msgs, condition):
    ids = chat(tok, msgs, condition)
    t = time.perf_counter()
    out = generate(model, tok, prompt=ids, max_tokens=MAX_TOKENS, verbose=False)
    return out, time.perf_counter() - t, len(ids)


def problems(parsed):
    errs = list(parsed["errors"])
    for c in parsed["calls"]:
        errs += validate_call(c)
    return errs


def decide(model, tok, msgs, condition):
    """One decision step, with the harness retry when condition == 'harness'."""
    raw, dt, n_prompt = run_model(model, tok, msgs, condition)
    parsed = parse_output(raw)
    trace = [{"raw": raw, "latency_s": round(dt, 3), "prompt_tokens": n_prompt}]
    if condition == "harness":
        errs = problems(parsed)
        if errs:
            fix = msgs + [{"role": "assistant", "content": raw},
                          {"role": "user", "content": "[harness] Your previous output was rejected: "
                           + "; ".join(errs) + ". Reply again with a valid tool call or a direct answer."}]
            raw, dt2, _ = run_model(model, tok, fix, condition)
            parsed = parse_output(raw)
            trace.append({"raw": raw, "latency_s": round(dt2, 3), "retry": True})
    return parsed, trace


def numbers_in(text):
    return [float(x.replace(",", "")) for x in re.findall(r"-?\d[\d,]*\.?\d*", text)]


def grade_single(parsed, expect):
    exp_tool = expect["tool"]
    pred = parsed["calls"][0]["name"] if parsed["calls"] else None
    schema_errs = problems(parsed)
    g = {"pred_tool": pred, "tool_ok": pred == exp_tool, "schema_ok": not schema_errs,
         "schema_errors": schema_errs, "multi_call": len(parsed["calls"]) > 1}
    if exp_tool is None:
        g["args_ok"] = None
        g["error"] = None if pred is None else "called_tool_when_not_needed"
    else:
        arg_errs = check_args(parsed["calls"][0]["arguments"], expect["spec"]) if g["tool_ok"] else ["wrong tool"]
        g["args_ok"] = g["tool_ok"] and not arg_errs and not schema_errs
        g["arg_errors"] = arg_errs
        if pred is None:
            g["error"] = "format_error" if parsed["errors"] else "missed_tool_call"
        elif not g["tool_ok"]:
            g["error"] = "wrong_tool"
        elif not g["args_ok"]:
            g["error"] = "schema_error" if schema_errs else "wrong_arguments"
        else:
            g["error"] = None
    g["success"] = g["tool_ok"] and (exp_tool is None or g["args_ok"])
    return g


def run_multistep(model, tok, case, condition):
    msgs = list(case["messages"])
    steps, keys = case["meta"]["expect"]["steps"], case["meta"]["expect"]["answer_contains"]
    i, traces, failure = 0, [], None
    for _ in range(len(steps) + 2):
        parsed, trace = decide(model, tok, msgs, condition)
        traces += trace
        if not parsed["calls"]:
            break
        call = parsed["calls"][0]
        if i >= len(steps):
            failure = "extra_tool_call"
            break
        st = steps[i]
        if call["name"] != st["tool"]:
            failure = f"step{i}_wrong_tool:{call['name']}"
            break
        schema = validate_call(call)
        result, advance = st["result"], 1
        if schema or check_args(call["arguments"], st["spec"]):
            alt = st.get("alt")
            if alt and not schema and not check_args(call["arguments"], alt["spec"]):
                result, advance = alt["result"], 1 + alt["skip"]  # equally valid strategy
            else:
                failure = f"step{i}_wrong_arguments"
                break
        msgs = msgs + [{"role": "assistant", "content": "", "tool_calls": [
            {"type": "function", "function": {"name": call["name"], "arguments": call["arguments"]}}]},
            {"role": "tool", "content": json.dumps(result)}]
        i += advance
    final = parsed["content"] if not parsed["calls"] else ""
    if failure is None and i < len(steps):
        failure = f"stopped_after_{i}_steps"
    want = [float(k) for k in keys]
    got = numbers_in(final)
    answer_ok = all(any(abs(g - w) <= max(0.011, abs(w) * 1e-3) for g in got) for w in want)
    if failure is None and not answer_ok:
        failure = "final_answer_wrong"
    return {"success": failure is None, "error": failure, "steps_done": i, "final": final}, traces


def summarize(rows):
    single = [r for r in rows if r["category"] != "multistep"]
    need_tool = [r for r in single if r["expect_tool"] is not None]
    no_tool = [r for r in single if r["expect_tool"] is None]
    pred_none = [r for r in single if r["grade"]["pred_tool"] is None]
    multi = [r for r in rows if r["category"] == "multistep"]

    def rate(xs, f):
        return round(sum(1 for x in xs if f(x)) / len(xs), 4) if xs else None

    lat = sorted(t["latency_s"] for r in rows for t in r["trace"])
    m = {
        "n": len(rows),
        "tool_selection_acc": rate(single, lambda r: r["grade"]["tool_ok"]),
        "argument_acc": rate(need_tool, lambda r: r["grade"]["args_ok"]),
        "schema_validity": rate(single, lambda r: r["grade"]["schema_ok"]),
        "no_tool_precision": rate(pred_none, lambda r: r["expect_tool"] is None),
        "no_tool_recall": rate(no_tool, lambda r: r["grade"]["pred_tool"] is None),
        "multistep_success": rate(multi, lambda r: r["grade"]["success"]),
        "task_success": rate(rows, lambda r: r["grade"]["success"]),
        "latency_median_s": lat[len(lat) // 2] if lat else None,
        "latency_p90_s": lat[int(len(lat) * 0.9)] if lat else None,
        "harness_retries": sum(1 for r in rows for t in r["trace"] if t.get("retry")),
    }
    by = {}
    for key in ("category", "split"):
        for v in sorted({r[key] for r in rows}):
            sub = [r for r in rows if r[key] == v]
            by[f"{key}={v}"] = {"n": len(sub), "task_success": rate(sub, lambda r: r["grade"]["success"])}
    errs = {}
    for r in rows:
        e = r["grade"].get("error")
        if e:
            e = e.split(":")[0]
            errs[e] = errs.get(e, 0) + 1
    m["breakdown"], m["errors"] = by, dict(sorted(errs.items(), key=lambda x: -x[1]))
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--condition", choices=["basic", "fewshot", "harness"], required=True)
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--test", default=str(ROOT / "data/test.jsonl"))
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()

    out_dir = ROOT / "results" / a.run
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "outputs.jsonl"
    done = {}
    if out_path.exists():
        for line in out_path.open():
            r = json.loads(line)
            done[r["id"]] = r
    cases = [json.loads(l) for l in open(a.test)][: a.limit]
    todo = [c for c in cases if c["meta"]["id"] not in done]
    print(f"[{a.run}] {len(done)} done, {len(todo)} to go", flush=True)

    if todo:
        model, tok = load(a.model, adapter_path=a.adapter)
        mx.reset_peak_memory()
        with out_path.open("a") as f:
            for k, case in enumerate(todo):
                meta = case["meta"]
                if meta["category"] == "multistep":
                    grade, trace = run_multistep(model, tok, case, a.condition)
                else:
                    parsed, trace = decide(model, tok, case["messages"], a.condition)
                    grade = grade_single(parsed, meta["expect"])
                row = {"id": meta["id"], "category": meta["category"], "split": meta["split"],
                       "expect_tool": meta["expect"].get("tool"), "grade": grade, "trace": trace}
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                done[meta["id"]] = row
                if k % 10 == 0:
                    print(f"  {k+1}/{len(todo)} {meta['id']} ok={grade['success']} "
                          f"peak={mx.get_peak_memory()/2**30:.2f}GB", flush=True)
        peak = mx.get_peak_memory() / 2**30
    else:
        peak = None

    rows = [done[c["meta"]["id"]] for c in cases if c["meta"]["id"] in done]
    m = summarize(rows)
    m.update({"run": a.run, "condition": a.condition, "adapter": a.adapter, "model": a.model,
              "max_tokens": MAX_TOKENS, "decoding": "greedy", "enable_thinking": False})
    if peak is not None:
        m["mlx_peak_memory_gb_this_session"] = round(peak, 2)
    (out_dir / "metrics.json").write_text(json.dumps(m, indent=2, ensure_ascii=False))
    print(json.dumps({k: v for k, v in m.items() if k not in ("breakdown",)}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
