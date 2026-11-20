# Results

Test set (v1): 200 cases, **145 unique prompts** (primary numbers below use the unique set; full-set numbers in parentheses). Greedy decoding, max 256 new tokens, thinking disabled, identical tools and system prompt in every run.

| Metric | Base + basic prompt | Base + few-shot | Base + schema harness | LoRA + basic prompt | LoRA + schema harness |
|---|---|---|---|---|---|
| Task success | 73.8% (76.5%) | 77.2% (79.0%) | 73.8% (76.5%) | 94.5% (93.0%) | 94.5% (93.0%) |
| Tool selection acc. | 85.9% (86.7%) | 89.1% (88.9%) | 84.4% (85.6%) | 99.2% (97.8%) | 99.2% (97.8%) |
| Argument acc. | 77.3% (79.2%) | 82.7% (84.2%) | 77.3% (79.2%) | 98.2% (98.3%) | 98.2% (98.3%) |
| Schema validity | 98.4% (98.9%) | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) | 100.0% (100.0%) |
| No-tool precision | 50.0% (76.5%) | 57.1% (81.2%) | 47.1% (74.3%) | 100.0% (100.0%) | 100.0% (100.0%) |
| No-tool recall | 88.9% (86.7%) | 88.9% (86.7%) | 88.9% (86.7%) | 94.4% (93.3%) | 94.4% (93.3%) |
| Multi-step success | 35.3% (30.0%) | 29.4% (25.0%) | 35.3% (30.0%) | 70.6% (60.0%) | 70.6% (60.0%) |
| Median latency (s) | 4.84 | 5.38 | 4.70 | 4.84 | 4.88 |

## Task success by category (unique prompts)

| Category | n | Base + basic prompt | Base + few-shot | Base + schema harness | LoRA + basic prompt | LoRA + schema harness |
|---|---|---|---|---|---|---|
| category=ambiguous | 6 | 66.7% | 66.7% | 66.7% | 83.3% | 83.3% |
| category=args | 36 | 88.9% | 91.7% | 88.9% | 100.0% | 100.0% |
| category=multistep | 17 | 35.3% | 29.4% | 35.3% | 70.6% | 70.6% |
| category=no_tool | 8 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| category=recovery | 21 | 23.8% | 42.9% | 23.8% | 100.0% | 100.0% |
| category=single | 57 | 91.2% | 93.0% | 91.2% | 96.5% | 96.5% |
| split=iid_template | 58 | 77.6% | 81.0% | 77.6% | 96.5% | 96.5% |
| split=ood | 87 | 71.3% | 74.7% | 71.3% | 93.1% | 93.1% |

## Post-hoc diagnostics (unique prompts)

Multi-step answer correct: the final reply contains the right number, whether or not every required tool was called (the strict metric also requires `calculate` for arithmetic, as the system prompt instructs). Announced without call: the reply says "let me / I'll …" but emits no tool call, on prompts where a tool or clarification was expected.

| Run | Multi-step success (strict) | Multi-step answer correct (lenient) | Announced without call |
|---|---|---|---|
| Base + basic prompt | 35.3% | 76.5% | 13 |
| Base + few-shot | 29.4% | 76.5% | 9 |
| Base + schema harness | 35.3% | 76.5% | 15 |
| LoRA + basic prompt | 70.6% | 70.6% | 0 |
| LoRA + schema harness | 70.6% | 70.6% | 0 |

## Error types (unique prompts)

- **Base + basic prompt**: missed_tool_call 16, wrong_arguments 7, stopped_after_1_steps 7, step0_wrong_arguments 4, schema_error 2, called_tool_when_not_needed 2
- **Base + few-shot**: missed_tool_call 12, stopped_after_1_steps 8, wrong_arguments 7, step0_wrong_arguments 4, called_tool_when_not_needed 2
- **Base + schema harness**: missed_tool_call 18, wrong_arguments 7, stopped_after_1_steps 7, step0_wrong_arguments 4, called_tool_when_not_needed 2
- **LoRA + basic prompt**: step0_wrong_arguments 5, wrong_arguments 2, called_tool_when_not_needed 1
- **LoRA + schema harness**: step0_wrong_arguments 5, wrong_arguments 2, called_tool_when_not_needed 1

## Paired comparison on task success (unique prompts)

| A → B | Purpose | A | B | B-only wins | A-only wins | McNemar p | Δ 95% bootstrap CI |
|---|---|---|---|---|---|---|---|
| base_harness → lora_harness | Isolates fine-tuning (same harness) | 73.8% | 94.5% | 30 | 0 | 1.9e-09 | [+14.5, +27.6] pp |
| base_basic → lora_basic | Same basic prompt | 73.8% | 94.5% | 30 | 0 | 1.9e-09 | [+14.5, +27.6] pp |
| base_fewshot → lora_basic | Few-shot prompting vs fine-tuning | 77.2% | 94.5% | 25 | 0 | 6e-08 | [+11.0, +23.4] pp |
