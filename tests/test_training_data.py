import json
import random

from src.assistant import said_numbers
from src.evaluate import examples, messages
from src.training_data import DOMAINS, brief, chat_row, faithful, random_plan, same_plan

NAMES = ["Elegir lugar", "Comprar semillas", "Armar canteros", "Instalar riego", "Plantar", "Abrir la huerta"]


def plans(n=200):
    rng = random.Random(3)
    return [random_plan(NAMES, rng) for _ in range(n)]


def test_random_plans_are_valid_and_varied():
    kinds, missing = set(), 0
    for plan in plans():
        seen = set()
        for t in plan["tasks"]:
            assert {d["task"] for d in t["depends_on"]} <= seen
            seen.add(t["name"])
            kinds |= {d["type"] for d in t["depends_on"]}
            if t["likely"] is None:
                missing += 1
                assert t["min"] is t["max"] is None
            else:
                assert 1 <= t["min"] <= t["likely"] <= t["max"] and t["min"] < t["max"]
        assert plan["deadline_days"] > 0
    assert kinds == {"FS", "SS", "FF"} and 20 < missing < 120


def test_same_seed_gives_the_same_plan():
    assert plans(3) == plans(3)


def test_brief_states_every_number_and_the_gap():
    for plan in plans(50):
        text = brief("Huerta", plan)
        expected = {t[k] for t in plan["tasks"] for k in ("min", "likely", "max")} - {None} | {plan["deadline_days"]}
        assert expected <= said_numbers(text)
        assert ("no se sabe" in text) == any(t["likely"] is None for t in plan["tasks"])


def test_text_with_a_lost_or_invented_number_is_rejected():
    plan = {"deadline_days": 30, "tasks": [
        {"name": "Plantar", "min": 2, "likely": 3, "max": 6, "depends_on": []}]}
    assert faithful("Plantar son 3 días, entre 2 y 6. Hay 30 días hábiles.", plan)
    assert not faithful("Plantar son 3 días, hasta 6. Hay 30 días hábiles.", plan)
    assert not faithful("Plantar son 3 días, entre 2 y 6. Hay 30 días hábiles y 14 vecinos.", plan)


def test_chat_row_uses_the_evaluation_prompt():
    plan = plans(1)[0]
    row = chat_row("hola", plan)["messages"]
    assert row[:2] == messages("hola", False)
    assert row[2]["role"] == "assistant" and json.loads(row[2]["content"]) == plan


def test_training_topics_are_not_evaluation_topics():
    used = " ".join(json.dumps(plan, ensure_ascii=False).lower() for folder in ("data", "data/heldout") for _, plan in examples(folder))
    for word in ("huerta", "podcast", "mural", "coro"):
        assert word not in used
    assert len(DOMAINS) == len(set(DOMAINS)) >= 20


def test_links_already_implied_by_others_are_not_generated():
    for plan in plans():
        after = {t["name"]: {d["task"] for d in t["depends_on"]} for t in plan["tasks"]}

        def ancestors(name):
            return set().union(*({o} | ancestors(o) for o in after[name]))

        for name, links in after.items():
            assert not any(a in ancestors(b) for a in links for b in links if a != b), plan


def test_text_that_reads_as_another_plan_is_rejected():
    def t(name, *after, kind="FS"):
        return {"name": name, "min": 1, "likely": 2, "max": 3, "depends_on": [{"task": a, "type": kind} for a in after]}

    plan = {"deadline_days": 9, "tasks": [t("Plantar"), t("Regar", "Plantar"), t("Abrir", "Regar")]}
    assert same_plan(plan, {"deadline_days": 9, "tasks": [t("plantar"), t("regar", "plantar", kind="SS"), t("abrir", "regar")]})
    assert not same_plan(plan, {"deadline_days": 9, "tasks": [t("Plantar"), t("Regar"), t("Abrir", "Regar")]})
    assert not same_plan(plan, {"deadline_days": 9, "tasks": [t("Plantar"), t("Regar", "Plantar"), t("Abrir", "Regar", "Plantar"), t("Otra", "Abrir")]})
    assert not same_plan(plan, None)


def test_other_word_forms_are_the_same_task_but_swapped_durations_are_not():
    def t(name, likely, *after):
        return {"name": name, "min": 1, "likely": likely, "max": 9, "depends_on": [{"task": a, "type": "FS"} for a in after]}

    plan = {"deadline_days": 20, "tasks": [t("Reunir al coro", 2), t("Reservar sala", 3, "Reunir al coro"), t("Vender entradas", 4)]}
    nouns = [t("Reunión del coro", 2), t("Venta de entradas", 4), t("Reserva de sala", 3, "Reunión del coro")]
    assert same_plan(plan, {"deadline_days": 20, "tasks": nouns})
    swapped = [t("Reunión del coro", 3), t("Venta de entradas", 4), t("Reserva de sala", 2, "Reunión del coro")]
    assert not same_plan(plan, {"deadline_days": 20, "tasks": swapped})
