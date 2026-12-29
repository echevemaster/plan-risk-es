"""Build training texts by combining written phrases with random plans: python -m src.phrases 100

The phrases are in data/training/phrases.json. The code picks them from a known plan, so the
correct answer needs no checking. Task names come from a local open model, once per topic.
"""

import json
import random
import re
import sys

from src.evaluate import ROOT, chat
from src.score import DURATION_KEYS
from src.training_data import DOMAINS, NAMES, WRITER, chat_row, random_plan

PHRASES = json.loads((ROOT / "data/training/phrases.json").read_text())
TASKS = ROOT / "data/training/tasks.json"
UNITS = ("cero un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho "
         "diecinueve veinte veintiún veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve").split()
TENS = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
HUNDREDS = {1: "ciento", 2: "doscientos", 3: "trescientos"}
LINK = {"FS": "after", "SS": "start_start", "FF": "finish_finish"}


def in_words(n):
    if n < 30:
        return UNITS[n]
    if n < 100:
        return TENS[n // 10] + (f" y {UNITS[n % 10]}" if n % 10 else "")
    return "cien" if n == 100 else HUNDREDS[n // 100] + (f" {in_words(n % 100)}" if n % 100 else "")


def days(n, words):
    return f"{in_words(n) if words else n} día{'s' if n != 1 else ''}"


def _upper(text):
    return text[:1].upper() + text[1:]


def compose(plan, style, rng):
    """Tell the plan with the phrases, in the order of its tasks."""
    words = style == "voice" or (style == "chat" and rng.random() < 0.3)
    pick = lambda kind: rng.choice(PHRASES[kind])
    low = lambda name: name[:1].lower() + name[1:]
    number = lambda n: re.sub(r"un$", "uno", in_words(n)) if words else str(n)

    def relation(t):
        links, name = t["depends_on"], low(t["name"])
        if not links:
            return [pick("free").format(A=name)]
        if len(links) == 2 and {d["type"] for d in links} == {"FS"}:
            return [pick("after_both").format(A=low(links[0]["task"]), C=low(links[1]["task"]), B=name)]
        return [pick(LINK[d["type"]]).format(A=low(d["task"]), B=name) for d in links]

    def duration(t, just_named):
        """With "eso" only when the task is the one just named."""
        name = low(t["name"])
        if t["likely"] is None:
            return pick("unknown_eso") if just_named and rng.random() < 0.5 else pick("unknown").format(T=name)
        times = {"N": days(t["likely"], words), "MIN": number(t["min"]), "MAX": number(t["max"])}
        if t["min"] == t["likely"]:
            return pick("duration_no_min").format(T=name, **times)
        return pick("duration_eso").format(**times) if just_named and rng.random() < 0.4 else pick("duration").format(T=name, **times)

    blocks = []
    for t in plan["tasks"]:
        first = rng.random() < 0.2  # the time comes before the order
        said = [duration(t, False), *relation(t)] if first else [*relation(t), duration(t, len(t["depends_on"]) < 2)]
        blocks.append(" ".join(_upper(x) for x in said))
    deadline = pick("deadline").format(N=days(plan["deadline_days"], words))
    blocks.insert(0 if rng.random() < 0.6 else len(blocks), deadline)
    if style == "notes":
        text = "\n".join(f"- {b}" for b in blocks)
    else:
        blocks = [pick("open"), *blocks, *([pick("close")] if rng.random() < 0.6 else [])]
        text = "\n".join(blocks) if style == "chat" else re.sub(r"[.:]", ",", " ".join(blocks)).lower().strip(", ")
    return re.sub(r"\bunos (1|un)\b", r"\1", text)


def rows(tasks, wanted, seed=1):
    rng, result = random.Random(seed), []
    while len(result) < wanted:
        topic = rng.choice(sorted(tasks))
        names = tasks[topic]
        chosen = sorted(rng.sample(range(len(names)), rng.randint(2, min(9, len(names)))))
        plan = random_plan([_upper(names[i]) for i in chosen], rng)
        if rng.random() < 0.3:  # people do not always tell things in order
            i = rng.randrange(len(plan["tasks"]) - 1)
            plan["tasks"][i:i + 2] = reversed(plan["tasks"][i:i + 2])
        style = rng.choice(["chat", "voice", "notes"])
        result.append({"topic": topic, "style": style, "text": compose(plan, style, rng), "plan": plan})
    return result


def write_tasks():
    """Ask the local model once for the tasks of every topic."""
    found = {}
    for topic in DOMAINS:
        answer, _ = chat(WRITER, [{"role": "user", "content": (
            f"Lista 10 tareas concretas y distintas para organizar {topic}, en el orden en que se harían. Cada una empieza con un "
            'verbo en infinitivo y tiene de 2 a 5 palabras, en minúsculas y sin números. Responde con JSON: {"tasks": ["..."]}')}], NAMES)
        names = [n.strip().rstrip(".").lower() for n in (answer or {"tasks": []})["tasks"]]
        names = [n for n in dict.fromkeys(names) if re.match(r"\w+[aeií]r\b", n) and not re.search(r"\d", n) and len(n.split()) <= 6]
        if len(names) >= 5:
            found[topic] = names
    TASKS.write_text(json.dumps(found, ensure_ascii=False, indent=2) + "\n")
    return found


if __name__ == "__main__":
    tasks = json.loads(TASKS.read_text()) if TASKS.exists() else write_tasks()
    # The last topics are kept apart, to watch the training on subjects it has not seen.
    apart = sorted(tasks)[-4:]
    sets = {"train": rows({k: v for k, v in tasks.items() if k not in apart}, int(sys.argv[1])),
            "valid": rows({k: tasks[k] for k in apart}, 12, seed=99)}
    (ROOT / "training").mkdir(exist_ok=True)
    for name, data in sets.items():
        (ROOT / f"training/{name}.jsonl").write_text(
            "".join(json.dumps(chat_row(r["text"], r["plan"]), ensure_ascii=False) + "\n" for r in data))
    print({name: len(data) for name, data in sets.items()}, "topics:", len(tasks))
