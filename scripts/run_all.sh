#!/usr/bin/env bash
# Full v2 experiment, every step under the hardware watchdog. Stops at the first failure;
# rerunning resumes (evals skip finished cases; training is skipped once a checkpoint is selected).
# v1 (first run, 885-row train set, test set with duplicates) is archived in results/v1/.
set -euo pipefail
cd "$(dirname "$0")/.."
PY=.venv/bin/python
WD="$PY scripts/watchdog.py --min-start-avail-gb ${MIN_START:-4.5} --min-avail-gb 1.0 --max-swap-growth-gb 2.0"
V=results/v2
ADAPTER=adapters/r8_l4_v2

ev() {  # run condition [adapter]
  local run=$1 cond=$2 ad=${3:-}
  if [ -f "$V/$run/metrics.json" ] && [ "$($PY -c "import json;print(json.load(open('$V/$run/metrics.json'))['n'])")" = 200 ]; then
    echo "== $run already complete"; return; fi
  echo "== eval $run ($cond) $(date +%T)"
  mkdir -p "$V/$run"
  $WD --log "$V/$run/mem.csv" -- $PY eval/harness.py --run "v2/$run" --condition "$cond" ${ad:+--adapter $ad}
}

ev base_basic basic
ev base_fewshot fewshot
ev base_harness harness

if [ ! -f "$ADAPTER/checkpoint.json" ]; then
  echo "== train $(date +%T)"
  mkdir -p "$V/train"
  # the watchdog may stop training early; checkpoints saved before that are still usable
  $WD --log "$V/train/mem.csv" -- .venv/bin/mlx_lm.lora \
    --model mlx-community/Qwen3-8B-4bit --train --data ./data -c configs/lora_r8.yaml \
    --iters 200 --batch-size 1 --learning-rate 1e-4 --max-seq-length 1024 --num-layers 4 \
    --mask-prompt --grad-checkpoint --steps-per-report 10 --steps-per-eval 50 --val-batches 10 \
    --save-every 50 --seed 0 --adapter-path "$ADAPTER" 2>&1 | tee "$V/train/train.log" || true
  $PY scripts/pick_checkpoint.py "$V/train/train.log" "$ADAPTER"
fi

ev lora_basic basic "$ADAPTER"
ev lora_harness harness "$ADAPTER"
$PY scripts/report.py
echo "== ALL DONE $(date +%T)"
