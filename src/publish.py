"""Build the Hugging Face dataset folder: python -m src.publish. It uploads nothing."""

import json
import shutil
from pathlib import Path

from src.simulate import apply_missing

ROOT = Path(__file__).parents[1]
CARD = ROOT / "dataset/README.md"
SPLITS = {"validation": "data", "test": "data/heldout"}


def rows(folder):
    """One row per text, with the plan as that text tells it."""
    result = []
    for path in sorted((ROOT / folder / "cases").glob("*.json")):
        case = json.loads(path.read_text())
        for example in case["examples"]:
            result.append({
                "id": example["id"], "case_id": case["case_id"],
                "text": (ROOT / folder / "descriptions" / f"{example['id']}.txt").read_text().strip(),
                "country": example["country"], "style": example["style"], "domain": case["domain"],
                "author": example["author"], "missing": example["missing"],
                "plan": apply_missing(case["plan"], example["missing"]), "source": case["source"],
            })
    return result


def write(target):
    (target / "data").mkdir(parents=True, exist_ok=True)
    for name, folder in SPLITS.items():
        lines = [json.dumps(row, ensure_ascii=False) for row in rows(folder)]
        (target / "data" / f"{name}.jsonl").write_text("\n".join(lines) + "\n")
    shutil.copy(CARD, target / "README.md")
    shutil.copy(ROOT / "src/score.py", target / "score.py")


if __name__ == "__main__":
    write(ROOT / "dist/plan-risk-es")
    print("Written to dist/plan-risk-es")
