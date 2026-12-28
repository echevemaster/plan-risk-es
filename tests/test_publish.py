import json
import re

from src.publish import CARD, SPLITS, rows, write
from src.score import score, total


def test_rows_hold_every_text_once_and_splits_share_no_project():
    validation, test = rows("data"), rows("data/heldout")
    assert (len(validation), len(test)) == (12, 10)
    assert len({r["id"] for r in validation + test}) == 22 and all(r["text"] for r in validation + test)
    assert not {r["case_id"] for r in validation} & {r["case_id"] for r in test}



def test_projects_from_an_unlicensed_source_are_left_out():
    data = rows("data") + rows("data/heldout")
    assert not [r["id"] for r in data if "figshare" in (r["source"]["url"] or "")]


def test_missing_durations_are_null_in_the_plan():
    for row in rows("data") + rows("data/heldout"):
        empty = {f"{t['id']}.duration" for t in row["plan"]["tasks"] if t["min"] is t["likely"] is t["max"] is None}
        assert empty == set(row["missing"])


def test_card_numbers_match_the_data():
    card = CARD.read_text()
    for name, folder in SPLITS.items():
        data = rows(folder)
        line = f"| `{name}` | {len(data)} | {len({r['case_id'] for r in data})} | {sum(bool(r['missing']) for r in data)} |"
        assert line in card
    data = rows("data") + rows("data/heldout")
    listed = re.search(r"imitates: ([A-Z, ]+) \|", card).group(1).split(", ")
    assert listed == sorted({r["country"] for r in data})
    assert {r["style"] for r in data} == {"chat", "voice", "notes", "formal"}
    assert {r["author"] for r in data} == {"llm"}


def test_written_files_round_trip_and_the_included_scorer_works(tmp_path):
    write(tmp_path)
    assert {str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*") if p.is_file()} == {
        "README.md", "score.py", "data/validation.jsonl", "data/test.jsonl"}
    data = [json.loads(line) for line in (tmp_path / "data/test.jsonl").read_text().splitlines()]
    assert data == rows("data/heldout")
    names = lambda plan: {t["id"]: t["name"] for t in plan["tasks"]}
    perfect = [{**r["plan"], "tasks": [{**t, "depends_on": [{**d, "task": names(r["plan"])[d["task"]]} for d in t["depends_on"]]}
                                       for t in r["plan"]["tasks"]]} for r in data]
    result = total([score(r["plan"], p) for r, p in zip(data, perfect)])
    assert result["tasks_f1"] == result["dependencies_f1"] == result["durations"] == 1
