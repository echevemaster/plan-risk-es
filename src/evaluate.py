"""Ask a local Ollama model to extract every plan, and score the answers.

Usage: python -m src.evaluate qwen3.5:2b
       python -m src.evaluate qwen3.5:2b --example
       python -m src.evaluate qwen3.5:2b --default-fs
       python -m src.evaluate qwen3.5:2b --heldout
       python -m src.evaluate --rescore results/*.json
"""

import json
import sys
import time
import urllib.request
from pathlib import Path

from src.score import score, total
from src.simulate import apply_missing

ROOT = Path(__file__).parents[1]
URL = "http://localhost:11434/api/chat"
DAYS = {"type": ["integer", "null"]}
SCHEMA = {
    "type": "object",
    "properties": {
        "deadline_days": DAYS,
        "tasks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "min": DAYS,
                    "likely": DAYS,
                    "max": DAYS,
                    "depends_on": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "task": {"type": "string"},
                                "type": {"type": "string", "enum": ["FS", "SS", "FF"]},
                            },
                            "required": ["task", "type"],
                        },
                    },
                },
                "required": ["name", "min", "likely", "max", "depends_on"],
            },
        },
    },
    "required": ["deadline_days", "tasks"],
}
PROMPT = """Extrae el plan del proyecto descrito por el usuario y responde solo con JSON.

- deadline_days: plazo total en días hábiles.
- tasks: una entrada por cada tarea, con un nombre corto y único.
- min, likely, max: duración mínima, más probable y máxima en días hábiles (1 semana = 5 días).
- Si el texto no dice cuánto dura una tarea, usa null en min, likely y max. No inventes duraciones.
- depends_on: solo las tareas de las que depende directamente, con el mismo nombre usado en tasks. Si no depende de ninguna, usa [].
- type: "FS" si empieza cuando la otra termina; "SS" si puede empezar cuando la otra empieza; "FF" si no puede terminar antes que la otra.

Esquema JSON:
""" + json.dumps(SCHEMA)
TYPE_RULE = next(line for line in PROMPT.splitlines() if line.startswith("- type:"))
DEFAULT_FS_RULE = (
    '- type: usa siempre "FS" (empieza cuando la otra termina), salvo que el texto diga de forma expresa otra cosa: '
    '"SS" solo si dice que puede empezar cuando la otra empieza; "FF" solo si dice que no puede terminar antes que la '
    'otra. Que dos tareas se hagan al mismo tiempo no crea una dependencia entre ellas.'
)


# One worked example, unrelated to the evaluation cases.
EXAMPLE_TEXT = """Va lo de la feria del barrio, tenemos 20 días hábiles. Primero hay que sacar el permiso, 4 días, entre 2 y 9. Con el permiso ya podemos armar los puestos, una semana, de 3 a 8 días, y también pedir la luz, que nadie nos supo decir cuánto tarda. Los carteles los vamos pintando desde que arranca el armado de los puestos: 3 días, 2 si ayudan todos, 6 si no. Abrimos cuando estén los puestos y la luz, es 1 día."""
EXAMPLE_PLAN = {
    "deadline_days": 20,
    "tasks": [
        {"name": "Permiso", "min": 2, "likely": 4, "max": 9, "depends_on": []},
        {"name": "Armado de puestos", "min": 3, "likely": 5, "max": 8, "depends_on": [{"task": "Permiso", "type": "FS"}]},
        {"name": "Luz", "min": None, "likely": None, "max": None, "depends_on": [{"task": "Permiso", "type": "FS"}]},
        {"name": "Carteles", "min": 2, "likely": 3, "max": 6, "depends_on": [{"task": "Armado de puestos", "type": "SS"}]},
        {"name": "Apertura", "min": 1, "likely": 1, "max": 1, "depends_on": [
            {"task": "Armado de puestos", "type": "FS"}, {"task": "Luz", "type": "FS"}]},
    ],
}


def messages(text, with_example, default_fs=False):
    prompt = PROMPT.replace(TYPE_RULE, DEFAULT_FS_RULE) if default_fs else PROMPT
    shots = [
        {"role": "user", "content": EXAMPLE_TEXT},
        {"role": "assistant", "content": json.dumps(EXAMPLE_PLAN, ensure_ascii=False)},
    ]
    return [{"role": "system", "content": prompt}, *(shots if with_example else []), {"role": "user", "content": text}]


def chat(model, messages, schema):
    """One answer of a local Ollama model, forced to follow a JSON schema."""
    body = {
        "model": model, "stream": False, "think": False, "format": schema,
        "options": {"temperature": 0, "seed": 1, "num_ctx": 8192, "num_predict": 3000},
        "messages": messages,
    }
    request = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        content = json.load(response)["message"]["content"]
    try:
        return json.loads(content), content
    except json.JSONDecodeError:  # answer cut off at num_predict
        return None, content


def ask(model, text, with_example=False, default_fs=False):
    return chat(model, messages(text, with_example, default_fs), SCHEMA)


def examples(folder="data"):
    """Yield (example, correct plan) for every description of a set."""
    for path in sorted((ROOT / folder / "cases").glob("*.json")):
        case = json.loads(path.read_text())
        for example in case["examples"]:
            yield example, apply_missing(case["plan"], example["missing"])


def rescore(result):
    """Score saved predictions again, without calling the model."""
    plans = {example["id"]: plan for example, plan in examples(result.get("set", "data"))}
    for row in result["rows"]:
        prediction = row["prediction"] if isinstance(row["prediction"], dict) else None
        row["score"] = score(plans[row["id"]], prediction)
    result["total"] = total([r["score"] for r in result["rows"]])
    return result


def run_name(model, with_example=False, default_fs=False):
    name = model.replace(":", "-").replace("/", "-")
    return name + ("-example" if with_example else "") + ("-fs" if default_fs else "")


def evaluate(model, with_example=False, default_fs=False, folder="data"):
    rows = []
    for example, _ in examples(folder):
        text = (ROOT / folder / "descriptions" / f"{example['id']}.txt").read_text().strip()
        start = time.time()
        prediction, raw = ask(model, text, with_example, default_fs)
        rows.append({
            "id": example["id"], "country": example["country"], "seconds": round(time.time() - start, 1),
            "prediction": prediction if prediction else raw,
        })
        print(example["id"], rows[-1]["seconds"], "s", file=sys.stderr)
    label = model + (" + example" if with_example else "") + (" + default FS" if default_fs else "")
    return rescore({"model": label, "set": folder, "rows": rows})


def save(result, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(result["model"], json.dumps(result["total"], indent=2))


if __name__ == "__main__":
    if sys.argv[1] == "--rescore":
        for name in sys.argv[2:]:
            save(rescore(json.loads(Path(name).read_text())), Path(name))
    else:
        model, options = sys.argv[1], ("--example" in sys.argv, "--default-fs" in sys.argv)
        folder, out = ("data/heldout", "results/heldout") if "--heldout" in sys.argv else ("data", "results")
        save(evaluate(model, *options, folder), ROOT / out / f"{run_name(model, *options)}.json")
