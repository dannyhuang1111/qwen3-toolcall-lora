"""Offline replay of the job-application pipeline's short-answer form prompt.

Questions are real form fields from the pipeline's traces plus questions recorded in
the user's standard-answers file; expected answers follow that file. Nothing is
submitted anywhere: the model only produces text.

The prompt is copied verbatim from form_harness.ask_healing_llm_sync in
~/.claude/scheduled-tasks/linkedin-job-apply (production runs it on Ollama qwen3:8b,
temperature 0.1). Here both models run in MLX with the same 4-bit base, greedy,
thinking disabled, so the base-vs-LoRA comparison is like for like.

  python eval/apply_replay.py --out results/apply_replay/base.jsonl
  python eval/apply_replay.py --adapter adapters/r8_l4_v2_iter200 --out results/apply_replay/lora.jsonl
"""

import argparse
import json
import re
import time
from pathlib import Path

from mlx_lm import generate, load

ROOT = Path(__file__).resolve().parents[1]

PROMPT = """你是陳以安 (CHEN YI-AN) 的求職代理人。
【候選人背景】：
- 國籍：馬來西亞 (Malaysia)，範例國立大學 (ENU) 碩士在讀 (MSc Data Science)。
- 簽證：持有 Student Pass 學生准證，實習可抵學分，不需雇主申請工作簽證 (No visa sponsorship needed)。
- 大學：範例科大企管學士 (SPU BBA)，GPA 3.40 / 4.0。
- 可實習時間：2027-01-11 至 2027-06-30，每週 5 天全職實習。
- 期望津貼：SGD 1,200 / 月。
- 相關年資：2 年。

遇到表單紅字錯誤欄位：
「{question}」

請給出 1~3 個單字或數字的簡明真實答案。直接輸出答案文字，不要有額外解釋：
"""

# Variant: same instructions, but the background is the fact sheet from the user's
# standard-answers file (履歷素材/13-投遞標準答案.md), condensed. Tests whether giving
# the model the facts matters more than which model answers.
FACTS = """- Name: First YI-AN, Last CHEN. Email: candidate@example.com. Phone: +65 8000 0000 (country code Singapore +65).
- City: Singapore. Nationality: Malaysia. Not a Singapore citizen or PR. Work pass: Student Pass; legally authorised for this internship (credit-bearing).
- School: Example National University (ENU), Master of Science (postgraduate), Data Science, Aug 2026 - Jun 2027 (graduation June 2027).
- Previous degree: Sample Polytechnic University, Bachelor of Business Administration, GPA 3.40 / 4.0.
- Internship availability: full-time, 5 days/week, 11/01/2027 to 30/06/2027 only (about 5.5 months; NOT available May-Dec 2027; cannot do 6+ months; cannot start immediately).
- Expected allowance: Negotiable; if numbers only: 1200 (SGD/month). Notice period: Not applicable (student).
- Years of experience: Python 4, SQL 1, data analysis 3, machine learning 3, Tableau 2, Power BI 0, Java 0, C++ 0.
- Languages: Mandarin native, English fluent. Heard about the job: LinkedIn. Never worked for this company. No friends/family there.
- Social profiles other than LinkedIn: N/A. Privacy notices / acknowledgements: Yes (acknowledged).
- Answer in the language of the form question (English questions get English answers). Yes/no questions get Yes or No."""

PROMPT_FACTS = """你是陳以安 (CHEN YI-AN) 的求職代理人。
【候選人背景（標準答案）】：
{facts}

遇到表單紅字錯誤欄位：
「{question}」

請給出 1~3 個單字或數字的簡明真實答案。直接輸出答案文字，不要有額外解釋：
"""

REPEAT = re.compile(r"(.{1,8}?)\1{7,}", re.S)


def grade(ans, case):
    a = ans.strip()
    ok = bool(re.search(case["expect"], a, re.I))
    if ok and case.get("forbid") and re.search(case["forbid"], a, re.I):
        ok = False
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--facts", action="store_true", help="use the standard-answers fact sheet")
    a = ap.parse_args()
    cases = json.load(open(ROOT / "eval/apply_replay_cases.json"))
    model, tok = load("mlx-community/Qwen3-8B-4bit", adapter_path=a.adapter)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w") as f:
        for c in cases:
            text = tok.apply_chat_template([{"role": "user", "content": (PROMPT_FACTS.format(facts=FACTS, question=c["q"]) if a.facts else PROMPT.format(question=c["q"]))}],
                                           tokenize=False, add_generation_prompt=True, enable_thinking=False)
            t = time.perf_counter()
            ans = generate(model, tok, prompt=tok.encode(text, add_special_tokens=False),
                           max_tokens=64, verbose=False)
            ans = re.sub(r"<think>.*?</think>", "", ans, flags=re.S).strip()
            row = {"q": c["q"], "answer": ans, "ok": grade(ans, c),
                   "prod": c.get("prod"), "prod_ok": None if c.get("prod") is None else grade(c["prod"], c),
                   "words": len(ans.split()), "repetition": bool(REPEAT.search(ans)),
                   "tool_call_leak": "<tool_call>" in ans, "latency_s": round(time.perf_counter() - t, 2)}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(("OK " if row["ok"] else "XX ") + c["q"][:60] + " -> " + ans.replace("\n", " ")[:60], flush=True)


if __name__ == "__main__":
    main()
