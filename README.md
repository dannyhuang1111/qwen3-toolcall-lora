# Fine-tuning Qwen3-8B for tool calling on a 16 GB MacBook

**Question:** can a LoRA adapter, trained on a 16 GB Apple M1 Pro laptop, make a 4-bit Qwen3-8B more reliable at tool calling, beyond what prompting and a validation harness achieve?

**Short answer.** Under the same schema-validation harness, task success rose from **68.5% to 86.0%** on 200 unique held-out prompts. The adapter fixed 39 cases and broke 4 (exact McNemar p = 3.1e-8, paired-bootstrap 95% CI +11.5 to +23.5 pp). It also beats a three-example **few-shot prompt** (77.5% → 86.0%, p = 0.0033, CI +3.5 to +14.0 pp). Most of the gain is in **recovering after a tool error**, which went from 28% to 100%. That includes 8 tests with error types the model never saw in training (37.5% → 100%). Few-shot remains better at asking clarifying questions, and multi-step tasks improved only slightly.

The reported adapter is training iteration 200. It was chosen by loss on the full validation set after an earlier, noisier selection rule had picked iteration 50 (see [How the checkpoint was chosen](#how-the-checkpoint-was-chosen)), and both are reported.

| | Base + prompt | Base + few-shot | Base + harness | **LoRA + harness** |
|---|---|---|---|---|
| Task success | 68.5% | 77.5% | 68.5% | **86.0%** |
| Tool selection accuracy | 80.0% | 88.9% | 78.3% | **95.0%** |
| Argument accuracy | 76.5% | 81.5% | 76.5% | **95.8%** |
| Schema validity | 98.3% | 100% | 100% | 100% |
| No-tool precision / recall | 70.5% / 70.5% | 78.9% / **91.8%** | 67.2% / 70.5% | **96.4%** / 88.5% |
| Error recovery (25) | 28% | 40% | 28% | **100%** |
| ↳ error types unseen in training (8) | 37.5% | 37.5% | 37.5% | **100%** |
| Ask when an argument is missing (25) | 28% | **84%** | 28% | 72% |
| Single tool selection (60) | 85.0% | 90.0% | 85.0% | **91.7%** |
| Argument generation (40) | 97.5% | 97.5% | 97.5% | **100%** |
| No tool needed (30) | 100% | 96.7% | 100% | 100% |
| Multi-step, strict (20) | 15% | 10% | 15% | **20%** |
| Multi-step, final answer correct (20) | 45% | **60%** | 45% | 55% |
| Median latency per decision | 4.80 s | 5.31 s | 4.70 s | 4.67 s |

LoRA + plain prompt scores identically to LoRA + harness on every metric. The full tables, error types and paired tests (including the iteration-50 and iteration-150 adapters) are in [results/v2/summary.md](results/v2/summary.md).

## What the numbers say

**The base model's failures are decisions, not syntax.** Its tool calls are 98.3% schema-valid without any harness, so the validation harness triggered only 4 retries in 200 cases and changed nothing. The failures that matter are elsewhere: it announces "let me retry" without emitting a call, it invents a location instead of asking, and it does arithmetic in its head instead of calling `calculate`. Because the harness cannot repair any of these, the base-harness → LoRA-harness comparison isolates the effect of fine-tuning.

**What fine-tuning fixed.** Of the 39 cases it fixed, 18 are error recovery, 11 are clarifying questions and 6 are single tool calls.
- **Error recovery: 28% → 100%.** This includes `timeout` and `permission_denied`, which never appear in training. The model learned the policy (retry a transient error, ask the user about a missing or forbidden file), not just the four trained error strings. Only 8 unseen-error cases were tested, so treat that as a strong signal rather than a precise rate.
- **"Announced but no call" replies dropped from 24 to 4.**
- **Better judgement about when not to call.** When the adapter answers without a tool, it is right 96% of the time; the base model is right 67% of the time, because it often skips a call it needed.

**Where it did not help, or hurt.** These are the 4 cases it broke, plus the categories where it fell short.
- **Asking for missing arguments: 72%, below few-shot's 84%.** One worked example in the prompt ("Find me a job." → ask which role and city) teaches the base model to ask about as well as fine-tuning does.
- **Two single-tool regressions.** Both say "I'll check the contents of the file…" and emit no call.
- **Multi-step tasks barely moved** (15% → 20% strict; fixed 3, broke 2). On the lenient measure, where only the final number has to be right, the adapter (55%) sits between the base model (45%) and few-shot (60%). The strict metric also requires `calculate` for arithmetic, as the system prompt instructs. Both models often skip that step and compute in their reply, so most strict failures are policy violations, not planning failures.
- **One repetition loop.** Asked about RAM vs storage, the adapter starts "RAM: RAM: RAM: …"; the base model had no such loops. A likely cause is in the data: during the data fix, concept answers were rewritten into an `X: definition` format, and that is exactly the pattern that loops. The iteration-50 adapter looped on a different prompt (`a. a. a. …`).

## How the checkpoint was chosen

The pipeline saved checkpoints every 50 iterations. Before any testing, it selected the one with the lowest validation loss measured on **10 validation batches**: iteration 50. Its test result (82.0%) had visible problems: single-tool selection regressed to 81.7% and "announced but no call" stayed at 7. A post-hoc run of iteration 150 scored 91.0%. Picking iteration 150 at that point would have meant choosing the model on the test set, so instead every checkpoint was re-scored on the **full 100-row validation set**, without touching test data:

| Iteration | Val loss, 10 batches (original rule) | Val loss, full set (final rule) | Test task success |
|---|---|---|---|
| 50 | **0.152** | 0.302 | 82.0% |
| 100 | 0.430 | 0.206 | not run |
| 150 | 0.266 | 0.215 | 91.0% (post hoc, seen before selection) |
| 200 | 0.422 | **0.173** | **86.0%** (not seen before selection) |

On the full set, iteration 50 has the *worst* loss of the four, so the 10-batch estimate was too noisy to rank checkpoints. The final rule selects iteration 200, whose test results had not been looked at. One caveat stands: the rule was changed after other test results were seen, so this is not a fully pre-registered result. Iteration 150's higher score is not used as the headline, because it was chosen after it had been tested. A clean result would need a larger validation set and a selection rule fixed in advance.

## Downstream check: a task the adapter was not trained for

The adapter was also replayed offline on a real downstream prompt: the short-answer form-filling prompt of a personal job-application agent, which runs the same base model. The test set was 40 real form questions from that agent's logs, graded against the candidate's own answer sheet. Nothing was submitted. The candidate's personal details are replaced by a fictional placeholder profile (`Yi-An Chen`, `candidate@example.com`) in [eval/apply_replay.py](eval/apply_replay.py), [the questions](eval/apply_replay_cases.json) and [the outputs](results/apply_replay/). The scores were computed before the replacement, and the replacement was applied consistently to answers and answer keys.

| | Original agent prompt | Prompt with the candidate's fact sheet |
|---|---|---|
| Base Qwen3-8B | 23 / 40 | **34 / 40** |
| LoRA (this adapter) | 16 / 40 | 33 / 40 |

The adapter fixed none of the base model's errors and broke 7. Its main failure was answering English form fields in Chinese (the agent's prompt is written in Chinese). It also replied "Student Pass" or "6" to yes/no questions. Tool-calling fine-tuning gave **negative transfer** to this neighbouring task. The dominant factor was missing context: both models invented an e-mail address and experience years until the prompt supplied the facts. Changing the prompt was worth +11 questions; changing the model was worth −7 to −1.

## Two rounds, and why the first one was too optimistic

The first round (v1, kept in [results/v1/](results/v1/)) reported **73.8% → 94.5%**. Building v2 showed that this overstated the effect:

| Problem in v1 | Effect | Fix in v2 |
|---|---|---|
| Test set had only 145 unique prompts out of 200; only 6 distinct "ask" prompts and 8 distinct "no tool" prompts | A few prompts dominated whole categories; base "ask" looked like 68% when it is 28% | 200 unique prompts, rejection-sampled against the training set |
| Every recovery test used one of the four error types seen in training | 100% recovery measured memorisation as much as skill | 8 tests with error types absent from training |
| Training set had 52 "no tool" and 83 "ask" rows (150 and 100 planned) | Under-represented the behaviours being tested | Generators expanded; exact plan mix, 1,000 unique rows |
| Multi-step grader rejected one valid strategy (one whole-year query instead of two per-quarter queries) | Penalised reasonable behaviour | Grader accepts it explicitly (tested in `tests/`) |
| Data had label errors (intern role with `job_type=contract`; Chinese questions answered in English) | Noisy targets | Fixed after a 100-row read-through ([data/review_log_round1.csv](data/review_log_round1.csv)) |
| No comparison against few-shot | The headline omitted the strongest cheap baseline | Few-shot vs LoRA paired test reported |

The v1 adapter also hallucinated a file path, reading `~/Desktop/amounts.txt` when asked for `ideas.txt`. It had memorised "the three amounts" from a training template. v2 diversifies that template's phrasing.

## Setup

| | |
|---|---|
| Hardware | MacBook Pro, Apple M1 Pro, 16 GB unified memory, on AC power |
| Model | `mlx-community/Qwen3-8B-4bit`, thinking disabled (`enable_thinking=False`) |
| Framework | MLX-LM 0.32.2, MLX 0.32.4, Python 3.12 |
| Method | LoRA on the 4-bit base (QLoRA-style): rank 8, scale 20, dropout 0, last 4 layers, 2.4 M trainable params (0.03%) |
| Training | 200 iterations, batch 1, lr 1e-4 (Adam), max sequence length 1024, loss on the final assistant turn only (`--mask-prompt`), gradient checkpointing, seed 0, ~22 min |
| Checkpoint | iteration 200: lowest loss on the full validation set ([adapters/r8_l4_v2_iter200/checkpoint.json](adapters/r8_l4_v2_iter200/checkpoint.json)); see above |
| Adapter size | 9.3 MB |
| Decoding | greedy, max 256 new tokens, identical system prompt and tool schemas in every run |

### Tools

Five tools are defined once in [scripts/tools.py](scripts/tools.py) and used byte-for-byte in training and evaluation: `search_web`, `read_file`, `search_jobs`, `query_database` (four tables with whitelisted filter columns) and `calculate` (evaluated by an AST-based safe evaluator, never `eval`). "No tool" is not a sixth function. It is the absence of a `<tool_call>`, which is how Qwen3's native format expresses it.

### Data (v2)

Generated by [scripts/make_data.py](scripts/make_data.py) from templates and entity pools, serialised with Qwen3's own chat template (`tools` / `tool_calls` fields, native `<tool_call>` format).

| Category | Train | Test |
|---|---:|---:|
| Single tool selection | 350 | 60 |
| Argument generation | 250 | 40 |
| No tool needed | 150 | 30 |
| Missing or ambiguous argument → ask | 100 | 25 |
| Tool error → recover | 100 | 25 (8 with unseen error types) |
| Multi-step (training: one row per decision point) | 50 | 20 end to end |
| **Total** | **1,000 unique** | **200 unique** |

Leakage controls:
- Test cases draw cities, job titles, file paths, search topics and number ranges from a pool disjoint from training.
- No test user message appears in training (enforced by rejection sampling and checked in `tests/`).
- About half the tool-calling tests use phrasings that never occur in training.

Multi-step tests run end to end against deterministic mock tools.

Data review: two 100-row read-throughs by Claude, not by a human ([round 1](data/review_log_round1.csv), [round 2](data/review_log_round2.csv)). Round 1 found 8 label or language errors; the generator was fixed and the data regenerated. In round 2 every tool label was correct, but 8 rows had templated free-text replies (for example, the same one-sentence description reused across topics). These replies are not graded, and they may explain some of the free-text side effects above.

### Grading

Every metric is computed by [eval/harness.py](eval/harness.py) from raw outputs saved in `results/v2/<run>/outputs.jsonl`. Arguments are checked field by field: normalised string equality, required keywords, numeric equivalence for expressions (`240*0.15` and `0.15*240` both pass) and filter dictionaries. Eight unit tests in [tests/test_grading.py](tests/test_grading.py) cover the parser, the safe calculator, every reference answer scoring as correct, the multi-step alternative path, and test-set uniqueness and disjointness.

## Running on 16 GB without hurting the machine

Every training and evaluation process ran under [scripts/watchdog.py](scripts/watchdog.py), which:
- refuses to start on battery or with too little free RAM;
- kills the job if available RAM drops below 1 GB, swap grows by more than 2 GB, or the process tree exceeds 12 GB;
- pauses the job when macOS reports CPU speed limiting.

It logs a memory sample every 3 s (`results/*/*/mem.csv`). Across both rounds, macOS never reported CPU throttling and no run was paused. The watchdog did stop jobs four times, every time before the machine came under real pressure:

| When | Trigger | Outcome |
|---|---|---|
| v1 first smoke test | swap +3.1 GB in 9 s while loading the model (only 2.9 GB RAM free) | User closed apps, rerun succeeded |
| v1 training, iteration 150 | swap +2.04 GB at a validation pass | Iteration-100 checkpoint (lowest validation loss) used |
| v2 first start | swap +2.15 GB while loading the model (4.3 GB free) | Restarted with more free RAM |
| v2 base-harness evaluation | available RAM 0.09 GB: a separate Ollama server loaded a 5 GB model mid-run | Ollama stopped, evaluation resumed from the saved case |

MLX peak memory: 4.97 GB during inference. During v2 training, available RAM bottomed out at 1.17 GB.

Two findings that change the original plan:
- **Sequence length 256 is not viable.** Qwen3's template injects the five tool schemas as about 700 tokens before the user speaks. MLX-LM truncates from the end, so at 256 tokens every training target would be cut off. v2 uses 1024 and drops any longer row instead of truncating it.
- **MLX-LM's default learning rate is 1e-5**, not the plan's 1e-4. LoRA rank is set through a YAML config ([configs/lora_r8.yaml](configs/lora_r8.yaml)), not a `--rank` flag.

## Limitations

- **Synthetic, same-family test set.** Train and test come from one generator. Entities and many phrasings are held out, but the task structure is shared. This is not a substitute for an external benchmark such as BFCL, and the numbers should not be compared with leaderboard results.
- **Small sub-categories.** 8 unseen-error cases and 20 multi-step cases. Per-category rates move about 4–5 pp per case.
- **One seed and one configuration** (rank 8, 4 layers, lr 1e-4, 200 iterations). No sweep, so nothing here says what the best configuration is. Validation loss was still falling at iteration 200, so longer training might help.
- **Checkpoint selection was revised after seeing test results** (see above). The reported checkpoint's own test results were not seen before it was selected.
- **No human review.** The read-throughs were done by Claude.
- **Strict multi-step grading** requires `calculate` for all arithmetic, per the system prompt. The lenient "final answer correct" column shows how much of the gap is policy rather than planning.

## Reproduce

```bash
uv venv --python 3.12 .venv && source .venv/bin/activate
uv pip install 'mlx-lm[train]' jsonschema psutil pytest
python -m pytest -q tests
python scripts/make_data.py --out data   # seed 7, deterministic
./scripts/run_all.sh                     # 3 base evals → training → 2 LoRA evals → report
# final checkpoint selection on the full validation set: see results/v2/fullval/
```

Use the adapter:

```python
from mlx_lm import load, generate
model, tok = load("mlx-community/Qwen3-8B-4bit", adapter_path="adapters/r8_l4_v2_iter200")
```

## Layout

```
scripts/tools.py            tool schemas, system prompt, validator, safe calculator, argument checker
scripts/make_data.py        template data generator with leakage controls
scripts/watchdog.py         hardware guard used for every run
scripts/run_all.sh          full experiment pipeline (resumable)
scripts/pick_checkpoint.py  best-validation checkpoint selection
scripts/report.py           summary tables, McNemar test, bootstrap CI, post-hoc diagnostics
eval/harness.py             evaluation under basic / few-shot / harness conditions
data/                       v2: train 1,000 · valid 100 · test 200 (all unique); data/v1/ first round
adapters/r8_l4_v2_iter200/  reported v2 adapter; r8_l4_v2_iter{50,100,150}/ other checkpoints; r8_l4_300/ v1
results/v2/, results/v1/    raw outputs, metrics, memory logs, summary.md per round
```
