Planned 300 iters. The hardware watchdog stopped training after iter 150 (swap grew 2.04 GB > 2.0 GB limit, at the iter-150 validation pass).
adapters.safetensors == 0000100_adapters.safetensors (iter 100).
Validation loss: iter 1 = 2.366, iter 50 = 0.357, iter 100 = 0.092, iter 150 = 0.235.
Iter 100 has the lowest validation loss, so it is the checkpoint selected by early stopping; it is used for all LoRA evaluations.
