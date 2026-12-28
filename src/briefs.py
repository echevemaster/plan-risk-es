"""Generate the Spanish writing briefs from the cases.

Usage: python -m src.briefs
"""

import json
from pathlib import Path

from src.simulate import apply_missing

ROOT = Path(__file__).parents[1]
STYLES = {"formal": "correo formal", "chat": "mensaje de chat", "notes": "notas de reunión", "voice": "audio transcrito"}
RELATION = {
    "FS": "empieza cuando termina «{}»",
    "SS": "empieza a la par de «{}» o después",
    "FF": "no puede terminar antes que «{}»",
}
INTRO = """# Guía para escribir las descripciones

Archivo generado con `python -m src.briefs`. No lo edite a mano.

Sirve para que personas escriban su propia versión de cada caso. Cada ficha indica el archivo donde va el texto.
Después, agregue la versión a `examples` en el caso, con `"author": "human"` y su país. Pautas:

- Escriba como lo contaría a otra persona, sin copiar la tabla ni seguir su orden.
- Incluya todas las tareas, sus duraciones, qué depende de qué y el plazo.
- Puede escribir números en palabras o usar semanas, si equivalen (1 semana = 5 días hábiles).
- Si una duración dice «no se sabe», no la invente: puede decirlo o directamente no mencionarla.
- No use un LLM para redactar ni corregir. Los errores naturales sirven.
"""


def _duration(task):
    if task["likely"] is None:
        return "no se sabe"
    if task["max"] == 0:
        return "hito, sin duración"
    if task["min"] == task["max"]:
        return f"{task['likely']} días"
    return f"{task['likely']} días, entre {task['min']} y {task['max']}"


def render(cases):
    parts = [INTRO]
    for case in cases:
        for example in case["examples"]:
            if example["author"] == "human":
                continue
            plan = apply_missing(case["plan"], example["missing"])
            names = {t["id"]: t["name"] for t in plan["tasks"]}
            parts.append(
                f"## {example['id']}\n\n"
                f"- **Situación:** {case['context']}\n"
                f"- **Estilo:** {STYLES[example['style']]}\n"
                f"- **Plazo:** {plan['deadline_days']} días hábiles\n"
                f"- **Archivo:** `data/descriptions/{example['id']}-human.txt`\n\n"
                "| Tarea | Duración | Dependencias |\n|---|---|---|\n"
                + "\n".join(
                    f"| {t['name']} | {_duration(t)} | "
                    + ("; ".join(RELATION[d["type"]].format(names[d["task"]]) for d in t["depends_on"]) or "ninguna")
                    + " |"
                    for t in plan["tasks"]
                )
                + "\n"
            )
    return "\n".join(parts)


if __name__ == "__main__":
    cases = [json.loads(p.read_text()) for p in sorted((ROOT / "data/cases").glob("*.json"))]
    (ROOT / "docs/briefs.md").write_text(render(cases))
