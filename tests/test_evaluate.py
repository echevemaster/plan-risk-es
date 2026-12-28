from src.evaluate import EXAMPLE_PLAN, EXAMPLE_TEXT, messages, run_name
from src.simulate import DURATION_KEYS


def test_example_is_only_sent_when_requested():
    assert [m["role"] for m in messages("hola", False)] == ["system", "user"]
    assert [m["role"] for m in messages("hola", True)] == ["system", "user", "assistant", "user"]


def test_example_plan_is_consistent():
    names = [t["name"] for t in EXAMPLE_PLAN["tasks"]]
    assert len(set(names)) == len(names)
    assert all(d["task"] in names for t in EXAMPLE_PLAN["tasks"] for d in t["depends_on"])
    assert [t["name"] for t in EXAMPLE_PLAN["tasks"] if t["likely"] is None] == ["Luz"]
    assert all(set(DURATION_KEYS) <= t.keys() for t in EXAMPLE_PLAN["tasks"])
    assert "20 días" in EXAMPLE_TEXT


def test_default_fs_changes_only_the_relation_rule():
    before = messages("hola", True)
    after = messages("hola", True, default_fs=True)
    assert before[1:] == after[1:]
    old, new = before[0]["content"].splitlines(), after[0]["content"].splitlines()
    changed = [(a, b) for a, b in zip(old, new) if a != b]
    assert len(old) == len(new) and len(changed) == 1
    assert changed[0][0].startswith("- type:") and "salvo que el texto diga" in changed[0][1]


def test_run_names_keep_each_variant_apart():
    assert run_name("qwen3.5:4b") == "qwen3.5-4b"
    assert run_name("qwen3.5:4b", True) == "qwen3.5-4b-example"
    assert run_name("qwen3.5:4b", False, True) == "qwen3.5-4b-fs"
    assert run_name("qwen3.5:4b", True, True) == "qwen3.5-4b-example-fs"
