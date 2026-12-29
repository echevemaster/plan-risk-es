"""Read the JSON plan in a model's answer."""

import json


def _close_late(text):
    """Undo a plan closed too early: '...}]}, {"name": ...' goes on as the same list of tasks. No data is added."""
    while True:
        try:
            _, end = json.JSONDecoder().raw_decode(text)
        except ValueError:
            return text
        if not (text[:end].endswith("]}") and text[end:].lstrip().startswith(",")):
            return text
        text = text[:end - 2] + text[end:]


def parse(content):
    """The JSON object of an answer, or None if it is not a usable plan."""
    try:
        plan = json.loads(_close_late(content[content.index("{"):content.rindex("}") + 1]))
        for t in plan["tasks"]:
            assert {"name", "min", "likely", "max", "depends_on"} <= t.keys()
            assert all({"task", "type"} <= d.keys() for d in t["depends_on"])
        return plan if "deadline_days" in plan else None
    except (ValueError, KeyError, TypeError, AttributeError, AssertionError):
        return None
