"""Compare a predicted plan with the correct one.

A prediction uses free-text task names. Each one is paired with at most one task of the
correct plan, by the `aliases` listed in the case. Durations are never used for pairing.
"""

import re
import unicodedata
from functools import lru_cache

DURATION_KEYS = ("min", "likely", "max")
FILLER = {"a", "ante", "con", "de", "del", "e", "el", "en", "la", "las", "lo", "los", "para", "y"}


def _normalise(text):
    """'Red_Desagüe', 'RedDesague' and 'red de desagüe' all become 'red desague'."""
    text = re.sub(r"(?<=[a-záéíóúñ])(?=[A-ZÁÉÍÓÚÑ])", " ", str(text))
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(w for w in re.findall(r"[a-z0-9]+", text) if w not in FILLER)


def _similarity(task, name):
    name = _normalise(name)
    hits = sum(_normalise(alias) in name for alias in task["aliases"])
    own = set(_normalise(task["name"]).split())
    return hits + 0.1 * len(own & set(name.split())) if hits else 0


def match(tasks, names):
    """Best one-to-one pairing. Returns {name position: task id}."""

    @lru_cache(maxsize=None)
    def best(i, used):
        if i == len(tasks):
            return 0, ()
        result = best(i + 1, used)
        for j, name in enumerate(names):
            similarity = 0 if used >> j & 1 else _similarity(tasks[i], name)
            if similarity:
                value, pairs = best(i + 1, used | 1 << j)
                if value + similarity > result[0]:
                    result = value + similarity, ((j, tasks[i]["id"]), *pairs)
        return result

    return dict(best(0, 0)[1])


def _implied(links):
    """Finish-to-start links that follow from chaining the given ones."""
    after = {}
    for source, target, kind in links:
        if kind == "FS":
            after.setdefault(source, set()).add(target)
    closure = set()
    for source in after:
        stack = list(after[source])
        while stack:
            target = stack.pop()
            if (source, target, "FS") not in closure:
                closure.add((source, target, "FS"))
                stack += after.get(target, ())
    return closure


def score(plan, prediction):
    """Raw counts for one description. Use `total` to turn them into rates."""
    prediction = prediction or {"deadline_days": None, "tasks": []}
    tasks, predicted = plan["tasks"], prediction["tasks"]
    pairs = match(tasks, [t["name"] for t in predicted])
    found = {task_id: predicted[j] for j, task_id in pairs.items()}

    durations = missing = detected = invented = 0
    for t in tasks:
        expected = [t[k] for k in DURATION_KEYS]
        got = [found[t["id"]][k] for k in DURATION_KEYS] if t["id"] in found else None
        if got is not None:
            milestone = expected == [0, 0, 0] and all(not v for v in got)
            durations += got == expected or milestone
        if expected == [None] * 3:
            missing += 1
            detected += got == expected
            invented += got is not None and got != expected

    ids = {}
    for j, t in enumerate(predicted):
        ids.setdefault(_normalise(t["name"]), pairs.get(j, f"extra-{j}"))
    expected_links = {(d["task"], t["id"], d["type"]) for t in tasks for d in t["depends_on"]}
    predicted_links = {
        (ids.get(_normalise(d["task"]), d["task"]), ids[_normalise(t["name"])], d["type"])
        for t in predicted for d in t["depends_on"]
    }
    predicted_links -= _implied(expected_links) - expected_links

    deadline = prediction["deadline_days"] == plan["deadline_days"]
    exact = (
        len(pairs) == len(tasks) == len(predicted) and durations == len(tasks)
        and predicted_links == expected_links and deadline
    )
    return {
        "plans": 1, "exact": int(exact), "deadline": int(deadline),
        "tasks": len(tasks), "tasks_predicted": len(predicted), "tasks_found": len(pairs), "durations": durations,
        "links": len(expected_links), "links_predicted": len(predicted_links),
        "links_found": len(expected_links & predicted_links),
        "missing": missing, "missing_detected": detected, "invented": invented,
    }


def total(scores):
    s = {k: sum(x[k] for x in scores) for k in scores[0]}
    return {
        "tasks_f1": 2 * s["tasks_found"] / (s["tasks"] + s["tasks_predicted"]),
        "durations": s["durations"] / s["tasks"],
        "dependencies_f1": 2 * s["links_found"] / (s["links"] + s["links_predicted"]),
        "deadline": s["deadline"] / s["plans"],
        "missing_detected": s["missing_detected"] / s["missing"] if s["missing"] else None,
        "invented": s["invented"] / s["missing"] if s["missing"] else None,
        "exact_plans": s["exact"] / s["plans"],
    }
