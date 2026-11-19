#!/usr/bin/env bash
# Full experiment, every step under the hardware watchdog. Stops at the first failure;
# rerunning resumes (evals skip finished cases, training is skipped if the adapter exists).
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
WD="$PY scripts/watchdog.py --min-start-avail-gb 4.5 --min-avail-gb 1.0 --max-swap-growth-gb 2.0"
ADAPTER=adapters/r8_l4_300

ev() {  # run condition [adapter]
  local run=$1 cond=$2 ad=${3:-}
  if [ -f "results/$run/metrics.json" ] && [ "$($PY -c "import json;print(json.load(open('results/$run/metrics.json'))['n'])")" = 200 ]; then
    echo "== $run already complete"; return; fi
  echo "== eval $run ($cond) $(date +%T)"
  $WD --log "results/$run/mem.csv" -- $PY eval/harness.py --run "$run" --condition "$cond" ${ad:+--adapter $ad}
}

ev base_basic basic
ev base_fewshot fewshot
ev base_harness harness

if [ ! -f "$ADAPTER/adapters.safetensors" ]; then
  echo "== train $(date +%T)"
  mkdir -p results/train_r8_l4_300
  $WD --log results/train_r8_l4_300/mem.csv -- .venv/bin/mlx_lm.lora \
    --model mlx-community/Qwen3-8B-4bit --train --data ./data -c configs/lora_r8.yaml \
    --iters 300 --batch-size 1 --learning-rate 1e-4 --max-seq-length 1024 --num-layers 4 \
    --mask-prompt --grad-checkpoint --steps-per-report 10 --steps-per-eval 50 --val-batches 25 \
    --save-every 100 --seed 0 --adapter-path "$ADAPTER" 2>&1 | tee results/train_r8_l4_300/train.log
fi

ev lora_basic basic "$ADAPTER"
ev lora_harness harness "$ADAPTER"
echo "== ALL DONE $(date +%T)"
