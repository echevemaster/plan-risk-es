"""Build the Hugging Face model folder: python -m src.publish_model ADAPTER_DIR. It uploads nothing."""

import json
import shutil
import sys
from pathlib import Path

from src.evaluate import PROMPT, ROOT

NAME = "plan-risk-es-qwen3-1.7b-lora"
KEPT = ("model", "fine_tune_type", "num_layers", "lora_parameters", "learning_rate", "batch_size", "mask_prompt", "max_seq_length", "seed")
CODE = ("answers", "links", "names", "score")  # what example.py needs to repair an answer


def write(adapter, target):
    target.mkdir(parents=True, exist_ok=True)
    for name in ("README.md", "LICENSE", "example.py"):
        shutil.copy(ROOT / "model" / name, target / name)
    (target / "src").mkdir(exist_ok=True)
    for name in CODE:
        shutil.copy(ROOT / "src" / f"{name}.py", target / "src" / f"{name}.py")
    shutil.copy(adapter / "adapters.safetensors", target / "adapters.safetensors")
    (target / "prompt.txt").write_text(PROMPT)
    config = json.loads((adapter / "adapter_config.json").read_text())
    (target / "adapter_config.json").write_text(json.dumps({k: config[k] for k in KEPT}, indent=2) + "\n")


if __name__ == "__main__":
    write(Path(sys.argv[1]), ROOT / "dist" / NAME)
    print(f"Written to dist/{NAME}")
