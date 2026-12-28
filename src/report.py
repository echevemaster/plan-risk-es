"""Print the README result tables from the saved evaluations: python -m src.report"""

import copy
import json

from src.evaluate import ROOT, rescore

MODELS = {"qwen3.5:2b": "qwen3.5-2b", "gemma4:e2b": "gemma4-e2b", "qwen3.5:4b": "qwen3.5-4b"}


def forced_fs(result):
    """The same answers with every relation rewritten to FS by code, scored again."""
    result = copy.deepcopy(result)
    for row in result["rows"]:
        for t in row["prediction"]["tasks"]:
            for d in t["depends_on"]:
                d["type"] = "FS"
    return rescore(result)


def column(folder, run):
    """The figures of one run, in the order of the table rows."""
    load = lambda name: rescore(json.loads((ROOT / folder / f"{name}.json").read_text()))
    result = load(run)
    fixed = forced_fs(result)
    count = lambda r, key: sum(row["score"][key] for row in r["rows"])
    pct = lambda r, key: round(100 * r["total"][key])
    asked = ROOT / folder / f"{run}-fs.json"
    return {
        "Tasks (F1)": pct(result, "tasks_f1"),
        "Exact durations (%)": pct(result, "durations"),
        "Dependencies (F1)": pct(result, "dependencies_f1"),
        "Dependencies, `--default-fs` instruction (F1)": pct(load(f"{run}-fs"), "dependencies_f1") if asked.exists() else "not run",
        "Dependencies, every relation set to FS by code (F1)": pct(fixed, "dependencies_f1"),
        f"Missing durations detected (of {count(result, 'missing')})": count(result, "missing_detected"),
        f"Plans without errors (of {len(result['rows'])})": count(result, "exact"),
        f"Plans without errors, FS by code (of {len(result['rows'])})": count(fixed, "exact"),
    }


def table(folder, suffixes):
    columns = {m: [column(folder, run + s) for s in suffixes] for m, run in MODELS.items()}
    lines = ["| | " + " | ".join(columns) + " |", "|---" * (len(columns) + 1) + "|"]
    for label in next(iter(columns.values()))[0]:
        lines.append(f"| {label} | " + " | ".join(" / ".join(str(c[label]) for c in cs) for cs in columns.values()) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    print("Validation (without / with the worked example)\n\n" + table("results", ["", "-example"]))
    print("\nTest (with the worked example)\n\n" + table("results/heldout", ["-example"]))
