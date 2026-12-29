import json
import subprocess
import sys

from src.evaluate import PROMPT
from src.publish_model import KEPT, write


def test_the_folder_is_complete_and_has_no_local_paths(tmp_path):
    adapter, target = tmp_path / "adapter", tmp_path / "out"
    adapter.mkdir()
    (adapter / "adapters.safetensors").write_bytes(b"weights")
    (adapter / "adapter_config.json").write_text(json.dumps({k: 1 for k in KEPT} | {"adapter_path": "/Users/me", "data": "x"}))
    write(adapter, target)
    assert {p.name for p in target.iterdir()} == {
        "README.md", "LICENSE", "example.py", "adapters.safetensors", "adapter_config.json", "prompt.txt", "src"}
    assert set(json.loads((target / "adapter_config.json").read_text())) == set(KEPT)
    assert (target / "prompt.txt").read_text() == PROMPT
    assert (target / "adapters.safetensors").read_bytes() == b"weights"
    assert not any(b"/Users/" in p.read_bytes() for p in target.rglob("*") if p.is_file())
    # The copied code works alone, outside this project.
    subprocess.run([sys.executable, "-c", "from src.answers import parse; from src.links import repair"], cwd=target, check=True)
