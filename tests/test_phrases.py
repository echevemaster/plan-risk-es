import json
import random
import re

from src.assistant import said_numbers
from src.phrases import PHRASES, compose, days, in_words, rows
from src.simulate import DURATION_KEYS

TASKS = {"una huerta": ["elegir el lugar", "comprar semillas", "armar los canteros", "instalar el riego", "plantar", "invitar vecinos", "abrir la huerta"],
         "un podcast": ["elegir el tema", "comprar micrófonos", "grabar", "editar", "publicar el episodio"]}


def test_every_phrase_has_the_slots_of_its_kind():
    times = {"N", "MIN", "MAX"}
    needed = {"after": {"A", "B"}, "after_both": {"A", "B", "C"}, "free": {"A"}, "start_start": {"A", "B"}, "finish_finish": {"A", "B"},
              "duration": {"T"} | times, "duration_no_min": {"T", "N", "MAX"}, "duration_eso": times, "unknown": {"T"},
              "unknown_eso": set(), "deadline": {"N"}, "open": set(), "close": set()}
    assert PHRASES.keys() == needed.keys()
    for kind, wanted in needed.items():
        for phrase in PHRASES[kind]:
            assert set(re.findall(r"{(\w+)}", phrase)) == wanted, phrase


def test_numbers_in_words_are_read_back():
    assert [in_words(n) for n in (1, 5, 16, 21, 30, 42, 100, 118)] == [
        "un", "cinco", "dieciséis", "veintiún", "treinta", "cuarenta y dos", "cien", "ciento dieciocho"]
    assert days(1, False) == "1 día" and days(10, True) == "diez días"


def test_texts_tell_the_whole_plan():
    for row in rows(TASKS, 300, seed=2):
        text, plan = row["text"].lower(), row["plan"]
        names = [t["name"] for t in plan["tasks"]]
        assert all(n.lower() in text for n in names), text
        assert "{" not in text and not re.search(r"\bunos (1|un)\b", text)
        assert " de el " not in text and " a el " not in text
        assert len(set(names)) == len(names)
        assert {d["task"] for t in plan["tasks"] for d in t["depends_on"]} <= set(names)
        assert "mínimo un," not in text and "un con suerte" not in text
        if re.search(r"\d", text):  # the reader does not know compound words such as "cuarenta y dos"
            numbers = {t[k] for t in plan["tasks"] for k in DURATION_KEYS} - {None} | {plan["deadline_days"]}
            assert numbers <= said_numbers(text) | {1}, text  # "un día" may be written in words


def test_texts_vary_and_repeat_with_the_same_seed():
    first, again = rows(TASKS, 60, seed=5), rows(TASKS, 60, seed=5)
    assert first == again and len({r["text"] for r in first}) == 60
    assert {r["style"] for r in first} == {"chat", "voice", "notes"}


def test_no_text_says_there_is_no_minimum_when_there_is_one():
    plan = {"deadline_days": 9, "tasks": [{"name": "Plantar", "min": 2, "likely": 3, "max": 6, "depends_on": []}]}
    for seed in range(40):
        assert {2, 3, 6, 9} <= said_numbers(compose(plan, "chat", random.Random(seed)))


def test_file_is_valid_json():
    assert json.dumps(PHRASES)


def test_short_projects_are_included():
    sizes = {len(row["plan"]["tasks"]) for row in rows(TASKS, 200, seed=3)}
    assert sizes == set(range(2, 8))
