# Results

Test set (v2): 200 cases, **200 unique prompts** (primary numbers below use the unique set; full-set numbers in parentheses). Greedy decoding, max 256 new tokens, thinking disabled, identical tools and system prompt in every run.

| Metric | Base + basic prompt | Base + few-shot | Base + schema harness | LoRA it200 + basic | LoRA it200 + harness | LoRA it50 + basic | LoRA it50 + harness | LoRA it150 + basic (post-hoc) |
|---|---|---|---|---|---|---|---|---|
| Task success | 68.5% (68.5%) | 77.5% (77.5%) | 68.5% (68.5%) | 86.0% (86.0%) | 86.0% (86.0%) | 82.0% (82.0%) | 82.0% (82.0%) | 91.0% (91.0%) |
| Tool selection acc. | 80.0% (80.0%) | 88.9% (88.9%) | 78.3% (78.3%) | 95.0% (95.0%) | 95.0% (95.0%) | 93.9% (93.9%) | 93.9% (93.9%) | 98.9% (98.9%) |
| Argument acc. | 76.5% (76.5%) | 81.5% (81.5%) | 76.5% (76.5%) | 95.8% (95.8%) | 95.8% (95.8%) | 89.9% (89.9%) | 89.9% (89.9%) | 97.5% (97.5%) |
| Schema validity | 98.3% (98.3%) | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) |
| No-tool precision | 70.5% (70.5%) | 78.9% (78.9%) | 67.2% (67.2%) | 96.4% (96.4%) | 96.4% (96.4%) | 93.1% (93.1%) | 93.1% (93.1%) | 98.4% (98.4%) |
| No-tool recall | 70.5% (70.5%) | 91.8% (91.8%) | 70.5% (70.5%) | 88.5% (88.5%) | 88.5% (88.5%) | 88.5% (88.5%) | 88.5% (88.5%) | 98.4% (98.4%) |
| Multi-step success | 15.0% (15.0%) | 10.0% (10.0%) | 15.0% (15.0%) | 20.0% (20.0%) | 20.0% (20.0%) | 15.0% (15.0%) | 15.0% (15.0%) | 30.0% (30.0%) |
| Median latency (s) | 4.80 | 5.31 | 4.70 | 4.66 | 4.67 | 4.80 | 4.80 | 4.75 |

## Task success by category (unique prompts)

| Category | n | Base + basic prompt | Base + few-shot | Base + schema harness | LoRA it200 + basic | LoRA it200 + harness | LoRA it50 + basic | LoRA it50 + harness | LoRA it150 + basic (post-hoc) |
|---|---|---|---|---|---|---|---|---|---|
| category=ambiguous | 25 | 28.0% | 84.0% | 28.0% | 72.0% | 72.0% | 72.0% | 72.0% | 100.0% |
| category=args | 40 | 97.5% | 97.5% | 97.5% | 100.0% | 100.0% | 97.5% | 97.5% | 100.0% |
| category=multistep | 20 | 15.0% | 10.0% | 15.0% | 20.0% | 20.0% | 15.0% | 15.0% | 30.0% |
| category=no_tool | 30 | 100.0% | 96.7% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| category=recovery | 25 | 28.0% | 40.0% | 28.0% | 100.0% | 100.0% | 100.0% | 100.0% | 96.0% |
| category=single | 60 | 85.0% | 90.0% | 85.0% | 91.7% | 91.7% | 81.7% | 81.7% | 95.0% |
| split=iid_template | 68 | 67.7% | 70.6% | 67.7% | 80.9% | 80.9% | 75.0% | 75.0% | 91.2% |
| split=ood | 69 | 73.9% | 78.3% | 73.9% | 88.4% | 88.4% | 82.6% | 82.6% | 82.6% |
| split=test_pool | 55 | 67.3% | 90.9% | 67.3% | 87.3% | 87.3% | 87.3% | 87.3% | 100.0% |
| split=unseen_error | 8 | 37.5% | 37.5% | 37.5% | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |

## Post-hoc diagnostics (unique prompts)

Multi-step answer correct: the final reply contains the right number, whether or not every required tool was called (the strict metric also requires `calculate` for arithmetic, as the system prompt instructs). Announced without call: the reply says "let me / I'll …" but emits no tool call, on prompts where a tool or clarification was expected.

| Run | Multi-step success (strict) | Multi-step answer correct (lenient) | Announced without call |
|---|---|---|---|
| Base + basic prompt | 15.0% | 45.0% | 21 |
| Base + few-shot | 10.0% | 60.0% | 15 |
| Base + schema harness | 15.0% | 45.0% | 24 |
| LoRA it200 + basic | 20.0% | 55.0% | 4 |
| LoRA it200 + harness | 20.0% | 55.0% | 4 |
| LoRA it50 + basic | 15.0% | 35.0% | 7 |
| LoRA it50 + harness | 15.0% | 35.0% | 7 |
| LoRA it150 + basic (post-hoc) | 30.0% | 45.0% | 0 |

## Error types (unique prompts)

- **Base + basic prompt**: called_tool_when_not_needed 18, missed_tool_call 18, wrong_arguments 7, stopped_after_2_steps 7, stopped_after_0_steps 6, schema_error 3, stopped_after_1_steps 2, step0_wrong_tool 1, step1_wrong_arguments 1
- **Base + few-shot**: missed_tool_call 15, wrong_arguments 7, stopped_after_2_steps 6, called_tool_when_not_needed 5, stopped_after_1_steps 5, stopped_after_0_steps 5, step0_wrong_tool 1, step1_wrong_arguments 1
- **Base + schema harness**: missed_tool_call 21, called_tool_when_not_needed 18, wrong_arguments 7, stopped_after_2_steps 7, stopped_after_0_steps 6, stopped_after_1_steps 2, step0_wrong_tool 1, step1_wrong_arguments 1
- **LoRA it200 + basic**: called_tool_when_not_needed 7, stopped_after_1_steps 7, wrong_arguments 3, stopped_after_0_steps 3, missed_tool_call 2, step0_wrong_arguments 2, stopped_after_2_steps 2, step0_wrong_tool 1, final_answer_wrong 1
- **LoRA it200 + harness**: called_tool_when_not_needed 7, stopped_after_1_steps 7, wrong_arguments 3, stopped_after_0_steps 3, missed_tool_call 2, step0_wrong_arguments 2, stopped_after_2_steps 2, step0_wrong_tool 1, final_answer_wrong 1
- **LoRA it50 + basic**: wrong_arguments 8, called_tool_when_not_needed 7, stopped_after_2_steps 7, stopped_after_0_steps 7, missed_tool_call 4, step1_wrong_arguments 2, step0_wrong_tool 1
- **LoRA it50 + harness**: wrong_arguments 8, called_tool_when_not_needed 7, stopped_after_2_steps 7, stopped_after_0_steps 7, missed_tool_call 4, step1_wrong_arguments 2, step0_wrong_tool 1
- **LoRA it150 + basic (post-hoc)**: stopped_after_0_steps 8, wrong_arguments 2, stopped_after_2_steps 2, missed_tool_call 1, called_tool_when_not_needed 1, stopped_after_1_steps 1, step0_wrong_tool 1, final_answer_wrong 1, step0_wrong_arguments 1

## Paired comparison on task success (unique prompts)

| A → B | Purpose | A | B | B-only wins | A-only wins | McNemar p | Δ 95% bootstrap CI |
|---|---|---|---|---|---|---|---|
| base_harness → lora200_harness | Isolates fine-tuning (same harness), selected it200 | 68.5% | 86.0% | 39 | 4 | 3.1e-08 | [+11.5, +23.5] pp |
| base_fewshot → lora200_basic | Few-shot prompting vs fine-tuning, selected it200 | 77.5% | 86.0% | 24 | 7 | 0.0033 | [+3.5, +14.0] pp |
| base_harness → lora_harness | Isolates fine-tuning (same harness) | 68.5% | 82.0% | 33 | 6 | 1.4e-05 | [+7.5, +19.5] pp |
| base_basic → lora_basic | Same basic prompt | 68.5% | 82.0% | 33 | 6 | 1.4e-05 | [+7.5, +19.5] pp |
| base_fewshot → lora_basic | Few-shot prompting vs fine-tuning | 77.5% | 82.0% | 19 | 10 | 0.14 | [-1.0, +9.5] pp |
