"""Print the table of the fine-tuned model: python -m src.report_tuned"""

import json

from src.answers import parse
from src.evaluate import ROOT, rescore
from src.links import repair

EMPTY = {"deadline_days": None, "tasks": []}
ROWS = {"Tasks (F1)": "tasks_f1", "Exact durations (%)": "durations", "Dependencies (F1)": "dependencies_f1", "Deadline (%)": "deadline",
        "Missing durations detected (%)": "missing_detected", "Missing durations invented (%)": "invented", "Plans without errors (%)": "exact_plans"}


def scores(name):
    """Totals after the code rules, plus the number of answers that could not be read."""
    data, unreadable = json.loads((ROOT / f"results/tuned/{name}.json").read_text()), 0
    for row in data["rows"]:
        plan = row["prediction"] if isinstance(row["prediction"], dict) else parse(row["prediction"])
        unreadable += plan is None
        row["prediction"] = repair(plan or EMPTY)
    return rescore(data)["total"], unreadable


def table(names):
    found = [scores(n) for n in names]
    lines = ["| | " + " | ".join(names) + " |", "|---" * (len(names) + 1) + "|"]
    lines += [f"| {label} | " + " | ".join(str(round(100 * total[key])) for total, _ in found) + " |" for label, key in ROWS.items()]
    return "\n".join([*lines, "| Unreadable answers | " + " | ".join(str(n) for _, n in found) + " |"])


if __name__ == "__main__":
    print(table(["test-original", "test-first-version", "test-tuned"]), "\n")
    print(table(["validation-original", "validation-tuned"]))
