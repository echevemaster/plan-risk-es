"""Write synthetic training texts with a local open model: python -m src.training_data 20

Code invents each plan, so the correct answer is known. The model only names the tasks and
turns the facts into a text. Texts that lose or add a number, or that read as another plan, are thrown away.
"""

import json
import random
import re
import sys
import time
from collections import Counter

from src.assistant import said_numbers
from src.evaluate import ROOT, ask, chat, messages
from src.names import _hits
from src.score import DURATION_KEYS, _normalise
from src.simulate import simulate_plan

WRITER = "qwen3.5:4b"
# None of these is a topic of the validation or test sets.
DOMAINS = [
    "una huerta comunitaria", "un podcast", "un mural en una escuela", "el concierto de un coro", "una tesis de grado",
    "una campaña de vacunación de mascotas", "la restauración de un auto antiguo", "una biblioteca barrial",
    "un torneo de ajedrez", "la fabricación de muebles a pedido", "una excursión escolar", "un gallinero",
    "una exposición de fotografía", "la reparación de un techo", "un curso de cerámica", "una revista universitaria",
    "la compra de una máquina para un taller textil", "un censo de árboles", "una obra de teatro", "un invernadero",
    "una auditoría interna", "la renovación de una plaza", "una campaña de donación de sangre", "un videojuego pequeño",
]
COUNTRIES = {"AR": "Argentina", "MX": "México", "CO": "Colombia", "PE": "Perú", "CL": "Chile", "UY": "Uruguay", "EC": "Ecuador"}
STYLES = {
    "chat": "un mensaje de WhatsApp informal, en varias líneas cortas",
    "voice": "la transcripción de un audio, en minúsculas, todo seguido y con muletillas",
    "notes": "notas de una reunión, breves y en viñetas",
    "formal": "un correo formal, en párrafos",
}
RELATION = {
    "FS": "empieza cuando termina «{}»", "SS": "puede empezar cuando empieza «{}», sin esperar a que termine",
    "FF": "no puede terminar antes de que termine «{}»",
}
NAMES = {"type": "object", "properties": {"tasks": {"type": "array", "items": {"type": "string"}}}, "required": ["tasks"]}
TEXT = {"type": "object", "properties": {"texto": {"type": "string"}}, "required": ["texto"]}


def random_plan(names, rng):
    """A plan over these task names, in order, with random durations and links to earlier tasks."""
    tasks, ancestors = [], {}
    for i, name in enumerate(names):
        likely = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15, 18, 20])
        low = max(1, round(likely * rng.uniform(0.5, 0.85)))
        high = max(likely + 1, round(likely * rng.uniform(1.3, 2.2)))
        links = []
        if i and rng.random() < 0.85:
            earlier = names[max(0, i - 3):i]
            for other in rng.sample(earlier, 2 if len(earlier) > 1 and rng.random() < 0.3 else 1):
                if any(other in ancestors[d["task"]] or d["task"] in ancestors[other] for d in links):
                    continue  # already implied by the other link
                links.append({"task": other, "type": rng.choices(["FS", "SS", "FF"], [90, 6, 4])[0]})
        ancestors[name] = set().union(*({d["task"]} | ancestors[d["task"]] for d in links))
        tasks.append({"name": name, "min": low, "likely": likely, "max": high, "depends_on": links})
    numbered = [{**t, "id": t["name"], "min": t["likely"], "max": t["likely"]} for t in tasks]
    planned = simulate_plan({"deadline_days": None, "tasks": numbered})["planned_days"]
    if rng.random() < 0.35:
        rng.choice(tasks).update(dict.fromkeys(DURATION_KEYS))
    return {"deadline_days": round(planned * rng.uniform(1.0, 1.35)), "tasks": tasks}


def brief(topic, plan):
    """The facts the writer has to tell."""
    lines = [f"Proyecto: {topic}.", f"Plazo total: {plan['deadline_days']} días hábiles."]
    for t in plan["tasks"]:
        time_ = ("no se sabe cuánto tarda" if t["likely"] is None else
                 f"lo normal son {t['likely']} días, mínimo {t['min']}, máximo {t['max']}")
        links = "; ".join(RELATION[d["type"]].format(d["task"]) for d in t["depends_on"]) or "puede empezar ya, no espera a ninguna"
        lines.append(f"- {t['name']}: {time_}; {links}.")
    return "\n".join(lines)


def faithful(text, plan):
    """True when the text has every number of the plan and no other one."""
    expected = {t[k] for t in plan["tasks"] for k in DURATION_KEYS} - {None} | {plan["deadline_days"]}
    said = said_numbers(text)
    return expected <= said and {int(n) for n in re.findall(r"\d+", text)} <= expected


def same_plan(plan, reading):
    """True when another reading of the text finds the same tasks, durations and links, whatever the link type."""
    if not reading or len(reading["tasks"]) != len(plan["tasks"]):
        return False
    days = lambda t: [t[k] for k in DURATION_KEYS]
    left, found = list(reading["tasks"]), {}
    for t in plan["tasks"]:
        same = [r for r in left if days(r) == days(t) and _hits(t["name"], r["name"])]
        if not same:
            return False
        best = max(same, key=lambda r: _hits(t["name"], r["name"]))
        left.remove(best)
        found[_normalise(best["name"])] = t["name"]
    links = {(found.get(_normalise(d["task"])), found[_normalise(r["name"])]) for r in reading["tasks"] for d in r["depends_on"]}
    return links == {(d["task"], t["name"]) for t in plan["tasks"] for d in t["depends_on"]}


def chat_row(text, plan):
    answer = json.dumps(plan, ensure_ascii=False)
    return {"messages": [*messages(text, False), {"role": "assistant", "content": answer}]}


def write_text(topic, style, country, rng):
    """((text, plan), "kept"), or (None, reason) if the text cannot be trusted."""
    count = rng.randint(4, 8)
    named, _ = chat(WRITER, [{"role": "user", "content": (
        f"Nombra {count} tareas concretas y distintas para organizar {topic}, en el orden en que se harían. "
        'Nombres de 1 a 4 palabras, sin números. Responde con JSON: {"tasks": ["..."]}')}], NAMES)
    names = list(dict.fromkeys(n.strip() for n in (named or {"tasks": []})["tasks"]))
    if not 3 <= len(names) <= 9 or len({_normalise(n) for n in names}) < len(names) or re.search(r"\d", "".join(names)):
        return None, "names"
    plan = random_plan(names, rng)
    answer, _ = chat(WRITER, [{"role": "user", "content": (
        f"Escribe {STYLES[style]}, en español de {COUNTRIES[country]}, donde una persona cuenta este plan a su equipo.\n\n"
        f"{brief(topic, plan)}\n\nReglas:\n- Incluye todas las tareas, todos los números en días y qué va antes de qué.\n"
        "- Si no se sabe cuánto tarda una tarea, dilo.\n- No agregues otros números, fechas, precios ni nombres de personas.\n"
        "- No copies la lista: cuéntalo como lo diría una persona.\n" 'Responde con JSON: {"texto": "..."}')}], TEXT)
    text = answer["texto"].strip() if answer else ""
    if not faithful(text, plan):
        return None, "numbers"
    reading, _ = ask(WRITER, text, with_example=True)
    return ((text, plan), "kept") if same_plan(plan, reading) else (None, "reading")


def main(wanted, seed=1):
    rng, rows, tries, start, reasons = random.Random(seed), [], 0, time.time(), Counter()
    out = ROOT / "training/raw.jsonl"
    out.parent.mkdir(exist_ok=True)
    with out.open("w") as f:
        while len(rows) < wanted and tries < 4 * wanted:
            topic, style, country = rng.choice(DOMAINS), rng.choice(list(STYLES)), rng.choice(list(COUNTRIES))
            tries += 1
            made, reason = write_text(topic, style, country, rng)
            reasons[reason] += 1
            print(len(rows), dict(reasons), f"{time.time() - start:.0f} s", flush=True)
            if made:
                rows.append(made)
                f.write(json.dumps({"topic": topic, "style": style, "country": country, "text": made[0], "plan": made[1]},
                                   ensure_ascii=False) + "\n")
                f.flush()
    print(f"{len(rows)} texts kept of {tries}, {time.time() - start:.0f} s, {dict(reasons)}")


if __name__ == "__main__":
    main(int(sys.argv[1]))
