"""Exercise the bundled input and edge cases."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(*arguments, success=True):
    result = subprocess.run(
        [sys.executable, "app.py", *arguments],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30,
    )
    if success:
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)
    assert result.returncode == 2 and "error" in result.stderr.lower(), result


def rejects(payload, filename):
    with TemporaryDirectory() as directory:
        path = Path(directory) / filename
        path.write_text(payload, encoding="utf-8")
        invoke(str(path), "--json", success=False)

report = invoke("sample.json", "--json")
assert report["totals"] == {"left": 10, "right": 11, "rests": 3, "accents": 9, "right_pct": 52.38}
assert report["longest_runs"]["R"] == {"length": 6, "start": [1, 5], "end": [2, 2]}
assert report["longest_runs"]["L"] == {"length": 4, "start": [3, 1], "end": [3, 4]}
assert report["bars"][1]["accent_steps"] == [3, 5, 7]
assert report["bars"][1]["stroke_density"] == 0.75
from app import analyze

quiet = analyze({"pattern": "----", "steps_per_bar": 4})
assert quiet["totals"]["right_pct"] is None and quiet["longest_runs"] == {"R": None, "L": None}
rejects('{"pattern":"R L r | l l l l", "steps_per_bar":4}', "bad.json")
rejects('{"pattern":"rX", "steps_per_bar":2}', "bad.json")

print("Sample and edge cases passed.")


def check_accent_pct():
    import json
    from pathlib import Path
    import subprocess
    import sys
    from tempfile import TemporaryDirectory

    folder = Path(__file__).resolve().parent
    data = json.loads((folder / "sample.json").read_text(encoding="utf-8"))
    data["pattern"] = "| R l - - r L - - |"
    with TemporaryDirectory() as temp:
        path = Path(temp) / "case.json"
        path.write_text(json.dumps(data), encoding="utf-8-sig")
        result = subprocess.run([sys.executable, "app.py", str(path), "--json"], cwd=folder,
                                check=True, capture_output=True, timeout=30)
        report = json.loads(result.stdout)
        assert report["accent_pct"] == 50, report


check_accent_pct()
