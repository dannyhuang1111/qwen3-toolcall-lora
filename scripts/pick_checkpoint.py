"""Select the saved checkpoint with the lowest validation loss and make it the adapter.

Reads the mlx_lm.lora log, keeps only iterations that have a saved
NNNNNNN_adapters.safetensors, copies the best one to adapters.safetensors and
writes checkpoint.json describing the choice.

  python scripts/pick_checkpoint.py results/v2/train/train.log adapters/r8_l4_v2
"""

import json
import re
import shutil
import sys
from pathlib import Path

log, adapter_dir = Path(sys.argv[1]), Path(sys.argv[2])
text = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(errors="ignore").replace("\r", "\n"))
vals = {int(i): float(v) for i, v in re.findall(r"^\s*(\d+)\s+val\s+([\d.]+)", text, re.M)}
saved = {int(p.name[:7]): p for p in adapter_dir.glob("[0-9]" * 7 + "_adapters.safetensors")}
cands = {i: v for i, v in vals.items() if i in saved}
if not cands:
    sys.exit(f"no checkpoint with a validation loss: vals={vals} saved={sorted(saved)}")
best = min(cands, key=cands.get)
shutil.copyfile(saved[best], adapter_dir / "adapters.safetensors")
info = {"selected_iter": best, "val_loss": cands[best], "all_val_losses": vals,
        "saved_iters": sorted(saved), "rule": "lowest validation loss among saved checkpoints"}
(adapter_dir / "checkpoint.json").write_text(json.dumps(info, indent=2))
print(json.dumps(info))
