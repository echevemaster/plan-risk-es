"""Score a model with mlx-lm, with or without a trained adapter.

Usage (in the training environment): python -m src.evaluate_tuned MODEL [ADAPTER_DIR] [--heldout] [--limit N]
Answers are not forced to follow the JSON schema, so an answer that src/answers.py cannot read counts as empty.
"""

import sys
import time

from mlx_lm import generate, load

from src.answers import parse
from src.evaluate import ROOT, examples, messages, rescore, save


def main(args):
    folder = "data/heldout" if "--heldout" in args else "data"
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else None
    named = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--limit")]
    adapter = named[1] if len(named) > 1 else None
    model, tokenizer = load(named[0], adapter_path=adapter)
    rows = []
    for example, _ in list(examples(folder))[:limit]:
        text = (ROOT / folder / "descriptions" / f"{example['id']}.txt").read_text().strip()
        prompt = tokenizer.apply_chat_template(messages(text, False), add_generation_prompt=True, enable_thinking=False)
        start = time.time()
        content = generate(model, tokenizer, prompt, max_tokens=3000)
        rows.append({"id": example["id"], "country": example["country"], "seconds": round(time.time() - start, 1),
                     "prediction": parse(content) or content})
        print(example["id"], rows[-1]["seconds"], "s", "" if parse(content) else "INVALID", file=sys.stderr, flush=True)
    name = "tuned" if adapter else "base"
    save(rescore({"model": f"{named[0]} ({name}, mlx)", "set": folder, "rows": rows}),
         ROOT / "training" / f"{name}-{folder.replace('/', '-')}.json")


if __name__ == "__main__":
    main(sys.argv[1:])
