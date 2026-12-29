"""Turn a project description into a plan: python example.py "TEXT" (needs mlx-lm and Apple silicon)."""

import json
import sys
from pathlib import Path

from mlx_lm import generate, load

from src.answers import parse
from src.links import repair

HERE = Path(__file__).parent

if __name__ == "__main__":
    model, tokenizer = load(json.loads((HERE / "adapter_config.json").read_text())["model"], adapter_path=str(HERE))
    messages = [{"role": "system", "content": (HERE / "prompt.txt").read_text()}, {"role": "user", "content": sys.argv[1]}]
    prompt = tokenizer.apply_chat_template(messages, add_generation_prompt=True, enable_thinking=False)
    answer = generate(model, tokenizer, prompt, max_tokens=3000)
    plan = parse(answer)
    print(json.dumps(repair(plan), ensure_ascii=False, indent=2) if plan else f"Unreadable answer:\n{answer}")
