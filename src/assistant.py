"""Turn a loose request into a plan by asking for what is missing, then compute its risk.

The model only reads what the person wrote. The code decides what to ask, removes any
duration the person did not say, and does all the calculations.
"""

import re
from os.path import commonprefix

from src.evaluate import SCHEMA, chat, messages
from src.score import _normalise
from src.simulate import DURATION_KEYS, simulate_plan

MODEL = "qwen3.5:4b"
WEEK, MONTH = 5, 21  # working days
WORDS = {w: i for i, w in enumerate(
    "cero un dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete "
    "dieciocho diecinueve veinte".split())} | {"una": 1, "uno": 1, "veinticinco": 25, "treinta": 30, "cuarenta": 40,
    "cincuenta": 50, "sesenta": 60, "noventa": 90}
ORDER = re.compile(r"\b(despues|antes|primero|luego|cuando|orden|mientras|a la par|a la vez|al mismo tiempo|en paralelo|"
                   r"termin\w+|una vez|hasta|depend\w+|seguid\w*|sigue\w*|final\w*|ultim\w+|previ\w+)\b")
DEADLINE = re.compile(r"\b(en|dentro de|menos de|maximo|tengo)\s+(\d+|" + "|".join(WORDS) + r")\s+(dia|semana|mes)")
RANGE = re.compile(r"\b(entre|minimo|al menos|por lo menos|\w+ (dias? )?a \w+)\b")
ACCEPTS = re.compile(r"^\s*(si|ok|dale|bueno|perfecto|esas|esta bien|de acuerdo)\b|\btodas\b")
SUGGESTION = {"type": "object", "properties": {"tasks": {"type": "array", "items": {"type": "string"}}}, "required": ["tasks"]}


def new_state():
    return {"said": "", "asked": [], "ideas": [], "waiting": None, "result": None, "plan": None}


def said_numbers(text):
    """Every number of working days the text could mean: digits, words, weeks and months."""
    text = _strip_accents(text.lower())
    number = r"(\d+|" + "|".join(sorted(WORDS, key=len, reverse=True)) + r")"
    value = lambda w: int(w) if w.isdigit() else WORDS[w]
    found = {value(m) for m in re.findall(rf"\b{number}\b", text) if m not in ("un", "una", "uno")}
    for unit, days in ((r"dias?", 1), (r"semanas?", WEEK), (r"mes(?:es)?", MONTH)):
        for low, high in re.findall(rf"\b{number}(?:\s*(?:a|o|y|-)\s*{number})?\s+{unit}\b", text):
            found |= {value(w) * days for w in (low, high) if w}
    return found


def _strip_accents(text):
    return text.translate(str.maketrans("áéíóúü", "aeiouu"))


def _key(name):
    """Names made only of words the normaliser drops, such as "A", keep their own text."""
    return _normalise(name) or name.strip().lower()


def _reaches(links, start, goal):
    stack, seen = [start], set()
    while stack:
        node = stack.pop()
        if node == goal:
            return True
        if node not in seen:
            seen.add(node)
            stack += links[node]
    return False


def _same_word(word, heard):
    if len(word) < 4:
        return heard == word
    if len(heard) == 4 and len(word) > 4 and heard not in ("pero", "para", "como"):
        return heard[:3] == word[:3]  # mudo, mudanza
    shared = len(commonprefix([word, heard]))
    return shared >= 4 and 2 * shared >= max(len(word), len(heard))


def _hits(name, text):
    """How many words of the name are in the text, whatever their ending (mudanza, mudarme)."""
    words, heard = _key(name).split(), _normalise(text).split() + _strip_accents(text.lower()).split()
    return sum(any(_same_word(w, h) for h in heard) for w in words)


def _mentioned(name, text):
    return 2 * _hits(name, text) > len(_key(name).split())


def _about(names, sentence):
    """The tasks a sentence talks about: those sharing the most words with it."""
    hits = {n: _hits(n, sentence) for n in names}
    best = max(hits.values(), default=0)
    return [n for n in names if best and hits[n] == best]


def _sentences(said):
    return [s for s in re.split(r"[.;\n]", said) if s.strip()]


def _deadline(names, said):
    """The last total time in the text: "en 2 meses" away from any task, or the answer to the deadline question."""
    found = None
    for sentence in _sentences(said):
        plain = _strip_accents(sentence.lower())
        if "plazo" in plain or (DEADLINE.search(plain) and not _about(names, sentence)):
            found = max(said_numbers(sentence), default=None) or found
    return found


def _numbers_for(name, names, said):
    """Numbers said about one task. A sentence that names no task may be about any of them, unless it is the deadline."""
    found = set()
    for sentence in _sentences(said):
        about = _about(names, sentence)
        plain = _strip_accents(sentence.lower())
        if name in about or not (about or "plazo" in plain or DEADLINE.search(plain)):
            found |= said_numbers(sentence)
    return found


def _said_likely(name, names, low, high, said):
    """The usual duration when the sentence that names the task says it, given its maximum and perhaps its minimum."""
    for sentence in _sentences(said):
        numbers = said_numbers(sentence)
        if name not in _about(names, sentence) or high not in numbers:
            continue
        inside = [n for n in numbers if (low or 0) < n < high]
        if len(inside) == 1 and (low is None or low in numbers):
            return inside[0]
        if numbers == {low, high} and not RANGE.search(_strip_accents(sentence.lower())):
            return low  # "1 día, como mucho 2"
    return None


def clean(raw, said):
    """Keep only what the person said. Returns the plan and notes about anything assumed or left out."""
    notes, names = [], [t["name"] for t in raw["tasks"]]
    tasks, ids = [], {}
    for t in raw["tasks"]:
        key = _key(t["name"])
        if not key or key in ids:
            continue
        if not _mentioned(t["name"], said):
            notes.append(f"No incluí «{t['name']}» porque no aparece en la conversación.")
            continue
        ids[key] = f"t{len(tasks) + 1}"
        known = _numbers_for(t["name"], names, said)
        low, likely, high = (t[k] if t[k] in known else None for k in DURATION_KEYS)
        if None not in (low, likely, high):
            low, likely, high = sorted((low, likely, high))
        elif likely is None and high is not None:
            if low is not None:
                low, high = sorted((low, high))
            likely = _said_likely(t["name"], names, low, high, said)
        if likely is None and None not in (low, high):
            likely = round((low + high) / 2)
            notes.append(f"{t['name']}: usé {likely} días, el punto medio entre {low} y {high}.")
        elif likely is not None:
            low = low if low is not None and low <= likely else None
            high = high if high is not None and high >= likely else None
        tasks.append({"id": ids[key], "name": t["name"].strip(), "min": low, "likely": likely, "max": high,
                      "depends_on": [], "raw": t["depends_on"]})
    before = {t["id"]: [] for t in tasks}
    ordered = ORDER.search(_strip_accents(said.lower()))
    for t in tasks:
        for d in t.pop("raw"):
            other = ids.get(_key(d["task"]))
            if ordered and other and other not in before[t["id"]] and not _reaches(before, other, t["id"]):
                before[t["id"]].append(other)
                t["depends_on"].append({"task": other, "type": "FS"})
    return {"deadline_days": _deadline(names, said), "tasks": tasks}, notes


def next_question(plan, asked):
    """The most useful missing piece, as (kind, text), or None when the plan can be calculated."""
    tasks = plan["tasks"]
    bullets = lambda ts: "\n".join(f"- {t['name']}" for t in ts)
    unknown = [t for t in tasks if t["likely"] is None]
    if unknown:
        intro = ("Sin un tiempo aproximado no puedo calcular el riesgo. Una estimación a ojo alcanza. ¿Cuántos días hábiles llevan?"
                 if "duration" in asked else
                 "¿Cuántos días hábiles lleva cada una? Lo normal y, si es posible, el mínimo y el máximo.")
        return "duration", f"{intro}\n{bullets(unknown)}"
    if len(tasks) > 1 and not any(t["depends_on"] for t in tasks) and "order" not in asked:
        return "order", f"¿En qué orden van? ¿Cuáles tienen que terminar antes de empezar otra?\n{bullets(tasks)}"
    fixed = [t for t in tasks if t["likely"] > 1 and (t["min"] is None or t["max"] is None or t["min"] == t["max"])]
    if fixed and "range" not in asked:
        return "range", ("¿Cuánto llevarían como mínimo, si todo sale bien, y como máximo, si se complica? "
                         f"Si no se sabe, se puede decir «no sé».\n{bullets(fixed)}")
    if plan["deadline_days"] is None and "deadline" not in asked:
        return "deadline", "¿Hay un plazo total, en días hábiles? Si no hay, se puede decir «no hay»."
    return None


def explain(plan, result, notes):
    names = {t["id"]: t["name"] for t in plan["tasks"]}
    days = lambda n: f"{round(n)} días"
    lines = []
    if result["deadline_probability"] is not None:
        lines.append(f"**Probabilidad de cumplir el plazo de {plan['deadline_days']} días hábiles: "
                     f"{round(100 * result['deadline_probability'])} %**\n")
    lines += [f"- Si todo dura lo normal: **{days(result['planned_days'])}**",
              f"- Para tener 80 % de confianza: **{days(result['p80_days'])}**" if result["p80_days"] is not None else
              "- Sin mínimos y máximos distintos no puedo calcular la probabilidad de atraso.",
              "- Un atraso en estas tareas atrasa todo: " + ", ".join(names[i] for i in result["critical_path"]),
              "", "| Tarea | Normal | Mínimo | Máximo | Va después de |", "|---|---|---|---|---|"]
    cell = lambda text: text.replace("|", "/")
    for t in plan["tasks"]:
        after = ", ".join(names[d["task"]] for d in t["depends_on"]) or "nada"
        lines.append(f"| {cell(t['name'])} | {t['likely']} | {t['min']} | {t['max']} | {cell(after)} |")
    if notes:
        lines += ["", "**Supuestos**"] + [f"- {n}" for n in notes]
    return "\n".join(lines + ["", "Si algo no está bien, se puede corregir con otro mensaje."])


def _in_context(state, message):
    """The answer with what it refers to. The questions themselves never reach the model: it takes them for facts."""
    if state["waiting"] == "deadline":
        return f"Plazo total: {message}"
    if state["waiting"] == "tasks" and state["ideas"] and ACCEPTS.search(_strip_accents(message.lower())):
        return f"Tareas: {', '.join(state['ideas'])}. {message}"
    unknown = [t["name"] for t in state["plan"]["tasks"] if t["likely"] is None] if state["plan"] else []
    if state["waiting"] == "duration" and len(unknown) == 1:
        return f"{unknown[0]}: {message}"
    return message


def step(state, message, extract, suggest):
    """Handle one message. `extract` and `suggest` call the model; tests pass fakes."""
    state = {**state, "asked": list(state["asked"]), "result": None}
    state["said"] = (state["said"] + "\n\n" + _in_context(state, message)).strip()
    raw = extract(state["said"])
    if raw is None:
        return state, "No pude leer ese mensaje. ¿Se puede contar de otra forma, con las tareas y sus tiempos?"
    plan, notes = clean(raw, state["said"])
    state["plan"] = plan
    if not plan["tasks"] or (len(plan["tasks"]) == 1 and "tasks" not in state["asked"]):
        state["ideas"] = suggest(state["said"])
        ideas = "\n".join(f"- {name}" for name in state["ideas"])
        so_far = f"Por ahora entendí una sola tarea: {plan['tasks'][0]['name']}. " if plan["tasks"] else ""
        kind, text = "tasks", (so_far + "¿Qué tareas hay que hacer? Estas son ideas para empezar, no datos del proyecto. "
                               f"¿Cuáles van, cuáles sobran y cuáles faltan?\n{ideas}")
    else:
        kind, text = next_question(plan, state["asked"]) or (None, "")
    if kind:
        state["asked"].append(kind)
        state["waiting"] = kind
        return state, text
    for t in plan["tasks"]:
        if t["min"] is None or t["max"] is None:
            t["min"], t["max"] = (t["likely"] if t[k] is None else t[k] for k in ("min", "max"))
            notes.append(f"{t['name']}: falta el mínimo o el máximo, así que el riesgo real puede ser mayor.")
    state["result"], state["waiting"] = simulate_plan(plan, seed=1), None
    return state, explain(plan, state["result"], notes)


def ollama_extract(said):
    return chat(MODEL, messages(said, True), SCHEMA)[0]


def ollama_suggest(said):
    system = ("Propón entre 4 y 7 tareas habituales para el proyecto del usuario, en orden y con nombres cortos en español. "
              'No des duraciones. Responde solo con JSON: {"tasks": ["..."]}')
    answer, _ = chat(MODEL, [{"role": "system", "content": system}, {"role": "user", "content": said}], SUGGESTION)
    return answer["tasks"][:7] if answer else []
