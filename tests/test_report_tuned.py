import re

from src.evaluate import ROOT
from src.report_tuned import scores


def test_the_readme_and_the_card_show_the_saved_results():
    total, unreadable = scores("test-tuned")
    shown = [round(100 * total[k]) for k in ("tasks_f1", "durations", "dependencies_f1")]
    assert unreadable == 0
    card = (ROOT / "model/README.md").read_text()
    assert [int(n) for n in re.findall(r"\| \*\*(\d+) %\*\* \|", card)] == shown
    readme = (ROOT / "README.md").read_text()
    for label, value in zip(("Tasks (F1)", "Exact durations (%)", "Dependencies (F1)"), shown):
        assert re.search(rf"^\| {re.escape(label)} \| \d+ \| \d+ \| {value} \|$", readme, re.M)
